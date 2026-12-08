#!/usr/bin/env python3
"""Write docs/goat/pages/index.html from catalog.json, and check it. Standard library only.

  python3 -I docs/goat/pages/build.py           write index.html
  python3 -I docs/goat/pages/build.py --check   fail when index.html is not what this writes,
                                                when catalog.json and the splash-page skill's
                                                examples.md list different pages, when a page
                                                lacks its tagline, or when a
                                                capture is missing

catalog.json is written by collect.py from the live pages. Only top-level pages are
listed: an entry with a parent is a sub-page, reached from its parent page, and is
left out. groups.json sets the order of the sections and their labels; every top-level
page is in exactly one section, and a page not ready for use (named in status) is in
the last section, dev, which holds nothing else. A section with one page shows no
heading, except dev. The styles are the
splash-page skill's own (.claude/skills/splash-page/templates/site/assets/site.css)
with this page's tokens (extra.css) and additions (extra-tail.css).
"""
import html
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

sys.path.insert(0, os.path.join(ROOT, "docs", "design-system"))
import sitebar  # noqa: E402
SKILL = os.path.join(ROOT, ".claude", "skills", "splash-page")
OUT = os.path.join(HERE, "index.html")
DEV = "dev"        # the last section: every page not ready for use, and nothing else
LABEL_MAX = 24     # a section label's length; longer reads as a headline that competes with the cards
HEAD = "<!-- Written by docs/goat/pages/build.py from page.html and catalog.json; edit those, then run the script. -->\n"
sys.path.insert(0, HERE)
from collect import pages as listed  # noqa: E402  the same reading of examples.md collect.py uses


def read(*p):
    with open(os.path.join(*p)) as f:
        return f.read()


def esc(s):
    return html.escape(s, quote=True)


def md(s):
    """Escape, then turn `code` spans from examples.md into <code>."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def plate(i, p, status=None):
    addr = re.sub(r"^https?://", "", p["url"])
    return f'''    <article class="plate" id="{esc(p["slug"])}" data-kind="{p["kind"]}">
      <a class="print" href="{esc(p["url"])}"><picture><source media="(prefers-color-scheme: dark)" srcset="shots/{p["slug"]}-dark.jpg"><img src="shots/{p["slug"]}-light.jpg" width="1080" height="675" loading="lazy" alt="The first screen of the {esc(p["name"])} landing page."></picture></a>
      <div>
        <span class="no">{esc(addr)}</span>
        <h4><a href="{esc(p["url"])}">{esc(p["name"])}</a>{f' <span class="st">{esc(status)}</span>' if status else ""}</h4>
        <p class="tg">{esc(p["tagline"])}</p>
        <p class="ld">{esc(p["lede"])}</p>
        <p class="fs"><b>First screen:</b> {md(p["shows"])}</p>
        <p class="go"><a href="{esc(p["url"])}">Open the page</a><a href="{esc(p["repo"])}">Repository</a></p>
      </div>
    </article>'''


def plates(groups):
    status = json.loads(read(HERE, "groups.json")).get("status", {})
    out, i = [], 0
    for g, members in groups:
        if headed(g, members):
            out.append(f'    <h3 class="gh" id="g-{g["id"]}"><span>{esc(g["title"])}</span></h3>')
        for p in members:
            i += 1
            out.append(plate(i, p, status.get(p["slug"])))
    return "\n".join(out)


def headed(g, members):
    """A section carries its label when it has more than one page; the In development section always does."""
    return len(members) > 1 or g["id"] == DEV


def grouped(cat):
    """[(group, [top-level page, ...]), ...] in the order of groups.json. Sub-pages are left out."""
    by = {p["slug"]: p for p in cat["pages"] if not p.get("parent")}
    return [(g, [by[s] for s in g["pages"] if s in by]) for g in json.loads(read(HERE, "groups.json"))["groups"]]


def problems(cat, groups_doc):
    """What is wrong with the catalogue's structure: sub-pages, sections, the In development section."""
    bad = []
    by = {p["slug"]: p for p in cat["pages"]}
    sub = {s for s, p in by.items() if p.get("parent")}
    status = groups_doc.get("status", {})
    for s in sorted(sub):
        par = by[s]["parent"]
        if par not in by:
            bad.append(f"{s}: its parent {par} is not in catalog.json")
        elif by[par].get("parent"):
            bad.append(f"{s}: its parent {par} is itself a sub-page; a parent is a top-level page")
    placed = [s for g in groups_doc["groups"] for s in g["pages"]]
    for s in sorted(set(placed) & sub):
        bad.append(f"groups.json places {s}, a sub-page of {by[s]['parent']}; sub-pages are reached from their parent and are in no section")
    for s in sorted(set(by) - sub - set(placed)):
        bad.append(f"{s} is a top-level page in catalog.json and in no section of groups.json")
    for s in sorted(set(placed) - set(by)):
        bad.append(f"groups.json names {s}, which catalog.json does not have")
    for s in sorted({s for s in placed if placed.count(s) > 1}):
        bad.append(f"groups.json puts {s} in more than one section")
    for s in sorted(set(status) - set(by)):
        bad.append(f"groups.json status names {s}, which catalog.json does not have")
    ids = [g["id"] for g in groups_doc["groups"]]
    if status and (not ids or ids[-1] != DEV):
        bad.append(f"groups.json: pages not ready for use are listed in status, and the last section is not {DEV}")
    for g in groups_doc["groups"]:
        if g["id"] == DEV:
            for s in g["pages"]:
                if s not in status:
                    bad.append(f"groups.json: {s} is in the In development section and has no status; a released page goes in its own section")
        else:
            for s in g["pages"]:
                if s in status:
                    bad.append(f"groups.json: {s} is {status[s]} and sits in section {g['id']}; a page not ready for use goes in the last section, {DEV}")
        t = g["title"]
        if "says" in g:
            bad.append(f"groups.json section {g['id']}: a section has a label only, no line under it that restates its pages")
        if len(t) > LABEL_MAX or t.endswith((".", ":")) or len(t.split()) > 4:
            bad.append(f"groups.json section {g['id']}: \"{t}\" reads as a sentence; a section title is a short label (at most four words, {LABEL_MAX} characters)")
    return bad


