#!/usr/bin/env python3
"""Build the quantum-and-llms hero as a cut-and-paste photo collage from openly licensed photographs.

Every cut-out is a real photograph from Wikimedia Commons, listed in SOURCES with its author and licence;
CREDITS.md beside this file carries the same list.
Nothing in a cut-out is generated: the script only cuts, scales, rotates, shadows and pastes. The board,
the tape, the typed paper labels, the inked dotted lines and the pencil limbs and eyes on the two machines
are drawn by the script.

Run:  python3 collage.py --cache DIR --out DIR [--variant a|b|c] [--name hero]
      writes <name>.jpg (1600x840), and for --name hero also thumb.jpg (1200x630), into --out.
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 840
UA = "goatdocs-collage/1.0 (documentation build; python-urllib)"

# key: Commons file name, the width the cut lines below were measured at, credit fields.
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
    "ai_rack": dict(file="Nvidia DGX GB200.jpg", width=1348,
                    title="Nvidia DGX GB200", author="Pokiiri", license="CC BY-SA 4.0"),
    "laptop_a": dict(file="PowerBook G4 12 white.jpg", width=520,
                     title="PowerBook G4 12 white", author="grmwnr (homewiki)", license="Public domain"),
    "laptop_b": dict(file="IBM Thinkpad R51.jpg", width=1291,
                     title="IBM Thinkpad R51", author="André Karwath (Aka)", license="CC BY-SA 4.0"),
    "phone_a": dict(file="Microsoft-Sharp-Kin-Two-Phone.jpg", width=1920,
                    title="Microsoft-Sharp-Kin-Two-Phone", author="Evan-Amos", license="Public domain"),
    "phone_b": dict(file="IPhone 4 - noscreen.jpg", width=1920,
                    title="IPhone 4 - noscreen", author="Yutaka Tsutano (screen removed by Kyro)",
                    license="CC BY 2.0"),
    "server_a": dict(file="Dell PowerEdge 2950.jpg", width=1280,
                     title="Dell PowerEdge 2950", author="Inspiredbymetal", license="Public domain"),
    "server_b": dict(file="HP Proliant ML350T G4.jpg", width=798,
                     title="HP Proliant ML350T G4", author="Guam", license="CC BY 2.5"),
    "locks": dict(file="Three padlocks.jpg", width=1648,
                  title="Three padlocks", author="Mx. Granger", license="CC0"),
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
    "ai_rack": [(36, 236), (1312, 228), (1322, 3790), (28, 3798)],
    "laptop_a": [(20, 10), (460, 8), (470, 258), (512, 330), (502, 384), (20, 388), (14, 262), (22, 250)],
    "laptop_b": [(500, 10), (1212, 110), (1150, 700), (1100, 880), (1060, 1000), (800, 1182), (720, 1200),
                 (60, 872), (80, 800), (450, 690), (470, 500)],
    "phone_a": [(70, 1800), (300, 320), (500, 230), (900, 270), (1160, 400), (1190, 600), (1060, 1100),
                (810, 1960), (700, 2210), (400, 2210), (120, 2110), (60, 1950)],
    "phone_b": [(90, 760), (250, 620), (1150, 90), (1310, 80), (1410, 250), (1460, 480), (800, 1080),
                (560, 1145), (200, 1052), (80, 900)],
    "server_a": [(110, 2), (1010, 2), (1010, 205), (110, 205)],
    "server_b": [(186, 186), (694, 186), (722, 240), (732, 1152), (168, 1152), (160, 240)],
    "lock_keyed": [(345, 600), (350, 260), (420, 165), (520, 140), (620, 180), (660, 300), (660, 590), (860, 600),
                   (870, 790), (330, 795)],
    "lock_combo": [(1000, 620), (1020, 250), (1100, 120), (1240, 90), (1370, 140), (1440, 260), (1450, 610),
                   (1570, 620), (1560, 1620), (960, 1630), (950, 640)],
    "lock_red": [(60, 1350), (80, 1150), (150, 1060), (260, 1040), (350, 1080), (400, 1200), (420, 1270),
                 (700, 1330), (780, 1600), (500, 1720), (150, 1600), (60, 1450)],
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


def cut_piece(src, poly, scale, rng, border=0, paper=(247, 244, 236), flip=False):
    """Return an RGBA clipping: the photo inside the scissor line, optionally a white paper margin outside it."""
    pad = border + 12
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    box = (int(min(xs)) - pad, int(min(ys)) - pad, int(max(xs)) + pad, int(max(ys)) + pad)
    crop = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), paper)
    crop.paste(src.crop((max(box[0], 0), max(box[1], 0), min(box[2], src.width), min(box[3], src.height))),
               (max(-box[0], 0), max(-box[1], 0)))
    sx, sy = scale if isinstance(scale, tuple) else (scale, scale)
    size = (max(1, round(crop.width * sx)), max(1, round(crop.height * sy)))
    crop = crop.resize(size, Image.LANCZOS)
    local = [((x - box[0]) * sx, (y - box[1]) * sy) for x, y in poly]
    inner_line = scissor_line(local, rng)
    inner = poly_mask(size, inner_line)
    if border:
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
# ---- ink and pencil ----------------------------------------------------------------------------------
def catmull(points, n=14):
    """A smooth path through hand-placed points, the way a hand draws through them."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def pencil(layer, points, rng, width=5.0, passes=2, ink=(34, 32, 36), alpha=215, wobble=1.6):
    """Draw a line the way a marker does: a little off the intended path, pressing harder in the middle,
    gone over a second time slightly to one side."""
    d = ImageDraw.Draw(layer)
    for p in range(passes):
        path = catmull([(x + rng.uniform(-wobble, wobble) * (p + 1), y + rng.uniform(-wobble, wobble) * (p + 1))
                        for x, y in points])
        drift_x = drift_y = 0.0
        n = len(path)
        a = alpha if p == 0 else int(alpha * 0.55)
        for i in range(n - 1):
            drift_x = max(-2.5, min(2.5, drift_x + rng.uniform(-0.45, 0.45)))
            drift_y = max(-2.5, min(2.5, drift_y + rng.uniform(-0.45, 0.45)))
            t = i / max(n - 1, 1)
            w = width * (0.55 + 0.6 * math.sin(math.pi * t)) * rng.uniform(0.85, 1.12) * (1 if p == 0 else 0.7)
            x0, y0 = path[i][0] + drift_x, path[i][1] + drift_y
            x1, y1 = path[i + 1][0] + drift_x, path[i + 1][1] + drift_y
            d.line([(x0, y0), (x1, y1)], fill=ink + (a,), width=max(1, int(round(w))))
            r = w / 2
            d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=ink + (a,))


