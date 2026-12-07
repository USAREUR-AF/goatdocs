#!/usr/bin/env python3
"""Build the quantum-and-llms hero as a cut-and-paste photo collage from openly licensed photographs.

Every picture element is a real photograph (or, for the typewriter, a scanned 1900s advertisement) from
Wikimedia Commons, listed in SOURCES with its author and licence; CREDITS.md beside this file carries the
same list. Nothing in a cut-out is generated: the script only cuts, scales, rotates, shadows and pastes.
The board, the tape and the typed paper labels are drawn by the script.

Run:  python3 collage.py --cache DIR --out DIR [--variant a|b|c]
      writes hero.jpg (1600x840) and thumb.jpg (1200x630) into --out for the chosen variant.
      Needs Pillow and numpy. Sources are downloaded once into --cache.
"""
import argparse
import math
import os
import random
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 840
UA = "goatdocs-collage/1.0 (documentation build; python-urllib)"

# key: Commons file name, the width the polygons below were measured at, credit fields.
SOURCES = {
    "diffie": dict(file="Whitfield Diffie Royal Society.jpg", width=648,
                   title="Whitfield Diffie Royal Society", author="Duncan.Hull", license="CC BY-SA 4.0"),
    "hellman": dict(file="Martin-Hellman.jpg", width=240,
                    title="Martin-Hellman", author=".:Ajvol:. (English Wikipedia)", license="CC BY-SA 3.0"),
    "earth": dict(file="The Earth seen from Apollo 17.jpg", width=1920,
                  title="The Earth seen from Apollo 17 (The Blue Marble)", author="NASA / Apollo 17 crew",
                  license="Public domain"),
    "quantum": dict(file="IBM Quantum System One.jpg", width=1920,
                    title="IBM Quantum System One", author="OJB Quantum", license="CC BY 4.0"),
    "rack": dict(file="Server Rack (54126210834).jpg", width=1920,
                 title="Server Rack", author="Tony Webster", license="CC BY 2.0"),
    "shoes_a": dict(file="Dark brown Loake Aldwych oxfords.jpg", width=1920,
                    title="Dark brown Loake Aldwych oxfords", author="Nick-D", license="CC BY-SA 4.0"),
    "shoes_b": dict(file="Acorn captoes side.JPG", width=1408,
                    title="Acorn captoes side", author="ASuitableWardrobe", license="CC BY 3.0"),
    "lace": dict(file="Knoten 001 2024 02 20.jpg", width=1920,
                 title="Knoten 001 2024 02 20 (shoelace with square knot)", author="Friedrich Haag",
                 license="CC BY-SA 4.0"),
    "locks": dict(file="Three padlocks.jpg", width=1648,
                  title="Three padlocks", author="Mx. Granger", license="CC0"),
    "typewriter": dict(file="Underwood Standard Typewriter No. 5 (colored).jpg", width=1920,
                       title="Underwood Standard Typewriter No. 5 (colored)", author="Unknown (advertisement)",
                       license="Public domain"),
}

