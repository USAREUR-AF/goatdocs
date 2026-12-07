# crypto-kit

The shared page shell and SVG figure builder for three pages: `../diffie-hellman/`,
`../elliptic-curves/` and `../quantum-and-llms/`. Each page's `build.py` imports `kit.py` from here.

- `page.css` and `goat-tree.css` are the hybrid-encryption page's stylesheet, so the four pages share
  one look; `kit.py` adds a few figure classes (`EXTRA_CSS`) and the design system's sitenav
  (`docs/design-system/sitenav.css`) as the top bar.
- `font-metrics.json` holds the widest advance of each character across the page's font stack. `kit.py`
  measures every SVG label with it, plus 6 % headroom, and refuses a figure whose labels overlap or
  leave the canvas.
- `write_or_check` writes a page's `index.html`, or with `--check` fails when the committed page is not
  what the script writes.
- A change here changes all three pages: rebuild each with its `build.py` and commit the results.

Standard library only.
