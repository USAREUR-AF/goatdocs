#!/usr/bin/env python3
"""Figures for goatdocs goat/hybrid-encryption/: fixed-layout SVG, page CSS classes only.

Every figure is 480 units wide and no text in it is smaller than 14 units, so it stays
readable in a 390 px window. Coordinates are fixed: no automatic layout. Two colors carry
meaning on the whole page: green is the symmetric tool (the content key and what it locks),
blue is the public-key tool (recipient keys and the small locked copies of the content key).
Everything else is ink and grey. A failed check is drawn as a stop bar, never in a warning
color.

    idea_svg()       one message encrypted once, one small locked key per reader
    agree_svg()      key agreement: the same secret on both sides, only public values sent
    tools_svg()      what each tool does well and badly, and what the hybrid keeps
    scale_svg()      bytes sent for a 1 MiB message as readers are added (computed)
    wraps_svg()      bytes each recipient adds to the header, by algorithm (computed)
    encrypt_svg()    encrypting for three recipients, step by step
    decrypt_svg()    decrypting as one recipient, with every check that can stop it
    kem_svg()        key transport (RSA-OAEP) beside a key encapsulation mechanism
    hpke_svg()       the HPKE key schedule, base mode, DHKEM(X25519, HKDF-SHA256)
    hybrid_svg()     X25519 and ML-KEM-768 combined into one shared secret
    age_svg()        the bytes of an age file encrypted to three recipients
    goat_svg()       goat's key bundle and sealed message, and what binds them
    bind_svg()       three changes to a header, and which ones binding catches
    members_svg()    adding and removing a recipient across key generations
"""
import html
import re

W = 480
MIN_TEXT = 14

# Terms of art the page's glossary defines. build.py fills these before any figure is drawn:
# TERM_RX matches any alias, TERM_KEY maps an alias to its glossary term, TERM_TIP gives the
# one-line native tooltip. The first use of a term in each figure becomes a term element.
TERM_RX = None
TERM_KEY = {}
TERM_TIP = {}


def term_key(match):
    return TERM_KEY.get(match) or TERM_KEY.get(match[:1].lower() + match[1:])

# ---- sizes used by the figures and the page, all from the specifications ------------------
MIB = 1024 * 1024
AGE_VERSION_LINE = len("age-encryption.org/v1\n")                  # 22
AGE_X25519_STANZA = len("-> X25519 ") + 43 + 1 + 43 + 1             # 98: 32 B share, 32 B body, base64 without padding
AGE_MAC_LINE = len("--- ") + 43 + 1                                 # 48: 32 B HMAC-SHA-256
AGE_NONCE = 16
AGE_CHUNK = 64 * 1024
AGE_TAG = 16


