# hybrid-encryption

The page that explains hybrid (envelope) encryption: one message encrypted once for many
recipients. It serves two readers in one order: plain words first, then the algorithms, byte
layouts and failure modes, with goat's grant-keyed encryption as the running example.

- `build.py` writes `index.html` from its own text and the drawings in `figures.py`. Run
  `python3 -I docs/goat/hybrid-encryption/build.py` after any change; the workflow runs it with
  `--check`.
- Mathematics is written in LaTeX in the text, `$...$` inline and `$$...$$` for a display equation, and
  typeset at build time by `../crypto-kit/texmath.py` with KaTeX 0.19.1: the page carries KaTeX's
  HTML+MathML and loads its stylesheet and fonts from `../crypto-kit/katex/`, served with the site;
  no mathematics is rendered in the browser and nothing comes from a CDN. The renderings
  are kept in `math.json` beside the page, so `--check` needs only Python. A new or changed formula
  needs Node once: `npm ci --prefix .github/pages/katex`, then this build. The build fails on a
  formula left in plain characters (a caret, a Unicode superscript, `mod`, a Greek letter) in body
  text outside code.
- `figures.py` draws every figure as fixed-layout SVG, 480 units wide, no text under 14 units.
  It refuses a label its estimate says will not fit its box. Green is the symmetric tool, blue the
  public-key tool; no other hue carries meaning.
- `GLOSSARY` in `build.py` is the page's one list of terms: it writes the "Words used here" list, the
  JSON data block the term cards read, and the term marks. The first use of each term in the text and in
  each figure becomes a term: hover, focus or tap opens a card with what it stands for, its meaning and,
  when an entry names a section or table row, "Go to section", which pushes a history entry and shows a
  "Back to where you were" button. One inline script, no library; without script each term keeps a native
  tooltip. A new term goes in `GLOSSARY`, never in the markup.
- Every age size on the page is computed by `figures.py` from the format (`age_size`); the sample
  header in `build.py` is real age output, and `build.py` fails if its byte count stops matching
  the computed one.
- goat statuses (in use, built, built and off, not built) follow ADR 1094, ADR 1106 and ADR 1223
  and `ops/grant-crypto/WIRE-FORMAT.md` in goatcore. When those change, change the status list in
  `build.py` to match.
- Checked with `.github/pages/fitcheck.py` and the visualization skill's `figlint.mjs` at 1440 and
  390 px in both schemes: no errors. Its remaining warnings are text at about 10 px in a 390 px
  window (the 14-unit floor every goat figure keeps), single words wrapping in narrow table cells,
  and the empty corner of the bar chart above its short bars.