def hand(layer, wrist, direction, rng, size=26, width=4.0):
    """A crude open hand: a small palm and five splayed fingers, reaching along direction (radians)."""
    cx = wrist[0] + math.cos(direction) * size * 0.35
    cy = wrist[1] + math.sin(direction) * size * 0.35
    palm = [(cx + math.cos(t) * size * 0.32 + rng.uniform(-1.5, 1.5), cy + math.sin(t) * size * 0.28 + rng.uniform(-1.5, 1.5))
            for t in np.linspace(0, 2 * math.pi, 7)]
    pencil(layer, palm, rng, width=width * 0.8, passes=1)
    for k, spread in enumerate((-1.25, -0.55, -0.15, 0.25, 0.7)):
        a = direction + spread * 0.75 + rng.uniform(-0.08, 0.08)
        length = size * (0.55 if k == 0 else rng.uniform(0.8, 1.0))
        bx, by = cx + math.cos(a) * size * 0.28, cy + math.sin(a) * size * 0.28
        bend = a + rng.uniform(-0.25, 0.25)
        mx, my = bx + math.cos(a) * length * 0.55, by + math.sin(a) * length * 0.55
        ex, ey = mx + math.cos(bend) * length * 0.5, my + math.sin(bend) * length * 0.5
        pencil(layer, [(bx, by), (mx, my), (ex, ey)], rng, width=width * 0.75, passes=1)


