# quantum-and-llms

The page that explains why the mathematics under RSA, Diffie-Hellman and elliptic curves is under threat
from quantum computers and from what AI models have shown in 2026. A short plain-language story under a
photo collage of Diffie and Hellman, then Shor's algorithm (factoring as finding a period, worked on 15 and 21),
discrete logarithms, Grover, harvest now and decrypt later, what ML-KEM rests on, published resource
estimates and why they fell, and a table of what is known and not known, each claim with its source and
date.

- `build.py` writes `index.html`. Every computed number (the period tables, the measurement
  probabilities, the GNFS and Gidney-Ekera work estimates) comes from the script, which prints them;
  every other number is cited on the page with its source and date. Run
  `python3 -I docs/goat/quantum-and-llms/build.py` after any change; the pages workflow runs it with
  `--check`.
- `hero.jpg` (1600 x 840) is the collage at the top of the page and `thumb.jpg` (1200 x 630) the
  link preview named by the page's `og:image` and `twitter:image` tags. `hero/collage.py` cuts both from
  openly licensed photographs listed in `hero/CREDITS.md`; `hero/variant-b.jpg` and `hero/variant-c.jpg`
  are two other arrangements of the same cut-outs.
- The shell, stylesheet and SVG builder are shared with the other two crypto pages in
  `../crypto-kit/`. Figures use blue and grey only.