def render(cat):
    groups = grouped(cat)
    ps = [p for _, members in groups for p in members]
    icon = "data:image/svg+xml," + urllib.parse.quote(read(HERE, "icon.svg").strip(), safe="=:/ '")
    css = read(SKILL, "templates", "site", "assets", "site.css")
    css = read(HERE, "extra.css") + css[css.index("* { box-sizing"):] + read(HERE, "extra-tail.css")
    bg = "\n".join(f"{p['slug']:<22}{p['url']}" for p in ps)
    page = read(HERE, "page.html")
    for k, v in {
        "ICON": icon, "CSS": css, "JS": read(HERE, "catalogue.js"), "BGCODE": esc(bg),
        "FIRST_NAME": esc(ps[0]["name"]), "FIRST_URL": esc(ps[0]["url"]), "FIRST_SLUG": ps[0]["slug"],
        "COUNT": str(len(ps)),
        "PLATES": plates(groups),
        "GROUPNAV": "".join(f'<a href="#g-{g["id"]}">{esc(g["title"])} <span>{len(m)}</span></a>' for g, m in groups if headed(g, m)),
        "PAGES_JSON": json.dumps([{"name": p["name"], "url": p["url"], "slug": p["slug"]} for p in ps]),
    }.items():
        page = page.replace("{{" + k + "}}", v)
    return HEAD + page


def main():
    cat = json.loads(read(HERE, "catalog.json"))
    page = sitebar.apply(render(cat), "goat/pages/")
    bad = []
    if "--check" in sys.argv[1:]:
        if not os.path.exists(OUT) or read(OUT) != page:
            bad.append("index.html is not current: run python3 -I docs/goat/pages/build.py")
    else:
        with open(OUT, "w") as f:
            f.write(page)
    want = [p["url"] for p in listed()]
    have = [p["url"] for p in cat["pages"]]
    if want != have:
        bad.append(f"catalog.json lists {have}, examples.md lists {want}: run collect.py --shots")
    for p in cat["pages"]:
        if not p["tagline"]:
            bad.append(f"{p['slug']}: no tagline in catalog.json")
        if p.get("tree") is False:
            bad.append(f"{p['slug']}: no goat-tree strip or site bar linking to this catalogue (splash-page skill, section 3)")
        for scheme in ("light", "dark"):
            if not os.path.exists(os.path.join(HERE, "shots", f"{p['slug']}-{scheme}.jpg")):
                bad.append(f"shots/{p['slug']}-{scheme}.jpg is missing")
    bad += problems(cat, json.loads(read(HERE, "groups.json")))
    if "{{" in page:
        bad.append("a {{...}} marker was not filled")
    for b in bad:
        print("docs/goat/pages:", b)
    if bad:
        return 1
    top = sum(len(m) for _, m in grouped(cat))
    print(f"docs/goat/pages: current; {top} top-level pages listed, {len(cat['pages']) - top} sub-pages reached from their parents")
    return 0


if __name__ == "__main__":
    sys.exit(main())