def eyes(layer, center, spacing, look, rng, r=11):
    """Two scribbled eyes with pupils turned towards look (a point), and heavy slanted brows."""
    for side in (-1, 1):
        ex, ey = center[0] + side * spacing / 2, center[1]
        ring = [(ex + math.cos(t) * r * rng.uniform(0.9, 1.1), ey + math.sin(t) * r * 0.85 * rng.uniform(0.9, 1.1))
                for t in np.linspace(0, 2 * math.pi * 1.15, 9)]
        d = ImageDraw.Draw(layer)
        d.ellipse([ex - r, ey - r * 0.85, ex + r, ey + r * 0.85], fill=(246, 242, 228, 235))
        pencil(layer, ring, rng, width=3.2, passes=2)
        a = math.atan2(look[1] - ey, look[0] - ex)
        px, py = ex + math.cos(a) * r * 0.5, ey + math.sin(a) * r * 0.4
        d.ellipse([px - r * 0.28, py - r * 0.28, px + r * 0.28, py + r * 0.28], fill=(25, 23, 26, 240))
        # brows high at the outside and low at the inside: a scowl
        pencil(layer, [(ex + side * r * 1.25, ey - r * 1.55), (ex - side * r * 1.05, ey - r * 0.55)], rng, width=6.5, passes=2)


def mouth(layer, center, width, rng):
    """A crude grimace: a pale scribbled mouth with a zigzag of teeth across it."""
    x0, x1, y = center[0] - width / 2, center[0] + width / 2, center[1]
    ImageDraw.Draw(layer).ellipse([x0, y - 10, x1, y + 10], fill=(246, 242, 228, 235))
    rim = [(center[0] + math.cos(t) * width / 2 * rng.uniform(0.95, 1.05), y + math.sin(t) * 10 * rng.uniform(0.9, 1.1))
           for t in np.linspace(0, 2 * math.pi * 1.1, 10)]
    pencil(layer, rim, rng, width=4, passes=2)
    n = 7
    teeth = [(x0 + 4 + (width - 8) * i / (n - 1), y + (6 if i % 2 else -6) + rng.uniform(-1.5, 1.5)) for i in range(n)]
    pencil(layer, teeth, rng, width=3, passes=1)


def dotted(layer, points, rng, gap=11.0, ink=(28, 30, 40)):
    """A dotted line inked by hand: dots and short dashes that drift in size and spacing."""
    path = catmull(points, n=40)
    d = ImageDraw.Draw(layer)
    acc, nxt = 0.0, rng.uniform(0, gap)
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        while acc + seg >= nxt:
            t = (nxt - acc) / seg if seg else 0
            x, y = x0 + (x1 - x0) * t + rng.uniform(-0.8, 0.8), y0 + (y1 - y0) * t + rng.uniform(-0.8, 0.8)
            r = rng.uniform(1.8, 3.0)
            if rng.random() < 0.3:
                a = math.atan2(y1 - y0, x1 - x0)
                L = rng.uniform(3, 6)
                d.line([(x - math.cos(a) * L, y - math.sin(a) * L), (x + math.cos(a) * L, y + math.sin(a) * L)],
                       fill=ink + (int(rng.uniform(170, 230)),), width=int(round(r * 1.4)))
            else:
                d.ellipse([x - r, y - r, x + r, y + r], fill=ink + (int(rng.uniform(170, 230)),))
            nxt += gap * rng.uniform(0.8, 1.25)
        acc += seg
    return path


def ink_down(canvas, layer, rng):
    """Lay an ink or pencil layer onto the board with paper tooth showing through."""
    a = np.asarray(layer).astype(np.float32)
    tooth = np.random.default_rng(rng.randrange(1 << 30)).uniform(0.72, 1.0, a.shape[:2])
    a[..., 3] *= tooth
    lay = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.45))
    canvas.paste(lay, (0, 0), lay)


def local_to_canvas(center, angle, u, v):
    """Where a point (u, v) measured from a clipping's centre lands after paste() rotates it by angle."""
    a = math.radians(angle)
    return (center[0] + u * math.cos(a) + v * math.sin(a), center[1] - u * math.sin(a) + v * math.cos(a))


