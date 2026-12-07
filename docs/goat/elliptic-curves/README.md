# elliptic-curves

The page that explains elliptic-curve cryptography and where the name comes from (elliptic integrals,
the arc length of an ellipse). Plain words first, with a curve whose two points can be dragged to show
chord-and-tangent addition, then the same curve over the integers mod 97, scalar multiplication as the
one-way step, key sizes, Curve25519 and P-256, ECDH, and what a quantum computer would change.

- `build.py` writes `index.html`; `ecmath.py` beside it computes every plotted point and number: the
  teaching curve y^2 = x^3 - 3x + 6 over the reals and over F97, the point additions, the toy ECDH, the
  Curve25519 group order and RFC 7748 section 6.1 test keys, and the P-256 base-point check. Run
  `python3 -I docs/goat/elliptic-curves/build.py` after any change; the pages workflow runs it with
  `--check`.
- Mathematics is written in LaTeX in the text, `$...$` inline and `$$...$$` for a display equation, and
  typeset at build time by `../crypto-kit/texmath.py` with KaTeX 0.19.1: the page carries KaTeX's
  HTML+MathML and loads its stylesheet and fonts from `../crypto-kit/katex/`, served with the site;
  no mathematics is rendered in the browser and nothing comes from a CDN. The renderings
  are kept in `math.json` beside the page, so `--check` needs only Python. A new or changed formula
  needs Node once: `npm ci --prefix .github/pages/katex`, then this build. The build fails on a
  formula left in plain characters (a caret, a Unicode superscript, `mod`, a Greek letter) in body
  text outside code.
- The shell, stylesheet and SVG builder are shared with the other two crypto pages in
  `../crypto-kit/`.
- The drag and keyboard interaction is one inline script with no library; without script the figures
  stay as drawn.