# Hand-placed cut lines, in each source's pixels at the width above.
POLY = {
    "diffie": [(8, 760), (12, 470), (45, 422), (122, 396), (150, 332), (182, 252), (192, 150), (222, 82),
               (280, 48), (342, 46), (396, 70), (432, 130), (442, 232), (452, 322), (472, 380), (532, 404),
               (592, 420), (604, 470), (606, 765)],
    "hellman": [(0, 280), (2, 214), (42, 190), (60, 170), (54, 120), (52, 70), (64, 30), (100, 7), (140, 5),
                (172, 24), (184, 60), (188, 110), (182, 160), (202, 198), (238, 214), (240, 280)],
    "quantum": [(620, 520), (1180, 520), (1260, 700), (1330, 880), (1340, 960), (1290, 1000), (1300, 1330),
                (1330, 1380), (1300, 1450), (1310, 1780), (1340, 1850), (1310, 1900), (1260, 1940), (1230, 2200),
                (1180, 2240), (1080, 2230), (990, 2320), (880, 2330), (840, 2230), (720, 2250), (640, 2230),
                (610, 2000), (560, 1920), (510, 1860), (540, 1790), (530, 1480), (510, 1380), (540, 1320),
                (560, 1000), (520, 960), (530, 880), (600, 700)],
    "rack": [(395, 280), (1350, 280), (1350, 740), (1180, 760), (1180, 850), (1400, 880), (1410, 960),
             (1395, 2780), (1300, 2812), (470, 2812), (400, 2780), (390, 960), (400, 890), (600, 860), (620, 760),
             (395, 740)],
    "shoes_a": [(130, 250), (300, 118), (480, 58), (700, 78), (1000, 178), (1300, 330), (1550, 500), (1760, 700),
                (1780, 900), (1650, 962), (1400, 1000), (1350, 1120), (1200, 1262), (950, 1252), (600, 1052),
                (300, 902), (150, 700), (140, 450)],
    # cut in front of the shoe trees, which carry the maker's plates
    "shoes_b": [(470, 44), (700, 60), (1000, 170), (1250, 240), (1312, 330), (1300, 420),
                (1290, 560), (1300, 660), (1220, 800), (900, 872), (700, 832), (400, 772), (200, 742), (126, 620),
                (150, 548), (400, 535), (455, 300)],
    "locks": [(335, 160), (500, 120), (640, 170), (700, 330), (870, 640), (880, 760), (690, 790), (760, 1000),
              (780, 1300), (700, 1330), (600, 1060), (560, 800), (330, 790), (330, 640), (330, 360)],
    "typewriter": [(60, 40), (1880, 30), (1900, 1500), (40, 1510)],
    "lace": [(100, 70), (1820, 80), (1840, 780), (1000, 700), (80, 860)],
}


def fetch(cache, key):
    os.makedirs(cache, exist_ok=True)
    s = SOURCES[key]
    path = os.path.join(cache, s["file"].replace(" ", "_"))
    if not os.path.exists(path):
        url = ("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(s["file"])
               + f"?width={s['width']}")
        for attempt in range(6):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read()
                break
            except OSError as e:
                print(f"fetch {key}: {e}; retrying", file=sys.stderr)
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit(f"could not download {url}")
        with open(path, "wb") as fh:
            fh.write(data)
        time.sleep(2)
    im = Image.open(path).convert("RGB")
    if im.width != s["width"]:
        im = im.resize((s["width"], round(im.height * s["width"] / im.width)), Image.LANCZOS)
    return im


# ---- scissors -------------------------------------------------------------------------------------------
def scissor_line(poly, rng, step=(14, 36), jitter=1.4, overcut=0.12):
    """Resample a closed polygon the way scissors cut it: short straight snips with small angle changes,
    the odd overcut notch where one snip ran past the next."""
    out = []
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L == 0:
            continue
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        t = 0.0
        while t < L:
            px, py = x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L
            j = rng.uniform(-jitter, jitter)
            out.append((px + nx * j, py + ny * j))
            if rng.random() < overcut and t > 0:
                d = rng.uniform(2.0, 4.5)
                out.append((px - nx * d, py - ny * d))
                out.append((px + nx * j * 0.5, py + ny * j * 0.5))
            t += rng.uniform(*step)
    return out