# ---- layout ---------------------------------------------------------------------------------------------
LAYOUTS = {
    # piece: (cx, cy, angle, scale)
    "a": dict(board="kraft", diffie=(612, 600, -3.5, 0.68), hellman=(1000, 598, 4, 1.62), earth=(808, 230, -5, 0.25),
              quantum=(250, 462, -13, 0.24), ai_rack=(1362, 462, 12, 0.122),
              laptop_a=(318, 92, 6, 0.42), phone_a=(100, 200, -12, 0.07), server_a=(452, 300, -4, 0.2),
              laptop_b=(1300, 105, -5, 0.19), phone_b=(1510, 200, 10, 0.1), server_b=(1150, 300, 5, 0.15)),
    "b": dict(board="cork", diffie=(605, 600, 2.5, 0.68), hellman=(1005, 598, -3, 1.62), earth=(805, 230, 4, 0.25),
              quantum=(1352, 462, 13, 0.24), ai_rack=(245, 462, -12, 0.122),
              laptop_a=(1290, 95, -5, 0.42), phone_a=(1505, 200, 12, 0.07), server_a=(1150, 300, 4, 0.2),
              laptop_b=(320, 105, 5, 0.19), phone_b=(95, 200, -10, 0.1), server_b=(452, 300, -5, 0.15)),
    "c": dict(board="paper", diffie=(612, 600, -2, 0.68), hellman=(1000, 598, 3, 1.62), earth=(806, 228, -3, 0.25),
              quantum=(235, 470, -15, 0.25), ai_rack=(1370, 470, 14, 0.128),
              laptop_a=(330, 85, 5, 0.4), phone_a=(95, 190, -10, 0.065), server_a=(460, 290, -3, 0.19),
              laptop_b=(1290, 100, -6, 0.18), phone_b=(1510, 195, 9, 0.095), server_b=(1145, 292, 4, 0.14)),
}


