#!/usr/bin/env python3
"""Build the thirteen small collages that sit beside the quantum page's AI-models timeline, one per event.

Same method as ../hero/collage.py, whose cutting, pasting, board, label, tape and pencil code this script
uses: every cut-out is a real photograph from Wikimedia Commons, listed in SOURCES with its author and
licence (CREDITS.md beside this file carries the same list). Nothing in a cut-out is generated. The board,
the typed labels, the rubber stamps, the redaction bars and the pencil marks are drawn by the script.

Run:  python3 collage.py --cache DIR [--out DIR] [--only N]
      writes 01.jpg ... 13.jpg (600x450) into --out (default: this folder). Needs Pillow and numpy.
"""
import argparse
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hero"))
import collage as kit  # noqa: E402  the hero's cut-paper toolkit

CW, CH = 1200, 900
CHALK = (244, 240, 226)     # a white grease pencil, for marks on dark photographs          # drawn at twice the published size, then reduced to 600x450
OUT_W, OUT_H = 600, 450

SOURCES = {
    "ram": dict(file="Samsung-1GB-DDR2-Laptop-RAM.jpg", width=1920, title="Samsung-1GB-DDR2-Laptop-RAM",
                author="Evan-Amos", license="Public domain"),
    "hawk": dict(file="Red-tailed hawk (51062809222).jpg", width=1920, title="Red-tailed hawk",
                 author="U.S. Fish and Wildlife Service, Midwest Region", license="Public domain"),
    "locks": dict(file="Three padlocks.jpg", width=1648, title="Three padlocks", author="Mx. Granger", license="CC0"),
    "hgx": dict(file="Nvidia DGX-B200-HGX.jpg", width=1920, title="Nvidia DGX B200 8-way GPU board (HGX)",
                author="Pokiiri", license="CC BY-SA 4.0"),
    "colander": dict(file="Sieve pasta.jpg", width=1920, title="Sieve pasta", author="GRAN", license="CC BY 3.0"),
    "g3": dict(file="Beige Power Macintosh G3 Minitower.jpg", width=598, title="Beige Power Macintosh G3 Minitower",
               author="Unknown (Wikimedia Commons)", license="Public domain"),
    "seeds": dict(file="Starr-080815-9799-Brassica oleracea var botrytis-Cauliflower seed packet and seeds-Makawao-Maui "
                       "(24557708839).jpg", width=1920, title="Cauliflower seed packet and seeds",
                  author="Forest and Kim Starr", license="CC BY 3.0 US"),
    "paper": dict(file="Stack of Copy Paper.jpg", width=1920, title="Stack of Copy Paper",
                  author="Jonathan Joseph Bondhus", license="CC BY-SA 3.0"),
    "stopwatch": dict(file="Stoppuhr hanhart.jpg", width=1920, title="Stoppuhr hanhart", author="Stefan (de.wikipedia)",
                      license="Public domain"),
    "oldlock": dict(file="Padlock Valimokatu Oulu 20250307 01.jpg", width=1920, title="Padlock Valimokatu Oulu",
                    author="Estormiz", license="CC0"),
    "chip": dict(file="Sycamore Quantum Chip.jpg", width=1920, title="Sycamore Quantum Chip", author="Coldupnorth",
                 license="CC BY-SA 4.0"),
    "scissors": dict(file="Small pair of blue scissors.jpg", width=1920, title="Small pair of blue scissors",
                     author="ZooFari", license="CC BY-SA 3.0"),
    "riemann": dict(file="Bernhard Riemann 2.jpg", width=1023, title="Bernhard Riemann 2", author="Unknown (19th century)",
                    license="Public domain"),
    "laptop": dict(file="PowerBook G4 12 white.jpg", width=520, title="PowerBook G4 12 white", author="grmwnr",
                   license="Public domain"),
    "hourglass": dict(file="Hourglass with sand.jpg", width=1894, title="Hourglass with sand", author="John Morgan",
                      license="CC BY 2.0"),
    "galaxy": dict(file="UGC 1810 and UGC 1813 in Arp 273 (captured by the Hubble Space Telescope).jpg", width=1920,
                   title="UGC 1810 and UGC 1813 in Arp 273", author="NASA, ESA and the Hubble Heritage Team",
                   license="Public domain"),
    "capitol": dict(file="Capitol Building Full View.jpg", width=1920, title="Capitol Building Full View", author="Noclip",
                    license="Public domain"),
    "bochum": dict(file="Ruhr-Universität Bochum (IA und weitere I-Gebäude).jpg", width=1920,
                   title="Ruhr-Universität Bochum (IA und weitere I-Gebäude)", author="Tionran", license="CC BY-SA 4.0"),
    "certificate": dict(file="Baltimore and Ohio Railroad stock certificate.jpg", width=1920,
                        title="Baltimore and Ohio Railroad stock certificate", author="Baltimore and Ohio Railroad",
                        license="Public domain"),
    "envelope": dict(file="Russia 1887-10-21 cover.jpg", width=1920, title="Russia 1887-10-21 cover", author="Russian Post",
                     license="Public domain"),
}

