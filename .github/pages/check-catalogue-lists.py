#!/usr/bin/env python3
"""Fail when a hand-built goat page is missing from the page list or the catalogue, or when a
sub-page or a page not ready for use would land among the catalogue's top-level pages.

  python3 -I .github/pages/check-catalogue-lists.py

Every docs/goat/<slug>/index.html is a landing page served at
https://usareur-af.github.io/goatdocs/goat/<slug>/. Each one must have a row in
the splash-page skill's list (.claude/skills/splash-page/examples.md) and an
entry in the public catalogue (docs/goat/pages/catalog.json, which build.py
renders as goat/pages/). Two directories are not entries: the catalogue itself,
and the splash-page skill's own page, which is for people who build pages.

A sub-page is listed in catalog.json with a parent, and the catalogue leaves it out. Two
rules find sub-pages so none slips into the main grid without one:
  - a page served under another catalogued page's path (goat/goatbuilder/core/ under
    goat/goatbuilder/) has that page as its parent;
  - a page in a site-bar menu whose home is itself a page of the menu (the Security menu,
    home goat/security/) has the home as its parent.
The catalogue's sections (groups.json) place no sub-page, and a page not ready for use only
in the last section (build.py, problems). No page's footer Elsewhere list links a sub-page.
Standard library only.
"""
import json
import os
import posixpath
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GOAT = os.path.join(ROOT, "docs", "goat")
EXAMPLES = os.path.join(ROOT, ".claude", "skills", "splash-page", "examples.md")
CATALOG = os.path.join(GOAT, "pages", "catalog.json")
BASE = "https://usareur-af.github.io/goatdocs/goat/"
NOT_ENTRIES = {"pages", "splash-page"}
SITE = "https://usareur-af.github.io/goatdocs/"
sys.path.insert(0, os.path.join(GOAT, "pages"))
sys.path.insert(0, os.path.join(ROOT, "docs", "design-system"))
import build  # noqa: E402  docs/goat/pages/build.py: the catalogue's own structure rules
import sitebar  # noqa: E402


def subpage_rules(pages):
    """Every page the two rules make a sub-page must carry that parent."""
    bad = []
    path = {p["slug"]: p["url"][len(SITE):] for p in pages if p["url"].startswith(SITE)}
    slug_of = {v: k for k, v in path.items()}
    for p in pages:
        mine = path.get(p["slug"])
        if not mine:
            continue
        above = [o for o in path.values() if o != mine and mine.startswith(o) and o != "goat/"]
        if above:
            want = slug_of[max(above, key=len)]
            if p.get("parent") != want:
                bad.append(f"{p['slug']}: served under {want}'s page, so it is a sub-page: add \"parent\": \"{want}\" to its catalog.json entry")
    for g in sitebar.GROUPS:
        if len(g) == 3 and g[1] in g[2] and g[1] in slug_of:
            home = slug_of[g[1]]
            for m in g[2]:
                if m != g[1] and m in slug_of and next(p for p in pages if p["slug"] == slug_of[m]).get("parent") != home:
                    bad.append(f"{slug_of[m]}: in the {g[0]} menu under {home}, so it is a sub-page: add \"parent\": \"{home}\" to its catalog.json entry")
    return bad


def elsewhere_rules(pages):
    """No footer Elsewhere list, generated or hand-written, links a sub-page."""
    bad = []
    sub = {p["url"][len(SITE):]: p["slug"] for p in pages if p.get("parent") and p["url"].startswith(SITE)}
    sub.update({p["url"]: p["slug"] for p in pages if p.get("parent")})
    for d, _, files in os.walk(os.path.join(ROOT, "docs")):
        if "index.html" not in files:
            continue
        here = os.path.relpath(d, os.path.join(ROOT, "docs")).replace(os.sep, "/") + "/"
        text = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        blocks = re.findall(r'<nav class="sitebar-elsewhere".*?</nav>', text, re.S)
        blocks += re.findall(r"<h2>Elsewhere</h2>.*?</ul>", text, re.S)
        for b in blocks:
            for h in re.findall(r'href="([^"#]*)', b):
                to = h if h.startswith("http") else posixpath.normpath(posixpath.join(here, h)) + "/"
                if to in sub:
                    bad.append(f"docs/{here}index.html: its Elsewhere list links {sub[to]}, a sub-page; link its parent instead")
    return bad


def main():
    listed = open(EXAMPLES).read()
    cat = json.load(open(CATALOG))
    catalogued = {p["url"] for p in cat["pages"]}
    bad = subpage_rules(cat["pages"]) + elsewhere_rules(cat["pages"])
    bad += [f"docs/goat/pages: {b}" for b in build.problems(cat, json.load(open(os.path.join(GOAT, "pages", "groups.json"))))]
    for slug in sorted(os.listdir(GOAT)):
        if slug in NOT_ENTRIES or not os.path.isfile(os.path.join(GOAT, slug, "index.html")):
            continue
        url = f"{BASE}{slug}/"
        if f"| {url} |" not in listed:
            bad.append(f"docs/goat/{slug}/index.html: no row for {url} in .claude/skills/splash-page/examples.md")
        if url not in catalogued:
            bad.append(f"docs/goat/{slug}/index.html: {url} is not in docs/goat/pages/catalog.json:"
                       " run python3 -I docs/goat/pages/collect.py --shots, then build.py")
    for line in bad:
        print(line, file=sys.stderr)
    if bad:
        return 1
    print("every hand-built goat page is in the page list and the catalogue; sub-pages and pages not ready for use stay out of the main grid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
