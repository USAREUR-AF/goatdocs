"""Shared page shell and SVG builder for the goatdocs crypto explainers (diffie-hellman, elliptic-curves,
quantum-and-llms).

The page CSS is the hybrid-encryption page's own stylesheet, copied here as page.css and goat-tree.css, plus
the few classes these pages add (EXTRA_CSS). The top bar is the design system's sitenav
(docs/design-system/sitenav.css). Figures use classes only, so light and dark both follow the page tokens.
Every label is measured with font-metrics.json (the widest advance of each character across the font stack,
plus 6 % headroom) before it is placed; render() refuses a figure whose labels overlap or leave the canvas.
Standard library only.
"""
import html
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOAT_TREE_CSS = open(os.path.join(HERE, "goat-tree.css")).read()
PAGE_CSS = open(os.path.join(HERE, "page.css")).read()
_METRICS = json.load(open(os.path.join(HERE, "font-metrics.json")))
_SAFETY = 1.06


def text_width(s, size, weight=400):
    """Width of s in SVG units at this size: the widest advance per character, plus 6 % headroom."""
    table = _METRICS["bold" if weight >= 600 else "regular"]
    fallback = table.get("M", 900)
    return sum(table.get(ch, fallback) for ch in s) / 1000 * size * _SAFETY


def _theme_overrides(css):
    """A host that sets data-theme on <html> gets the same light and dark tokens the media query gives."""
    import re
    light = re.search(r":root \{(.*?)\}", css, re.S).group(1)
    dark = re.search(r"@media \(prefers-color-scheme: dark\) \{\s*:root \{(.*?)\}", css, re.S).group(1)
    light = "\n".join(l for l in light.split("\n") if "--mono" not in l and "--sans" not in l and "color-scheme" not in l)
    return (f"\n:root[data-theme=dark] {{{dark} color-scheme: dark; }}\n"
            f":root[data-theme=light] {{{light} color-scheme: light; }}\n")

EXTRA_CSS = """
/* added for the crypto explainers: same tokens, a few more figure classes */
svg .pg { fill: var(--line); } svg .pa { fill: var(--sym); } svg .pb { fill: var(--asym); }
svg .potsep { fill: none; stroke: var(--panel); stroke-width: 2; }
svg .potrim { fill: none; stroke: var(--ink); stroke-width: 1.5; }
svg .cv { fill: none; stroke: var(--ink); stroke-width: 2.4; stroke-linejoin: round; }
svg .cvq { fill: none; stroke: var(--line); stroke-width: 1.5; }
svg .dot { fill: var(--quiet); }
svg .dotq { fill: var(--rule); }
svg .fq { fill: var(--quiet); } svg .fp { fill: var(--panel); }
svg .ptk { fill: var(--ink); stroke: var(--panel); stroke-width: 2; }
svg .ring { fill: none; stroke: var(--ink); stroke-width: 2; }
svg .ringa { fill: none; stroke: var(--sym); stroke-width: 2.5; }
svg .ringb { fill: none; stroke: var(--asym); stroke-width: 2.5; }
svg .ta { fill: var(--sym); } svg .tb { fill: var(--asym); }
svg .lad { fill: none; stroke: var(--asym); stroke-width: 2; stroke-dasharray: 5 5; }
svg .lk { fill: none; stroke: var(--ink); stroke-width: 2; }
svg .lkd { fill: none; stroke: var(--ink); stroke-width: 2; stroke-dasharray: 2 5; stroke-linecap: round; }
svg .xmark { fill: none; stroke: var(--ink); stroke-width: 2.5; stroke-linecap: round; }
svg .drag { cursor: grab; }
svg .hit { fill: transparent; stroke: none; }
.layer { color: var(--accent); border-color: var(--accent); }
.try { background: var(--panel); border: 1px solid var(--rule); border-radius: 14px; padding: 14px 18px; margin: 0 0 20px; }
.try label { display: grid; grid-template-columns: 9.5em 1fr 2.2em; align-items: center; gap: 12px; font-size: 16px; margin: 4px 0; }
.try input[type=range] { width: 100%; accent-color: var(--accent); }
.try output { font: 600 16px/1 var(--mono); text-align: right; }
.try p { margin: 8px 0 0; font-size: 16px; color: var(--quiet); }
.hero-art { margin: 0 0 22px; }
.hero-art svg, .hero-art img { display: block; width: 100%; height: auto; border-radius: 16px; border: 1px solid var(--rule); }
.story p { font-size: 19px; line-height: 1.6; }
.handoff { border-top: 1px solid var(--rule); padding-top: 14px; margin-top: 22px; }
.expert-start { border-top: 3px solid var(--rule); }
.math { font-family: var(--mono); font-size: .9em; white-space: nowrap; }
.eq { font: 16px/1.5 var(--mono); background: var(--code-bg); border: 1px solid var(--rule); border-radius: 12px; padding: 12px 16px; margin: 0 0 16px; overflow-x: auto; }
.expert-start { border-top: 3px solid var(--accent); }
"""

