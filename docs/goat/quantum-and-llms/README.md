# quantum-and-llms

The page that explains why the mathematics under RSA, Diffie-Hellman and elliptic curves is under threat
from quantum computers and from what AI models have shown in 2026, set as a long-form feature. A short
version for anyone under a photo collage of Diffie and Hellman, then the long version: key exchange
against signatures, Shor's algorithm worked on 15 and 21, discrete logarithms, Grover, error correction,
why small factoring demonstrations say nothing about RSA-2048, the week of 30 November to 5 December 2026
sorted into shown, claimed and guessed, what a hybrid key exchange buys, published resource estimates,
harvest now and decrypt later, goat's status by layer, and a table of what is known and not known, each
claim with its source and date.

- `article.md` is the page's text. Its `[KEY]` passages (at most two), `[PULL QUOTE]` and `[QUOTE]` blocks,
  `[[sidenotes]]` and fenced `[FIGURE n]` specifications are read by the renderer in `build.py`, which
  replaces each figure specification with the figure it draws. An indented line that is `$$...$$` is a
  display equation. A fenced block that opens with `[EQUATION] caption` holds `$$...$$` lines set as one
  captioned equation; one that opens with `[PSEUDOCODE] caption` holds pseudocode, set in monospace with
  its keywords, function names and `#` comments styled.
- The page has two reading modes, chosen with the Words / Pictures switch under the title and kept in
  `localStorage` and in the address (`?view=pictures`). Pictures hides every paragraph, list and quote
  marked as prose and shows the figures, equations, pseudocode and tables in order, each introduced by
  the `[THREAD]` line written before it in `article.md` (5 to 15 words; shown only in pictures mode).
  Quotes named in `PICTURE_QUOTES` stay, and the timeline keeps its dates, headlines, tags and collages.
  Without JavaScript, and in print, the page is the full article.
- Mathematics is written in LaTeX in the text, `$...$` inline and `$$...$$` for a display equation, and
  typeset at build time by `../crypto-kit/texmath.py` with KaTeX 0.19.1: the page carries KaTeX's
  HTML+MathML and loads its stylesheet and fonts from `../crypto-kit/katex/`, served with the site;
  no mathematics is rendered in the browser and nothing comes from a CDN. The renderings
  are kept in `math.json` beside the page, so `--check` needs only Python. A new or changed formula
  needs Node once: `npm ci --prefix .github/pages/katex`, then this build. The build fails on a
  formula left in plain characters (a caret, a Unicode superscript, `mod`, a Greek letter) in body
  text outside code.
- `build.py` writes `index.html`. Every computed number (the period tables, the measurement
  probabilities, the GNFS and Gidney-Ekerå work estimates, the learning-with-errors miniature, the Figure 1 times from the measured X25519 rate, and the numbers in the
  equations and pseudocode, including a simulation of Shor's discrete-logarithm measurement on Figure 6's group) comes from
  the script, which prints them, and the build fails if `article.md` states a different value. Every
  other number is cited on the page with its source and date. Run
  `python3 -I docs/goat/quantum-and-llms/build.py` after any change; the pages workflow runs it with
  `--check`.
- `editorial.css` is this page's own type and layout over the crypto-kit sheet: Source Serif 4 (Google
  Fonts) for reading, Geist (the site bar's face) for labels, figures and tables; blue, teal and warm
  neutrals; light and dark. From 1024 px wide the page is a reading column of at most 650 px with a 260 to 300 px
  right margin for sidenotes and every other pull quote; figures, tables, the timeline, paired passages and
  section openers span column and margin, and from 1200 px a 180 px left gutter is kept for the site's
  page-contents list. `build.py` marks which pull quotes sit in the margin and which passages pair.
  `figure-metrics.json` holds the per-character widths the figure builder
  measures labels with: the larger of the crypto-kit table and Geist, so a label that fits in one fits
  in the other.
- Figures are hand-built SVG, drawn by `build.py` with the crypto-kit `Svg` builder, which refuses a
  figure whose labels overlap or leave the canvas.
- `primes.py` draws the gallery of patterns in the primes in section 2 (Ulam and Sacks spirals, the primes as
  polar points at two zooms, Gaussian primes, the prime count against x / ln x and li(x)), every point computed
  from its own sieve. Its dots are single paths of short relative moves, about 160 KB for all six drawings.
- `hero.jpg` (1600 x 840) is the collage at the top of the page and `thumb.jpg` (1200 x 630) the
  link preview named by the page's `og:image` and `twitter:image` tags. `hero/collage.py` cuts both from
  openly licensed photographs listed in `hero/CREDITS.md`; `hero/variant-a.jpg` and `hero/variant-c.jpg`
  are two other arrangements of the same cut-outs.
- `timeline/01.jpg` to `13.jpg` (600 x 450) are one small collage per event in the AI-models timeline, shown beside
  the list on wide screens and above each event on phones. `timeline/collage.py` cuts them, with the hero's code, from
  the openly licensed photographs listed in `timeline/CREDITS.md`; `build.py` holds their alt text in `TIMELINE_ART`.
