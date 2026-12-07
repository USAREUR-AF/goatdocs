# diffie-hellman

The page that explains Diffie-Hellman key agreement: how two parties who have never met agree on a
secret while every message between them is overheard. Plain words first (a paint-mixing picture, then a
worked example with p = 23 and sliders for the two secrets), then the hardness assumptions, forward
secrecy, man-in-the-middle attacks, and how hybrid encryption turns the agreed secret into a wrap key
through HKDF.

- `build.py` writes `index.html` from its own text and figures. Run
  `python3 -I docs/goat/diffie-hellman/build.py` after any change; the pages workflow runs it with
  `--check`. Every number on the page (the p = 23 tables, the 617-digit 2048-bit modulus, the 2^112 work
  estimate) is computed by the script, which prints them.
- Mathematics is written in LaTeX in the text, `$...$` inline and `$$...$$` for a display equation, and
  typeset at build time by `../crypto-kit/texmath.py` with KaTeX 0.19.1: the page carries KaTeX's
  HTML+MathML and loads its stylesheet and fonts from `../crypto-kit/katex/`, served with the site;
  no mathematics is rendered in the browser and nothing comes from a CDN. The renderings
  are kept in `math.json` beside the page, so `--check` needs only Python. A new or changed formula
  needs Node once: `npm ci --prefix .github/pages/katex`, then this build. The build fails on a
  formula left in plain characters (a caret, a Unicode superscript, `mod`, a Greek letter) in body
  text outside code.
- The shell, stylesheet and SVG builder are shared with the other two crypto pages in
  `../crypto-kit/`. The builder measures every label and refuses a figure whose text overlaps or leaves
  the canvas.
- Green is the symmetric tool (the content key and what it locks), blue the public-key step, as on the
  hybrid-encryption page; no other hue carries meaning.
- The protocol details on the page (age's X25519 stanza, HPKE's DHKEM context, TLS 1.3 `psk_ke` and
  CertificateVerify) follow the age specification, RFC 9180 and RFC 8446.