def age_size(plaintext, recipients):
    """Bytes of an age file with X25519 recipients (age-encryption.org/v1)."""
    chunks = max(1, -(-plaintext // AGE_CHUNK))
    return (AGE_VERSION_LINE + recipients * AGE_X25519_STANZA + AGE_MAC_LINE
            + AGE_NONCE + plaintext + chunks * AGE_TAG)


# bytes of key material one recipient adds, before text or JSON encoding
WRAPS = [
    ("age, X25519", 32 + 16 + 16, "32 B share + 16 B file key + 16 B tag"),
    ("goat v1, ECDH P-256", 65 + 12 + 32 + 16, "65 B point + 12 B nonce + 32 B key + 16 B tag"),
    ("RSA-OAEP, 2048-bit", 256, "one 256 B block"),
    ("RSA-OAEP, 3072-bit", 384, "one 384 B block"),
    ("age, ML-KEM-768 + X25519", 1120 + 16 + 16, "1,120 B enc + 16 B file key + 16 B tag"),
    ("goat v2, X25519 + ML-KEM-768", 32 + 1088 + 12 + 32 + 16, "32 + 1,088 B + 12 B nonce + 48 B wrap"),
]


def esc(s):
    return html.escape(s, quote=True)


def text_width(s, size, mono=False, bold=False):
    """A conservative width estimate, used to refuse a label that would not fit its box."""
    if mono:
        return len(s) * size * 0.65
    w = 0.0
    for ch in s:
        if ch in "il.,:;'|!()[] ":
            w += 0.30
        elif ch in "mwMW@":
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.53
    return w * size * (1.07 if bold else 1.0)


class Fig:
    def __init__(self, id_):
        self.id = id_
        self.out = []
        self.seen = set()

    def mark(self, s):
        """Escape s and wrap the first use of each glossary term in this figure in a term element."""
        if TERM_RX is None:
            return esc(s)
        out, pos = [], 0
        for m in TERM_RX.finditer(s):
            key = term_key(m.group(0))
            if key is None or key in self.seen:
                continue
            self.seen.add(key)
            out.append(esc(s[pos:m.start()]))
            out.append(f'<tspan class="term" data-term="{esc(key)}"><title>{esc(TERM_TIP[key])}</title>'
                       f'{esc(m.group(0))}</tspan>')
            pos = m.end()
        out.append(esc(s[pos:]))
        return "".join(out)

    def raw(self, s):
        self.out.append(s)

    def rect(self, x, y, w, h, cls="bx", rx=8, extra=""):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"{extra}/>')

    def text(self, x, y, s, cls="t", size=15, bold=False, anchor=None, mono=False, fit=None, halo=False):
        if size < MIN_TEXT:
            raise ValueError(f"{self.id}: text {s!r} at {size} is below {MIN_TEXT}")
        if fit is not None and text_width(s, size, mono, bold) > fit:
            raise ValueError(f"{self.id}: {s!r} is about {text_width(s, size, mono, bold):.0f} wide, room {fit}")
        a = f' text-anchor="{anchor}"' if anchor else ""
        b = ' font-weight="700"' if bold else ""
        c = cls + (" mono" if mono else "") + (" halo" if halo else "")
        d = ' data-lint="halo"' if halo else ""
        self.out.append(f'<text x="{x}" y="{y}"{a} class="{c}" font-size="{size}"{b}{d}>{self.mark(s)}</text>')

    def lines(self, x, y, rows, cls="tq", size=14, gap=18, anchor=None, mono=False, fit=None):
        for i, s in enumerate(rows):
            self.text(x, y + i * gap, s, cls, size, False, anchor, mono, fit)

    def path(self, d, cls="ln", extra=""):
        self.out.append(f'<path d="{d}" class="{cls}"{extra}/>')

    def line(self, pts, cls="ln", nohead=True):
        self.path("M" + "L".join(f"{x} {y}" for x, y in pts), cls, ' data-lint="nohead"' if nohead else "")

    def arrow(self, pts, cls="ln", head="fl"):
        """A line with a filled head at its last point."""
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        dx, dy = x1 - x0, y1 - y0
        n = (dx * dx + dy * dy) ** 0.5 or 1
        ux, uy = dx / n, dy / n
        px, py = -uy, ux
        end = (x1 - ux * 9, y1 - uy * 9)
        self.path("M" + "L".join(f"{x} {y}" for x, y in pts[:-1]) + f"L{end[0]:.1f} {end[1]:.1f}", cls)
        a = (x1 - ux * 10 + px * 5, y1 - uy * 10 + py * 5)
        b = (x1 - ux * 10 - px * 5, y1 - uy * 10 - py * 5)
        self.out.append(f'<path d="M{x1} {y1}L{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}Z" class="{head}"/>')

    def box(self, x, y, w, h, title, sub=(), cls="bx", size=15, center=True, mono_sub=False, title_cls="t"):
        self.rect(x, y, w, h, cls)
        rows = [sub] if isinstance(sub, str) else list(sub)
        block = 18 + 18 * len(rows)
        ty = y + (h - block) / 2 + 15
        room = w - 16
        if center:
            self.text(x + w / 2, ty, title, title_cls, size, True, "middle", fit=room)
            self.lines(x + w / 2, ty + 20, rows, "tq", 14, 18, "middle", mono_sub, room)
        else:
            self.text(x + 12, ty, title, title_cls, size, True, fit=room)
            self.lines(x + 12, ty + 20, rows, "tq", 14, 18, None, mono_sub, room)

    def key(self, x, y, cls="ks", s=1.0):
        """A key lying flat: bow centered on (x, y), blade to the right, about 34 by 14."""
        r = 6.5 * s
        self.out.append(f'<circle cx="{x}" cy="{y}" r="{r}" class="{cls}"/>'
                        f'<path d="M{x + r} {y}h{20 * s}M{x + 15 * s + r} {y}v{6 * s}M{x + 20 * s + r} {y}v{4.5 * s}" '
                        f'class="{cls}" data-lint="nohead"/>')

    def lock(self, x, y, fill="fs", ring="ks"):
        """A small closed padlock, about 16 by 20, top left corner at (x, y)."""
        self.out.append(f'<path d="M{x + 3.5} {y + 9}V{y + 6}a4.5 4.5 0 0 1 9 0V{y + 9}" class="{ring}" data-lint="nohead"/>')
        self.out.append(f'<rect x="{x}" y="{y + 9}" width="16" height="11" rx="2" class="{fill}"/>')

    def doc(self, x, y, w=34, h=42):
        """A page of text, top left at (x, y)."""
        self.rect(x, y, w, h, "bx", 4)
        for i in range(4):
            ln = w - 12 - (8 if i == 3 else 0)
            self.out.append(f'<path d="M{x + 6} {y + 10 + i * 8}h{ln}" class="ln" data-lint="nohead"/>')

    def num(self, x, y, n, cls="fi"):
        self.out.append(f'<circle cx="{x}" cy="{y}" r="11" class="{cls}"/>')
        self.text(x, y + 5, str(n), "ton", 14, True, "middle")

    def stop(self, x, y, half=8):
        """A stop bar across a vertical or horizontal line end: the way is closed."""
        self.out.append(f'<path d="M{x - half} {y}h{2 * half}" class="stopbar" data-lint="nohead"/>')

    def brace(self, x1, x2, y, up=False):
        """A square bracket under (or over) a run from x1 to x2."""
        d = -8 if up else 8
        self.path(f"M{x1} {y}v{d}H{x2}v{-d}", "ln", ' data-lint="nohead"')

    def vbrace(self, x, y1, y2, left=True):
        d = -8 if left else 8
        self.path(f"M{x} {y1}h{d}V{y2}h{-d}", "ln", ' data-lint="nohead"')

    def svg(self, h, label):
        return (f'<svg id="{self.id}" class="viz" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">\n'
                + "\n".join(self.out) + "\n</svg>")


# ---- 1. the idea ----------------------------------------------------------------------------
def idea_svg():
    f = Fig("fig-idea")
    # the content key, top left
    f.key(34, 46, "ks", 1.3)
    f.lines(18, 78, ["content key"], "t", 15)
    f.lines(18, 96, ["random, new for", "this message"], "tq", 14)
    # three locked copies
    xs = (150, 260, 370)
    for i, (x, who) in enumerate(zip(xs, "ABC")):
        f.rect(x, 16, 96, 60, "ba", 10)
        f.lock(x + 12, 28, "fa", "ka")
        f.key(x + 50, 38, "ks", 0.8)
        f.text(x + 48, 66, f"for reader {who}", "t", 14, False, "middle", fit=88)
    f.line([(78, 46), (148, 46)], "lsd")
    f.line([(136, 46), (136, 100), (418, 100), (418, 78)], "lsd")
    f.line([(308, 100), (308, 78)], "lsd")
    # the message, encrypted once
    f.doc(18, 150)
    f.arrow([(58, 171), (142, 171)], "ls", "fs")
    f.rect(150, 134, 316, 74, "bs", 10)
    f.lock(164, 160, "fs", "ks")
    f.text(192, 166, "the message, encrypted once", "t", 15, True, fit=264)
    f.text(192, 186, "with the content key", "tq", 14, fit=264)
    f.text(18, 216, "message", "t", 15)
    # the envelope
    f.brace(150, 466, 222)
    f.text(308, 250, "the envelope: 3 locked keys + 1 ciphertext", "tq", 14, False, "middle", fit=316)
    return f.svg(262, "One message is encrypted once with a random content key. The content key is copied three times, "
                      "and each copy is locked for one reader with that reader's public key. The three small locked keys "
                      "and the one ciphertext travel together as the envelope.")


# ---- 1b. key agreement -----------------------------------------------------------------------
def agree_svg():
    f = Fig("fig-agree")
    L, R, BW = 12, 328, 140
    f.text(L, 22, "sender", "t", 15, True)
    f.text(L + BW + 316, 22, "reader B", "t", 15, True, "end")
    # each side's private key, and the public key made from it
    f.box(L, 36, BW, 50, "private key e", "used once", "ba", 14)
    f.box(R, 36, BW, 50, "private key r", "never leaves B", "ba", 14)
    f.arrow([(L + 90, 86), (L + 90, 104)], "la", "fa")
    f.arrow([(R + 50, 86), (R + 50, 104)], "la", "fa")
    f.rect(L + 40, 104, 100, 34, "chipa", 6)
    f.text(L + 90, 126, "public key E", "t", 14, False, "middle", fit=94)
    f.rect(R, 104, 100, 34, "chipa", 6)
    f.text(R + 50, 126, "public key R", "t", 14, False, "middle", fit=94)
    f.lines(240, 50, ["public from private:", "quick to compute"], "tq", 14, 18, "middle", fit=172)
    f.lines(240, 94, ["private from public:", "out of reach"], "tq", 14, 18, "middle", fit=172)
    # the private keys stay home; the public keys cross
    f.line([(L + 20, 86), (L + 20, 232)], "ln")
    f.line([(R + BW - 20, 86), (R + BW - 20, 232)], "ln")
    f.arrow([(L + BW, 121), (R, 258)], "la", "fa")
    f.arrow([(R, 121), (L + BW, 258)], "la", "fa")
    f.text(240, 172, "only E and R", "t", 14, True, "middle", halo=True)
    f.text(240, 214, "cross the wire", "t", 14, True, "middle", halo=True)
    f.box(L, 232, BW, 52, "e with R", "gives secret S", "bx", 14)
    f.box(R, 232, BW, 52, "r with E", "gives the same S", "bx", 14)
    # someone who saw everything public
    f.line([(240, 222), (240, 294)], "lnd")
    f.stop(240, 296, 10)
    f.box(152, 302, 176, 76, "an observer", ("sees E and R, but has", "neither e nor r: no S"), "bxd", 14)
    # S is used for one thing: the key that locks the content key
    f.arrow([(L + 70, 284), (L + 70, 398)], "ln", "fl")
    f.arrow([(R + 70, 284), (R + 70, 398)], "ln", "fl")
    f.box(L, 400, BW, 52, "HKDF", "S to KEK", "bx", 14)
    f.box(R, 400, BW, 52, "HKDF", "the same KEK", "bx", 14)
    f.arrow([(L + 70, 452), (L + 70, 470)], "ln", "fl")
    f.arrow([(R + 70, 452), (R + 70, 470)], "ln", "fl")
    f.box(L, 472, BW + 30, 56, "AEAD(KEK, K)", "locks the content key", "bs", 14)
    f.box(R, 472, BW, 56, "open with KEK", "gives K", "bs", 14)
    f.arrow([(L + BW + 30, 500), (R, 500)], "la", "fa")
    f.text(249, 492, "locked K, 48 B", "t", 14, False, "middle", fit=140, halo=True)
    f.line([(12, 548), (468, 548)], "rule")
    f.lines(12, 572, ["Only E and the locked K travel with the message.",
                      "S and the KEK are computed on each side and never sent."], "tq", 14, 18, fit=460)
    return f.svg(600, "Key agreement between a sender and reader B. The sender makes a private key e for this one wrap and "
                      "the public key E from it; B holds a private key r and the public key R. Making a public key from a "
                      "private key is quick; going back is out of reach. Only E and R cross the wire. The sender combines "
                      "e with R, and B combines r with E, and both get the same secret S. An observer who sees E and R but "
                      "has neither private key cannot compute S. Each side turns S into the same key-encryption key with "
                      "HKDF. The sender locks the content key K with an AEAD under that key and sends the 48-byte locked K "
                      "with E; B opens it with the same key. S and the key-encryption key are never sent.")


# ---- 2. two tools --------------------------------------------------------------------------
def tools_svg():
    f = Fig("fig-tools")
    cols = [(168, "Symmetric", "bs"), (270, "Public key", "ba"), (372, "Hybrid", "bx")]
    cw = 96
    for x, name, cls in cols:
        f.rect(x, 12, cw, 34, cls, 8)
        f.text(x + cw / 2, 34, name, "t", 14, True, "middle", fit=cw - 6)
    rows = [
        (["Reader needs a secret", "shared beforehand"], [("yes", False), ("no", True), ("no", True)]),
        (["Message length", "per operation"], [("any", True), ("190 B ¹", False), ("any", True)]),
        (["Work per byte"], [("small", True), ("large", False), ("small", True)]),
        (["Ciphertexts for", "three readers"], [("1 ²", True), ("3 full", False), ("1 + 3 tiny", True)]),
    ]
    y = 62
    for label, cells in rows:
        f.line([(12, y - 6), (472, y - 6)], "rule")
        f.lines(12, y + 18, label, "t", 14, 18, fit=152)
        for (x, _, _), (val, good) in zip(cols, cells):
            cx = x + 14
            cy = y + 14 + (9 if len(label) > 1 else 0)
            f.raw(f'<circle cx="{cx}" cy="{cy - 5}" r="6" class="{"dotg" if good else "doto"}"/>')
            f.text(cx + 12, cy, val, "t", 14, False, fit=cw - 26)
        y += 30 + 18 * len(label)
    f.line([(12, y - 6), (472, y - 6)], "rule")
    f.raw(f'<circle cx="18" cy="{y + 12}" r="6" class="dotg"/>')
    f.text(30, y + 17, "keeps the property", "tq", 14)
    f.raw(f'<circle cx="196" cy="{y + 12}" r="6" class="doto"/>')
    f.text(208, y + 17, "the weakness", "tq", 14)
    f.lines(12, y + 44, ["¹ RSA-2048, OAEP with SHA-256. X25519 carries no message.",
                         "² only if all three already hold the same secret key."], "tq", 14, 18, fit=460)
    return f.svg(y + 70, "A comparison of three ways to encrypt. Symmetric encryption handles any length with little work "
                         "per byte, but the reader must already share the secret key. Public-key encryption needs no shared "
                         "secret, but carries at most 190 bytes per RSA-2048 operation, costs much more per byte, and makes "
                         "a full copy per reader. Hybrid encryption keeps the good property in every row: no shared secret, "
                         "any length, little work per byte, and one ciphertext plus three tiny locked keys for three readers.")


# ---- 3. scaling, computed --------------------------------------------------------------------
def scale_points(n_max=10, size=MIB):
    copies = [(n, n * age_size(size, 1)) for n in range(1, n_max + 1)]
    env = [(n, age_size(size, n)) for n in range(1, n_max + 1)]
    return copies, env


def scale_svg():
    f = Fig("fig-scale")
    copies, env = scale_points()
    x0, x1, y0, y1 = 40, 380, 256, 48      # plot box: x for 1..10 readers, y for 0..10 MiB
    xs = lambda n: x0 + (n - 1) * (x1 - x0) / 9
    ys = lambda b: y0 - (b / MIB) * (y0 - y1) / 10
    for t in range(0, 11, 2):
        y = ys(t * MIB)
        f.line([(x0, y), (x1 + 6, y)], "grid" if t else "axis")
        f.text(x0 - 8, y + 5, f"{t}", "tq", 14, False, "end")
    f.text(12, y1 - 12, "MiB sent", "tq", 14)
    for n in range(1, 11):
        f.text(xs(n), y0 + 22, str(n), "tq", 14, False, "middle")
    f.text((x0 + x1) / 2, y0 + 44, "readers", "tq", 14, False, "middle")
    for pts, cls, dot in ((copies, "seriesb", "ptb"), (env, "seriesa", "pta")):
        f.line([(xs(n), round(ys(b), 1)) for n, b in pts], cls)
        for n, b in pts:
            f.raw(f'<circle cx="{xs(n):.1f}" cy="{ys(b):.1f}" r="4.5" class="{dot}"><title>{n} reader{"s" if n > 1 else ""}: '
                  f'{b:,} bytes</title></circle>')
    f.text(x1 + 12, ys(copies[-1][1]) + 5, "a copy each", "t", 14, fit=W - x1 - 14)
    f.text(x1 + 12, ys(env[-1][1]) - 8, "envelope", "t", 14, fit=W - x1 - 14)
    # legend
    f.line([(x0 + 10, 12), (x0 + 34, 12)], "seriesa")
    f.text(x0 + 40, 17, "one envelope", "tq", 14)
    f.line([(x0 + 160, 12), (x0 + 184, 12)], "seriesb")
    f.text(x0 + 190, 17, "a full copy per reader", "tq", 14)
    return f.svg(310, f"A line chart of bytes sent for a 1 MiB message as readers go from 1 to 10. A full encrypted copy "
                      f"per reader grows in a straight line to {copies[-1][1]:,} bytes for ten readers. One envelope stays "
                      f"almost flat: {env[0][1]:,} bytes for one reader and {env[-1][1]:,} bytes for ten, "
                      f"{AGE_X25519_STANZA} bytes more per reader.")


# ---- 4. per-recipient wrap sizes, computed ---------------------------------------------------
def wraps_svg():
    f = Fig("fig-wraps")
    top, row = 12, 50
    bx0, bx1 = 12, 404
    mx = 1200
    for i, (name, b, parts) in enumerate(WRAPS):
        y = top + i * row
        f.text(12, y + 15, name, "t", 14, True, fit=300)
        w = max(3, (bx1 - bx0) * b / mx)
        f.rect(bx0, y + 22, round(w, 1), 14, "bar", 3)
        f.text(bx0 + w + 8, y + 34, f"{b:,} B", "t", 14)
    y = top + len(WRAPS) * row
    f.line([(12, y - 4), (472, y - 4)], "rule")
    f.lines(12, y + 16, ["Classical wraps add tens to hundreds of bytes per reader.",
                         "Post-quantum wraps add about 1.1 KB, still tiny beside a payload."], "tq", 14, 18, fit=460)
    return f.svg(y + 44, "A bar chart of the bytes one recipient adds to the header, before text or JSON encoding. "
                 + "; ".join(f"{n}: {b} bytes" for n, b, _ in WRAPS) + ".")


# ---- 5. encrypting -------------------------------------------------------------------------
def encrypt_svg():
    f = Fig("fig-encrypt")
    # 1 content key
    f.num(24, 32, 1)
    f.rect(44, 10, 184, 50, "bs", 8)
    f.key(66, 35, "ks")
    f.text(104, 31, "content key K", "t", 14, True, fit=120)
    f.text(104, 50, "32 random bytes", "tq", 14, fit=120)
    # 2 wrap K for each recipient
    f.num(24, 104, 2)
    xs = (44, 192, 340)
    for x, who in zip(xs, "ABC"):
        f.rect(x, 82, 128, 56, "ba", 8)
        f.text(x + 64, 104, f"wrap K to {who}", "t", 14, True, "middle", fit=118)
        f.text(x + 64, 124, f"under pk_{who}", "tq", 14, False, "middle", fit=118)
    f.line([(136, 60), (136, 68), (108, 68), (108, 80)], "ls")
    f.line([(136, 68), (404, 68), (404, 80)], "ls")
    f.line([(256, 68), (256, 80)], "ls")
    # 3 header
    f.num(24, 186, 3)
    f.rect(44, 164, 424, 48, "bx", 8)
    f.text(56, 192, "header:", "t", 14, True)
    hx = 118
    for lab, w, cls in (("suite", 54, "chip"), ("entry A", 78, "chipa"), ("entry B", 78, "chipa"), ("entry C", 78, "chipa")):
        f.rect(hx, 171, w, 34, cls, 5)
        f.text(hx + w / 2, 192, lab, "t", 14, False, "middle", fit=w - 6)
        hx += w + 8
    for x in xs:
        f.arrow([(x + 64, 138), (x + 64, 164)], "la", "fa")
    # 4 AEAD over the payload, once
    f.num(24, 268, 4)
    f.doc(44, 244, 30, 40)
    f.arrow([(78, 264), (120, 264)], "ln", "fl")
    f.rect(124, 236, 204, 58, "bs", 8)
    f.text(224, 260, "AEAD, once", "t", 14, True, "middle", fit=180)
    f.text(224, 280, "key K, nonce, AAD = header", "tq", 14, False, "middle", fit=184)
    f.arrow([(256, 212), (256, 234)], "ln", "fl")
    f.text(262, 226, "AAD", "tq", 14)
    f.arrow([(328, 264), (348, 264)], "ls", "fs")
    f.rect(352, 244, 116, 40, "bs", 8)
    f.text(410, 269, "ciphertext, tag", "t", 14, False, "middle", fit=108)
    f.text(59, 304, "message", "tq", 14, False, "middle")
    # 5 erase K
    f.num(24, 356, 5)
    f.text(44, 361, "erase K from memory; send header, nonce, ciphertext and tag", "t", 14, fit=430)
    return f.svg(378, "Encrypting one message for three recipients in five steps. One: generate a random 32-byte content key K. "
                      "Two: for each recipient, wrap K with a key encapsulation mechanism and an AEAD under that recipient's "
                      "public key. Three: write the header, which holds the suite identifier and the three wrapped entries. "
                      "Four: encrypt the message once with an AEAD under K, with a nonce, and with the header as associated "
                      "data, giving ciphertext and a tag. Five: erase K and send the header, nonce, ciphertext and tag.")


# ---- 6. decrypting -------------------------------------------------------------------------
def decrypt_svg():
    f = Fig("fig-decrypt")
    steps = [
        ("find my entry", "by key id, or try each entry", "no entry: not a recipient"),
        ("decapsulate with sk_B", "shared secret, then KEK", None),
        ("open the wrap", "the entry's tag verifies", "tag fails: wrong key or forged"),
        ("check the header", "MAC, or header as AAD", "header changed: reject all"),
        ("decrypt the payload", "each chunk's tag verifies", "a tag fails: release nothing"),
    ]
    y = 12
    bw = 236
    for i, (title, sub, fail) in enumerate(steps):
        cls = "ba" if i < 3 else "bs"
        f.num(24, y + 28, i + 1)
        f.box(44, y, bw, 56, title, sub, cls, 14)
        if fail:
            f.line([(44 + bw, y + 28), (316, y + 28)], "lnd")
            f.raw(f'<path d="M318 {y + 18}v20" class="stopbar" data-lint="nohead"/>')
            f.lines(330, y + 24, fail.split(": ", 1)[0:1], "t", 14, fit=146)
            f.lines(330, y + 42, fail.split(": ", 1)[1:], "tq", 14, fit=146)
        if i < len(steps) - 1:
            f.arrow([(44 + bw / 2, y + 56), (44 + bw / 2, y + 74)], "ln", "fl")
        y += 76
    f.arrow([(44 + bw / 2, y - 20), (44 + bw / 2, y + 2)], "ls", "fs")
    f.rect(44, y + 4, bw, 34, "bs", 8)
    f.text(44 + bw / 2, y + 26, "the message", "t", 14, True, "middle")
    return f.svg(y + 50, "Decrypting as recipient B in five steps, each of which can stop. One: find B's entry in the header, by "
                         "key identifier or by trying each; with no entry, B is not a recipient. Two: decapsulate with B's "
                         "private key to get a shared secret, and derive a wrapping key from it. Three: open the wrapped "
                         "content key; if its tag fails, stop. Four: check the header's MAC or associated data; if the header "
                         "changed, reject everything. Five: decrypt the payload; if any chunk's tag fails, release nothing.")


# ---- 7. key transport against a KEM ---------------------------------------------------------
def kem_svg():
    f = Fig("fig-kem")
    f.text(12, 22, "Key transport: RSA-OAEP", "t", 15, True)
    f.rect(12, 36, 104, 44, "bs", 8)
    f.key(32, 58, "ks")
    f.text(76, 63, "K", "t", 15, True, "middle")
    f.arrow([(116, 58), (156, 58)], "ls", "fs")
    f.box(160, 36, 164, 44, "RSA-OAEP(pk, K)", (), "ba", 14)
    f.arrow([(324, 58), (352, 58)], "la", "fa")
    f.box(356, 36, 112, 44, "256 B", (), "chipa", 14)
    f.lines(12, 106, ["The sender picks K, and K itself travels inside the RSA block.",
                      "2048-bit RSA: 256 B out, at most 190 B in."], "tq", 14, 18, fit=460)
    f.line([(12, 146), (468, 146)], "rule")
    f.text(12, 174, "Key encapsulation: KEM, then a wrap", "t", 15, True)
    f.box(12, 190, 124, 48, "Encap(pk)", (), "ba", 14)
    f.arrow([(136, 214), (164, 214)], "la", "fa")
    f.rect(168, 188, 140, 54, "bx", 8)
    f.text(180, 210, "enc: sent", "t", 14, fit=124)
    f.text(180, 230, "ss: never sent", "tq", 14, fit=124)
    f.arrow([(308, 230), (340, 230), (340, 260)], "la", "fa")
    f.box(284, 262, 112, 54, "KDF", "ss to KEK", "bx", 14)
    f.arrow([(340, 316), (340, 332)], "ln", "fl")
    f.box(244, 336, 192, 56, "AEAD(KEK, K)", "K + 16 B tag", "bs", 14)
    f.line([(238, 242), (238, 410)], "la")
    f.arrow([(340, 392), (340, 408)], "ls", "fs")
    f.rect(140, 410, 328, 40, "chipa", 8)
    f.text(304, 435, "entry = enc + wrapped K", "t", 14, True, "middle")
    f.lines(12, 270, ["The KEM picks its", "own random secret;", "the sender's K", "is wrapped", "under a key", "derived from it."],
            "tq", 14, 18, fit=226)
    return f.svg(462, "Two ways to give one recipient the content key K. Key transport with RSA-OAEP encrypts K directly "
                      "under the recipient's public key: the sender picks K and K travels inside a 256-byte block. A key "
                      "encapsulation mechanism instead produces its own random shared secret and an encapsulation that is "
                      "sent; the shared secret is never sent. A KDF turns the shared secret into a key-encryption key, an "
                      "AEAD wraps K under it, and the entry is the encapsulation plus the wrapped K.")


# ---- 8. HPKE key schedule ------------------------------------------------------------------
def hpke_svg():
    f = Fig("fig-hpke")
    f.text(12, 22, "Encap(pkR): DHKEM(X25519, HKDF-SHA256), id 0x0020", "t", 14, True, fit=460)
    rows = [
        ("skE, pkE = GenerateKeyPair()", "fresh per wrap", "ba"),
        ("dh = X25519(skE, pkR)", "32 B", "ba"),
        ("enc = pkE", "32 B, sent", "chipa"),
        ("kem_context = enc ‖ pkR", "64 B", "bx"),
    ]
    y = 36
    for code, note, cls in rows:
        f.rect(12, y, 300, 34, cls, 6)
        f.text(22, y + 22, code, "t", 14, mono=True, fit=284)
        f.text(322, y + 22, note, "tq", 14, fit=150)
        y += 42
    f.rect(12, y, 456, 72, "bx", 6)
    f.text(22, y + 20, 'eae_prk = LabeledExtract("", "eae_prk", dh)', "t", 14, mono=True, fit=440)
    f.text(22, y + 40, 'ss = LabeledExpand(eae_prk, "shared_secret",', "t", 14, mono=True, fit=440)
    f.text(60, y + 60, 'kem_context, 32)', "t", 14, mono=True, fit=440)
    y += 80
    f.arrow([(240, y), (240, y + 18)], "ln", "fl")
    y += 22
    f.text(12, y + 18, "KeySchedule(mode, ss, info, psk, psk_id)", "t", 14, True, fit=460)
    y += 30
    f.rect(12, y, 456, 74, "bx", 6)
    f.text(22, y + 20, "ksc = mode ‖ H(psk_id) ‖ H(info)", "t", 14, mono=True, fit=440)
    f.text(22, y + 42, 'secret = LabeledExtract(ss, "secret", psk)', "t", 14, mono=True, fit=440)
    f.text(22, y + 62, "H(x) = LabeledExtract(\"\", label, x)", "tq", 14, mono=True, fit=440)
    y += 82
    outs = [("key", "Nk = 32 B"), ("base_nonce", "Nn = 12 B"), ("exporter_secret", "Nh = 32 B")]
    for i, ((name, note), (x, bw)) in enumerate(zip(outs, ((12, 128), (146, 148), (300, 168)))):
        f.arrow([(240, y), (x + bw / 2, y + 22)], "ln", "fl")
        f.rect(x, y + 26, bw, 56, "bs" if i < 2 else "bx", 6)
        f.text(x + bw / 2, y + 48, name, "t", 14, False, "middle", mono=True, fit=bw - 16)
        f.text(x + bw / 2, y + 68, note, "tq", 14, False, "middle", fit=bw - 16)
    y += 96
    f.lines(12, y + 12, ["Message i uses nonce = base_nonce XOR i (big-endian, 12 B).",
                         'Labels carry "HPKE-v1" and the suite id, so no two uses collide.'], "tq", 14, 18, fit=460)
    return f.svg(y + 40, "The HPKE key schedule of RFC 9180 in base mode with DHKEM over X25519 and HKDF-SHA256. The sender "
                         "makes a fresh ephemeral key pair, computes a 32-byte X25519 shared value with the recipient's public "
                         "key, and sends the 32-byte ephemeral public key as enc. The KEM context is enc followed by the "
                         "recipient's public key. A labeled extract and a labeled expand turn the shared value into the "
                         "shared secret. The key schedule hashes the mode, the PSK identifier and the info string into a "
                         "context, extracts a secret from the shared secret and the PSK, and expands three outputs: the AEAD "
                         "key, a 12-byte base nonce, and an exporter secret. Message i uses the base nonce XOR i.")


# ---- 9. post-quantum hybrid KEM ---------------------------------------------------------------
def hybrid_svg():
    f = Fig("fig-hybrid")
    legs = [(12, "X25519", ["public key 32 B", "enc 32 B", "secret 32 B"], "ss_X, ct_X, pk_X"),
            (248, "ML-KEM-768", ["public key 1,184 B", "ciphertext 1,088 B", "secret 32 B"], "ss_M")]
    for x, name, rows, out in legs:
        f.rect(x, 12, 220, 104, "ba", 8)
        f.text(x + 12, 36, name, "t", 15, True)
        f.lines(x + 12, 60, rows, "tq", 14, 20, fit=196)
        f.arrow([(x + 110, 116), (x + 110, 150)], "la", "fa")
        f.text(x + 118, 140, out, "tq", 14, fit=118)
    f.rect(12, 154, 456, 54, "bs", 8)
    f.text(240, 176, "combiner: one 32 B shared secret", "t", 15, True, "middle", fit=440)
    f.text(240, 196, "secure while either KEM is unbroken", "tq", 14, False, "middle", fit=440)
    f.line([(12, 226), (468, 226)], "rule")
    rows = [
        ("X-Wing (draft-ietf-hpke-pq, age)", "SHA3-256(ss_M‖ss_X‖ct_X‖pk_X‖label)"),
        ("TLS X25519MLKEM768", "ss_M ‖ ss_X into the TLS key schedule"),
        ("goat v2-x25519-mlkem768", "SHA3-256(label‖ss_M‖ss_X‖ct_X‖pk_X)"),
    ]
    y = 248
    for name, how in rows:
        f.text(12, y, name, "t", 14, True, fit=460)
        f.text(12, y + 20, how, "tq", 14, mono=(name[0] != "T"), fit=460)
        y += 48
    f.lines(12, y + 2, ["goat v2 then derives the wrapping key with HKDF-SHA256,",
                        'info "grant-crypto/dek-wrap/v2".'], "tq", 14, 18, fit=460)
    return f.svg(y + 26, "A hybrid post-quantum KEM. An X25519 leg with a 32-byte public key, a 32-byte encapsulation and a "
                         "32-byte secret, and an ML-KEM-768 leg with a 1,184-byte public key, a 1,088-byte ciphertext and a "
                         "32-byte secret, feed one combiner that outputs one 32-byte shared secret, which stays secure while "
                         "either KEM is unbroken. Three combiners: X-Wing hashes the ML-KEM secret, the X25519 secret, the "
                         "X25519 ciphertext, the X25519 public key and a label with SHA3-256; TLS X25519MLKEM768 feeds the "
                         "two secrets concatenated into the TLS key schedule; goat's v2 suite hashes the label first, then the "
                         "same four values, with SHA3-256, and derives the wrapping key with HKDF-SHA256.")


# ---- 10. age anatomy ------------------------------------------------------------------------
def age_svg():
    f = Fig("fig-age")
    rows = [
        ("age-encryption.org/v1", AGE_VERSION_LINE, "bx", "version line"),
        ("-> X25519 stanza 1", AGE_X25519_STANZA, "ba", "recipient 1"),
        ("-> X25519 stanza 2", AGE_X25519_STANZA, "ba", "recipient 2"),
        ("-> X25519 stanza 3", AGE_X25519_STANZA, "ba", "recipient 3"),
        ("--- MAC", AGE_MAC_LINE, "bx", "HMAC-SHA-256"),
        ("nonce", AGE_NONCE, "bs", "random"),
        ("chunk 1 | tag", AGE_CHUNK + AGE_TAG, "bs", "64 KiB + 16 B"),
        ("chunk 2 | tag", AGE_CHUNK + AGE_TAG, "bs", "64 KiB + 16 B"),
        ("last chunk | tag", None, "bs", "1 B to 64 KiB + 16 B"),
    ]
    x, w, y, h = 40, 270, 12, 36
    ys = []
    for label, size, cls, note in rows:
        f.rect(x, y, w, h - 4, cls, 5)
        f.text(x + 12, y + 21, label, "t", 14, mono=True, fit=w - 20)
        f.text(x + w + 10, y + 21, f"{size:,} B" if size else "", "t", 14)
        ys.append(y)
        y += h
    f.vbrace(32, ys[0], ys[4] + h - 4)
    f.vbrace(32, ys[5], ys[-1] + h - 4)
    f.raw(f'<text class="tq" font-size="14" transform="translate(18 {(ys[0] + ys[4] + h) / 2}) rotate(-90)" '
          f'text-anchor="middle">header, text</text>')
    f.raw(f'<text class="tq" font-size="14" transform="translate(18 {(ys[5] + ys[-1] + h) / 2}) rotate(-90)" '
          f'text-anchor="middle">payload, binary</text>')
    # MAC coverage
    f.vbrace(392, ys[0], ys[4] + 10, left=False)
    f.lines(406, ys[1] + 20, ["MAC", "covers", "these"], "tq", 14, 18, fit=70)
    y += 10
    f.line([(12, y), (468, y)], "rule")
    der = [
        ("file key", "16 random bytes, wrapped in each stanza"),
        ("MAC key", 'HKDF-SHA-256(file key, salt "", "header")'),
        ("payload key", 'HKDF-SHA-256(file key, nonce, "payload")'),
        ("chunk nonce", "11 B counter ‖ 1 B last-chunk flag"),
    ]
    y += 24
    for name, how in der:
        f.text(12, y, name, "t", 14, True)
        f.text(112, y, how, "tq", 14, fit=356)
        y += 22
    return f.svg(y, f"The bytes of an age file encrypted to three X25519 recipients. The text header is a "
                    f"{AGE_VERSION_LINE}-byte version line, three recipient stanzas of {AGE_X25519_STANZA} bytes each, "
                    f"each holding an ephemeral share and the wrapped file key, and a {AGE_MAC_LINE}-byte line with an "
                    f"HMAC-SHA-256 over the header. The binary payload is a 16-byte nonce and then chunks of 64 KiB, each "
                    f"followed by a 16-byte tag; the last chunk holds 1 byte to 64 KiB. The file key is 16 random bytes. "
                    f"The MAC key and the payload key are derived from it with HKDF-SHA-256, the payload key with the "
                    f"nonce as salt. Each chunk's nonce is an 11-byte counter and a 1-byte last-chunk flag.")


# ---- 11. goat's grant-keyed encryption ------------------------------------------------------
def goat_svg():
    f = Fig("fig-goat")
    f.text(12, 22, "KeyBundle on keys/<release-set>/<generation>", "t", 14, True, mono=False, fit=460)
    f.rect(12, 34, 456, 222, "bx", 10)
    f.text(26, 58, "suite  rs  gen", "t", 14, mono=True)
    f.text(250, 58, "v1-ecdh-p256, set, N", "tq", 14, fit=210)
    for i, m in enumerate(("member A", "member B", "member C")):
        y = 72 + i * 42
        f.rect(26, y, 428, 34, "ba", 6)
        f.text(38, y + 22, m, "t", 14, True)
        f.text(140, y + 22, "epk 65 B · nonce 12 B · wct 48 B", "tq", 14, fit=306)
    f.text(26, 220, "signer, sig", "t", 14, mono=True)
    f.text(140, 220, "ECDSA P-256 over the whole", "tq", 14, fit=306)
    f.text(140, 240, "transcript; verify before unwrapping", "tq", 14, fit=306)
    f.arrow([(240, 256), (240, 290)], "ls", "fs")
    f.text(250, 278, "one DEK, many messages", "tq", 14)
    f.text(12, 310, "Envelope, one per message, on the data topic", "t", 14, True, fit=460)
    f.rect(12, 322, 456, 74, "bs", 10)
    f.text(26, 346, "suite  rs  gen", "t", 14, mono=True)
    f.text(250, 346, "authenticated, not secret", "tq", 14, fit=210)
    f.text(26, 376, "nonce 12 B · ct ‖ tag 16 B", "t", 14, fit=430)
    f.line([(12, 414), (468, 414)], "rule")
    f.lines(12, 436, ["Envelope AAD: suite, rs, gen, data topic.",
                      "Wrap AAD: suite, epk, the member's public key.",
                      "KEK = HKDF-SHA256(ECDH, info \"grant-crypto/dek-wrap/v1\")."], "tq", 14, 20, fit=460)
    return f.svg(490, "goat's grant-keyed encryption in two structures. A key bundle, published on the topic keys, release "
                      "set, generation, holds the suite, release set and generation, one wrapped entry per member with a "
                      "65-byte ephemeral point, a 12-byte nonce and a 48-byte wrapped key, and an ECDSA P-256 signature "
                      "that a member verifies before unwrapping. One data key from the bundle seals many messages. Each "
                      "message is an envelope with the suite, release set and generation, authenticated but not secret, a "
                      "12-byte nonce, and the ciphertext with a 16-byte tag. The envelope's associated data binds the "
                      "suite, release set, generation and data topic; the wrap's associated data binds the suite, the "
                      "ephemeral key and the member's public key.")


# ---- 12. binding the header -------------------------------------------------------------------
def bind_svg():
    f = Fig("fig-bind")
    f.text(124, 22, "header not bound", "t", 14, True, "middle", fit=220)
    f.text(356, 22, "header bound (MAC, AAD)", "t", 14, True, "middle", fit=220)
    rows = [
        ("An outsider deletes reader B's entry", ("B silently locked out;", "A sees nothing wrong"), False,
         ("A's check fails:", "the file is rejected"), True),
        ("An outsider relabels the suite or generation", ("the reader acts on", "the forged label"), False,
         ("the tag fails before", "the label is used"), True),
        ("Reader A, who knows K, adds an entry for C", ("C reads it, and it looks", "like the sender's"), False,
         ("still accepted: A can", "redo the MAC; sign it"), False),
    ]
    y = 36
    for label, (a1, a2), ok1, (b1, b2), ok2 in rows:
        f.line([(12, y), (468, y)], "rule")
        f.text(12, y + 22, label, "t", 14, True, fit=456)
        for x, (t1, t2), ok in ((12, (a1, a2), ok1), (244, (b1, b2), ok2)):
            f.rect(x, y + 32, 224, 50, "bxa" if ok else "bxd", 8)
            f.raw(f'<circle cx="{x + 16}" cy="{y + 57}" r="6" class="{"dotg" if ok else "doto"}"/>')
            f.text(x + 30, y + 53, t1, "t", 14, fit=188)
            f.text(x + 30, y + 71, t2, "tq", 14, fit=188)
        y += 94
    f.line([(12, y), (468, y)], "rule")
    f.raw(f'<circle cx="18" cy="{y + 20}" r="6" class="dotg"/>')
    f.text(30, y + 25, "caught", "tq", 14)
    f.raw(f'<circle cx="110" cy="{y + 20}" r="6" class="doto"/>')
    f.text(122, y + 25, "not caught", "tq", 14)
    return f.svg(y + 40, "Three changes to an envelope's header, without and with binding the header to the payload by a MAC "
                         "or as associated data. An outsider deletes reader B's entry: unbound, B is silently locked out and "
                         "A notices nothing; bound, A's check fails and the file is rejected. An outsider relabels the suite "
                         "or generation: unbound, the reader acts on the forged label; bound, the tag fails before the label "
                         "is used. Reader A, who knows the content key, adds an entry for C: in both cases it is accepted, "
                         "because A can recompute the MAC; only a sender signature catches this.")


# ---- 13. adding and removing recipients --------------------------------------------------------
def members_svg():
    f = Fig("fig-members")
    cols = [("gen 1", "A, B, C"), ("gen 2", "D added"), ("gen 3", "C removed")]
    have = {"A": (1, 1, 1), "B": (1, 1, 1), "C": (1, 1, 0), "D": (0, 1, 1)}
    x0, cw, y0, rh = 96, 124, 64, 46
    for i, (g, why) in enumerate(cols):
        x = x0 + i * cw
        f.text(x + cw / 2, 24, g, "t", 15, True, "middle")
        f.text(x + cw / 2, 44, why, "tq", 14, False, "middle", fit=cw - 6)
    for r, (who, row) in enumerate(have.items()):
        y = y0 + r * rh
        f.text(30, y + 28, who, "t", 15, True, "middle")
        f.line([(12, y), (468, y)], "rule")
        for i, h in enumerate(row):
            x = x0 + i * cw
            if h:
                f.rect(x + 10, y + 8, cw - 20, rh - 16, "bs", 6)
                f.key(x + 44, y + rh / 2, "ks", 0.9)
            else:
                f.rect(x + 10, y + 8, cw - 20, rh - 16, "bxd", 6)
    y = y0 + 4 * rh
    f.line([(12, y), (468, y)], "rule")
    # the past stays readable to C
    f.text(12, y + 28, "C keeps the gen 1 and gen 2 keys it already unwrapped.", "t", 14, fit=460)
    f.text(12, y + 48, "goat: D cannot read gen 1; that key was not kept.", "t", 14, fit=460)
    f.line([(12, y + 64), (468, y + 64)], "rule")
    f.text(12, y + 90, "Re-wrap the same key for D", "t", 14, True)
    f.text(12, y + 110, "D can read everything under that key, past included.", "tq", 14, fit=460)
    f.text(12, y + 140, "New key, new generation", "t", 14, True)
    f.text(12, y + 160, "The only way to shut a removed reader out of new data.", "tq", 14, fit=460)
    return f.svg(y + 176, "A grid of four recipients across three key generations. In generation 1, A, B and C hold the key. "
                          "In generation 2, D is added and A, B, C and D hold the new key. In generation 3, C is removed and "
                          "A, B and D hold the new key. C keeps the generation 1 and 2 keys it already unwrapped. D cannot "
                          "read generation 1, because the key service kept no copy of that key to wrap for D. Re-wrapping "
                          "the same key for a new reader opens everything under that key, past included; a new key in a new "
                          "generation is the only way to shut a removed reader out of new data.")


ALL = [idea_svg, agree_svg, tools_svg, scale_svg, wraps_svg, encrypt_svg, decrypt_svg, kem_svg, hpke_svg, hybrid_svg,
       age_svg, goat_svg, bind_svg, members_svg]