def offset_poly(poly, d):
    """Move each vertex outward by d along the bisector of its two edges (polygons here are listed clockwise
    in image coordinates, so the outward normal of an edge is (dy, -dx))."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        def nrm(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            return (sgn * dy / L, -sgn * dx / L)
        a, b = nrm(p0, p1), nrm(p1, p2)
        bx, by = a[0] + b[0], a[1] + b[1]
        L = math.hypot(bx, by) or 1
        k = min(1 / max((a[0] * bx + a[1] * by) / L, 0.35), 2.5)
        out.append((p1[0] + bx / L * d * k, p1[1] + by / L * d * k))
    return out


def poly_mask(size, poly, ss=3):
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in poly], fill=255)
    return m.resize(size, Image.LANCZOS)


def print_grain(im, rng, amount=5):
    """Paper and ink grain so a clipping does not look like a screen image."""
    a = np.asarray(im).astype(np.int16)
    noise = np.random.default_rng(rng.randrange(1 << 30)).normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + noise, 0, 255).astype(np.uint8))


def cut_piece(src, poly, scale, rng, border=0, paper=(247, 244, 236), mask_fn=None, flip=False):
    """Return an RGBA clipping: the photo inside the scissor line, optionally a white paper margin outside it."""
    pad = border + 12
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    box = (int(min(xs)) - pad, int(min(ys)) - pad, int(max(xs)) + pad, int(max(ys)) + pad)
    crop = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), paper)
    crop.paste(src.crop((max(box[0], 0), max(box[1], 0), min(box[2], src.width), min(box[3], src.height))),
               (max(-box[0], 0), max(-box[1], 0)))
    sx, sy = scale if isinstance(scale, tuple) else (scale, scale)
    size = (max(1, round(crop.width * sx)), max(1, round(crop.height * sy)))
    key = mask_fn(crop).resize(size, Image.LANCZOS) if mask_fn is not None else None
    crop = crop.resize(size, Image.LANCZOS)
    local = [((x - box[0]) * sx, (y - box[1]) * sy) for x, y in poly]
    inner_line = scissor_line(local, rng)
    inner = poly_mask(size, inner_line)
    if mask_fn is not None:
        inner = ImageChops.multiply(inner, key)
    if border and mask_fn is not None:
        outer = inner.filter(ImageFilter.MaxFilter(2 * border + 1))
    elif border:
        outer = poly_mask(size, scissor_line(offset_poly(local, border), rng, jitter=1.1))
    else:
        outer = inner
    crop = print_grain(crop, rng, 3.5)
    out = Image.new("RGBA", size, paper + (0,))
    out.paste(Image.new("RGB", size, paper), (0, 0), outer)
    out.paste(crop, (0, 0), inner)
    out.putalpha(outer)
    # a faint fall-off across the clipping, as a sheet of paper lifted at one edge catches less light
    g = np.linspace(1.0, 0.94, size[1])[:, None] * np.linspace(0.97, 1.0, size[0])[None, :]
    rgb = np.asarray(out.convert("RGB")).astype(np.float32) * g[..., None]
    out = Image.merge("RGBA", (*Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).split(), out.getchannel("A")))
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out


def lace_key(crop):
    """Keep the yellow lace, drop the black shoe leather behind it."""
    hsv = np.asarray(crop.convert("HSV")).astype(np.int16)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = Image.fromarray((((h > 20) & (h < 50) & (s > 90) & (v > 80)) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MinFilter(5))
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15))
    return m.filter(ImageFilter.GaussianBlur(1.2))


def paste(canvas, piece, center, angle, lift=1.0):
    """Rotate a clipping, give it a soft shadow as if it stands a little off the board, glue it down."""
    rot = piece.rotate(angle, resample=Image.BICUBIC, expand=True)
    a = rot.getchannel("A")
    cx, cy = int(center[0] - rot.width / 2), int(center[1] - rot.height / 2)
    for blur, dx, dy, op in ((6 * lift, 5 * lift, 7 * lift, 0.32), (1.4, 1.5, 2, 0.30)):
        sh = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, op=op: int(v * op))
        canvas.paste((30, 22, 14), (int(cx + dx), int(cy + dy)), sh)
    canvas.paste(rot, (cx, cy), rot)


# ---- board, tape, labels --------------------------------------------------------------------------------
def board(kind, rng):
    g = np.random.default_rng(rng.randrange(1 << 30))
    if kind == "kraft":
        base = np.array([186, 156, 115], np.float32)
    elif kind == "cork":
        base = np.array([170, 128, 84], np.float32)
    else:
        base = np.array([232, 226, 212], np.float32)
    low = Image.fromarray((g.random((H // 20, W // 20)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    low = (np.asarray(low).astype(np.float32) - 128) / 128 * 9
    fine = g.normal(0, 7 if kind != "cork" else 16, (H, W))
    img = base[None, None, :] + (low + fine)[..., None]
    if kind == "cork":
        dots = g.random((H, W)) < 0.04
        img[dots] *= 0.72
        img = np.asarray(Image.fromarray(img.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)
    else:
        # paper fibres: short pale and dark streaks
        fib = Image.new("L", (W, H), 128)
        d = ImageDraw.Draw(fib)
        for _ in range(2600):
            x, y = g.uniform(0, W), g.uniform(0, H)
            ang, L = g.uniform(0, math.pi), g.uniform(4, 16)
            d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=int(g.choice([96, 160])), width=1)
        img += ((np.asarray(fib).astype(np.float32) - 128) / 128 * 7)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return Image.fromarray((img * vig[..., None]).clip(0, 255).astype(np.uint8))


def tape(canvas, center, length, angle, rng, width=46):
    t = Image.new("RGBA", (length, width), (0, 0, 0, 0))
    right = [(length - rng.uniform(0, 6), y) for y in range(0, width + 1, 5)]
    left = [(rng.uniform(0, 6), y) for y in range(width, -1, -5)]
    poly = [(0, 0), (length, 0)] + right + [(length, width), (0, width)] + left
    ImageDraw.Draw(t).polygon(poly, fill=(236, 226, 196, 150))
    n = np.random.default_rng(rng.randrange(1 << 30)).normal(0, 10, (width, length))
    a = np.asarray(t).astype(np.float32)
    a[..., :3] += n[..., None]
    t = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    rot = t.rotate(angle, resample=Image.BICUBIC, expand=True)
    cx, cy = int(center[0] - rot.width / 2), int(center[1] - rot.height / 2)
    sh = rot.getchannel("A").filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * 0.25))
    canvas.paste((40, 30, 20), (cx + 1, cy + 2), sh)
    canvas.paste(rot, (cx, cy), rot)


def font(size, bold=True):
    for path in ("/System/Library/Fonts/Supplemental/Courier New Bold.ttf" if bold else
                 "/System/Library/Fonts/Supplemental/Courier New.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise SystemExit("no monospace typewriter-style font found; add its path to font()")


def label(text, size, rng, paper=(246, 242, 228)):
    """A strip of paper with the words typed on it: each letter a little off the line and unevenly inked."""
    f = font(size)
    adv = f.getlength("M")
    w, h = int(adv * len(text) + size * 1.1), int(size * 1.7)
    im = Image.new("RGB", (w, h), paper)
    d = ImageDraw.Draw(im)
    x = size * 0.55
    for ch in text:
        ink = int(rng.uniform(18, 60))
        d.text((x + rng.uniform(-0.6, 0.6), size * 0.32 + rng.uniform(-1.2, 1.2)), ch, font=f, fill=(ink, ink - 4, ink - 8))
        x += adv
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    poly = [(2, 2), (w - 2, 3), (w - 3, h - 2), (3, h - 3)]
    return cut_piece(im, poly, 1.0, rng, border=0, paper=paper)


# ---- layouts --------------------------------------------------------------------------------------------
def build(cache, variant, seed):
    rng = random.Random(seed)
    src = {k: fetch(cache, k) for k in SOURCES}
    bg = {"a": "kraft", "b": "cork", "c": "paper"}[variant]
    canvas = board(bg, rng).convert("RGB")

    earth_r = 856
    earth_poly = [(956 + (earth_r + 26) * math.cos(t), 956 + (earth_r + 26) * math.sin(t))
                  for t in np.linspace(0, 2 * math.pi, 46, endpoint=False)]
    earth_poly = [(x + rng.uniform(-8, 8), y + rng.uniform(-8, 8)) for x, y in earth_poly]

    if variant == "a":
        L = dict(type=(1400, 112, 6, 0.135), locks=(140, 118, -14, 0.17), diffie=(612, 590, -3.5, 0.68),
                 hellman=(1000, 588, 4, 1.62), earth=(808, 222, -6, 0.262), quantum=(395, 655, 14, 0.2),
                 rack=(1215, 668, -12, 0.14), shoes_a=(545, 776, 4, 0.155), shoes_b=(1045, 782, -3, 0.2),
                 lace=(808, 752, -5, 0.29))
    elif variant == "b":
        L = dict(type=(195, 112, -8, 0.125), locks=(1470, 110, 12, 0.16), diffie=(600, 592, 2.5, 0.68),
                 hellman=(1005, 590, -3, 1.62), earth=(800, 220, 5, 0.262), quantum=(1210, 655, -14, 0.2),
                 rack=(390, 668, 12, 0.14), shoes_a=(545, 778, -3, 0.155), shoes_b=(1045, 782, 3, 0.2),
                 lace=(800, 752, 4, 0.29))
    else:
        L = dict(type=(1420, 690, 7, 0.115), locks=(150, 700, -10, 0.16), diffie=(615, 592, -2, 0.68),
                 hellman=(1000, 590, 3, 1.62), earth=(808, 220, -3, 0.262), quantum=(250, 300, 9, 0.2),
                 rack=(1360, 300, -8, 0.14), shoes_a=(545, 778, 3, 0.155), shoes_b=(1045, 782, -2, 0.2),
                 lace=(806, 752, -3, 0.29))

    def put(key, srckey=None, border=0, flip=False, lift=1.0, mask_fn=None, poly=None):
        cx, cy, ang, sc = L[key]
        piece = cut_piece(src[srckey or key], poly or POLY[srckey or key], sc, rng, border=border, flip=flip,
                          mask_fn=mask_fn)
        paste(canvas, piece, (cx, cy), ang, lift)

    put("type", "typewriter", border=0, lift=0.8)
    put("locks", border=6, lift=0.9)
    put("diffie", border=7)
    put("hellman", border=6)
    put("earth", border=8, poly=earth_poly, lift=1.4)
    put("quantum", border=6, lift=1.2)
    put("rack", border=6, lift=1.2)
    put("shoes_a", border=5, flip=True)
    put("shoes_b", border=5)
    put("lace", border=3, mask_fn=lace_key, lift=1.3)

    labels = {
        "a": [("WHITFIELD DIFFIE", 18, (440, 425), -5), ("MARTIN HELLMAN", 18, (1190, 420), 4),
              ("New Directions in Cryptography, 1976", 15, (1350, 250), 4), ("quantum computer", 16, (230, 812), 5),
              ("AI data center", 16, (1385, 816), -4)],
        "b": [("WHITFIELD DIFFIE", 18, (445, 420), 4), ("MARTIN HELLMAN", 18, (1185, 425), -3),
              ("New Directions in Cryptography, 1976", 15, (245, 250), -4), ("quantum computer", 16, (1370, 812), -5),
              ("AI data center", 16, (230, 816), 4)],
        "c": [("WHITFIELD DIFFIE", 18, (440, 425), -3), ("MARTIN HELLMAN", 18, (1185, 420), 3),
              ("New Directions in Cryptography, 1976", 15, (1380, 800), 5), ("quantum computer", 16, (250, 520), 4),
              ("AI data center", 16, (1365, 520), -3)],
    }[variant]
    for text, size, c, ang in labels:
        paste(canvas, label(text, size, rng), c, ang, lift=0.6)

    tapes = {"a": [((805, 22), 120, -10), ((1395, 22), 90, 18)],
             "b": [((800, 26), 120, 8), ((200, 22), 90, -14)],
             "c": [((805, 18), 120, 4), ((1420, 610), 90, -20)]}[variant]
    for c, length, ang in tapes:
        tape(canvas, c, length, ang, rng)
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", required=True, help="directory for the downloaded source photographs")
    ap.add_argument("--out", required=True, help="directory for hero.jpg and thumb.jpg")
    ap.add_argument("--variant", default="a", choices="abc")
    ap.add_argument("--seed", type=int, default=1976)
    ap.add_argument("--name", default="hero", help="file stem: <name>.jpg and, for hero, thumb.jpg")
    a = ap.parse_args()
    img = build(a.cache, a.variant, a.seed)
    os.makedirs(a.out, exist_ok=True)
    hero = os.path.join(a.out, f"{a.name}.jpg")
    img.save(hero, quality=84, optimize=True, progressive=True)
    if a.name == "hero":
        # thumb: 1200x630 (1.905:1) from the 1600x840 (1.905:1) hero
        img.resize((1200, 630), Image.LANCZOS).save(os.path.join(a.out, "thumb.jpg"), quality=86, optimize=True,
                                                    progressive=True)
    print(hero, os.path.getsize(hero))


if __name__ == "__main__":
    main()