def build(cache, variant, seed):
    rng = random.Random(seed)
    src = {k: fetch(cache, k) for k in SOURCES}
    L = LAYOUTS[variant]
    canvas = board(L["board"], rng).convert("RGB")

    def piece(key, srckey=None, border=0, poly=None):
        cx, cy, ang, sc = L[key]
        return cut_piece(src[srckey or key], poly or POLY[srckey or key], sc, rng, border=border)

    def put(key, srckey=None, border=0, poly=None, lift=1.0):
        cx, cy, ang, sc = L[key]
        p = piece(key, srckey, border, poly)
        paste(canvas, p, (cx, cy), ang, lift)
        return p.size

    # 1. the traffic: inked dotted lines first, so the devices and the Earth sit on top of their ends
    earth_c = L["earth"][:2]
    devices = ["laptop_a", "phone_a", "server_a", "laptop_b", "phone_b", "server_b"]
    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lines = []
    for k in devices:
        x, y = L[k][:2]
        mx, my = (x + earth_c[0]) / 2, (y + earth_c[1]) / 2
        bow = rng.uniform(-30, 30)
        lines.append(dotted(ink, [(x, y), (mx + bow * 0.3, my + bow), earth_c], rng))
    pairs = [("laptop_a", "phone_a"), ("laptop_a", "server_a"), ("laptop_b", "phone_b"), ("laptop_b", "server_b"),
             ("laptop_a", "laptop_b")]
    for a, b in pairs:
        (x0, y0), (x1, y1) = L[a][:2], L[b][:2]
        lift_y = -70 if (a, b) == ("laptop_a", "laptop_b") else rng.uniform(-25, 25)
        lines.append(dotted(ink, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + lift_y), (x1, y1)], rng))
    ink_down(canvas, ink, rng)

    for k in devices:
        put(k, border=5, lift=0.9)

    # padlocks sit on the lines, part-way along, each one a different lock from the same photograph
    lock_spots = [(lines[0], 0.45, "lock_keyed", 0.07), (lines[3], 0.5, "lock_combo", 0.05),
                  (lines[10], 0.5, "lock_keyed", 0.065), (lines[5], 0.45, "lock_red", 0.065),
                  (lines[7], 0.55, "lock_combo", 0.05)]
    for path, t, which, sc in lock_spots:
        x, y = path[int(len(path) * t)]
        p = cut_piece(src["locks"], POLY[which], sc, rng, border=3)
        paste(canvas, p, (x, y), rng.uniform(-14, 14), lift=0.7)

    # 2. the Earth and the two people holding it up
    earth_r = 856
    earth_poly = [(956 + (earth_r + 26) * math.cos(t) + rng.uniform(-8, 8),
                   956 + (earth_r + 26) * math.sin(t) + rng.uniform(-8, 8))
                  for t in np.linspace(0, 2 * math.pi, 46, endpoint=False)]
    put("diffie", border=7)
    put("hellman", border=6)
    put("earth", border=8, poly=earth_poly, lift=1.4)

    # 3. the two machines, leaning in, with pencil limbs and eyes drawn over the collage
    pencil_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    left_hands, right_hands = [(470, 450), (464, 540)], [(1168, 450), (1176, 545)]
    targets = {"quantum": left_hands, "ai_rack": right_hands}
    if variant == "b":
        targets = {"quantum": right_hands, "ai_rack": left_hands}
    for key in ("quantum", "ai_rack"):
        cx, cy, ang, sc = L[key]
        w, h = put(key, border=6, lift=1.3)
        inward = 1 if cx < W / 2 else -1
        for i, (tx, ty) in enumerate(targets[key]):
            sx, sy = local_to_canvas((cx, cy), ang, inward * w * 0.36, -h * (0.2 - 0.1 * i))
            elbow = ((sx + tx) / 2 + rng.uniform(-10, 10), (sy + ty) / 2 - 10 + rng.uniform(-6, 6))
            pencil(pencil_layer, [(sx, sy), elbow, (tx, ty)], rng, width=10)
            hand(pencil_layer, (tx, ty), math.atan2(ty - elbow[1], tx - elbow[0]), rng, size=46, width=6)
        for j, side in enumerate((-1, 1)):
            hx, hy = local_to_canvas((cx, cy), ang, side * w * 0.2, h * 0.44)
            stride = (1 if (j == 0) else -0.6) * inward
            knee = (hx + stride * 34 + rng.uniform(-6, 6), hy + 62 + rng.uniform(-6, 6))
            foot = (knee[0] - stride * 12 + rng.uniform(-6, 6), min(H - 16, knee[1] + 66))
            pencil(pencil_layer, [(hx, hy), knee, foot], rng, width=10)
            pencil(pencil_layer, [foot, (foot[0] + inward * 34, foot[1] + rng.uniform(-3, 3))], rng, width=9)
        ex, ey = local_to_canvas((cx, cy), ang, inward * w * 0.04, -h * 0.33)
        eyes(pencil_layer, (ex, ey), w * 0.4, (W / 2, 520), rng, r=20)
        mx, my = local_to_canvas((cx, cy), ang, inward * w * 0.04, -h * 0.22)
        mouth(pencil_layer, (mx, my), w * 0.36, rng)
    ink_down(canvas, pencil_layer, rng)

    labels = [("WHITFIELD DIFFIE", 18, (600, 742), -3), ("MARTIN HELLMAN", 18, (1010, 742), 3),
              ("New Directions in Cryptography, 1976", 15, (806, 812), -1)]
    qx, ax = L["quantum"][0], L["ai_rack"][0]
    labels += [("quantum computer", 16, (qx + (-70 if qx < W / 2 else 70), 812), 4 if qx < W / 2 else -4),
               ("AI data center", 16, (ax + (70 if ax > W / 2 else -70), 812), -4 if ax > W / 2 else 4)]
    for text, size, c, ang in labels:
        paste(canvas, label(text, size, rng), c, ang, lift=0.6)
    for c, length, ang in (((808, 18), 120, -8), ((L["laptop_a"][0] + 40, L["laptop_a"][1] - 52), 80, 14)):
        tape(canvas, c, length, ang, rng)
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", required=True, help="directory for the downloaded source photographs")
    ap.add_argument("--out", required=True, help="directory for the JPEGs")
    ap.add_argument("--variant", default="a", choices="abc")
    ap.add_argument("--seed", type=int, default=1976)
    ap.add_argument("--name", default="hero", help="file stem: <name>.jpg and, for hero, thumb.jpg")
    a = ap.parse_args()
    img = build(a.cache, a.variant, a.seed)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{a.name}.jpg")
    img.save(path, quality=84, optimize=True, progressive=True)
    if a.name == "hero":
        img.resize((1200, 630), Image.LANCZOS).save(os.path.join(a.out, "thumb.jpg"), quality=86, optimize=True,
                                                    progressive=True)
    print(path, os.path.getsize(path))


if __name__ == "__main__":
    main()
