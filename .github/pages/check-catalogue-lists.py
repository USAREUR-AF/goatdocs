#!/usr/bin/env python3
"""Fail when a hand-built goat page is missing from the page list or the catalogue.

  python3 -I .github/pages/check-catalogue-lists.py

Every docs/goat/<slug>/index.html is a landing page served at
https://usareur-af.github.io/goatdocs/goat/<slug>/. Each one must have a row in
the splash-page skill's list (.claude/skills/splash-page/examples.md) and an
entry in the public catalogue (docs/goat/pages/catalog.json, which build.py
renders as goat/pages/). Two directories are not entries: the catalogue itself,
and the splash-page skill's own page, which is for people who build pages.
Standard library only.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GOAT = os.path.join(ROOT, "docs", "goat")
EXAMPLES = os.path.join(ROOT, ".claude", "skills", "splash-page", "examples.md")
CATALOG = os.path.join(GOAT, "pages", "catalog.json")
BASE = "https://usareur-af.github.io/goatdocs/goat/"
NOT_ENTRIES = {"pages", "splash-page"}


def main():
    listed = open(EXAMPLES).read()
    catalogued = {p["url"] for p in json.load(open(CATALOG))["pages"]}
    bad = []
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
    print("every hand-built goat page is in the page list and the catalogue")
    return 0


if __name__ == "__main__":
    sys.exit(main())