def write_or_check(path, out):
    """Write the page, or with --check fail when the committed page differs from what this script writes."""
    if "--check" in sys.argv:
        with open(path, encoding="utf-8") as fh:
            if fh.read() != out:
                raise SystemExit(f"{path} is not current: run its build.py and commit the result")
        print(f"{os.path.basename(os.path.dirname(path))}/index.html is current")
        return
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out)


SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sup(n):
    return str(n).translate(SUP)


def esc(s):
    return html.escape(str(s), quote=True)


def f(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class FigError(SystemExit):
    pass


class Svg:
    """A hand-laid SVG figure. Every text is measured and its box recorded; check() refuses overlaps."""

    def __init__(self, fid, w, h, alt):
        self.fid, self.w, self.h, self.alt = fid, w, h, alt
        self.parts, self.boxes = [], []

    def raw(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=14, weight=400, cls="t", anchor="start", mono=False, id=None, halo=False,
             check=True, extra=""):
        plain = s if isinstance(s, str) else str(s)
        if mono:
            wdt = 0.64 * size * len(plain)
        else:
            wdt = text_width(plain, size, weight)
        x0 = x - wdt if anchor == "end" else x - wdt / 2 if anchor == "middle" else x
        if check:
            self.boxes.append((x0, y - 0.8 * size, x0 + wdt, y + 0.24 * size, plain))
        c = cls + (" mono" if mono else "") + (" halo" if halo else "")
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        i = f' id="{id}"' if id else ""
        fw = f' font-weight="{weight}"' if weight != 400 else ""
        self.parts.append(f'<text x="{f(x)}" y="{f(y)}"{a}{i} class="{c}" font-size="{size}"{fw}{extra}>{esc(plain)}</text>')
        return wdt

    def rect(self, x, y, w, h, cls="bx", rx=10, extra=""):
        self.parts.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" class="{cls}"{extra}/>')

    def circle(self, cx, cy, r, cls, extra=""):
        self.parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" class="{cls}"{extra}/>')

    def path(self, d, cls, nohead=True, extra=""):
        n = ' data-lint="nohead"' if nohead else ""
        self.parts.append(f'<path d="{d}" class="{cls}"{n}{extra}/>')

    def poly(self, pts, cls, nohead=True, extra=""):
        d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
        self.path(d, cls, nohead, extra)

    def arrow(self, pts, cls="ln", head="fl", size=9, extra=""):
        """Polyline with a filled triangular head whose tip lands exactly on the last point."""
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        bx, by = x2 - ux * size, y2 - uy * size
        body = pts[:-1] + [(bx, by)]
        d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in body)
        self.parts.append(f'<path d="{d}" class="{cls}"{extra}/>')
        px, py = -uy * size * 0.5, ux * size * 0.5
        self.parts.append(f'<path d="M{f(x2)} {f(y2)}L{f(bx + px)} {f(by + py)}L{f(bx - px)} {f(by - py)}Z" class="{head}"{extra}/>')

    # ---- small pictograms ------------------------------------------------------------------------------
    def key(self, x, y, s=1.0, cls="ks"):
        r = 6.5 * s
        self.circle(x, y, r, cls)
        self.path(f"M{f(x + r)} {f(y)}h{f(20 * s)}M{f(x + r + 15 * s)} {f(y)}v{f(6 * s)}M{f(x + r + 20 * s)} {f(y)}v{f(4.5 * s)}", cls)

    def lock(self, x, y, cls_shackle="ka", cls_body="fa"):
        self.path(f"M{f(x + 3.5)} {f(y)}V{f(y - 3)}a4.5 4.5 0 0 1 9 0V{f(y)}", cls_shackle)
        self.rect(x, y, 16, 11, cls_body, rx=2)

    def person(self, cx, cy, cls="fq"):
        """A plain person mark: head and shoulders, 24 units tall, centred on (cx, cy)."""
        self.circle(cx, cy - 6, 5.5, cls)
        self.path(f"M{f(cx - 10)} {f(cy + 12)}a10 9 0 0 1 20 0Z", cls)

    def pot(self, cx, cy, r, fills, label_id=None):
        """A paint pot drawn as a disc split into equal wedges, one per ingredient (classes pg/pa/pb)."""
        n = len(fills)
        if n == 1:
            self.circle(cx, cy, r, fills[0])
        else:
            for i, c in enumerate(fills):
                a0 = -math.pi / 2 + 2 * math.pi * i / n
                a1 = -math.pi / 2 + 2 * math.pi * (i + 1) / n
                x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
                x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
                large = 1 if a1 - a0 > math.pi else 0
                self.path(f"M{f(cx)} {f(cy)}L{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 {large} 1 {f(x1)} {f(y1)}Z", c)
            for i in range(n):
                a0 = -math.pi / 2 + 2 * math.pi * i / n
                self.path(f"M{f(cx)} {f(cy)}L{f(cx + r * math.cos(a0))} {f(cy + r * math.sin(a0))}", "potsep")
        self.circle(cx, cy, r, "potrim")

    def check(self):
        for i, a in enumerate(self.boxes):
            if a[0] < 2 or a[2] > self.w - 2 or a[1] < 2 or a[3] > self.h - 2:
                raise FigError(f"{self.fid}: text off canvas: {a[4]!r} {tuple(round(v) for v in a[:4])}")
            for b in self.boxes[i + 1:]:
                if a[0] < b[2] + 2 and b[0] < a[2] + 2 and a[1] < b[3] and b[1] < a[3]:
                    raise FigError(f"{self.fid}: text overlap: {a[4]!r} / {b[4]!r}")

    def render(self):
        self.check()
        body = "\n".join(self.parts)
        return (f'<svg id="{self.fid}" class="viz" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{esc(self.alt)}">\n{body}\n</svg>')