# Hand-placed cut lines for the clippings cut along a drawn line; the rest are cut around the object itself.
POLY = {
    "lock_keyed": [(345, 600), (350, 260), (420, 165), (520, 140), (620, 180), (660, 300), (660, 590), (860, 600),
                   (870, 790), (330, 795)],
    "lock_combo": [(1000, 620), (1020, 250), (1100, 120), (1240, 90), (1370, 140), (1440, 260), (1450, 610),
                   (1570, 620), (1560, 1620), (960, 1630), (950, 640)],
}


def rect(x0, y0, x1, y1, wob=10, seed=0):
    """A clipping cut with four long scissor strokes, each a little off square."""
    r = random.Random(seed)
    return [(x0 + r.uniform(-wob, wob), y0 + r.uniform(-wob, wob)), (x1 + r.uniform(-wob, wob), y0 + r.uniform(-wob, wob)),
            (x1 + r.uniform(-wob, wob), y1 + r.uniform(-wob, wob)), (x0 + r.uniform(-wob, wob), y1 + r.uniform(-wob, wob))]


def oval(cx, cy, rx, ry, n=30, seed=0):
    r = random.Random(seed)
    return [(cx + rx * math.cos(t) + r.uniform(-6, 6), cy + ry * math.sin(t) + r.uniform(-6, 6))
            for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def around(img, margin=18, thr=34, box=None):
    """Cut loosely around an object on a plain background: the convex outline of everything that differs from
    the background colour, pushed out by a margin, as scissors go round a shape without following every notch."""
    a = np.asarray(img).astype(np.int16)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    m = (np.abs(a - bg).max(axis=2) > thr).astype(np.uint8) * 255
    if box:
        keep = np.zeros_like(m); keep[box[1]:box[3], box[0]:box[2]] = 1; m = m * keep
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7)))
    ys, xs = np.nonzero(m[::4, ::4])
    pts = sorted(set(zip((xs * 4).tolist(), (ys * 4).tolist())))

    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    simple = [hull[0]]                      # drop hull points closer together than a snip
    for p in hull[1:]:
        if math.hypot(p[0] - simple[-1][0], p[1] - simple[-1][1]) > 24:
            simple.append(p)
    return kit.offset_poly(simple, margin)


