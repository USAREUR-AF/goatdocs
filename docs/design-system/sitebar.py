#!/usr/bin/env python3
"""The goat site bar: one navigation for every goat page goatdocs serves.

This file is the only place the site's navigation is written down. It holds the
structure (GROUPS, PAGES) and writes four pieces of markup into a page, each between
a pair of markers:

  <!-- sitebar:head --> ... <!-- /sitebar:head -->    the face, sitebar.css and sitebar.js
  <!-- sitebar:top --> ... <!-- /sitebar:top -->      the site bar, and the page's "On this page" row
  <!-- sitebar:pager --> ... <!-- /sitebar:pager -->  previous / next within the page's group
  <!-- sitebar:related --> ... <!-- /sitebar:related -->  optional: a "Related explainers" block
  <!-- sitebar:elsewhere --> ... <!-- /sitebar:elsewhere -->  optional: the footer's Elsewhere links, in short
                                                       labelled groups, from the catalogue (docs/goat/pages/groups.json)

Every page's build calls apply(); a hand-written page is rewritten with --write.

  python3 -I docs/design-system/sitebar.py --write   rewrite the markers in every page
  python3 -I docs/design-system/sitebar.py --check   fail if any page differs from what this writes,
                                                     or its site bar differs from the canonical one

The rule: the site bar never changes between pages. Only the mark of the current page and
the current group differs, and the check strips those before it compares.
"""
import html
import json
import os
import posixpath
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
REPO = "https://github.com/USAREUR-AF/goatcore"

