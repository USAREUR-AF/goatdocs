# crypto-kit

The shared page shell and SVG figure builder for three pages: `../diffie-hellman/`,
`../elliptic-curves/` and `../quantum-and-llms/`. Each page's `build.py` imports `kit.py` from here.

- `page.css` is the hybrid-encryption page's stylesheet, so the four pages share one look; `kit.py`
  adds a few figure classes (`EXTRA_CSS`), and its `write_or_check` fills the design system's site bar
  (`docs/design-system/sitebar.py`).
- `font-metrics.json` holds the widest advance of each character across the page's font stack. `kit.py`
  measures every SVG label with it, plus 6 % headroom, and refuses a figure whose labels overlap or
  leave the canvas.
- `texmath.py` typesets every `$...$` and `$$...$$` in a page's body with KaTeX (version pinned in
  `texmath.py` and `.github/pages/katex/package-lock.json`) and stores the renderings in the page's
  `math.json`. Formulas not yet stored are rendered by `.github/pages/katex/render.mjs`; the pages
  workflow re-renders every stored formula with `render.mjs --check`. It also refuses a page whose body
  text still writes a formula in plain characters. The hybrid-encryption page uses it too.
- `katex/` is KaTeX 0.19.1's stylesheet (font sources trimmed to woff2), its woff2 fonts and its MIT
  licence, written by `node .github/pages/katex/render.mjs --vendor`; the pages load it from here, never
  from a CDN, and `render.mjs --check` fails when it differs from the pinned package.
- `write_or_check` writes a page's `index.html`, or with `--check` fails when the committed page is not
  what the script writes.
- A change here changes all three pages: rebuild each with its `build.py` and commit the results.

Standard library only; Node and the pinned katex package only to render a new formula.