def stamp(layer, text, center, angle, size, rng, ink=(36, 48, 92)):
    """A rubber stamp: capitals in a double box, inked unevenly and set down a little crooked."""
    f = ImageFont.truetype(kit_font_path(), size)
    tw = int(f.getlength(text)); th = int(size * 1.25)
    pad = int(size * 0.45)
    im = Image.new("L", (tw + 2 * pad, th + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, im.width - 4, im.height - 4], outline=255, width=max(3, size // 9))
    d.rectangle([size // 5, size // 5, im.width - size // 5, im.height - size // 5], outline=255, width=max(1, size // 18))
    d.text((pad, pad - size * 0.08), text, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    g = np.random.default_rng(rng.randrange(1 << 30))
    patchy = np.asarray(Image.fromarray((g.random((im.height // 6 + 1, im.width // 6 + 1)) * 255).astype(np.uint8))
                        .resize(im.size, Image.BICUBIC)).astype(np.float32) / 255
    a *= (0.55 + 0.6 * patchy) * g.uniform(0.75, 1.0, a.shape)
    rgba = np.zeros(a.shape + (4,), np.uint8)
    rgba[..., :3] = ink; rgba[..., 3] = (a.clip(0, 1) * 225).astype(np.uint8)
    s = Image.fromarray(rgba).rotate(angle, resample=Image.BICUBIC, expand=True)
    layer.alpha_composite(s, (int(center[0] - s.width / 2), int(center[1] - s.height / 2)))


def kit_font_path():
    for p in ("/System/Library/Fonts/Supplemental/Arial Black.ttf", "/System/Library/Fonts/Supplemental/Impact.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return p
    raise SystemExit("no bold sans font found for the stamps; add its path to kit_font_path()")


def redact(layer, box, rng):
    """A black marker bar over a line of typed text."""
    x0, y0, x1, y1 = box
    pts = [(x0 + rng.uniform(-3, 3), y0 + rng.uniform(-2, 2)), (x1 + rng.uniform(-3, 3), y0 + rng.uniform(-2, 2)),
           (x1 + rng.uniform(-3, 3), y1 + rng.uniform(-2, 2)), (x0 + rng.uniform(-3, 3), y1 + rng.uniform(-2, 2))]
    ImageDraw.Draw(layer).polygon(pts, fill=(18, 17, 20, 238))


def memo(lines, size, rng, width=None, paper=(247, 243, 230)):
    """A typed sheet: several lines, each letter a little off the line."""
    f = kit.font(size)
    adv = f.getlength("M")
    w = width or int(adv * max(len(l) for l in lines) + size * 1.6)
    h = int(size * (1.5 * len(lines) + 1.2))
    im = Image.new("RGB", (w, h), paper)
    d = ImageDraw.Draw(im)
    rows = []
    for i, line in enumerate(lines):
        x, y = size * 0.8, size * 0.6 + i * size * 1.5
        rows.append((x, y, x + adv * len(line), y + size * 1.15))
        for ch in line:
            ink = int(rng.uniform(18, 60))
            d.text((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-1, 1)), ch, font=f, fill=(ink, ink - 4, ink - 8))
            x += adv
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    return kit.cut_piece(im, [(2, 2), (w - 2, 3), (w - 3, h - 2), (3, h - 3)], 1.0, rng), rows


# ---- the thirteen vignettes ----------------------------------------------------------------------------
class Sheet:
    def __init__(self, src, rng):
        self.src, self.rng = src, rng
        kit.W, kit.H = CW, CH
        self.canvas = kit.board("cork", rng).convert("RGB")
        self.ink = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))

    def cut(self, key, poly, scale, center, angle, border=6, lift=1.0):
        piece = kit.cut_piece(self.src[key], poly, scale, self.rng, border=border)
        kit.paste(self.canvas, piece, center, angle, lift)
        return piece.size

    def around(self, key, scale, center, angle, border=6, margin=18, thr=34, box=None, lift=1.0):
        return self.cut(key, around(self.src[key], margin, thr, box), scale, center, angle, border, lift)

    def label(self, text, size, center, angle, lift=0.6):
        kit.paste(self.canvas, kit.label(text, size, self.rng), center, angle, lift)

    def memo(self, lines, size, center, angle, redact_rows=()):
        piece, rows = memo(lines, size, self.rng)
        if redact_rows:
            lay = Image.new("RGBA", piece.size, (0, 0, 0, 0))
            for i in redact_rows:
                x0, y0, x1, y1 = rows[i]
                redact(lay, (x0 - 4, y0 + 2, x1 + 6, y1 + 2), self.rng)
            piece.alpha_composite(lay)
        kit.paste(self.canvas, piece, center, angle, 0.7)

    def pencil(self, pts, width=7, passes=2, ink=(34, 32, 36)):
        kit.pencil(self.ink, pts, self.rng, width=width, passes=passes, ink=ink)

    def ring(self, center, rx, ry, width=7, ink=(34, 32, 36)):
        c = [(center[0] + rx * math.cos(t) * self.rng.uniform(0.95, 1.05), center[1] + ry * math.sin(t) * self.rng.uniform(0.95, 1.05))
             for t in np.linspace(-0.4, 2 * math.pi + 0.5, 13)]
        self.pencil(c, width, ink=ink)

    def stamp(self, text, center, angle, size):
        self.flush()
        lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        stamp(lay, text, center, angle, size, self.rng)
        self.canvas.paste(lay, (0, 0), lay)

    def flush(self):
        kit.ink_down(self.canvas, self.ink, self.rng)
        self.ink = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))

    def date(self, text):
        self.label(text, 30, (CW - 150, 62), 3)

    def tape(self, center, length, angle):
        kit.tape(self.canvas, center, length, angle, self.rng, width=40)

    def done(self):
        self.flush()
        return self.canvas.resize((OUT_W, OUT_H), Image.LANCZOS)


def v01(s):   # OpenSSL memory bug
    s.around("ram", 0.62, (600, 470), -6, border=8)
    s.ring((520, 470), 150, 100, width=11, ink=CHALK)
    s.pencil([(440, 410), (480, 452), (462, 476), (520, 505), (505, 528), (575, 562)], width=8, ink=CHALK)
    s.pencil([(650, 410), (760, 330), (790, 300)], width=6)
    s.label("OpenSSL: one bug in one program", 32, (420, 150), -3)
    s.label("CVE-2026-45447", 30, (900, 300), 4)
    s.stamp("PATCHED", (880, 760), -12, 74)
    s.date("9 June")


def v02(s):   # HAWK and weakened AES
    s.around("hawk", 1.6, (360, 360), -8, border=7, margin=30, thr=40)
    s.label("HAWK", 40, (360, 640), -2)
    s.stamp("WITHDRAWN", (380, 730), -9, 62)
    s.cut("locks", POLY["lock_combo"], 0.36, (900, 520), 8, border=6)
    s.pencil([(870, 470), (890, 500), (878, 520), (905, 548), (896, 570)], width=5)
    s.label("AES, weakened", 30, (900, 820), 3)
    s.label("full AES: unaffected", 26, (880, 170), -3)
    s.date("28 July")


def v03(s):   # RSA-896 by the classical sieve on GPUs
    s.cut("hgx", rect(60, 160, 1860, 1480, seed=3), 0.42, (470, 420), -4, border=7)
    s.cut("colander", rect(560, 90, 1820, 1120, seed=4), 0.33, (930, 330), 9, border=6)
    s.label("RSA-896  =  p  ×  q", 44, (600, 760), -2)
    s.label("the classical sieve, on GPUs", 28, (420, 120), -3)
    s.date("19 September")


def v04(s):   # NIST curve seeds from 1997-98 timestamps
    s.around("g3", 0.95, (380, 480), -5, border=7, thr=28)
    s.cut("seeds", rect(40, 30, 1880, 1420, seed=5), 0.3, (880, 470), 6, border=6)
    s.label("seed  <-  timestamp, 1997-98", 32, (640, 790), -2)
    s.pencil([(560, 330), (650, 280), (720, 300)], width=6)
    s.pencil([(700, 285), (722, 300), (704, 318)], width=6)
    s.label("NIST curve seeds", 32, (380, 120), -4)
    s.label("no weakness follows", 26, (900, 160), 3)
    s.date("16 October")


def v05(s):   # OpenAI preprint on the Exponential Time Hypothesis
    s.cut("paper", rect(20, 30, 1900, 1260, seed=6), 0.4, (500, 470), -3, border=7)
    s.around("stopwatch", 0.24, (880, 520), 10, border=7, thr=40)
    s.label("Exponential Time Hypothesis", 34, (520, 150), -3)
    s.label("refuted?  (preprint)", 32, (450, 780), 2)
    s.pencil([(1010, 160), (1050, 120), (1090, 140), (1085, 190), (1050, 220), (1050, 260)], width=8)
    s.pencil([(1048, 298), (1052, 302)], width=12)
    s.date("17 October")


def v06(s):   # DeepMind and legacy 1,024-bit RSA
    s.cut("oldlock", rect(230, 380, 1500, 900, seed=7), 0.55, (430, 450), -5, border=7)
    s.ring((300, 425), 80, 60, width=9, ink=CHALK)
    s.ring((560, 500), 80, 60, width=9, ink=CHALK)
    s.label("1", 30, (230, 340), -6)
    s.label("2", 30, (650, 410), 5)
    s.label("RSA-1024 (legacy)", 34, (420, 700), -3)
    s.around("locks", 0.5, (960, 470), 7, border=6, thr=40, box=(330, 120, 880, 800))
    s.label("RSA-2048: unaffected", 28, (930, 760), 3)
    s.date("6 November")


def v07(s):   # Preprints cut the RSA-2048 quantum circuit
    s.around("chip", 0.5, (420, 290), -6, border=7, thr=26)
    s.label("RSA-2048 circuit: 1,000,000,000 gates", 30, (500, 580), -1)
    kit.dotted(s.ink, [(770, 500), (774, 580), (770, 660)], s.rng, gap=12)
    s.around("scissors", 0.32, (985, 585), -2, border=6, thr=40)
    s.label("cut by new preprints", 30, (880, 220), 4)
    s.label("on paper, not peer reviewed", 26, (380, 800), 3)
    s.date("6-27 November")


def v08(s):   # Machine-checked Riemann hypothesis proof announced
    s.cut("riemann", oval(511, 690, 470, 650, seed=8), 0.55, (330, 470), -4, border=8)
    s.label("Bernhard Riemann", 28, (330, 840), -2)
    s.around("laptop", 1.25, (860, 470), 5, border=7, thr=30)
    s.memo(["zeta(s) = 0  =>  Re(s) = 1/2", "proof checked by machine", "(announced)"], 22, (855, 420), 5)
    s.date("20 November")


def v09(s):   # Quantum attack on ML-KEM's lattices at galactic cost
    s.cut("hourglass", rect(160, 140, 1730, 2700, seed=9), 0.33, (720, 450), 4, border=7)
    s.cut("galaxy", oval(820, 560, 640, 470, seed=10), 0.16, (330, 640), -8, border=6)
    s.label("one galaxy", 26, (330, 790), -3)
    s.label("cost: above 2^1000 operations", 32, (560, 110), -2)
    s.label("ML-KEM lattices", 30, (1020, 800), 3)
    s.date("30 November")


def v10(s):   # US agencies' statement
    s.cut("capitol", rect(10, 110, 1910, 790, seed=11), 0.52, (560, 250), -3, border=7)
    s.memo(["AI firms disclosed weaknesses", "in some cryptography in use.", "No immediate, widespread threat.",
            "Findings: xxxxxxxxxxxxxxx", "Algorithms: xxxxxxxxxxxx"], 28, (600, 620), 2, redact_rows=(3, 4))
    s.date("2 December")


def v11(s):   # Bochum classical curve-logarithm attack
    s.cut("bochum", rect(20, 20, 1900, 1300, seed=12), 0.3, (330, 310), -5, border=7)
    loop = [(760, 330), (850, 250), (960, 270), (1010, 360), (960, 450), (860, 460), (800, 400)]
    s.pencil([(700, 760), (720, 640), (745, 520), (770, 420)] + loop, width=8)
    kit.dotted(s.ink, [(700, 760), (840, 600), (960, 455)], s.rng, gap=13)
    s.label("Pollard's rho", 30, (900, 540), 4)
    s.label("faster, asymptotically", 30, (330, 620), -3)
    s.label("no effect at real sizes", 26, (360, 760), 2)
    s.date("2 December")


def v12(s):   # Chrome distrusts P-256 certificate-authority keys
    s.cut("certificate", rect(10, 10, 1910, 1237, seed=13), 0.5, (560, 470), -3, border=7)
    s.stamp("NOT TRUSTED AFTER 15 MARCH 2027", (590, 480), 7, 50)
    s.label("P-256 certificate-authority keys", 30, (520, 130), -3)
    s.label("Chrome, then Mozilla, Let's Encrypt, Microsoft", 24, (560, 820), 2)
    s.date("3 December")


def v13(s):   # The labs' statement of 5 December
    s.cut("envelope", rect(5, 5, 1915, 1118, seed=14), 0.5, (590, 470), -4, border=7)
    s.stamp("WITHHELD", (640, 470), -14, 96)
    s.label("which algorithms?", 34, (380, 800), 3)
    s.label("Anthropic and OpenAI", 30, (430, 130), -3)
    s.date("5 December")


VIGNETTES = [v01, v02, v03, v04, v05, v06, v07, v08, v09, v10, v11, v12, v13]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", required=True, help="directory for the downloaded source photographs")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--only", type=int, help="build just this one (1-13)")
    a = ap.parse_args()
    kit.SOURCES = SOURCES
    src = {k: kit.fetch(a.cache, k) for k in SOURCES}
    os.makedirs(a.out, exist_ok=True)
    for i, fn in enumerate(VIGNETTES, 1):
        if a.only and a.only != i:
            continue
        s = Sheet(src, random.Random(1000 + i))
        fn(s)
        path = os.path.join(a.out, f"{i:02d}.jpg")
        s.done().save(path, quality=80, optimize=True, progressive=True)
        print(path, os.path.getsize(path))


if __name__ == "__main__":
    main()
