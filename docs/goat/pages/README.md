# The catalogue of goat landing pages

Every goat landing page in one page, served at `goat/pages/`. `index.html` is written by
`build.py`; do not edit it by hand.

| File | What it is |
|---|---|
| `collect.py` | reads the page list from `.claude/skills/splash-page/examples.md`, fetches each live page and records its title, tagline and lede in `catalog.json`; with `--shots` captures each first screen at 1440 x 900, light and dark, into `shots/` (needs Chrome; resizes with macOS `sips`) |
| `catalog.json` | what `collect.py` recorded, plus `parent` on a sub-page (set by hand, kept by `collect.py`): a page that belongs under another, such as the security explainers under `security`. The catalogue lists only top-level pages; a sub-page is reached from its parent |
| `build.py` | writes `index.html` from `page.html` and `catalog.json`; `--check` (run in CI) fails when it is not current, when `catalog.json` and `examples.md` list different pages, or a page lacks its captures or tagline |
| `groups.json` | the sections, in the order a deployment meets them, each with a short label; `status` names a page not ready for use, which goes in the last section, `dev` (In development), and nowhere else; `elsewhere` is the footer's Elsewhere links on the goat pages (`docs/design-system/sitebar.py`). A section with one page shows no label, except `dev` |
| `page.html` | the text and layout |
| `extra.css`, `extra-tail.css` | this page's tokens and additions, around the splash-page skill's own `site.css` |
| `catalogue.js` | copy button and the first screen's slideshow |

When a page is added to `examples.md` or a live page changes its words or first screen:

```sh
python3 -I docs/goat/pages/collect.py --shots
python3 -I docs/goat/pages/build.py
```

`.github/pages/check-catalogue-lists.py` (run in CI) fails when a hand-built `docs/goat/<slug>/index.html` has no row in `examples.md` or no entry in `catalog.json`; when a page served under another catalogued page, or in a site-bar menu whose home is a page of that menu (Security), has no `parent`; when a section places a sub-page or a page not ready for use sits outside `dev`; and when any page's Elsewhere list links a sub-page. A new sub-page is added to both in the pull request that adds it; the commands above bring the catalogue up to date.