# Every goat page: its path under docs/ (a directory, served as index.html), its label in the
# menus and the pager, and its sections for the "On this page" row (id, label), in page order.
PAGES = {
    "goat/": ("Overview", [("what", "What it is"), ("parts", "The parts"), ("first-hour", "First hour"), ("numbers", "Numbers")]),
    "goat/security/": ("Security", [("position", "The idea"), ("rebuild", "Rebuild"), ("status", "Status"), ("start", "Try it")]),
    "goat/sec4laymen/": ("Security in plain words", [("basics", "Letters"), ("locks", "Locks"), ("route", "Sealed route"), ("trust", "No inside"), ("quantum", "Quantum"), ("rebuild", "Rebuild"), ("words", "Words")]),
    "goat/hybrid-encryption/": ("Hybrid encryption", [("why", "Why"), ("idea", "The idea"), ("share", "Shared secret"), ("encrypt", "Step by step"), ("pq", "Post-quantum"), ("goat", "In goat"), ("words", "Words")]),
    "goat/diffie-hellman/": ("Diffie-Hellman", [("exchange", "The exchange"), ("eve", "What Eve sees"), ("forward", "Forward secrecy"), ("mitm", "Authentication"), ("hybrid", "In hybrid encryption")]),
    "goat/elliptic-curves/": ("Elliptic curves", [("curve", "The curve"), ("name", "The name"), ("add", "Adding points"), ("sizes", "Key sizes"), ("ecdh", "ECDH"), ("quantum", "Quantum")]),
    "goat/quantum-and-llms/": ("Quantum and AI threats", [("jobs", "Two jobs"), ("shor", "Shor"), ("qec", "Error correction"), ("week", "The week"), ("hybrid", "Hybrid"), ("estimates", "Estimates"), ("hndl", "Harvest now"), ("sources", "Sources")]),
    "goat/security/phoenix/": ("Phoenix site rebuild", [("why", "Why"), ("carried", "What returns"), ("modes", "Two modes"), ("steps", "Seven steps"), ("passkeys", "Passkeys"), ("drift", "Drift"), ("endpoints", "Devices"), ("root", "Root of trust"), ("review", "Review page"), ("status", "Status")]),
    "goat/security/connections/": ("Every connection", [("map", "One site"), ("handshake", "Handshake"), ("authorities", "Certificates"), ("fips", "Validated")]),
    "goat/security/notes/": ("Security notes and sources", [("layers", "Layers"), ("mtls", "Mutual TLS"), ("boundary", "Boundary"), ("clocks", "Clocks"), ("zero-trust", "Four checks"), ("quantum", "Quantum"), ("code", "In the code")]),
    "goat/goatbuilder/": ("goatbuilder", [("roles", "Roles"), ("billie", "Billie kids"), ("services", "Services"), ("path", "One path"), ("metal", "From the metal"), ("try", "Try it")]),
    # The machine roles goatbuilder builds that have no landing page of their own (docs/goat/goatbuilder/roles.py).
    "goat/goatbuilder/core/": ("core", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/obs/": ("obs", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/phone/": ("phone", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/breakglass/": ("break-glass", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/network-jump/": ("Network-gear jump box", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/federation-boundary/": ("Federation boundary", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/simple-boundary/": ("Simple boundary", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/octo-pod/": ("octo-pod", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goatbuilder/your-own-role/": ("Your own role", [("what", "What it is"), ("build", "What it builds"), ("status", "Status"), ("code", "The code")]),
    "goat/goat-cli/": ("goat command line", [("health", "Health"), ("who", "Who"), ("access", "Access"), ("errors", "Errors"), ("verbs", "Verbs"), ("try", "Try it")]),
    "goat/panoscope/": ("panoscope", [("what", "What it is"), ("screens", "Screens"), ("draw", "What it draws"), ("load", "Load"), ("start", "Quick start")]),
    "goat/fieldkit-feeds/": ("Fieldkit feeds", [("how", "How it works"), ("screens", "Screens"), ("runs", "What runs"), ("numbers", "Numbers")]),
    "goat/industry/": ("For industry", [("fit", "Fit"), ("nations", "Everywhere"), ("standards", "Standards"), ("license", "License"), ("path", "Path"), ("contact", "Contact")]),
    "hello-galaxy/": ("Hello Galaxy tutorial", [("series", "The series"), ("start", "Start"), ("numbers", "Numbers")]),
    "goat/splash-page/": ("Landing pages", [("gallery", "What it builds"), ("where", "Where it lives"), ("checks", "Checks"), ("start", "Start")]),
    "goat/cost-calculator/": ("Cost calculator", [("calc", "Calculator"), ("scale", "Cloud at scale"), ("prices", "Prices"), ("assume", "Assumptions")]),
    "goat/cost-calculator/projections/": ("How cost scales", [("sites", "Sites"), ("users", "Users"), ("data", "Data"), ("regions", "Regions"), ("integrations", "Integrations"), ("tco", "3 years")]),
    "goat/pages/": ("All pages", [("plates", "The pages")]),
}

# The site bar, left to right after the wordmark. A plain link is (label, path); a group is
# (label, home, [paths]) and opens as a menu. A group's pages are its previous/next order.
GROUPS = [
    ("Overview", "goat/"),
    ("Security", "goat/security/", ["goat/security/", "goat/security/phoenix/", "goat/sec4laymen/", "goat/hybrid-encryption/", "goat/diffie-hellman/",
                                    "goat/elliptic-curves/", "goat/quantum-and-llms/", "goat/security/notes/"]),
    ("Components", "goat/#parts", ["goat/goatbuilder/", "goat/goat-cli/", "goat/panoscope/", "goat/fieldkit-feeds/", "goat/industry/"]),
    ("Guides", "goat/pages/", ["hello-galaxy/", "goat/cost-calculator/", "goat/splash-page/"]),
    ("All pages", "goat/pages/"),
]

MARK = ('<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="square" aria-hidden="true">'
        '<path d="M24 22L12 18L6 28L10 40L18 44"/><path d="M40 22L52 18L58 28L54 40L46 44"/><path d="M24 22L26 38L32 48L38 38L40 22"/></svg>')
GH = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0c4.42 0 8 3.58 8 8a8.01 8.01 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 '
      '0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82a7.6 7.6 0 0 0-4 0C3.49 1.13 '
      '2.82 1.35 2.82 1.35c-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66'
      '-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A8 8 0 0 1 0 8c0-4.42 '
      '3.58-8 8-8Z"/></svg>')
CHEVRON = '<svg class="sitebar__chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5L6 7.5L9 4.5"/></svg>'


# without the script, menus open on hover and keyboard focus, and on a phone the groups form one scrolling row
NOSCRIPT = (".sitebar__group:hover>.sitebar__menu,.sitebar__group:focus-within>.sitebar__menu{display:block}"
            ".sitebar-toc:target{display:block}"
            "@media (max-width:999px){.sitebar__toggle{display:none!important}.sitebar__nav{display:block;position:static;overflow-x:auto;"
            "box-shadow:none;border:0}.sitebar__list{flex-direction:row;padding:0}.sitebar__item{border:0}"
            ".sitebar__group>.sitebar__menu{display:none!important}}")

# Page contents: on wide windows (1200 px and up) a vertical list overlaid on the left, in its own lane; the page
# moves right by the lane's width so the list never covers it. Narrower, the list is a menu opened by Contents.


def esc(s):
    return html.escape(s, quote=True)


def href(here, to):
    """A relative link from page `here` to page `to` (both paths under docs/, `to` may carry #id)."""
    path, _, frag = to.partition("#")
    rel = posixpath.relpath(path or here, here.rstrip("/") or ".")
    rel = "./" if rel == "." else rel + ("/" if path.endswith("/") and not rel.endswith("/") else "")
    return rel + ("#" + frag if frag else "")


def group_of(page):
    for g in GROUPS:
        if len(g) == 3 and page in g[2]:
            return g
    return None


def head(page):
    up = href(page, "design-system/")
    return (f'<link rel="preload" href="{up}fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
            f'<link rel="stylesheet" href="{up}sitebar.css">\n'
            f'<script src="{up}sitebar.js" defer></script>\n'
            f'<noscript><style>{NOSCRIPT}</style></noscript>')


def top(page):
    if page not in PAGES:
        raise SystemExit(f"sitebar.py: {page} is not in PAGES")
    mine = group_of(page)
    items = []
    for i, g in enumerate(GROUPS):
        if len(g) == 2:
            cur = ' aria-current="page"' if g[1] == page else ""
            items.append(f'<li class="sitebar__item"><a class="sitebar__top" href="{href(page, g[1])}"{cur}>{esc(g[0])}</a></li>')
            continue
        label, _, members = g
        cur = " data-current" if g is mine else ""
        links = "".join(
            f'<li><a href="{href(page, m)}"{" aria-current=\"page\"" if m == page else ""}>{esc(PAGES[m][0])}</a></li>' for m in members)
        items.append(f'<li class="sitebar__item sitebar__group"{cur}><button class="sitebar__top" type="button" aria-expanded="false" '
                     f'aria-controls="sitebar-m{i}">{esc(label)}{CHEVRON}</button>'
                     f'<ul class="sitebar__menu" id="sitebar-m{i}">{links}</ul></li>')
    bar = (f'<header class="sitebar">\n'
           f'  <div class="sitebar__bar">\n'
           f'    <a class="sitebar__brand" href="{href(page, "goat/")}">{MARK}<span>goat</span></a>\n'
           f'    <button class="sitebar__toggle" type="button" aria-expanded="false" aria-controls="sitebar-nav">'
           f'<span class="sitebar__burger" aria-hidden="true"></span>Menu</button>\n'
           f'    <nav class="sitebar__nav" id="sitebar-nav" aria-label="goat pages"><ul class="sitebar__list">{"".join(items)}</ul></nav>\n'
           f'    <a class="sitebar__contents" href="#sitebar-contents" role="button" aria-expanded="false" aria-controls="sitebar-contents">'
           f'Contents{CHEVRON}</a>\n'
           f'    <a class="sitebar__gh" href="{REPO}">{GH}<span>GitHub</span></a>\n'
           f'  </div>\n')
    sections = PAGES[page][1]
    if not sections:
        raise SystemExit(f"sitebar.py: {page} has no sections; every page lists its contents")
    links = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in sections)
    toc = (f'<nav class="sitebar-toc" id="sitebar-contents" aria-label="Contents" data-nosnippet>'
           f'<p class="sitebar-toc__title">Contents</p><ul>{links}</ul></nav>')
    return bar + '</header>\n' + toc


def pager(page):
    g = group_of(page)
    if not g:
        return ""
    label, home, members = g
    i = members.index(page)

    def card(cls, rel, word, m):
        if m is None:
            return f'<span class="sitebar-pager__{cls}" aria-hidden="true"></span>'
        return (f'<a class="sitebar-pager__{cls}" href="{href(page, m)}" rel="{rel}">'
                f'<span>{word}</span><strong>{esc(PAGES[m][0])}</strong></a>')
    prev = members[i - 1] if i > 0 else None
    nxt = members[i + 1] if i + 1 < len(members) else None
    return (f'<nav class="sitebar-pager" aria-label="{esc(label)} pages">'
            f'{card("prev", "prev", "Previous", prev)}'
            f'<a class="sitebar-pager__group" href="{href(page, home)}">{esc(label)} <span>{i + 1} of {len(members)}</span></a>'
            f'{card("next", "next", "Next", nxt)}</nav>')


# "Related explainers": pages that carry it, and the pages each lists with a one-line reason.
RELATED = {
    "goat/security/": ["goat/hybrid-encryption/", "goat/diffie-hellman/", "goat/elliptic-curves/", "goat/quantum-and-llms/"],
    "goat/hybrid-encryption/": ["goat/diffie-hellman/", "goat/elliptic-curves/", "goat/quantum-and-llms/", "goat/security/"],
}
SAYS = {
    "goat/security/": "How goat is secured: tunnels, certificates, and rebuilding a site.",
    "goat/hybrid-encryption/": "One message encrypted once, readable by many people.",
    "goat/diffie-hellman/": "How two machines agree on a secret key in public.",
    "goat/elliptic-curves/": "The math behind today's small, fast public keys.",
    "goat/quantum-and-llms/": "Why that math is under threat, and what replaces it.",
}


def related(page):
    if page not in RELATED:
        return ""
    cards = "".join(f'<li><a href="{href(page, m)}"><strong>{esc(PAGES[m][0])}</strong><span>{esc(SAYS[m])}</span></a></li>'
                    for m in RELATED[page])
    return (f'<aside class="sitebar-related" aria-labelledby="sitebar-related-h"><h2 id="sitebar-related-h">Related explainers</h2>'
            f'<ul>{cards}</ul></aside>')


# The footer's Elsewhere links: groups.json "elsewhere" names catalogue pages by slug, plus four fixed
# destinations. Only top-level pages may appear (a sub-page is reached from its parent), and a page
# not ready for use carries its status. Every group has at least two links, so its label never just
# repeats its one link.
CATALOGUE = os.path.join(DOCS, "goat", "pages")
FIXED = {"@docs": ("Documentation", None), "@pages": ("Every goat page", "goat/pages/"),
         "@repos": ("Every public repository", "reference/repositories/"),
         "@errors": ("Every error code", "reference/errors/")}
SITE = "https://usareur-af.github.io/goatdocs/"


def elsewhere(page):
    with open(os.path.join(CATALOGUE, "groups.json"), encoding="utf-8") as f:
        doc = json.load(f)
    with open(os.path.join(CATALOGUE, "catalog.json"), encoding="utf-8") as f:
        by = {p["slug"]: p for p in json.load(f)["pages"]}
    status = doc.get("status", {})
    out = []
    for g in doc["elsewhere"]:
        if len(g["links"]) < 2:
            raise SystemExit(f"sitebar.py: Elsewhere group {g['title']!r} has one link; fold it into another group")
        items = []
        for s in g["links"]:
            mark = ""
            if s in FIXED:
                label, to = FIXED[s]
                link = (posixpath.relpath(".", page.rstrip("/")) + "/") if to is None else href(page, to)
            elif s not in by:
                raise SystemExit(f"sitebar.py: Elsewhere names {s}, which docs/goat/pages/catalog.json does not have")
            elif by[s].get("parent"):
                raise SystemExit(f"sitebar.py: Elsewhere names {s}, a sub-page of {by[s]['parent']}; only top-level pages go there")
            else:
                p = by[s]
                if p["url"].startswith(SITE):
                    to = p["url"][len(SITE):]
                    label, link = PAGES[to][0] if to in PAGES else p["name"], href(page, to)
                else:
                    label, link = p["name"], p["url"]
                if s in status:
                    mark = f' <span class="sitebar-elsewhere__st">{esc(status[s].lower())}</span>'
            cur = ' aria-current="page"' if link == "./" else ""
            items.append(f'<li><a href="{esc(link)}"{cur}>{esc(label)}</a>{mark}</li>')
        out.append(f'<h2>{esc(g["title"])}</h2><ul>{"".join(items)}</ul>')
    return f'<nav class="sitebar-elsewhere" aria-label="Elsewhere">{"".join(out)}</nav>'


PARTS = {"head": head, "top": top, "pager": pager, "related": related, "elsewhere": elsewhere}
REQUIRED = ("head", "top", "pager")


def _region(name):
    return re.compile(r"<!-- sitebar:%s -->.*?<!-- /sitebar:%s -->" % (name, name), re.S)


def apply(text, page):
    """Fill every sitebar marker pair in `text` for `page`; the head, top and pager pairs are required."""
    for name, fn in PARTS.items():
        rx = _region(name)
        found = len(rx.findall(text))
        if found == 0 and name in REQUIRED:
            raise SystemExit(f"sitebar.py: {page}: no <!-- sitebar:{name} --> marker pair")
        if found > 1:
            raise SystemExit(f"sitebar.py: {page}: {found} <!-- sitebar:{name} --> marker pairs; one is allowed")
        body = fn(page)
        text = rx.sub(lambda _m: f"<!-- sitebar:{name} -->{body}<!-- /sitebar:{name} -->", text)
    return text


def page_of(path):
    """The PAGES key of an index.html file."""
    rel = os.path.relpath(os.path.dirname(os.path.abspath(path)), DOCS).replace(os.sep, "/") + "/"
    return rel


def canonical(text, page):
    """The site bar of a page with every link resolved to a site path and the current marks removed."""
    m = re.search(r'<header class="sitebar">.*?</div>\n', text, re.S)
    if not m:
        return None
    bar = re.sub(r' aria-current="page"| data-current', "", m.group(0))
    base = page

    def resolve(mm):
        h = mm.group(1)
        if h.startswith(("http:", "https:", "#")):
            return f'href="{h}"'
        p, _, f = h.partition("#")
        full = posixpath.normpath(posixpath.join(base, p)) + "/"
        return f'href="/{full}{"#" + f if f else ""}"'
    return re.sub(r'href="([^"]*)"', resolve, bar)


def main():
    check = "--check" in sys.argv[1:]
    if not check and "--write" not in sys.argv[1:]:
        print(__doc__)
        return 2
    bad, bars = 0, {}
    for page in PAGES:
        path = os.path.join(DOCS, page, "index.html")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        want = apply(text, page)
        if check:
            if want != text:
                print(f"docs/{page}index.html: its sitebar markup is not current: run python3 -I docs/design-system/sitebar.py --write "
                      "(or the page's build.py)")
                bad += 1
            for i, _ in PAGES[page][1]:
                if f'id="{i}"' not in text:
                    print(f"docs/{page}index.html: the 'On this page' row links #{i}, and the page has no element with that id")
                    bad += 1
            for old in ('class="sitenav"', 'class="goat-tree"'):
                if old in text:
                    print(f"docs/{page}index.html: still carries {old}; the site bar replaces it")
                    bad += 1
            if text.count('<header class="sitebar">') != 1:
                print(f"docs/{page}index.html: has {text.count('<header class=\"sitebar\">')} site bars; one is required")
                bad += 1
            bars[page] = canonical(text, page)
        elif want != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(want)
            print(f"wrote docs/{page}index.html")
    if check:
        ref = canonical(top("goat/"), "goat/")
        for page, bar in bars.items():
            if bar != ref:
                print(f"docs/{page}index.html: its site bar differs from the canonical one (the rule: the site bar never changes between pages)")
                bad += 1
        if bad:
            return 1
        print(f"sitebar: {len(PAGES)} pages carry the one site bar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