def figure(svg, caption=None, extra=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure{extra}><div class="sheet">{svg.render()}</div>{cap}</figure>'


GOAT_TREE_NAV = ('<nav class="goat-tree" aria-label="goat pages"><a href="https://usareur-af.github.io/goatdocs/goat/pages/">'
                 '<span aria-hidden="true">&larr;</span> All goat pages</a></nav>')


SITENAV_HEAD = ('<link rel="preload" href="../../design-system/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
                '<link rel="stylesheet" href="../../design-system/sitenav.css">\n'
                '<script src="../../design-system/sitenav.js" defer></script>\n')
SITENAV_BRAND = '<a class="sitenav__brand" href="../" aria-label="goat"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="square" aria-hidden="true"><path d="M24 22L12 18L6 28L10 40L18 44"/><path d="M40 22L52 18L58 28L54 40L46 44"/><path d="M24 22L26 38L32 48L38 38L40 22"/><path d="M28 30h2M34 30h2"/></svg><span>goat</span></a>'
SITENAV_GH = '<a class="sitenav__gh" href="https://github.com/USAREUR-AF/goatcore"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0c4.42 0 8 3.58 8 8a8.01 8.01 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82a7.6 7.6 0 0 0-4 0C3.49 1.13 2.82 1.35 2.82 1.35c-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A8 8 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/></svg><span>GitHub</span></a>'


def sitenav(sections, site):
    """The design system's top bar: (href, label) pairs for this page's sections, then for other pages."""
    sec = "".join(f'<a class="sitenav__link" href="{h}">{esc(t)}</a>' for h, t in sections)
    oth = "".join(f'<a class="sitenav__link" href="{h}">{esc(t)}</a>' for h, t in site)
    return (f'{GOAT_TREE_NAV}\n<header class="sitenav" style="--sitenav-max: 760px; --sitenav-pad: 20px">\n'
            f'  <div class="sitenav__bar">\n    {SITENAV_BRAND}\n    <div class="sitenav__links">\n'
            f'      <nav class="sitenav__sections" aria-label="On this page">{sec}</nav>\n'
            f'      <nav class="sitenav__site" aria-label="Other pages">{oth}</nav>\n'
            f'    </div>\n    {SITENAV_GH}\n  </div>\n</header>')


def page(title, description, body, script="", search="", nav=GOAT_TREE_NAV, head=""):
    js = f"<script>\n{script}\n</script>" if script else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{head}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<style>{GOAT_TREE_CSS}</style>
<style>{PAGE_CSS}{_theme_overrides(PAGE_CSS)}{EXTRA_CSS}</style>
{SITENAV_HEAD}</head>
<body>
{nav}
{body}
<footer>
  <div class="wrap">
    <p><a href="../">goat</a><a href="https://usareur-af.github.io/goatdocs/goat/hybrid-encryption/">Hybrid encryption</a><a href="https://github.com/USAREUR-AF/goatdocs">Repository</a></p>
    <p>Portions written by U.S. Federal government employees within the scope of their employment are in the public domain in the United States. Part of <a href="https://github.com/USAREUR-AF/goatcore">goat</a>.</p>
  </div>
</footer>
{js}
</body>
</html>
"""
