#!/usr/bin/env python3
"""Build quantum-and-llms/index.html: text, figures and every computed number on the page come from this script.
Numbers that are not computed here are cited on the page, with the source and its date.

Run: python3 -I docs/goat/quantum-and-llms/build.py           (writes index.html beside this file, prints the computed facts)
     python3 -I docs/goat/quantum-and-llms/build.py --check   (fails if index.html is not current)
"""
import cmath
import math
import os
import sys
from datetime import date
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crypto-kit"))
import json  # noqa: E402
import kit  # noqa: E402
kit._METRICS = json.load(open(os.path.join(HERE, "figure-metrics.json")))   # Geist and the kit stack
from kit import write_or_check, Svg, page, sup, esc, f, text_width  # noqa: E402
sys.path.insert(0, HERE)
import primes  # noqa: E402

HYBRID = "https://usareur-af.github.io/goatdocs/goat/hybrid-encryption/"
DH = "../diffie-hellman/"
EC = "../elliptic-curves/"
SITE = "https://usareur-af.github.io/goatdocs/goat/"
PAGE_URL = SITE + "quantum-and-llms/"
SECURITY = SITE + "security/"
# The hero is a photo collage cut from openly licensed photographs by hero/collage.py (sources and licences in
# hero/CREDITS.md): hero.jpg (1600x840) on the page, thumb.jpg (1200x630) as the link preview.
HERO_IMG, HERO_W, HERO_H, THUMB = "hero.jpg", 1600, 840, "thumb.jpg"
HERO_ALT = ("Collage of photographs cut out and pasted on dark brown board: Whitfield Diffie and Martin Hellman hold up "
            "a photograph of the Earth, ringed by cut-out laptops, phones and servers joined by inked dotted lines with "
            "padlocks on them, while an AI data-center rack from the left and a quantum computer from the right, given "
            "pencil-drawn arms, legs and scowling eyes, close in on them with hands outstretched.")


EDITORIAL_CSS = open(os.path.join(HERE, "editorial.css")).read()
FONTS_HEAD = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
              '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;1,8..60,400..600&amp;display=swap">\n')


def efig(svg, title, caption, wide=True, note=""):
    """An editorial figure: the finding as its title, the drawing on a full-width sheet, a note, the caption under it."""
    cls = ' class="wide"' if wide else ""
    return (f'<figure{cls}><p class="fig-title">{title}</p><div class="sheet">{svg.render()}</div>{note}'
            f'<figcaption>{caption}</figcaption></figure>')


def hero_img():
    return f'<img src="{HERO_IMG}" width="{HERO_W}" height="{HERO_H}" alt="{esc(HERO_ALT)}">'



# ---- the numbers ----------------------------------------------------------------------------------------
# hero: a toy RSA modulus
HP, HQ = 61, 53
HN = HP * HQ
PRIMES_TO_HQ = [n for n in range(2, HQ + 1) if all(n % d for d in range(2, int(n ** 0.5) + 1))]
TRIES = len(PRIMES_TO_HQ)                                       # trial division finds 53 on this try
assert HN == 3233 and math.isqrt(HN) == 56 and PRIMES_TO_HQ[-1] == HQ
DIGITS_2048 = len(str(2 ** 2047))


def order(a, n):
    k, v = 1, a % n
    while v != 1:
        v, k = v * a % n, k + 1
    return k


def shor_classical(a, n):
    """The classical half of Shor: given the period r of a^x mod n, try gcd(a^(r/2) -+ 1, n)."""
    r = order(a, n)
    if r % 2:
        return r, None, None, None
    h = pow(a, r // 2, n)
    return r, h, math.gcd(h - 1, n), math.gcd(h + 1, n)


# worked example 1: N = 21, a = 2
N1, A1 = 21, 2
SEQ1 = [pow(A1, x, N1) for x in range(18)]
R1, H1, G1M, G1P = shor_classical(A1, N1)
assert R1 == 6 and H1 == 8 and (G1M, G1P) == (7, 3) and G1M * G1P == N1
# worked example 2: N = 15, a = 7
N2, A2 = 15, 7
SEQ2 = [pow(A2, x, N2) for x in range(8)]
R2, H2, G2M, G2P = shor_classical(A2, N2)
assert R2 == 4 and H2 == 4 and (G2M, G2P) == (3, 5)
# a choice that fails: a = 14 mod 15 has r = 2 and 14^1 = -1 mod 15
RF, HF, GFM, GFP = shor_classical(14, 15)
assert RF == 2 and HF == 14 and (GFM, GFP) == (1, 15)
# how often a random a works for N = 21
COPRIME21 = [a for a in range(2, 21) if math.gcd(a, 21) == 1]


def works(a, n):
    r, h, g1, g2 = shor_classical(a, n)
    return h is not None and h != n - 1 and 1 < g1 < n


GOOD21 = [a for a in COPRIME21 if works(a, 21)]

# the quantum step for N = 21, a = 2: exact measurement distribution after the quantum Fourier transform
QBITS = 9
Q = 2 ** QBITS                                                  # Q = 512 >= N^2 = 441
assert Q >= N1 * N1 and Q // 2 < N1 * N1


def shor_distribution(a, n, q):
    groups = {}
    for x in range(q):
        groups.setdefault(pow(a, x, n), []).append(x)
    probs = []
    for y in range(q):
        tot = 0.0
        for xs in groups.values():
            amp = sum(cmath.exp(2j * math.pi * x * y / q) for x in xs) / q
            tot += abs(amp) ** 2
        probs.append(tot)
    return probs


PROBS = shor_distribution(A1, N1, Q)
assert abs(sum(PROBS) - 1) < 1e-9
PEAKS = [round(k * Q / R1) for k in range(R1)]                  # 0, 85, 171, 256, 341, 427
NEAR = sum(PROBS[y] for p in PEAKS for y in range(p - 1, p + 2) if 0 <= y < Q)
P0, P85 = PROBS[0], PROBS[85]


def convergent_den(y, q, nmax):
    return Fraction(y, q).limit_denominator(nmax).denominator


CF85 = convergent_den(85, Q, N1)
CF171 = convergent_den(171, Q, N1)
assert CF85 == 6 and CF171 == 3

# classical scaling: trial division, the general number field sieve (o(1) dropped), Shor's Toffoli count
GNFS_C = (64 / 9) ** (1 / 3)


def log2_trial(b):
    return b / 2


def log2_gnfs(b):
    ln_n = b * math.log(2)
    return GNFS_C * ln_n ** (1 / 3) * math.log(ln_n) ** (2 / 3) / math.log(2)


def toffoli_ge2019(n):
    return 0.3 * n ** 3 + 0.0005 * n ** 3 * math.log2(n)       # Gidney and Ekera 2019, abstract formula


def qubits_ge2019(n):
    return 3 * n + 0.002 * n * math.log2(n)


GNFS2048 = log2_gnfs(2048)
SHOR2048 = math.log2(toffoli_ge2019(2048))
GE_Q2048 = round(qubits_ge2019(2048))
GE_T2048 = toffoli_ge2019(2048)
GNFS829, GNFS896 = log2_gnfs(829), log2_gnfs(896)
GNFS3072 = log2_gnfs(3072)

# Roetteler, Naehrig, Svore, Lauter 2017 upper bounds, from the abstract's formulas, n = 256
RN = 256
ROET_Q = 9 * RN + 2 * math.ceil(math.log2(RN)) + 10
ROET_T = 448 * RN ** 3 * math.log2(RN) + 4090 * RN ** 3
assert ROET_Q == 2330

# cited estimates (see the sources table)
GID25_LQ, GID25_T = 1399, 6.5e9          # Gidney, arXiv 2505.15917 (21 May 2025), table 5
BAB26_T = 90e6                           # Babbush et al., arXiv 2603.28846 (30 Mar 2026), < 90 million Toffolis
CFS26_RUNS, CFS26_LOG2 = 22, 38.98       # Chevignard, Fouque, Schrottenloher, ePrint 2026/280

# Grover: square-root speedup on key search
MARGIN = [("AES-128", 128, 64, "Grover"),
          ("AES-256", 256, 128, "Grover"),
          ("RSA-2048", 112, math.log2(GID25_T), "Shor"),
          ("256-bit curve", 128, math.log2(BAB26_T), "Shor")]
# ML-KEM-768 (Kyber768): core-SVP hardness, classical and quantum, Kyber round-3 specification (4 Aug 2021),
# Table 4: 183 and 166 bits. Shor does not apply.
MLKEM768_CORESVP = (183, 166)
# Post-quantum candidates broken by ordinary computers. Both were designed for NIST security level 1: at least as hard
# as an AES-128 key search, 2^128.
BROKEN = [("SIKE", "about ten minutes on one processor core", "Castryck and Decru, 2022"),     # ePrint 2022/975
          ("Rainbow", "53 hours on a laptop", "Beullens, 2022")]                                # ePrint 2022/214

# discrete log as a two-dimensional period: p = 23, g = 5, h = 5^6 (the Diffie-Hellman page's numbers)
DP, DG, DS = 23, 5, 6
DH_ = pow(DG, DS, DP)
DORD = order(DG, DP)
assert DH_ == 8 and DORD == 22
DROWS = 8
HITS = {y: [x for x in range(DORD) if pow(DG, x, DP) * pow(DH_, y, DP) % DP == 1] for y in range(DROWS)}
assert all(HITS[y] == [(-DS * y) % DORD] for y in range(DROWS))

# Module-LWE in miniature: b = A s + e mod q
LQ = 97
LA = [[23, 61, 8], [45, 12, 77], [5, 90, 34], [71, 39, 58]]
LS = [3, -1, 2]
LE = [1, -2, 0, 1]
LB = [(sum(a * s for a, s in zip(row, LS)) + e) % LQ for row, e in zip(LA, LE)]
LB0 = [sum(a * s for a, s in zip(row, LS)) % LQ for row in LA]

# ML-KEM-768 dimensions (FIPS 203): module rank k = 3 over polynomials of degree 256, q = 3329
MLKEM_K, MLKEM_N, MLKEM_Q = 3, 256, 3329
MLKEM_DIM = MLKEM_K * MLKEM_N
# ML-KEM-768 sizes from FIPS 203 (section 8): encapsulation key 384k + 32 bytes, ciphertext 32(d_u k + d_v) with d_u = 10, d_v = 4
MLKEM_EK, MLKEM_CT = 384 * MLKEM_K + 32, 32 * (10 * MLKEM_K + 4)
assert (MLKEM_EK, MLKEM_CT) == (1184, 1088)


def dlog_qft_support(g, h, p, n):
    """Shor on a discrete logarithm with registers of the group's size n: f(x, y) = g^x h^y mod p, then the quantum
    Fourier transform on both registers. Returns every (u, v) the measurement can give."""
    groups = {}
    for x in range(n):
        for y in range(n):
            groups.setdefault(pow(g, x, p) * pow(h, y, p) % p, []).append((x, y))
    out = set()
    for u in range(n):
        for v in range(n):
            tot = sum(abs(sum(cmath.exp(2j * math.pi * (u * x + v * y) / n) for x, y in xs)) ** 2 for xs in groups.values())
            if tot / n ** 4 > 1e-9:
                out.add((u, v))
    return out


# the curve pseudocode's claim, checked on Figure 6's group: only pairs with v = 6u (mod 22) come out, so a = v / u
DLOG_SUPPORT = dlog_qft_support(DG, DH_, DP, DORD)
assert DLOG_SUPPORT == {(u, DS * u % DORD) for u in range(DORD)}
assert all(v * pow(u, -1, DORD) % DORD == DS for u, v in DLOG_SUPPORT if math.gcd(u, DORD) == 1)
# the surface code: 2d^2 - 1 qubits for distance d (d^2 data, d^2 - 1 measure); Willow's distance-7 patch is 101 qubits,
# the 97 of the code and 4 that remove leakage (Google Quantum AI, Nature, December 2024); Lambda = 2.14 per step d -> d + 2
WILLOW_D, WILLOW_Q, WILLOW_LAMBDA = 7, 101, 2.14
SC_Q7 = 2 * WILLOW_D ** 2 - 1
assert SC_Q7 == 97 and WILLOW_Q - SC_Q7 == 4
# Gidney 2025: about 700 physical qubits per logical qubit, 1,399 logical qubits: a little under a million
GID25_PHYS = GID25_LQ * 700
assert 0.9e6 < GID25_PHYS < 1e6

FACTS = {
    "toy modulus 61*53": HN, "primes up to 53 (trial-division tries)": TRIES, "digits of a 2048-bit number": DIGITS_2048,
    "2^x mod 21, x=0..17": SEQ1, "r, 2^(r/2), gcd-, gcd+ for 21": (R1, H1, G1M, G1P),
    "7^x mod 15, x=0..7": SEQ2, "r, 7^(r/2), gcd-, gcd+ for 15": (R2, H2, G2M, G2P),
    "a=14 mod 15": (RF, HF, GFM, GFP), "a coprime to 21": COPRIME21, "a that work for 21": GOOD21,
    "Q": Q, "peaks": PEAKS, "P(0), P(85)": (round(P0, 4), round(P85, 4)), "mass within 1 of a peak": round(NEAR, 4),
    "denominator from 85/512, 171/512": (CF85, CF171),
    "log2 GNFS 829, 896, 2048, 3072": tuple(round(v, 1) for v in (GNFS829, GNFS896, GNFS2048, GNFS3072)),
    "log2 Toffoli GE2019 2048": round(SHOR2048, 1), "GE2019 logical qubits 2048": GE_Q2048,
    "GE2019 Toffoli 2048": f"{GE_T2048:.3g}", "Roetteler qubits, Toffoli n=256": (ROET_Q, f"{ROET_T:.3g}"),
    "log2 6.5e9, log2 90e6": (round(math.log2(GID25_T), 1), round(math.log2(BAB26_T), 1)),
    "CFS26 total Toffoli": f"{CFS26_RUNS * 2 ** CFS26_LOG2:.3g}",
    "dlog hits x per row y": HITS, "ML-KEM-768 key, ciphertext bytes": (MLKEM_EK, MLKEM_CT), "LWE b (with e), A s (no e)": (LB, LB0), "ML-KEM-768 dimension": MLKEM_DIM,
}


def p2(v):
    """2 to a power, written with a superscript, rounded to whole bits."""
    return "2" + sup(int(round(v)))


# ---- figures --------------------------------------------------------------------------------------------


def fig_period():
    n = len(SEQ1)
    s = Svg("fig-period", 640, 316,
            f"Stems for 2 to the power x, mod 21, for x from 0 to {n - 1}. The values run 1, 2, 4, 8, 16, 11 and then "
            f"repeat, three times over; the sequence returns to 1 at x = 0, 6 and 12, so the period is r = {R1}.")
    x0, x1, yb, yt = 58, 612, 250, 92
    X = lambda x: x0 + x * (x1 - x0) / (n - 1)
    Y = lambda v: yb - v * (yb - yt) / 20
    half = (x1 - x0) / (n - 1) / 2
    for k in range(n // R1):
        a, b = X(k * R1) - half + 2, X(k * R1 + R1 - 1) + half - 2
        s.rect(a, yt - 16, b - a, yb - yt + 16, "cyc" if k % 2 == 0 else "cyc2", rx=6)
    for v in (0, 10, 20):
        s.path(f"M{x0 - half} {f(Y(v))}H{x1 + half}", "grid")
        s.text(x0 - half - 8, Y(v) + 5, str(v), 14, 400, "tq", "end")
    for x, v in enumerate(SEQ1):
        s.path(f"M{f(X(x))} {yb}V{f(Y(v))}", "stem" if v != 1 else "stema")
        s.circle(X(x), Y(v), 7 if v == 1 else 5.5, "pta" if v == 1 else "ptk")
        s.text(X(x), Y(v) - 14, str(v), 14, 700 if v == 1 else 400, "ta" if v == 1 else "tq", "middle", halo=True)
    for x in range(0, n, R1):
        s.text(X(x), yb + 24, f"x = {x}", 14, 700, "ta", "middle")
    for x in (3, 9, 15):
        s.text(X(x), yb + 24, str(x), 14, 400, "tq", "middle")
    s.text(x1 + half, yb + 50, "exponent x", 14, 700, "tq", "end")
    s.text(x0 - half, yb + 50, "value of 2ˣ mod 21", 14, 700, "tq")
    for k in range(n // R1):
        a, b = X(k * R1), X(k * R1 + R1)
        b = min(b, X(n - 1) + half)
        s.path(f"M{f(a)} 62V52H{f(b)}V62", "brk")
        s.text((a + b) / 2, 40, f"r = {R1}" if k else f"period r = {R1}", 16, 700, "ta", "middle", halo=True)
    return s


def fig_qft():
    s = Svg("fig-qft", 600, 330,
            f"A bar chart of the probability of each measurement result y from 0 to {Q - 1}, computed exactly for N = 21, "
            f"a = 2 and Q = {Q}. Nearly all the probability sits in six spikes at y = {', '.join(map(str, PEAKS))}, "
            f"the multiples of {Q}/{R1}. Reading y = 85 gives 85/512, close to 1/6, so the period is 6.")
    x0, x1, yb, yt = 64, 580, 256, 44
    pmax = max(PROBS)
    top = 0.17
    assert pmax <= top
    X = lambda y: x0 + y * (x1 - x0) / (Q - 1)
    Y = lambda p: yb - p * (yb - yt) / top
    for p in (0, 0.05, 0.10, 0.15):
        s.path(f"M{x0} {f(Y(p))}H{x1}", "grid")
        s.text(x0 - 12, Y(p) + 5, f"{p:.2f}", 13, 400, "tq", "end")
    d = "".join(f"M{f(X(y))} {yb}V{f(Y(p))}" for y, p in enumerate(PROBS) if p > 1e-4)
    s.path(d, "la")
    for y in PEAKS:
        s.text(X(y), yb + 22, str(y), 13, 400, "tq", "middle")
    s.text(x1, yb + 46, f"measured value y (0 to {Q - 1})", 13, 700, "tq", "end")
    s.text(16, 22, "probability", 13, 700, "tq")
    xa = X(85)
    s.path(f"M{f(xa)} {f(Y(P85) - 6)}V{f(Y(0.155) + 6)}", "lnd")
    s.text(xa + 8, Y(0.155) - 12, "85/512 ≈ 1/6", 14, 700, "t", halo=True)
    s.text(xa + 8, Y(0.155) + 6, "so r = 6", 14, 400, "t", halo=True)
    return s


def fig_scale():
    s = Svg("fig-scale", 640, 380,
            f"A chart of work against key length, from 64 to 4096 bits, with work on a log scale. Trial division doubles its "
            f"work with every two bits and leaves the chart at 400 bits. The number field sieve grows more slowly: about "
            f"{p2(GNFS2048)} operations at 2048 bits. Shor's algorithm grows as the cube of the length: about "
            f"{p2(SHOR2048)} quantum gates at 2048 bits. Two real factoring records, RSA-250 and RSA-896, sit on the sieve curve.")
    x0, x1, yb, yt = 70, 500, 312, 44
    bmin, bmax, vmax = 64, 4096, 200
    X = lambda b: x0 + (b - bmin) * (x1 - x0) / (bmax - bmin)
    Y = lambda v: yb - v * (yb - yt) / vmax
    for v in (0, 50, 100, 150, 200):
        s.path(f"M{x0} {f(Y(v))}H{x1}", "grid")
        s.text(x0 - 10, Y(v) + 5, p2(v), 14, 400, "tq", "end")
    for b in (64, 1024, 2048, 3072, 4096):
        s.text(X(b), yb + 24, str(b), 14, 400, "tq", "middle")
    s.text(x1, yb + 52, "length of N in bits", 14, 700, "tq", "end")
    s.text(x0 - 46, 20, "work (operations or gates)", 14, 700, "tq")
    bs = list(range(bmin, bmax + 1, 16))
    gn = [(X(b), Y(log2_gnfs(b))) for b in bs]
    s.raw('<path d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in gn) + f'L{x1} {yb}L{x0} {yb}Z" class="areab"/>')
    s.poly([(X(b), Y(log2_trial(b))) for b in bs if log2_trial(b) <= vmax], "cvd")
    s.poly(gn, "seriesb")
    s.poly([(X(b), Y(math.log2(toffoli_ge2019(b)))) for b in bs], "seriesa")
    s.text(X(400) + 10, Y(184), "trial division", 14, 700, "tq")
    s.text(x1 + 10, Y(log2_gnfs(bmax)) + 5, "number field", 15, 700, "tb")
    s.text(x1 + 10, Y(log2_gnfs(bmax)) + 24, "sieve", 15, 700, "tb")
    s.text(x1 + 10, Y(math.log2(toffoli_ge2019(bmax))) + 5, "Shor", 15, 700, "ta")
    s.text(x1 + 10, Y(math.log2(toffoli_ge2019(bmax))) + 24, "(quantum)", 14, 400, "ta")
    s.path(f"M{f(X(2048))} {f(Y(vmax))}V{yb}", "lnd")
    s.circle(X(2048), Y(GNFS2048), 6, "ptb")
    s.circle(X(2048), Y(SHOR2048), 6, "pta")
    s.text(X(2048) + 12, Y(GNFS2048) - 12, f"≈ {p2(GNFS2048)} operations", 15, 700, "tb", halo=True)
    s.text(X(2048) + 12, Y(SHOR2048) - 12, f"≈ {p2(SHOR2048)} gates", 15, 700, "ta", halo=True)
    s.text(X(2048) + 8, Y(vmax) + 14, "2048 bits", 14, 700, "tq", halo=True)
    for b in (829, 896):
        s.circle(X(b), Y(log2_gnfs(b)), 5, "ringb")
    s.path(f"M{f(X(862))} {f(Y(GNFS829) + 9)}V{f(Y(62) - 18)}", "ln")
    s.text(X(862) - 60, Y(62), "records: RSA-250 (2020)", 14, 700, "t", halo=True)
    s.text(X(862) - 60, Y(62) + 19, "and RSA-896 (2026)", 14, 700, "t", halo=True)
    return s


def fig_dlog():
    s = Svg("fig-dlog", 640, 352,
            f"A grid of dots for x from 0 to {DORD - 1} across and y from 0 to {DROWS - 1} down, marking where "
            f"5 to the x times 8 to the y is 1 mod 23. The marked dots fall on parallel slanted lines: each row's dot sits "
            f"{DS} places to the left of the row above, wrapping round at {DORD}. That slant is the secret exponent {DS}.")
    x0, y0, dx, dy = 70, 60, 25, 30
    X = lambda x: x0 + x * dx
    Yr = lambda y: y0 + y * dy
    s.rect(X(-0.5), Yr(-0.5), dx * DORD, dy * DROWS, "plate", rx=6)
    for x in (0, 5, 10, 15, DORD - 1):
        s.text(X(x), 32, str(x), 14, 400, "tq", "middle")
    s.text(X(-0.5) - 6, 32, "x", 14, 700, "tq", "end")
    for y in range(DROWS):
        s.text(X(-0.5) - 8, Yr(y) + 5, f"y = {y}", 14, 400, "tq", "end")
    segs = []
    for k in range(3):
        xa, ya = 22 * k + DS * 0.5, -0.5                        # x = 22k - 6y, clipped to the plate
        xb, yb_ = 22 * k - DS * (DROWS - 0.5), DROWS - 0.5
        if xa > DORD - 0.5:
            ya, xa = (22 * k - (DORD - 0.5)) / DS, DORD - 0.5
        if xb < -0.5:
            yb_, xb = (22 * k + 0.5) / DS, -0.5
        segs.append(f"M{f(X(xa))} {f(Yr(ya))}L{f(X(xb))} {f(Yr(yb_))}")
    lines = "".join(segs)
    s.raw(f'<path d="{lines}" class="lane" data-lint="nohead"/>')
    for y in range(DROWS):
        for x in range(DORD):
            if x in HITS[y]:
                s.circle(X(x), Yr(y), 8, "pta")
            else:
                s.circle(X(x), Yr(y), 2.6, "dotq")
    ya = Yr(1) - 16
    s.path(f"M{f(X(10))} {f(ya + 6)}V{f(ya)}H{f(X(16))}V{f(ya + 6)}", "brk")
    s.text(X(13), ya - 6, f"{DS} steps", 14, 700, "ta", "middle", halo=True)
    yl = Yr(DROWS - 1) + 44
    s.text(X(-0.5), yl, "marked: 5ˣ · 8ʸ mod 23 = 1", 15, 700, "t")
    s.text(X(-0.5), yl + 22, f"each row steps {DS} to the left, wrapping at {DORD}", 14, 400, "tq")
    return s


def fig_margin():
    cs, cq = MLKEM768_CORESVP
    s = Svg("fig-margin", 640, 560,
            "A bar chart of work in bits. AES-128: 128 bits classically, 64 with Grover's algorithm. AES-256: 256 and 128. "
            f"RSA-2048: 112 bits classically, about {round(math.log2(GID25_T))} with Shor's algorithm. A 256-bit elliptic curve: "
            f"128 bits classically, about {round(math.log2(BAB26_T))} with Shor's algorithm. ML-KEM-768: {cs} bits classically "
            f"and {cq} with a quantum computer; Shor does not apply. Grover's steps cannot be shared out: a million times "
            "faster needs a trillion machines. Below, two post-quantum candidates designed to be as hard as AES-128 and "
            f"broken on ordinary computers: SIKE, in {BROKEN[0][1]} ({BROKEN[0][2]}), and Rainbow, in {BROKEN[1][1]} "
            f"({BROKEN[1][2]}).")
    x0, wmax = 150, 400
    sc = wmax / 256
    y = 44
    s.rect(x0, 12, 14, 12, "fgy", rx=2); s.text(x0 + 20, 23, "best classical attack", 14, 400, "tq")
    s.rect(x0 + 210, 12, 14, 12, "fs", rx=2); s.text(x0 + 230, 23, "with a quantum computer", 14, 400, "tq")
    rows = MARGIN + [("ML-KEM-768", cs, cq, "no Shor")]
    for name, c, qv, alg in rows:
        s.text(x0 - 14, y + 29, name, 15, 700, "t", "end")
        s.rect(x0, y + 4, c * sc, 18, "fgy", rx=3)
        s.text(x0 + c * sc + 8, y + 19, p2(c), 14, 700, "t")
        s.rect(x0, y + 26, max(qv * sc, 3), 18, "fs", rx=3)
        s.text(x0 + qv * sc + 8, y + 41, f"{p2(qv)}  {alg}", 14, 700, "ta")
        y += 60
    for k, line in enumerate(["and these steps cannot be", "shared out: a million times",
                              "faster needs a trillion machines"]):
        s.text(410, 52 + 18 * k, line, 14, 400, "tq")
    s.path(f"M{x0} 38V{y - 8}", "axis")
    s.text(x0, y + 14, "work in bits: each extra bit doubles the effort", 14, 400, "tq")
    y += 44
    s.path(f"M20 {y - 16}H620", "rule")
    s.text(20, y + 4, "post-quantum candidates broken on ordinary computers", 14, 700, "t")
    y += 14
    for name, how, who in BROKEN:
        s.text(x0 - 14, y + 29, name, 15, 700, "t", "end")
        s.rect(x0, y + 4, 128 * sc, 18, "hollow", rx=3)
        s.text(x0 + 128 * sc + 8, y + 19, "designed to be as hard as AES-128", 14, 400, "tq")
        s.path(f"M{x0 + 2} {y + 30}l11 11M{x0 + 13} {y + 30}l-11 11", "xmark")
        s.text(x0 + 22, y + 41, f"broken: {how}", 14, 700, "t")
        s.text(x0 + 22, y + 59, f"({who})", 14, 400, "t")
        y += 76
    return s


def fig_bugmath():
    s = Svg("fig-bugmath", 600, 286,
            "Two panels. Left, a bug in one program: three programs stand on the same hard problem, one has a flaw, and "
            "the fix is to patch that program. Right, a break in the mathematics: the hard problem underneath cracks, all "
            "three programs fall, and the fix is to replace the algorithm.")

    def panel(px, title, broken_all):
        s.text(px + 136, 26, title, 15, 700, "t", "middle")
        for i in range(3):
            bx = px + 8 + i * 90
            cls = "bxd" if broken_all or i == 1 else "bx"
            s.rect(bx, 56, 80, 92, cls)
            s.text(bx + 40, 112, "program", 13, 400, "tq", "middle")
            s.text(bx + 40, 134, str(i + 1), 15, 700, "t", "middle")
        s.rect(px + 8, 160, 260, 44, "ba")
        s.text(px + 138, 187, "the hard problem", 14, 700, "t", "middle")

    panel(16, "A bug in one program", False)
    panel(316, "A break in the math", True)
    # left: the flaw is in program 2 only
    cx = 16 + 8 + 90 + 40
    s.path(f"M{cx - 10} 66l20 20M{cx + 10} 66l-20 20", "xmark")
    s.text(152, 232, "the others are unaffected", 13, 400, "tq", "middle")
    s.text(152, 256, "fix: patch program 2", 14, 700, "t", "middle")
    # right: a crack through the foundation, every program above it marked
    s.path("M346 160l10 12-8 10 10 12-4 10", "xmark")
    s.path("M556 160l-10 12 8 10-10 12 4 10", "xmark")
    for i in range(3):
        cx = 316 + 8 + i * 90 + 40
        s.path(f"M{cx - 10} 66l20 20M{cx + 10} 66l-20 20", "xmark")
    s.text(452, 232, "every correct program falls", 13, 400, "tq", "middle")
    s.text(452, 256, "fix: replace the algorithm", 14, 700, "t", "middle")
    return s


def lab(s, x, y, letter, lines, cls):
    """A figure label in one color: the letter or word in bold, then its text, wrapped onto the lines given."""
    s.text(x, y, letter + ":", 14, 700, cls)
    s.text(x + text_width(letter + ":", 14, 700) + 3, y, lines[0], 14, 400, cls)
    for k, line in enumerate(lines[1:], 1):
        s.text(x, y + 18 * k, line, 14, 400, cls)


def fig_hndl():
    s = Svg("fig-hndl", 640, 488,
            "Two timelines starting today. Top: moving to post-quantum encryption takes y years, and data sent until then "
            "must stay secret for x more years. A quantum computer or a new attack can break today's encryption after z "
            "years. Because y and x together run past z, the overlap is shaded: data recorded before the move finishes "
            "can still be read while it matters. Bottom: the move is short enough that the secret ends before the break, "
            "and nothing is exposed.")
    x0, x1 = 24, 616
    # state 1: y + x > z
    ye, xe, ze = 216, 520, 404
    s.text(x0, 20, "Moving too slowly: the secret outlasts the break", 15, 700, "t")
    lab(s, x0, 50, "y", ["years to finish moving", "to post-quantum encryption"], "t")
    lab(s, ye + 10, 50, "x", ["years that data sent until then", "must stay secret"], "ta")
    s.rect(ze, 80, xe - ze, 136, "expo", rx=0)
    s.rect(x0, 80, ye - x0, 28, "bgy", rx=4)
    s.rect(ye, 80, xe - ye, 28, "bs", rx=4)
    s.rect(ze, 80, xe - ze, 28, "expob", rx=0)
    lab(s, x0, 140, "z", ["years until a quantum computer or a new attack", "can break today's encryption"], "t")
    s.rect(x0, 168, ze - x0, 28, "bzz", rx=4)
    s.path(f"M{ze} 74V216", "lnd")
    s.arrow([(x0, 216), (x1, 216)], "axis", "fl")
    s.path(f"M{x0} 209V223", "axis")
    s.text(x0, 238, "today", 14, 700, "tq")
    s.text(x1, 238, "time", 14, 400, "tq", "end")
    lab(s, 330, 262, "exposed", ["data recorded before", "the move finishes can still be read", "while it matters"], "tx")
    s.path(f"M{(ze + xe) / 2} 222V246", "ln")
    # state 2: y + x < z
    top = 338
    ye2, xe2, ze2 = 104, 384, 500
    s.path(f"M{x0} {top - 22}H{x1}", "rule")
    s.text(x0, top, "Moving early enough: the secret ends before the break", 15, 700, "t")
    s.rect(x0, top + 12, ye2 - x0, 32, "bgy", rx=4)
    s.rect(ye2, top + 12, xe2 - ye2, 32, "bs", rx=4)
    s.text((x0 + ye2) / 2, top + 33, "y", 15, 700, "t", "middle")
    s.text((ye2 + xe2) / 2, top + 33, "x", 15, 700, "ta", "middle")
    s.rect(x0, top + 52, ze2 - x0, 32, "bzz", rx=4)
    s.text((x0 + ze2) / 2, top + 73, "z", 15, 700, "t", "middle")
    s.path(f"M{xe2} {top + 8}V{top + 100}", "lnd")
    s.arrow([(x0, top + 100), (x1, top + 100)], "axis", "fl")
    s.path(f"M{x0} {top + 93}V{top + 107}", "axis")
    s.text(x0, top + 122, "today", 14, 700, "tq")
    s.text(xe2 + 10, top + 122, "secrecy ends before the break:", 14, 700, "ta")
    s.text(xe2 + 10, top + 140, "nothing exposed", 14, 400, "ta")
    return s




YEAR = 365.25 * 86400                                    # Julian year, seconds
AGE_UNIVERSE_YR = 13.8e9                                 # Planck 2018: 13.787 +/- 0.020 billion years
# Measured on the machine that built this page (Apple M3, OpenSSL 4.1.0, 7 December 2026):
#   openssl speed -seconds 2 ecdhx25519             -> 22,776.8 X25519 key agreements per second
#   TCP connect + full TLS 1.3 handshake (X25519, ECDSA P-256 certificate) over loopback, median of 500 -> 0.74 ms
X25519_PER_S = 22776.8
TLS13_HS_S = 0.74e-3
BLINK_S = (0.1, 0.4)                                     # BioNumbers 100706, duration of a single eye blink
LCP_S = (1.1, 1.4)                                       # DebugBear, CrUX median Largest Contentful Paint, desktop and mobile, 2024
X25519_S = 1 / X25519_PER_S
# Pollard's rho on Curve25519's prime-order subgroup: about sqrt(pi * l / 4) group operations
CURVE_L = 2 ** 252 + 27742317777372353535851937790883648493
RHO_LOG2 = math.log2(math.sqrt(math.pi * CURVE_L / 4))
assert round(RHO_LOG2, 1) == 125.8
RHO_W = 2 ** round(RHO_LOG2, 1)                          # the page's 2^125.8
EARTH_OPS = 1e18                                         # every computer on Earth, operations per second (order of magnitude)
CRACK_S = RHO_W / EARTH_OPS
CRACK_YR = CRACK_S / YEAR
# The same work if speed doubles every T years and the attacker always runs on the newest machines:
# work done by time t is r0*T/ln2*(2^(t/T) - 1); set it equal to W and solve for t.
MOORE_T = 2 * YEAR
MOORE_S = MOORE_T * math.log2(1 + RHO_W * math.log(2) / (EARTH_OPS * MOORE_T))
MOORE_YR = MOORE_S / YEAR
assert abs(EARTH_OPS * MOORE_T / math.log(2) * (2 ** (MOORE_S / MOORE_T) - 1) / RHO_W - 1) < 1e-9
# Why that row is only a thought experiment: IRDS 2022 (More Moore) projects the physical gate length to saturate
# around 12 nm; silicon's lattice constant is 0.5431 nm, so atoms along a row sit a/sqrt(2) = 0.384 nm apart.
GATE_MIN_NM, SI_LATTICE_NM = 12, 0.5431
SI_ATOMS = round(GATE_MIN_NM / (SI_LATTICE_NM / math.sqrt(2)), -1)
assert SI_ATOMS == 30
# Shor run time once a large enough machine exists (sources table): 18 to 23 minutes for a 256-bit curve
# (Babbush et al., March 2026), under a week for RSA-2048 (Gidney, May 2025)
SHOR_S = (18 * 60, 7 * 86400)
assert 40e-6 < X25519_S < 50e-6 and round(CRACK_YR / 1e12, 1) == 2.3 and round(MOORE_YR) == 79
assert CRACK_YR > 100 * AGE_UNIVERSE_YR
FACTS.update({"X25519 key agreement, microseconds (measured)": round(X25519_S * 1e6, 1),
              "log2 Pollard rho on Curve25519": round(RHO_LOG2, 2),
              "crack at 1e18/s, trillion years": round(CRACK_YR / 1e12, 2),
              "crack time / age of the universe": round(CRACK_YR / AGE_UNIVERSE_YR),
              "crack with doubling every 2 years, years": round(MOORE_YR, 1),
              "silicon atoms across a 12 nm gate": SI_ATOMS})


class Both:
    """A figure drawn twice: wide with row labels at the left, narrow with each label above its row."""
    def __init__(self, wide, narrow):
        self.wide, self.narrow = wide, narrow

    def render(self):
        return self.wide.render().replace('class="viz"', 'class="viz gapw"', 1) + \
            self.narrow.render().replace('class="viz"', 'class="viz gapn"', 1)


GAP_TICKS = [(-6, "microsecond"), (-3, "millisecond"), (0, "second"), (math.log10(60), "minute"),
             (math.log10(3600), "hour"), (math.log10(86400), "day"), (math.log10(YEAR), "year"),
             (math.log10(100 * YEAR), "century"), (math.log10(5000 * YEAR), "recorded history"),
             (math.log10(AGE_UNIVERSE_YR * YEAR), "age of the universe")]


GAP_ROWS = [  # kind, icon, label, sub-label, value (seconds or a (low, high) range)
    ("use", "key", "Use the key", "one X25519 key agreement, laptop", X25519_S),
    ("ref", "shake", "A full TLS 1.3 handshake", "measured on the same laptop", TLS13_HS_S),
    ("ref", "eye", "An eye blink", "", BLINK_S),
    ("ref", "page", "A web page appears", "median, Chrome users, 2024", LCP_S),
    ("gap",),
    ("crack", "globe", "Crack it today", "every computer on Earth", CRACK_S),
    ("crackif", "steps", "If Moore's law never slowed", "a thought experiment, not a forecast", MOORE_S),
    ("crack", "atom", "Crack it, quantum computer", "Shor's algorithm, once one exists", SHOR_S),
    ("wait", "glass", "Wait for that machine", "none exists today", None),
    ("math", "sigma", "Crack it with new math", "found by AI or anyone else", None),
]


def gap_value_texts(kind, val, room):
    """Longest-first value labels; the figure takes the first that fits where it goes."""
    if kind == "use":
        return [f"{val * 1e6:.0f} microseconds, every connection", f"{val * 1e6:.0f} microseconds"]
    if kind == "ref":
        if isinstance(val, tuple):
            return [f"{val[0]:g} to {val[1]:g} seconds"]
        return [f"{val * 1e3:.1f} milliseconds"]
    if val == CRACK_S:
        return [f"{CRACK_YR / 1e12:.1f} trillion years: {CRACK_YR / AGE_UNIVERSE_YR:.0f} times the age of the universe",
                f"{CRACK_YR / 1e12:.1f} trillion years, {CRACK_YR / AGE_UNIVERSE_YR:.0f} × the universe's age",
                f"{CRACK_YR / 1e12:.1f} trillion years, {CRACK_YR / AGE_UNIVERSE_YR:.0f} × universe age",
                f"{CRACK_YR / 1e12:.1f} trillion years"]
    if val == MOORE_S:
        return [f"{MOORE_YR:.0f} years, if doubling every 2 years never slowed", f"{MOORE_YR:.0f} years, if it never slowed",
                f"{MOORE_YR:.0f} years if never slowed", f"{MOORE_YR:.0f} years"]
    return ["18 minutes to under a week", "18 min to under a week", "18 min to 7 days"]


GAP_SUB = 0.5
GAP_SCALE = "time (skewed logarithmic)"


def gap_wrap(text, width, size=13):
    lines, cur = [], ""
    for word in text.split(" "):
        nxt = (cur + " " + word).strip()
        if text_width(nxt, size) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur]


def gap_icon(s, kind, cx, cy, tone):
    """A 26-unit line pictogram centred on (cx, cy)."""
    c = {"use": "icoa", "crack": "icob", "crackif": "icob"}.get(tone, "icoq")
    if kind == "key":
        s.circle(cx - 6, cy, 6, c)
        s.path(f"M{f(cx)} {f(cy)}h13M{f(cx + 9)} {f(cy)}v5M{f(cx + 13)} {f(cy)}v4", c)
    elif kind == "shake":
        s.path(f"M{f(cx - 12)} {f(cy - 4)}h22m-5 -4l5 4l-5 4M{f(cx + 12)} {f(cy + 5)}h-22m5 -4l-5 4l5 4", c)
    elif kind == "eye":
        s.path(f"M{f(cx - 13)} {f(cy)}Q{f(cx)} {f(cy - 12)} {f(cx + 13)} {f(cy)}Q{f(cx)} {f(cy + 12)} {f(cx - 13)} {f(cy)}Z", c)
        s.circle(cx, cy, 3.5, c.replace("ico", "icf"))
    elif kind == "page":
        s.rect(cx - 13, cy - 10, 26, 20, c, rx=3)
        s.path(f"M{f(cx - 13)} {f(cy - 4)}h26", c)
        for dx in (-9, -5.5, -2):
            s.circle(cx + dx, cy - 7, 0.9, c.replace("ico", "icf"))
    elif kind == "globe":
        s.circle(cx, cy, 11, c)
        s.raw(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="5" ry="11" class="{c}"/>')
        s.path(f"M{f(cx - 11)} {f(cy)}h22M{f(cx - 9.5)} {f(cy - 5.5)}h19M{f(cx - 9.5)} {f(cy + 5.5)}h19", c)
    elif kind == "steps":
        for i, hgt in enumerate((4, 9, 18)):
            s.rect(cx - 12 + i * 9, cy + 10 - hgt, 6, hgt, c.replace("ico", "icf"), rx=1)
    elif kind == "atom":
        for a in (0, 60, 120):
            s.raw(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="13" ry="4.5" transform="rotate({a} {f(cx)} {f(cy)})" class="{c}"/>')
        s.circle(cx, cy, 2.4, c.replace("ico", "icf"))
    elif kind == "glass":
        s.path(f"M{f(cx - 8)} {f(cy - 11)}h16M{f(cx - 8)} {f(cy + 11)}h16M{f(cx - 6)} {f(cy - 11)}C{f(cx - 6)} {f(cy - 3)} {f(cx + 6)} {f(cy + 3)} "
               f"{f(cx + 6)} {f(cy + 11)}M{f(cx + 6)} {f(cy - 11)}C{f(cx + 6)} {f(cy - 3)} {f(cx - 6)} {f(cy + 3)} {f(cx - 6)} {f(cy + 11)}", c)
    elif kind == "sigma":
        s.path(f"M{f(cx + 9)} {f(cy - 11)}h-18l10 11l-10 11h18", c)


def gap_ticks(s, P, axis_y, W):
    """Tick labels in plain units, each placed in the highest row where it and its leader cross nothing."""
    placed = []   # (row, x0, x1, x)
    first = ["second", "hour", "day", "year", "century", "recorded history", "microsecond", "minute", "millisecond"]
    for lg, name in sorted(GAP_TICKS, key=lambda t: first.index(t[1]) if t[1] in first else len(first)):
        x = P(lg)
        w = text_width(name, 13)
        anc = "start" if x - w / 2 < 2 else "end" if x + w / 2 > W - 2 else "middle"
        x0 = x if anc == "start" else x - w if anc == "end" else x - w / 2
        for row in range(4 if W < 500 else 3):
            ok = all(not (r == row and x0 < b1 + 6 and a0 < x0 + w + 6) and
                     not (r < row and a0 - 3 <= x <= b1 + 3) and
                     not (r > row and x0 - 3 <= xx <= x0 + w + 3)
                     for r, a0, b1, xx in placed)
            if ok:
                break
        else:
            continue   # no row has room (narrow only): the grid line stays, the label is left out
        placed.append((row, x0, x0 + w, x))
        yl = axis_y + 22 + row * 19
        s.path(f"M{f(x)} {axis_y}V{f(yl - 12)}", "tickl")
        s.text(x, yl, name, 13, 400, "tq", anc)
    return max(r for r, *_ in placed) + 1


def fig_gap_one(narrow):
    W = 370 if narrow else 760
    px0, px1 = (12, W - 10) if narrow else (290, W - 10)
    lo, hi = -6, 20.3
    # Logarithmic in seconds from one second up; below one second each tenfold step is drawn GAP_SUB as wide.
    U = lambda lg: lg if lg >= 0 else GAP_SUB * lg
    dec = (px1 - px0) / (U(hi) - U(lo))
    P = lambda lg: px0 + (U(lg) - U(lo)) * dec
    X = lambda sec: P(math.log10(sec))
    bh = 28
    top = 50
    ys, y = [], top
    for r in GAP_ROWS:
        if r[0] == "gap":
            ys.append(y + 4)
            y += 18
            continue
        ys.append(y + (42 if narrow else 20))
        y += (70 if narrow else 50) + ((56 if narrow else 22) if r[0] == "math" else 0)
    axis_y = y + 6
    xu = X(AGE_UNIVERSE_YR * YEAR)
    alt = (f"One logarithmic time axis from a microsecond to trillions of years, one bar per row. Using the key, one X25519 "
           f"key agreement on a laptop, takes {X25519_S * 1e6:.0f} microseconds, less than a full TLS handshake "
           f"({TLS13_HS_S * 1e3:.1f} ms), an eye blink or a web page appearing. Cracking it with the best known method on "
           f"every computer on Earth takes about {CRACK_YR / 1e12:.1f} trillion years, {CRACK_YR / AGE_UNIVERSE_YR:.0f} times "
           f"the age of the universe; about {MOORE_YR:.0f} years in a thought experiment where computers keep doubling in speed every two years forever; 18 "
           f"minutes to under a week on a quantum computer that does not exist yet, with no known date; and an unknown time "
           f"by new mathematics.")
    s = Svg("fig-gap-n" if narrow else "fig-gap", W, 1000, alt)
    # the region longer than the universe has existed, and the reference line
    u_bot = ys[[r[0] for r in GAP_ROWS].index("wait")] - (40 if narrow else 26)
    s.rect(xu, top - 18, px1 - xu, u_bot - top + 18, "beyond", rx=0)
    for lg, _ in GAP_TICKS[:-1]:
        s.path(f"M{f(P(lg))} {top - 18}V{axis_y}", "grid")
    s.path(f"M{f(xu)} {top - 30}V{u_bot}", "uref")
    s.text(xu + 6, top - 34, "age of the universe" + ("" if narrow else ": 13.8 billion years"), 13, 700, "t", "end")
    def ht(x, y, txt, size, weight, cls, anchor="start"):
        """A row text: gridlines pass behind it (haloed on the sheet, or on its own bar)."""
        return s.text(x, y, txt, size, weight, "tb" if cls == "tbin" else cls, anchor, halo=cls not in ("ton", "tbin"),
                      extra=' data-lint="halo"')

    for r, yr in zip(GAP_ROWS, ys):
        kind = r[0]
        if kind == "gap":
            s.path(f"M{px0 if narrow else 4} {yr}H{px1}", "rule")
            continue
        _, icon, label, sub, val = r
        tcls = "ta" if kind == "use" else "tb" if kind in ("crack", "crackif") else "t"
        if narrow:
            gap_icon(s, icon, px0 + 13, yr - 28, kind)
            ht(px0 + 34, yr - 23, label, 14, 700, tcls)
        else:
            gap_icon(s, icon, 18, yr, kind)
            ht(42, yr - (2 if sub else -5), label, 14, 700, tcls)
            if sub:
                ht(42, yr + 14, sub, 13, 400, "tq")
        if kind in ("use", "ref", "crack", "crackif"):
            bar = {"use": "bara", "ref": "barq", "crack": "barb", "crackif": "barh"}[kind]
            lo_s, hi_s = val if isinstance(val, tuple) else (val, val)
            xa, xb = X(lo_s), X(hi_s)
            if xb > xa:
                s.rect(px0, yr - bh / 2, xb - px0, bh, bar + " soft", rx=3)
            s.rect(px0, yr - bh / 2, xa - px0, bh, bar, rx=3)
            texts = gap_value_texts(kind, val, None)
            inside = [t for t in texts if text_width(t, 13, 600) + 20 <= xa - px0]
            right = [t for t in texts if xb + 8 + text_width(t, 13, 600) <= W - 4]
            if kind in ("crack", "crackif") and inside:   # inside the bar, and short of the universe line
                xe = min(xa, xu) - 10
                fit = [t for t in inside if text_width(t, 13, 600) + 10 <= xe - px0]
                ht(xe, yr + 4.5, (fit or inside)[0], 13, 600, "ton" if kind == "crack" else "tbin", "end")
            elif right:
                ht(xb + 8, yr + 4.5, right[0], 13, 600, tcls if kind != "ref" else "tq")
            else:
                ht(xa - 10, yr + 4.5, inside[0], 13, 600, "ton", "end")
        elif kind == "wait":
            s.rect(px0, yr - bh / 2, px1 - px0 - 26, bh, "unk", rx=3)
            ht(px1 - 10, yr + 7, "?", 20, 700, "tq", "middle")
            ht(px0 + 10, yr + 4.5, "when will such a machine exist? no one knows", 13, 600, "tq") \
                if not narrow else ht(px0 + 10, yr + 4.5, "when will it exist? no one knows", 13, 600, "tq")
        else:  # new mathematics: only a question mark, never a value
            cx = px0 + 40
            lines = gap_wrap("unknown: on 5 December two labs reported weaknesses in some deployed cryptography "
                             "without saying which", px1 - 12 - cx)
            hh = 19 * len(lines) + 16
            bt = yr - 6 if narrow else yr - 18
            s.rect(px0, bt, px1 - px0, hh, "unk", rx=6)
            ht(px0 + 20, bt + hh / 2 + 11, "?", 32, 700, "tq", "middle")
            for i, line in enumerate(lines):
                ht(cx, bt + 20 + 19 * i, line, 13, 400, "tq")
    s.path(f"M{px0} {axis_y}H{px1}", "axis")
    xs = P(0)    # the skew changes at one second: a small break on the axis marks it
    s.path(f"M{f(xs - 5)} {axis_y + 5}L{f(xs - 1)} {axis_y - 5}M{f(xs + 1)} {axis_y + 5}L{f(xs + 5)} {axis_y - 5}", "brk1")
    rows = gap_ticks(s, P, axis_y, W)
    scale_y = axis_y + 22 + 19 * rows + 10
    s.text(px0, scale_y, GAP_SCALE, 13, 400, "t")
    s.h = scale_y + 10
    return s


# How the doubling row of figure 1 is worked out: HTML under the figure, so its mathematics is typeset.
GAP_NOTE = (
    rf"<p class='fig-note'>Moore’s-law row, a thought experiment: start at $r_0 = 10^{{18}}$ operations per second, "
    rf"double every $T = 2$ years, and solve for the time to do $W = 2^{{125.8}}$ operations:"
    rf"$$t = T \log_2\!\left(1 + \frac{{W \ln 2}}{{r_0 T}}\right) \approx {MOORE_YR:.0f} \text{{ years}}$$"
    rf"Real chips cannot keep doubling: transistor gates stop shrinking near {GATE_MIN_NM} nm, about {SI_ATOMS:.0f} "
    rf"silicon atoms across.</p>")


def fig_gap():
    """Figure 1: using the key against cracking it, on one logarithmic time axis."""
    return Both(fig_gap_one(False), fig_gap_one(True))


def fig_jobs():
    """Figure 2: two lanes between browser and server; a key-exchange break reaches back, a signature break does not."""
    s = Svg("fig-jobs", 640, 312,
            "A browser and a server joined by two lanes: key exchange with X25519, and the signature on the certificate. "
            "Below, a time axis with three marks: recorded, today and the day the math breaks. From that day an arrow "
            "curves back to the recording: a key-exchange break opens old recordings. A second arrow points only "
            "forward: a signature break forges new certificates from that day on.")
    s.rect(20, 34, 92, 140, "bx", rx=8); s.text(66, 109, "browser", 15, 700, "t", "middle")
    s.rect(528, 34, 92, 140, "bx", rx=8); s.text(574, 109, "server", 15, 700, "t", "middle")
    s.path("M112 72H528", "lsa")
    s.text(320, 60, "1 · key exchange: agree on a secret", 15, 700, "ta", "middle")
    s.text(320, 92, "X25519", 14, 400, "ta", "middle")
    s.path("M112 140H528", "lk")
    s.text(320, 128, "2 · signature: prove who you are", 15, 700, "t", "middle")
    s.text(320, 160, "certificate, ECDSA or RSA", 14, 400, "t", "middle")
    ya = 236
    s.arrow([(20, ya), (626, ya)], "axis", "fl")
    marks = [(92, "recorded"), (300, "today"), (500, "the day the math breaks")]
    for x, lab in marks:
        s.path(f"M{x} {ya - 6}V{ya + 6}", "axis")
        s.text(x, ya + 24, lab, 14, 700, "tq", "middle")
    # tape reel at "recorded"
    s.circle(84, ya - 16, 7, "reel"); s.circle(102, ya - 16, 7, "reel"); s.path(f"M84 {ya - 9}H102", "reelt")
    ex, ey, cx_, cy_ = 116, ya - 20, 300, 132
    L = math.hypot(ex - cx_, ey - cy_)
    ux, uy = (ex - cx_) / L, (ey - cy_) / L
    bx_, by_ = ex - ux * 12, ey - uy * 12
    s.raw(f'<path d="M500 {ya - 8}Q{cx_} {cy_} {f(bx_)} {f(by_)}" class="lsa" data-lint="nohead"/>')
    s.raw(f'<path d="M{ex} {ey}L{f(bx_ - uy * 6)} {f(by_ + ux * 6)}L{f(bx_ + uy * 6)} {f(by_ - ux * 6)}Z" class="fs"/>')
    s.text(300, 196, "opens old recordings", 14, 700, "ta", "middle", halo=True)
    s.circle(500, ya + 44, 4, "fi")
    s.arrow([(504, ya + 44), (622, ya + 44)], "lk", "fi", 10)
    s.text(620, ya + 68, "forges new certificates from this day on", 14, 700, "t", "end")
    return s


def fig_qec():
    """Figure 8: one physical qubit, one logical qubit (Willow's 101), and the 1,399-logical-qubit machine."""
    s = Svg("fig-qec", 640, 368,
            "Three panels. One physical qubit, wrong about once in a thousand operations. One logical qubit: Google's Willow "
            "chip used 101 physical qubits to hold one, and each step up in code size cut the error by 2.14. The machine for "
            "RSA-2048: 1,399 logical qubits, about a million physical qubits in Gidney's 2025 design, beside a speck for "
            "today's largest chips, hundreds to thousands of physical qubits.")
    # A
    s.text(20, 28, "one physical qubit", 15, 700, "t")
    s.circle(78, 140, 13, "ptk")
    s.path("M58 112q5 -7 10 0t10 0t10 0t10 0", "lwob")
    s.text(20, 272, "wrong about once", 14, 400, "tq")
    s.text(20, 290, "in 1,000 operations", 14, 400, "tq")
    # B: 7 x 7 data qubits, 6 x 6 inner checks, 16 boundary checks = 101
    bx0, by0, p = 202, 66, 24
    s.rect(bx0 - 16, by0 - 16, 6 * p + 32, 6 * p + 32, "patch", rx=6)
    for i in range(6):
        for j in range(6):
            s.circle(bx0 + p * i + p / 2, by0 + p * j + p / 2, 3.6, "chk")
    for i in range(0, 6, 2):
        for side in range(4):
            x, y = [(bx0 + p * i + p / 2, by0 - 8), (bx0 + p * (i + 1) + p / 2, by0 + 6 * p + 8),
                    (bx0 - 8, by0 + p * (i + 1) + p / 2), (bx0 + 6 * p + 8, by0 + p * i + p / 2)][side]
            s.circle(x, y, 3.6, "chk")
    for side in range(4):
        x, y = [(bx0 + p * 5.5, by0 - 8), (bx0 + p * 0.5, by0 + 6 * p + 8), (bx0 - 8, by0 + p * 0.5), (bx0 + 6 * p + 8, by0 + p * 5.5)][side]
        s.circle(x, y, 3.6, "chk")
    for i in range(7):
        for j in range(7):
            s.circle(bx0 + p * i, by0 + p * j, 4.6, "ptk")
    s.text(bx0 - 16, 28, "one logical qubit", 15, 700, "ta")
    for k, line in enumerate(["Google Willow, 2024:", "101 qubits hold one logical", "qubit; each step up in size",
                              "cuts the error by 2.14"]):
        s.text(bx0 - 16, 272 + 18 * k, line, 14, 700 if k == 0 else 400, "t")
    # C: 1,399 logical qubits as a dense pattern, 38 x 37 cells (1,406; the last row is partial)
    cx0, cy0, cp = 408, 50, 5.4
    cols, full = 38, 1399 // 38
    s.raw(f'<defs><pattern id="lq" width="{cp}" height="{cp}" patternUnits="userSpaceOnUse">'
          f'<rect x="0.5" y="0.5" width="{f(cp - 1.4)}" height="{f(cp - 1.4)}" class="lqs"/></pattern></defs>')
    s.raw(f'<rect x="{cx0}" y="{cy0}" width="{f(cols * cp)}" height="{f(full * cp)}" fill="url(#lq)"/>')
    s.raw(f'<rect x="{cx0}" y="{f(cy0 + full * cp)}" width="{f((1399 - cols * full) * cp)}" height="{f(cp)}" fill="url(#lq)"/>')
    s.text(cx0, 28, "the machine for RSA-2048", 15, 700, "t")
    for k, line in enumerate(["1,399 logical qubits ≈", "just under 1,000,000 physical", "qubits (Gidney, 2025)"]):
        s.text(cx0, 272 + 18 * k, line, 14, 700 if k == 0 else 400, "t")
    s.rect(cx0, 334, 3, 3, "spk", rx=0)
    s.text(cx0 + 12, 340, "largest chips today: hundreds to", 13, 400, "tq")
    s.text(cx0 + 12, 356 - 1, "thousands of physical qubits", 13, 400, "tq")
    return s


def fig_gates():
    """Figure 9: gates that must all succeed, log scale: 21, IBM's logical computation, RSA-2048."""
    s = Svg("fig-gates", 640, 320,
            "A logarithmic axis of gates that must all succeed, from 1 to 10 billion. At the far left, factoring 21 in 2012: "
            "a handful of gates, in a circuit shortened using the answer, also matched by an abacus and a dog. In the "
            "middle, the largest error-detected logical computation, IBM and the University of Chicago in July 2026: 468 T "
            "gates on 70 logical qubits. At the far right, RSA-2048 in Gidney's 2025 design: 6.5 billion Toffoli gates on "
            "1,399 logical qubits. A dashed bracket over the gap is what error correction has to cover.")
    x0, x1, ya = 40, 600, 172
    X = lambda lg: x0 + lg * (x1 - x0) / 10
    s.path(f"M{x0} {ya}H{x1 + 14}", "axis")
    for lg, lab in [(0, "1"), (2, "100"), (4, "10⁴"), (6, "10⁶"), (8, "10⁸"), (10, "10¹⁰")]:
        s.path(f"M{f(X(lg))} {ya - 5}V{ya + 5}", "axis")
        s.text(X(lg), ya + 24, lab, 14, 400, "tq", "middle")
    s.text(x1 + 14, 304, "gates that must all succeed (log scale)", 14, 700, "tq", "end")
    a, b, c = X(1.0), X(math.log10(468)), X(math.log10(6.5e9))
    s.circle(a, ya, 6, "ptk"); s.circle(b, ya, 6, "pta"); s.circle(c, ya, 7, "ptb")
    s.path(f"M{f(a)} {ya - 8}V100", "ln")
    for k, line in enumerate(["factoring 21 (2012)", "a handful of gates, circuit", "shortened using the answer",
                              "also achieved by: abacus, dog", "(Gutmann and Neuhaus, 2025)"]):
        s.text(20, 18 + 18 * k, line, 14, 700 if k == 0 else 400, "t")
    s.path(f"M{f(c)} {ya - 9}V82", "ln")
    for k, line in enumerate(["RSA-2048 (Gidney, 2025)", "6.5 billion Toffoli gates", "on 1,399 logical qubits"]):
        s.text(620, 18 + 18 * k, line, 14, 700 if k == 0 else 400, "tb", "end")
    s.path(f"M{f(b + 10)} 140V132H{f(c - 10)}V140", "brkd")
    s.text((b + c) / 2, 122, "what error correction has to cover", 14, 700, "tq", "middle", halo=True)
    s.path(f"M{f(b)} {ya + 8}V{ya + 34}", "ln")
    for k, line in enumerate(["largest error-detected logical computation", "(IBM and U. Chicago, July 2026):",
                              "468 T gates on 70 logical qubits"]):
        s.text(b - 40, ya + 52 + 18 * k, line, 14, 700 if k == 0 else 400, "ta" if k == 0 else "tq")
    return s


def fig_bits():
    """Figure 11: a vertical ruler of security in bits, with one dashed mark for the rumor."""
    s = Svg("fig-bits", 640, 380,
            "A vertical ruler of security in bits from 0 to 130. Solid marks: 128 bits for 256-bit curves as sold and "
            "AES-128; 112 for RSA-2048; 80 for RSA-1024, never broken in public and no longer allowed; 63 for the SHA-1 "
            "collision computed in 2017. A dashed mark at 85 is the rumored, unconfirmed cost of the undisclosed curve "
            "attack. Between 128 and 85 is the margin that may be gone; between 85 and 63 the margin that would be left.")
    rx, yb, yt = 250, 350, 30
    Y = lambda b: yb - b * (yb - yt) / 130
    s.path(f"M{rx} {yb}V{yt}", "ruler")
    for b in range(0, 131, 10):
        s.path(f"M{rx - (8 if b % 50 == 0 else 5)} {f(Y(b))}H{rx}", "axis")
        if b % 20 == 0:
            s.text(rx - 14, Y(b) + 5, str(b), 14, 400, "tq", "end")
    s.text(rx - 14, yt - 8 + 2, "bits", 14, 700, "tq", "end")
    marks = [(128, 48, ["256-bit curves as sold; AES-128"], False), (112, 88, ["RSA-2048"], False),
             (85, 132, ["rumored cost of the undisclosed", "curve attack (unconfirmed)"], True),
             (80, 180, ["RSA-1024: never broken in public,", "no longer allowed"], False),
             (63, 228, ["SHA-1 collision, computed in 2017;", "warned of in 2005"], False)]
    for b, ly, lab, dashed in marks:
        y = Y(b)
        s.circle(rx, y, 6, "hollow" if dashed else "ptb")
        s.path(f"M{rx + 8} {f(y)}L{rx + 22} {f(y)}L{rx + 34} {ly - 5}H{rx + 40}", "lnd" if dashed else "ln")
        lead = f"{b} ·"
        w = s.text(rx + 46, ly, lead, 14, 700, "tq" if dashed else "t")
        for k, line in enumerate(lab):
            s.text(rx + 52 + w, ly + 18 * k, line, 14, 700 if k == 0 and not dashed else 400, "tq" if dashed else "t")
    bx = rx - 64
    s.path(f"M{bx + 6} {f(Y(128))}H{bx}V{f(Y(85))}H{bx + 6}", "brk")
    s.text(bx - 8, Y(106.5) - 4, "margin that", 14, 700, "ta", "end")
    s.text(bx - 8, Y(106.5) + 14, "may be gone", 14, 700, "ta", "end")
    s.path(f"M{bx + 6} {f(Y(84))}H{bx}V{f(Y(63))}H{bx + 6}", "brkq")
    s.text(bx - 8, Y(73.5) - 4, "margin that", 14, 400, "tq", "end")
    s.text(bx - 8, Y(73.5) + 14, "would be left", 14, 400, "tq", "end")
    s.text(rx + 46, 300, "each bit doubles the attacker's work", 14, 400, "tq")
    return s


# Figure 12: one lattice, two descriptions. The secret key is a short, nearly square basis; the public key is a
# unimodular change of it (det 1), so both describe exactly the same dots. The published point is the hidden point
# plus small noise. Rounding to the nearest corner of the cell the published point falls in finds the hidden point
# with the short basis and a wrong dot with the long one; the asserts below check both.
LG1, LG2 = (44, 5), (-5, 44)                          # secret key: short, nearly square directions (px, y up)
LUM = ((2, 1), (3, 2))
assert LUM[0][0] * LUM[1][1] - LUM[0][1] * LUM[1][0] == 1
LB1 = (LUM[0][0] * LG1[0] + LUM[0][1] * LG2[0], LUM[0][0] * LG1[1] + LUM[0][1] * LG2[1])
LB2 = (LUM[1][0] * LG1[0] + LUM[1][1] * LG2[0], LUM[1][0] * LG1[1] + LUM[1][1] * LG2[1])
LNOISE = (-4, -20)                                    # published point - hidden point (px, y up)


def lat_coords(t, u, v):
    """Coordinates of t in the basis (u, v)."""
    det = u[0] * v[1] - u[1] * v[0]
    return (t[0] * v[1] - t[1] * v[0]) / det, (u[0] * t[1] - u[1] * t[0]) / det


def fig_basis():
    s = Svg("fig-basis", 640, 404,
            "Two panels showing the same dots and, in the same place in both, a hidden dot circled and a published point "
            "marked x just beside it. Left, the secret key: two short, square directions tile the plane in small square "
            "cells; the x sits in one, and rounding to that cell's nearest corner lands on the hidden dot. Right, the public "
            "key: two long, slanted directions for the same dots tile the plane in long thin slanted cells; the x sits in "
            "one whose nearest corner is a different dot, so rounding lands on the wrong point.")
    pw, ph, top = 290, 236, 58
    panels = [(20, "the secret key: short, square directions", LG1, LG2, "the hidden point", True),
              (330, "the public key: long, slanted directions", LB1, LB2, "the wrong point", False)]
    for px, title, u, v, result, good in panels:
        hx, hy = px + 160, top + 104                  # hidden dot, same place in both panels
        tx, ty = hx + LNOISE[0], hy - LNOISE[1]       # published point
        S = lambda dx, dy: (hx + dx, hy - dy)         # lattice offset (px, y up) -> screen
        P = lambda a, b, p=u, q=v: S(a * p[0] + b * q[0], a * p[1] + b * q[1])
        clip = f"cl{px}"
        s.raw(f'<clipPath id="{clip}"><rect x="{px}" y="{top}" width="{pw}" height="{ph}" rx="6"/></clipPath>')
        s.rect(px, top, pw, ph, "plate", rx=6)
        s.text(px, top - 30, title.split(": ")[0] + ":", 15, 700, "ta" if good else "tb")
        s.text(px, top - 11, title.split(": ")[1] + ("" if good else " for the same dots"), 14, 400, "t")
        # the tiling: a patch of cells around the published point, each the parallelogram the two directions span
        a, b = lat_coords(LNOISE, u, v)
        ca, cb = math.floor(a), math.floor(b)
        d, dz = "", ""                                # every other cell shaded, so each cell reads as a shape
        for i in range(ca - 16, ca + 17):
            for j in range(cb - 16, cb + 17):
                q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                if min(abs(x - hx) for x, _ in q) > pw or min(abs(y - hy) for _, y in q) > ph:
                    continue
                seg = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in q) + "Z"
                if (i + j) % 2:
                    dz += seg
                else:
                    d += seg
        s.raw(f'<path d="{dz}" class="tilez" clip-path="url(#{clip})"/>')
        s.raw(f'<path d="{d}" class="tile" clip-path="url(#{clip})"/>')
        cell = [P(ca, cb), P(ca + 1, cb), P(ca + 1, cb + 1), P(ca, cb + 1)]
        s.raw(f'<path d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in cell) +
              f'Z" class="{"cellg" if good else "cellb"}" clip-path="url(#{clip})"/>')
        # the dots: the same lattice in both panels, drawn from the secret basis
        for i in range(-8, 9):
            for j in range(-8, 9):
                x, y = S(i * LG1[0] + j * LG2[0], i * LG1[1] + j * LG2[1])
                if px + 8 <= x <= px + pw - 8 and top + 8 <= y <= top + ph - 8:
                    s.circle(x, y, 3.2, "dotl")
        # the two directions, drawn from a nearby dot
        bx, by = S(-3 * LG1[0] - 2 * LG2[0] if good else -3 * LG1[0] - 1 * LG2[0],
                   -3 * LG1[1] - 2 * LG2[1] if good else -3 * LG1[1] - 1 * LG2[1])
        for w in (u, v):
            s.arrow([(bx, by), (bx + w[0], by - w[1])], "lsa" if good else "lna", "fs" if good else "fa", 10)
        s.circle(bx, by, 4, "fs" if good else "fa")
        # rounding: the corner of the cell nearest the published point, which Babai rounding also picks
        corners = [(ca, cb), (ca + 1, cb), (ca, cb + 1), (ca + 1, cb + 1)]
        near = min(corners, key=lambda c: math.hypot(P(*c)[0] - tx, P(*c)[1] - ty))
        assert near == (round(a), round(b)), (title, near)
        gx, gy = P(*near)
        assert px + 10 <= gx <= px + pw - 10 and top + 10 <= gy <= top + ph - 10, (title, gx, gy)
        if good:
            assert near == (0, 0)
        else:
            assert (0, 0) not in corners and math.hypot(gx - hx, gy - hy) > 55
        s.circle(hx, hy, 9, "ringa" if good else "ringq")
        if not good:
            s.circle(gx, gy, 9, "ringb")
        L = math.hypot(gx - tx, gy - ty)
        ux, uy = (gx - tx) / L, (gy - ty) / L
        s.arrow([(tx + ux * 7, ty + uy * 7), (gx - ux * 11, gy - uy * 11)], "lsa" if good else "lna", "fs" if good else "fa", 8)
        s.path(f"M{f(tx - 4.5)} {f(ty - 4.5)}l9 9M{f(tx + 4.5)} {f(ty - 4.5)}l-9 9", "xmarki")
        mx, my = (hx + 22, hy - 20) if good else (gx - 24, gy + 18)   # a check or cross badge by the point rounded to
        s.circle(mx, my, 10, "fs" if good else "fa")
        if good:
            s.path(f"M{f(mx - 5)} {f(my)}l3.5 3.8l6.5 -7.6", "badgemk")
        else:
            s.path(f"M{f(mx - 4)} {f(my - 4)}l8 8M{f(mx + 4)} {f(my - 4)}l-8 8", "badgemk")
        s.text(px, top + ph + 24, "round to the nearest corner:", 14, 400, "tq")
        s.text(px, top + ph + 42, result, 14, 700, "ta" if good else "tb")
    ly = top + ph + 74
    s.path(f"M24 {ly - 9}l9 9M33 {ly - 9}l-9 9", "xmarki")
    s.text(42, ly, "published point = hidden point + small noise", 14, 400, "tq")
    s.circle(352, ly - 4.5, 8, "ringq")
    s.text(368, ly, "hidden point", 14, 400, "tq")
    return s


def padlock(s, x, y, shut=True, cls="lkb", w=30):
    """A padlock: body w x 0.8w at (x, y) top-left, shackle above; open shackle lifts and swings."""
    h = w * 0.78
    r = w * 0.3
    if shut:
        s.path(f"M{f(x + w / 2 - r)} {f(y)}V{f(y - r * 0.6)}a{f(r)} {f(r)} 0 0 1 {f(2 * r)} 0V{f(y)}", "shk")
    else:
        s.path(f"M{f(x + w / 2 - r)} {f(y - r * 0.9)}V{f(y - r * 1.5)}a{f(r)} {f(r)} 0 0 1 {f(2 * r)} 0V{f(y - r * 0.6)}", "shk")
    s.rect(x, y, w, h, cls, rx=4)


def fig_hybrid():
    s = Svg("fig-hybrid", 640, 348,
            "A strongbox holding the session key, closed by two padlocks in series: X25519, an elliptic curve, and ML-KEM-768, "
            "a lattice. Beneath, three outcomes: if the curve is broken the second lock still holds; if the lattice is broken "
            "the first still holds; only if both are broken is the box open. A certificate nameplate, the signature, sits "
            "outside and is not covered.")
    s.rect(20, 56, 190, 120, "box", rx=10)
    s.path("M20 84H210", "boxl")
    s.text(115, 136, "session key", 16, 700, "t", "middle")
    s.path("M210 104H262", "hasp"); s.path("M262 92V116", "hasp")
    padlock(s, 230, 128, True, "lka", 30)
    padlock(s, 268, 128, True, "lkb", 30)
    s.path("M245 128V116M283 128V104", "hasp")
    s.text(318, 70, "1 · X25519: elliptic curve, 32 bytes,", 14, 700, "ta")
    s.text(318, 88, "decades of attacks survived", 14, 400, "ta")
    s.text(318, 128, "2 · ML-KEM-768: lattice, 1,088 bytes,", 14, 700, "tb")
    s.text(318, 146, "standardized 2024", 14, 400, "tb")
    s.path("M298 66H312M298 124H312", "ln")
    cases = [(20, "curve broken", False, True, "box stays shut"), (178, "lattice broken", True, False, "box stays shut"),
             (336, "both broken", False, False, "box open")]
    for x, lab, a_shut, b_shut, res in cases:
        s.text(x, 230, lab, 14, 700, "t")
        padlock(s, x, 258, a_shut, "lka", 24)
        padlock(s, x + 34, 258, b_shut, "lkb", 24)
        ok = a_shut or b_shut
        if ok:
            s.path(f"M{x + 72} 270l6 6l12 -13", "tick")
        else:
            s.path(f"M{x + 72} 264l12 12M{x + 84} 264l-12 12", "xmark")
        s.text(x, 314, res, 14, 700 if not ok else 400, "t" if not ok else "tq")
    s.rect(458, 214, 170, 64, "plateq", rx=6)
    s.text(543, 240, "certificate: signature,", 13, 700, "t", "middle")
    s.text(543, 258, "still ECDSA or RSA", 13, 400, "t", "middle")
    s.text(543, 300, "not covered", 14, 700, "tq", "middle")
    return s


def fig_shrink():
    s = Svg("fig-shrink", 640, 360,
            "A chart of physical qubits needed to break RSA-2048, log scale, by year. A falling staircase through about a "
            "billion in 2012 (Fowler et al.), 20 million in 2019 (Gidney and Ekerå) and under a million in 2025 (Gidney). "
            "At 2026 a hollow point marks a design for hardware not yet built: 22,593 cat qubits (Alice & Bob). Below it a "
            "gray bar marks the largest machines built: about 100 qubits in an error-corrected patch, and 6,100 atoms "
            "trapped. Beside the design: when a machine this size will exist: unknown.")
    x0, x1, yb, yt = 96, 414, 300, 34
    X = lambda yr: x0 + (yr - 2012) * (x1 - x0) / 14
    Y = lambda lg: yb - (lg - 1) * (yb - yt) / 8
    for lg in range(1, 10):
        s.path(f"M{x0} {f(Y(lg))}H{x1 + 12}", "grid")
    for lg, lab in [(1, "10"), (3, "1,000"), (5, "100,000"), (7, "10 million"), (9, "1 billion")]:
        s.text(x0 - 10, Y(lg) + 5, lab, 14, 400, "tq", "end")
    for yr in (2012, 2016, 2020, 2024, 2026):
        s.text(X(yr), yb + 24, str(yr), 14, 400, "tq", "middle")
    s.text(20, 16, "physical qubits needed for RSA-2048", 14, 700, "tq")
    pts = [(2012, 9.0), (2019, math.log10(2e7)), (2025, 6.0)]
    d = f"M{f(X(pts[0][0]))} {f(Y(pts[0][1]))}"
    for (ya_, la), (yb_, lb) in zip(pts, pts[1:]):
        d += f"H{f(X(yb_))}V{f(Y(lb))}"
    s.raw(f'<path d="{d}" class="stair" data-lint="nohead"/>')
    for yr, lg in pts:
        s.circle(X(yr), Y(lg), 6, "ptk")
    s.text(X(2012) + 10, Y(9) + 24, "2012 · about 1 billion", 14, 700, "t")
    s.text(X(2012) + 10, Y(9) + 42, "(Fowler et al.)", 14, 400, "t", halo=True)
    s.text(X(2019) + 10, Y(math.log10(2e7)) - 26, "2019 · 20 million", 14, 700, "t", halo=True)
    s.text(X(2019) + 10, Y(math.log10(2e7)) - 8, "(Gidney and Ekerå)", 14, 400, "t", halo=True)
    s.text(X(2025) - 12, Y(6) + 5, "2025 · under 1 million", 14, 700, "t", "end", halo=True)
    s.text(X(2025) - 12, Y(6) + 23, "(Gidney)", 14, 400, "t", "end", halo=True)
    # 2026: one design for hardware not yet built, and the largest machines built, each labeled beside its mark
    xd, yd = X(2026), Y(math.log10(22593))
    s.circle(xd, yd, 6, "hollowa")
    lx = xd + 16
    for k, (line, cls, w) in enumerate([("design, not built:", "ta", 700), ("22,593 cat qubits", "ta", 400),
                                        ("for RSA-2048", "ta", 400), ("(Alice & Bob, 2026)", "ta", 400)]):
        s.text(lx, yd + 5 - 18 * (3 - k), line, 14, w, cls)
    ytop = Y(math.log10(6100))
    s.rect(xd - 7, ytop, 14, Y(2) - ytop, "band", rx=3)
    for k, (line, w) in enumerate([("largest machines built:", 700), ("about 100 qubits in one", 400),
                                   ("error-corrected patch", 400), ("(Google, 2024); 6,100 atoms", 400),
                                   ("trapped (Caltech, 2025)", 400)]):
        s.text(lx, ytop + 16 + 18 * k, line, 14, w, "t")
    s.path(f"M{f(xd - 14)} {f(yd)}H{f(xd - 30)}", "brkd")
    s.text(xd - 38, yd + 5, "when a machine this size will exist: unknown", 14, 400, "ta", "end", halo=True)
    return s


# ---- the article ----------------------------------------------------------------------------------------
# article.md is the page's text. This renderer reads the small subset it uses: headings, paragraphs, **bold**,
# *italic*, `code`, [links](url), $inline$ and $$display$$ LaTeX (typeset by crypto-kit/texmath.py), tables, lists, indented equations, [KEY] passages, [PULL QUOTE] and
# [QUOTE] blocks, [[sidenotes]], and fenced [FIGURE n] specifications, which it replaces with the figure drawn here.
import re  # noqa: E402

SECTION_IDS = {1: "jobs", 2: "problems", 3: "shor", 4: "grover", 5: "qec", 6: "small", 7: "week", 8: "weakened",
               9: "hybrid", 10: "estimates", 11: "hndl", 12: "goat", 13: "known"}
# wide screens: each pair of passages sits side by side, matched by how the first and second begin
PAIRS = (("<p class=\"prose\">The first job is <strong>key exchange</strong>", "<p class=\"prose\">The second job is <strong>signatures</strong>"),
         ("<p class=\"prose\"><strong>Factoring.</strong>", "<p class=\"prose\"><strong>The discrete logarithm.</strong>"))
WEIGH = '<ul class="prose"><li><strong>Shown in public:</strong>'   # the claims sorted by weight: a grid of short blocks
# Quotes that state a fact the argument needs stay in pictures mode; every other quote is prose and hides with it.
PICTURE_QUOTES = {"galactic", "have always existed"}
PSEUDO_KEYWORDS = {"input", "output", "repeat", "until", "for", "each", "if", "else", "then", "return", "while", "and", "or",
                   "not", "send", "keep"}
FIELDS = ("What is drawn:", "The one finding:", "Labels:", "Caption:", "Note for the builder:", "Rule for the builder:",
          "Do not draw:", "Keep the current", "Title on the figure:", "Footnote for the caption:", "Sources for the caption:")


# One cut-paper collage per timeline event, in order: the file and what it shows and means for the event.
TIMELINE_ART = [
    ("timeline/01.jpg", "Collage: a laptop memory stick with one chip circled in white pencil and a crack drawn through it, "
                        "stamped PATCHED: a single bug in one program, OpenSSL, now fixed; the mathematics is untouched."),
    ("timeline/02.jpg", "Collage: a hawk in flight stamped WITHDRAWN beside a brass padlock with a pencilled crack, labelled "
                        "AES, weakened: the HAWK scheme was withdrawn, and only a weakened AES fell; full AES is unaffected."),
    ("timeline/03.jpg", "Collage: GPU boards with a kitchen colander pasted over them and a typed strip reading RSA-896 = p x q: "
                        "a 896-bit RSA number factored by the classical sieve on GPUs; engineering, not new mathematics."),
    ("timeline/04.jpg", "Collage: a beige late-1990s desktop computer, a seed packet with spilled seeds and a typed slip reading "
                        "seed <- timestamp, 1997-98: the NIST curves' seeds came from 1990s timestamps; no weakness follows."),
    ("timeline/05.jpg", "Collage: a deep stack of paper and a stopwatch under the words Exponential Time Hypothesis, refuted? "
                        "(preprint): a claim to beat brute force, but only on inputs too large to write down."),
    ("timeline/06.jpg", "Collage: a rusty padlock on a barn door with two spots circled, labelled RSA-1024 (legacy), beside a "
                        "clean modern padlock labelled RSA-2048: unaffected: two weaknesses, in legacy key sizes only."),
    ("timeline/07.jpg", "Collage: a Google Sycamore quantum chip, and blue scissors cutting a typed strip reading RSA-2048 "
                        "circuit: 1,000,000,000 gates: preprints shrink the quantum circuit for RSA-2048, on paper only."),
    ("timeline/08.jpg", "Collage: a nineteenth-century portrait of Bernhard Riemann beside a laptop whose screen carries a typed "
                        "slip, zeta(s) = 0 => Re(s) = 1/2, proof checked by machine (announced)."),
    ("timeline/09.jpg", "Collage: a tall hourglass towering over a small cut-out photograph of a spiral galaxy, labelled cost: "
                        "above 2^1000 operations and ML-KEM lattices: a proven attack at a cost too vast to matter."),
    ("timeline/10.jpg", "Collage: the US Capitol above a typed memo reading AI firms disclosed weaknesses in some cryptography "
                        "in use. No immediate, widespread threat, with the findings and the algorithms blacked out."),
    ("timeline/11.jpg", "Collage: a university building in Bochum beside a pencilled rho-shaped path, Pollard's rho, with a "
                        "dotted shortcut across it: faster asymptotically, with no effect at real key sizes."),
    ("timeline/12.jpg", "Collage: an old engraved certificate stamped NOT TRUSTED AFTER 15 MARCH 2027, labelled P-256 "
                        "certificate-authority keys: browsers will stop trusting these keys; no attack is described."),
    ("timeline/13.jpg", "Collage: an old postal envelope stamped WITHHELD, labelled Anthropic and OpenAI and which algorithms?: "
                        "the labs said models found weaknesses in the math but did not say which algorithms."),
]
# On wide screens the panel beside the timeline shows the collage of the event crossing the middle of the window.
TIMELINE_JS = ("(()=>{const li=[...document.querySelectorAll('ol.tl>li[data-v]')],im=[...document.querySelectorAll('.tlp-f img')];"
               "if(!li.length||!im.length||!('IntersectionObserver' in window))return;"
               "const show=i=>im.forEach((m,k)=>m.classList.toggle('on',k===i));"
               "const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)show(+e.target.dataset.v)}),"
               "{rootMargin:'-45% 0px -50% 0px'});li.forEach(l=>io.observe(l));})();")


class Article:
    def __init__(self, figs):
        self.figs, self.sn, self.pending, self.maths = figs, 0, [], []

    def keep_math(self, m):
        """Set a $...$ formula aside so the Markdown rules below never touch its LaTeX; render() puts it back."""
        self.maths.append(esc(m.group(0)))
        return f"\x00{len(self.maths) - 1}\x00"

    def inline(self, t):
        t = re.sub(r"\$\$.+?\$\$|\$[^$]+?\$", self.keep_math, t)
        t = esc(t).replace("&#x27;", "'")
        t = re.sub(r"&quot;(.+?)&quot;", "\u201c\\1\u201d", t)            # typographic quotes and apostrophes
        t = re.sub(r"(?<=[\w)])'(?=[\w\s,.;:)]|$)", "\u2019", t)
        t = re.sub(r"\[\[\* (.+?)\]\]", lambda m: self.note_mark(m.group(1)), t)
        t = re.sub(r"\[\[(.+?)\]\]", lambda m: self.sidenote(m.group(1)), t)
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)\*(?!\w)", r"<em>\1</em>", t)
        return t

    def note_mark(self, text):
        """An asterisk note: a plain mark in the sentence; the note itself sits beside the paragraph or under it."""
        self.pending.append(text)
        return '<span class="ast" aria-hidden="true">*</span>'

    def sidenote(self, raw):
        self.sn += 1
        n = self.sn
        body = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", raw)
        return (f'<label class="sn-ref" for="sn{n}" aria-label="note {n}">{n}</label>'
                f'<input type="checkbox" class="sn-tg" id="sn{n}"><span class="sn"><span class="sn-n">{n}</span> {body}</span>')

    def table(self, rows):
        cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
        head, body = cells[0], cells[2:]
        if head[:2] == ["Date (2026)", "Headline"]:
            return self.timeline(body)
        cls = " dated" if head[0].startswith("Date") else ""
        th = "".join(f"<th>{self.inline(c)}</th>" for c in head)
        tb = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>" for r in body)
        return f'<div class="tw{cls}"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'

    def timeline(self, rows):
        """The dated record as a timeline: date, one plain headline, a short line, a status tag; the full text folds away.
        Each event has a small cut-paper collage (timeline/NN.jpg, built by timeline/collage.py): inline above the
        event on narrow screens, and on wide screens in a panel that stays beside the list and shows the event in view."""
        def tag(status):
            word = status.split(";")[0].split(",")[0].strip()
            kind = ("demo" if word.startswith(("Shown", "Proven")) else "claim" if word.startswith(("Claimed", "Stated"))
                    else "pol" if word.startswith("Policy") else "ctx")
            rest = status[len(word):].lstrip(",; ").strip()
            return f'<span class="tag t-{kind}">{self.inline(word)}</span>' + (f' <span class="st">{self.inline(rest)}</span>' if rest else "")
        if len(rows) != len(TIMELINE_ART):
            raise SystemExit(f"timeline has {len(rows)} events but timeline/ has {len(TIMELINE_ART)} collages")

        def img(i, cls=""):
            src, alt = TIMELINE_ART[i]
            return (f'<img{cls} src="{src}" width="600" height="450" loading="lazy" decoding="async" alt="{esc(alt)}">')
        items = "".join(
            f'<li data-v="{i}"><p class="d">{self.inline(d)}</p><div class="e"><figure class="tlv">{img(i)}</figure>'
            f'<h4>{self.inline(h)}</h4><p>{self.inline(sh)}</p>'
            f'<p class="tg">{tag(st)}</p><details><summary>Full statement</summary><p>{self.inline(full)}</p></details></div></li>'
            for i, (d, h, sh, full, st) in enumerate(rows))
        panel = "".join(img(i, ' class="on"' if i == 0 else "") for i in range(len(rows)))
        credit = ('<p class="tlc"><small>The collages are cut from openly licensed photographs and shared under CC BY-SA 4.0; '
                  '<a href="#image-credits">image credits</a>.</small></p>')
        return (f'<div class="tlx"><ol class="tl">{items}</ol><div class="tlp"><div class="tlp-f">{panel}</div></div></div>'
                f'{credit}<script>{TIMELINE_JS}</script>')

    def quote(self, lines):
        text = " ".join(l.lstrip(">").strip() for l in lines)
        kind = "pq" if text.startswith("[PULL QUOTE]") else "pq dc" if text.startswith("[DEEP CUT]") else "iq"
        text = re.sub(r"^\[(PULL QUOTE|QUOTE|DEEP CUT)\]\s*", "", text)
        words, attr = text.split(" — ", 1)
        url = re.search(r"(https://\S+)$", attr).group(1)
        attr = attr[: -len(url)].rstrip(" .")
        a = self.inline(attr)
        if "<em>" in a:
            a = re.sub(r"<em>(.+?)</em>", rf'<a href="{url}"><em>\1</em></a>', a, count=1)
        else:
            a += f' (<a href="{url}">source</a>)'
        q = self.inline(words.strip().strip('"'))
        if kind == "pq dc":
            kick = '<p class="dc-k">From the record</p>'
            return (f'<figure class="pq dc prose">{kick}<blockquote><p>{q}</p></blockquote>'
                    f'<figcaption>{a}</figcaption></figure>')
        cls = "" if any(k in words for k in PICTURE_QUOTES) else " prose"
        return (f'<figure class="{kind}{cls}"><blockquote><p>{q}</p></blockquote>'
                f'<figcaption>{a}</figcaption></figure>')

    def figure(self, lines):
        head = re.match(r"\[(?:KEEP )?FIGURE (\d+)\]\s*(.+)", lines[0].strip())
        n, title = int(head.group(1)), head.group(2)
        fields, cur = {}, None
        for l in lines[1:]:
            s = l.strip()
            hit = next((k for k in FIELDS if s.startswith(k)), None)
            if hit:
                cur = hit
                fields[cur] = s[len(hit):].strip()
            elif cur:
                fields[cur] += " " + s
        cap = fields.get("Caption:") or fields.get("The one finding:", "")
        cap = cap.strip().strip('"').strip()
        cap = cap[0].upper() + cap[1:]
        if not cap.endswith("."):
            cap += "."
        if "Footnote for the caption:" in fields:
            note = fields["Footnote for the caption:"].strip()
            cap += " " + note[0].upper() + note[1:]
        src = fields.get("Sources for the caption:", "").strip()
        cap = self.inline(cap) + (f'<span class="cap-src">{self.inline(src)}</span>' if src else "")
        return efig(self.figs[n], self.inline(title), cap, note=GAP_NOTE if n == 1 else "")

    def pseudocode(self, caption, lines):
        """A pseudocode block: monospace, keywords and function names in the accent, comments quiet, one-line caption."""
        def line(raw):
            code, hash_, comment = raw.partition("#")
            code = re.sub(r"^(\s*)([a-z][\w-]*)(?=\(.*\):\s*$)", lambda m: f"{m.group(1)}\x01f{m.group(2)}\x02", code)    # name(args): opens a definition
            code = re.sub(r"\b([a-z]+)\b", lambda m: f"\x01k{m.group(1)}\x02" if m.group(1) in PSEUDO_KEYWORDS else m.group(1), code)
            code = esc(code).replace("&#x27;", "'")
            code = re.sub(r"\x01([fk])(.*?)\x02", r'<span class="\1">\2</span>', code)
            return code + (f'<span class="c">#{esc(comment)}</span>' if hash_ else "")
        body = "\n".join(line(l) for l in lines)
        return (f'<figure class="code"><pre class="pseudo" data-box="output"><code>{body}</code></pre>'
                f'<figcaption>{self.inline(caption)}</figcaption></figure>')

    def equation(self, caption, lines):
        """A display equation with a one-line caption under it."""
        maths = "\n".join(self.inline(l.strip()) for l in lines if l.strip())
        return f'<figure class="eqf">{maths}<figcaption>{self.inline(caption)}</figcaption></figure>'

    def blocks(self, md):
        lines, i, out = md.split("\n"), 0, []
        while i < len(lines):
            l = lines[i]
            if not l.strip():
                i += 1
            elif l.startswith("```"):
                j = i + 1
                while not lines[j].startswith("```"):
                    j += 1
                inner = lines[i + 1:j]
                if inner[0].strip() == "[GALLERY] primes":
                    out.append(("fig", primes.gallery()))
                elif inner[0].startswith("[PSEUDOCODE]"):
                    out.append(("code", self.pseudocode(inner[0][len("[PSEUDOCODE]"):].strip(), inner[1:])))
                elif inner[0].startswith("[EQUATION]"):
                    out.append(("eq", self.equation(inner[0][len("[EQUATION]"):].strip(), inner[1:])))
                else:
                    out.append(("fig", self.figure(inner)))
                i = j + 1
            elif l.startswith("[THREAD]"):
                out.append(("thread", f'<p class="thread">{self.inline(l[len("[THREAD]"):].strip())}</p>'))
                i += 1
            elif l.startswith("    $$"):
                j = i
                while j < len(lines) and lines[j].startswith("    $$"):
                    j += 1
                out.append(("eq", "\n".join(self.inline(x.strip()) for x in lines[i:j])))
                i = j
            elif l.startswith("    "):
                j = i
                while j < len(lines) and lines[j].startswith("    "):
                    j += 1
                out.append(("eq", '<pre class="eq" data-box="output">' + esc("\n".join(x[4:] for x in lines[i:j])) + "</pre>"))
                i = j
            elif l.startswith("|"):
                j = i
                while j < len(lines) and lines[j].startswith("|"):
                    j += 1
                out.append(("table", self.table(lines[i:j])))
                i = j
            elif l.startswith(">"):
                j = i
                while j < len(lines) and lines[j].startswith(">"):
                    j += 1
                out.append(("quote", self.quote(lines[i:j])))
                i = j
            elif l.startswith("- "):
                j = i
                while j < len(lines) and lines[j].startswith("- "):
                    j += 1
                # a list of links (Read next) is navigation and stays in pictures mode; any other list is prose
                cls = "" if all(x.startswith("- [") for x in lines[i:j]) else ' class="prose"'
                out.append(("list", f'<ul{cls}>' + "".join(f"<li>{self.inline(x[2:])}</li>" for x in lines[i:j]) + "</ul>"))
                i = j
            elif l.startswith("#"):
                level = len(l) - len(l.lstrip("#"))
                out.append((f"h{level}", l[level:].strip()))
                i += 1
            elif l.strip() == "---":
                out.append(("rule", ""))
                i += 1
            else:
                t = l.strip()
                if t.startswith("[KEY]"):                 # a key passage: a left rule and slightly larger type
                    out.append(("p", f'<p class="key prose">{self.inline(t[len("[KEY]"):].strip())}</p>'))
                else:
                    para = f'<p class="prose">{self.inline(t)}</p>'
                    if self.pending:
                        notes = "".join(f'<aside class="ast-note">* {n}</aside>' for n in self.pending)
                        para = f'<div class="noted prose">{para.replace(" class=\"prose\"", "", 1)}{notes}</div>'
                        self.pending = []
                    out.append(("p", para))
                i += 1
        return out

    @staticmethod
    def wide_layout(bl):
        """Placement on wide screens: pull quotes alternate between the right margin ("side") and the full content
        width ("out"), a side quote only where text follows for it to sit beside and the text before it does not end in a
        colon that leads into it; paired passages and the claims list
        are marked so they set as columns. Phones show every block in one column, as before."""
        out, prev, i = [], "side", 0
        while i < len(bl):
            kind, val = bl[i]
            nxt = bl[i + 1] if i + 1 < len(bl) else ("", "")
            if kind == "quote" and val.startswith('<figure class="pq'):
                led_in = bool(out) and out[-1][1].split("<aside", 1)[0].removesuffix("</div>").removesuffix("</p>").endswith(":")
                pos = prev = "side" if prev == "out" and nxt[0] == "p" and not led_in else "out"
                out.append((kind, val.replace('<figure class="pq', f'<figure class="pq {pos}', 1)))
            elif kind == "p" and nxt[0] == "p" and any(val.startswith(a) and nxt[1].startswith(b) for a, b in PAIRS):
                out.append(("p", f'<div class="pair">{val}{nxt[1]}</div>'))
                i += 1
            elif kind == "list" and val.startswith(WEIGH):
                out.append((kind, val.replace('<ul class="prose">', '<ul class="weigh">', 1)))
            else:
                out.append((kind, val))
            i += 1
        return out

    def render(self, md, hero):
        bl = self.wide_layout(self.blocks(md))
        title = bl[0][1]
        dek = re.sub(r"</?p\b[^>]*>", "", bl[1][1])
        k = 2
        about = ""                                    # [ABOUT]: who publishes the page, under the dek
        if "[ABOUT]" in bl[k][1]:
            about = '<p class="about">' + re.sub(r"</?p[^>]*>", "", bl[k][1]).replace("[ABOUT]", "").strip() + "</p>"
            k += 1
        story = []
        while bl[k][0] != "rule":
            story.append(bl[k][1])
            k += 1
        k += 1
        html = [f'<header class="hero"><div class="wrap"><p class="kicker">goat · security explainers</p>'
                f'<h1>{self.inline(title).replace("public-key", "<span class=\"nw\">public-key</span>")}</h1><p class="lede">{dek}</p>{about}</div>'
                f'<div class="hero-art">{hero}</div></header>',
                VIEW_SWITCH,
                '<section id="story" class="story"><div class="wrap">' + "\n".join(story) + "</div></section>"]
        deep, sec, tail = [], None, []

        def close():
            if sec is not None:
                deep.append("\n".join(sec) + "</div></section>")
        for kind, val in bl[k:]:
            if kind == "h1":
                deep.append(f'<section id="long" class="deep-open"><div class="wrap"><p class="layer">In detail</p>'
                            f'<h2>{self.inline(val)}</h2></div></section>')
                continue
            if kind == "h2":
                close()
                m = re.match(r"(\d+)\.\s+(.+)", val)
                if m:
                    n = int(m.group(1))
                    sec = [f'<section id="{SECTION_IDS[n]}"><div class="wrap"><p class="num"><b>{n}</b></p>'
                           f'<h2>{self.inline(m.group(2))}</h2>']
                else:
                    sid = re.sub(r"[^a-z]+", "-", val.lower()).strip("-")
                    sid = "next" if sid == "read-next" else sid
                    sec = [f'<section id="{sid}" class="end"><div class="wrap"><h2>{self.inline(val)}</h2>']
                continue
            if kind == "rule":
                continue
            if kind == "h3":
                sec.append(f"<h3>{self.inline(val)}</h3>")
            else:
                sec.append(val)
        close()
        out = "\n".join(html) + '\n<div class="deep">\n' + "\n".join(deep) + "\n</div>"
        return re.sub(r"\x00(\d+)\x00", lambda m: self.maths[int(m.group(1))], out)


# ---- page -----------------------------------------------------------------------------------------------
# The reading-mode switch: words (the whole article) or pictures (figures, equations, pseudocode and tables, each
# introduced by its [THREAD] line). Hidden until the script runs, so without JavaScript the page is the full article.
# The choice is kept in localStorage and in the address (?view=pictures), so a pictures link opens in pictures.
VIEW_KEY = "goat-quantum-view"
VIEW_LABEL = "Pictures: only the figures, equations and tables, one line between each"
VIEW_SWITCH = (
    '<div class="viewsw" hidden><div class="wrap">'
    f'<button type="button" class="vs" data-vs aria-pressed="false" aria-label="{VIEW_LABEL}">'
    '<span class="vs-w">Words</span><span class="vs-track"><span class="vs-knob"></span></span><span class="vs-p">Pictures</span></button>'
    '<p class="vs-note">Pictures shows only the figures, equations and tables, with one line between each.</p>'
    '</div></div>\n'
    f'<button type="button" class="vs vs-mini" data-vs aria-pressed="false" aria-label="{VIEW_LABEL}" hidden>'
    '<span class="vs-w">Words</span><span class="vs-track"><span class="vs-knob"></span></span><span class="vs-p">Pictures</span></button>')
# Set before the body is drawn, so a reader who chose pictures never sees the words flash first.
VIEW_HEAD = ('<script>(function(){try{var v=new URLSearchParams(location.search).get("view");'
             f'if(v!=="pictures"&&v!=="words")v=localStorage.getItem("{VIEW_KEY}");'
             'if(v==="pictures")document.documentElement.setAttribute("data-view","pictures")}catch(e){}})();</script>\n')
VIEW_JS = """\
(function () {
  var root = document.documentElement, bar = document.querySelector(".viewsw"), KEY = "%s";
  var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-vs]"));
  if (!bar) return;
  bar.hidden = false;
  buttons.forEach(function (b) { b.hidden = false; });
  // The anchor is the item nearest the top of the screen that both modes show: a figure, equation, table or heading.
  function anchor() {
    var best = null, dist = Infinity, top = 72;
    document.querySelectorAll("figure, .tw, ol.tl > li, h2, h3").forEach(function (el) {
      if (el.closest(".prose")) return;
      var r = el.getBoundingClientRect();
      if (!r.height || r.bottom <= top) return;
      if (Math.abs(r.top - top) < dist) { best = el; dist = Math.abs(r.top - top); }
    });
    return best;
  }
  function apply(view, keep) {
    var a = keep ? anchor() : null, before = a ? a.getBoundingClientRect().top : 0;
    if (view === "pictures") root.setAttribute("data-view", "pictures"); else root.removeAttribute("data-view");
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(view === "pictures")); });
    // Read the anchor's new place first: that read lays the page out, which may itself move scrollY.
    if (a) { var now = a.getBoundingClientRect().top; window.scrollTo({ top: window.scrollY + now - before, behavior: "instant" }); }
  }
  function remember(view) {
    try { localStorage.setItem(KEY, view); } catch (e) {}
    var u = new URL(location.href);
    if (view === "pictures") u.searchParams.set("view", "pictures"); else u.searchParams.delete("view");
    history.replaceState(history.state, "", u);
  }
  var start = root.getAttribute("data-view") === "pictures" ? "pictures" : "words";
  apply(start, false);
  if (start === "pictures") remember(start);
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      var next = b.getAttribute("aria-pressed") === "true" ? "words" : "pictures";
      apply(next, true);
      remember(next);
    });
  });
  // The small copy of the switch shows once the one under the title has scrolled away.
  function away() { root.classList.toggle("vs-away", bar.getBoundingClientRect().bottom < 0); }
  window.addEventListener("scroll", away, { passive: true });
  away();
})();""" % VIEW_KEY

IMAGE_CREDITS = """\
<section id="image-credits">
  <div class="wrap">
    <p><small><b>Image credits.</b> The collage at the top is cut from these photographs, all on Wikimedia Commons:
    <a href="https://commons.wikimedia.org/wiki/File:Whitfield_Diffie_Royal_Society.jpg">Whitfield Diffie</a> by Duncan.Hull (CC BY-SA 4.0);
    <a href="https://commons.wikimedia.org/wiki/File:Martin-Hellman.jpg">Martin Hellman</a> by .:Ajvol:. on English Wikipedia (CC BY-SA 3.0);
    <a href="https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg">The Blue Marble</a> by NASA, Apollo 17 crew (public domain);
    <a href="https://commons.wikimedia.org/wiki/File:IBM_Quantum_System_One.jpg">IBM Quantum System One</a> by OJB Quantum (CC BY 4.0);
    <a href="https://commons.wikimedia.org/wiki/File:Nvidia_DGX_GB200.jpg">AI accelerator rack</a> by Pokiiri (CC BY-SA 4.0);
    <a href="https://commons.wikimedia.org/wiki/File:PowerBook_G4_12_white.jpg">PowerBook G4</a> by grmwnr (public domain);
    <a href="https://commons.wikimedia.org/wiki/File:IBM_Thinkpad_R51.jpg">IBM ThinkPad R51</a> by André Karwath (CC BY-SA 4.0);
    <a href="https://commons.wikimedia.org/wiki/File:Microsoft-Sharp-Kin-Two-Phone.jpg">Kin Two phone</a> by Evan-Amos (public domain);
    <a href="https://commons.wikimedia.org/wiki/File:IPhone_4_-_noscreen.jpg">iPhone 4</a> by Yutaka Tsutano, screen removed by Kyro (CC BY 2.0);
    <a href="https://commons.wikimedia.org/wiki/File:Dell_PowerEdge_2950.jpg">Dell PowerEdge 2950</a> by Inspiredbymetal (public domain);
    <a href="https://commons.wikimedia.org/wiki/File:HP_Proliant_ML350T_G4.jpg">HP ProLiant ML350</a> by Guam (CC BY 2.5);
    <a href="https://commons.wikimedia.org/wiki/File:Three_padlocks.jpg">Three padlocks</a> by Mx. Granger (CC0).
    The collage is shared under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; the list with titles and the script that cuts it are in <a href="https://github.com/USAREUR-AF/goatdocs/tree/main/docs/goat/quantum-and-llms/hero">hero/</a>.</small></p>
    <p><small>{timeline}</small></p>
  </div>
</section>
"""


def timeline_credits():
    """The timeline collages' photographs, read from timeline/CREDITS.md, as one sentence of credits."""
    rows = []
    for line in open(os.path.join(HERE, "timeline", "CREDITS.md"), encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not cells[0][:1].isdigit():
            continue
        n, title, author, lic, src = cells
        url = re.search(r"\((https://[^)]+)\)", src).group(1)
        lic = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", lic)
        lic = "public domain" if lic == "Public domain" else lic
        rows.append(f'<a href="{esc(url)}">{esc(title)}</a> by {esc(author)} ({esc(lic)})')
    return ("The timeline collages are cut from these photographs, all on Wikimedia Commons: " + "; ".join(rows) +
            '. They are shared under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; the list '
            'by collage and the script that cuts them are in <a href="https://github.com/USAREUR-AF/goatdocs/tree/main/docs/'
            'goat/quantum-and-llms/timeline">timeline/</a>.')


# section 9, "How fast the mesh networks moved": days from the US agencies' statement of 2 December 2026 to each
# provider's change (sources table: Tailscale changelog, NetBird releases, Nebula pull request 2087, WireGuard list)
PQ_EVENT = date(2026, 12, 2)
PQ_MOVES = {"Tailscale v1.106.3, on by default": date(2026, 12, 2), "NetBird canary build": date(2026, 12, 3),
            "NetBird v0.85.0, opt-in": date(2026, 12, 7), "Nebula hybrid handshake merged": date(2026, 12, 4),
            "WireGuard maintainer's post": date(2026, 12, 2)}
PQ_DAYS = {k: (v - PQ_EVENT).days for k, v in PQ_MOVES.items()}
assert PQ_DAYS["NetBird v0.85.0, opt-in"] == 5 and PQ_DAYS["Tailscale v1.106.3, on by default"] == 0
FACTS.update({f"days after 2 December to {k}": v for k, v in PQ_DAYS.items()})
PQ_WANT = (f"| {PQ_DAYS['Tailscale v1.106.3, on by default']} days |",
           f"| {PQ_DAYS['NetBird canary build']} and {PQ_DAYS['NetBird v0.85.0, opt-in']} days |",
           f"| {PQ_DAYS['Nebula hybrid handshake merged']} days |",
           "put one in a stable release five days later")


def build():
    figs = {1: fig_gap(), 2: fig_jobs(), 3: fig_scale(), 4: fig_period(), 5: fig_qft(), 6: fig_dlog(), 7: fig_margin(),
            8: fig_qec(), 9: fig_gates(), 10: fig_bugmath(), 11: fig_bits(), 12: fig_basis(), 13: fig_hybrid(),
            14: fig_shrink(), 15: fig_hndl()}
    md = open(os.path.join(HERE, "article.md"), encoding="utf-8").read()
    # every number this script computes and the article states must agree
    for want in (f"at most {TRIES} tries", f"{DIGITS_2048} decimal digits", f"about $2^{{{round(GNFS2048)}}}$ operations",
                 f"{p2(SHOR2048)} at 2048", f"{len(GOOD21)} of the {len(COPRIME21)} usable", f"{NEAR:.0%} of the probability",
                 f"each hold {P0:.3f}", f"= ({', '.join(map(str, LB0))})", f"= ({', '.join(map(str, LB))})",
                 f"dimension {MLKEM_DIM}", f"{GE_Q2048:,} (formula)", f"${GE_T2048 / 1e9:.2f} \\times 10^9$ (formula",
                 f"$\\le {ROET_Q:,}$ (formula)", f"{p2(math.log2(GID25_T))} (Shor)", f"{p2(math.log2(BAB26_T))} (Shor)",
                 # figure 1 and the opening's note
                 f"Using a key: {X25519_S * 1e6:.0f} µs", f"about $2^{{125.8}}$ operations, some {CRACK_YR / 1e12:.1f} trillion years",
                 f"every computer on Earth: {CRACK_YR / 1e12:.1f} trillion years", "the universe's 13.8 billion years",
                 f"quantum computer: {SHOR_S[0] // 60} minutes to a week",
                 # the pictures-mode equations and pseudocode
                 f"\\approx 2^{{{RHO_LOG2:.1f}}} \\text{{ steps}}$$", f"\\;\\approx\\; {CRACK_YR / 1e12:.1f} \\text{{ trillion years}}$$",
                 f"$n \\approx 2^{{{round(math.log2(CURVE_L))}}}$",
                 f"N = {N1}, a = {A1}: Q = {Q}, y = {PEAKS[1]},\n#   {PEAKS[1]}/{Q} ≈ 1/{CF85}, so r = {R1}",
                 f"has v ≡ {DS}u (mod {DORD})", f"({DG}^x · {DH_}^y mod {DP})",
                 f"$k = {MLKEM_K}$, $n = {MLKEM_N}$, $q = {MLKEM_Q}$", f"{MLKEM_EK:,} bytes", f"{MLKEM_CT:,} bytes",
                 f"is {SC_Q7} qubits by this count plus {WILLOW_Q - SC_Q7}", f"$\\Lambda = {WILLOW_LAMBDA}$",
                 f"{GID25_LQ:,} logical qubits at about {GID25_PHYS // GID25_LQ} physical each",
                 f"$M = 10^{{{round(2 * math.log10(1e6))}}}$") + PQ_WANT:
        assert want in md, f"article.md does not state the computed value: {want!r}"
    body = Article(figs).render(md, hero_img()) + IMAGE_CREDITS.replace("{timeline}", timeline_credits())
    title = "Why today's public-key math is under threat"
    desc = ("Banks, email and every website rest on one-way math that has held for fifty years without proof. What AI labs "
            "and quantum computers have shown against it, what is not known, and what to do about it.")
    thumb = PAGE_URL + THUMB
    head = (f'<meta property="og:type" content="article">\n<meta property="og:title" content="{esc(title)}">\n'
            f'<meta property="og:description" content="{esc(desc)}">\n<meta property="og:url" content="{PAGE_URL}">\n'
            f'<meta property="og:image" content="{thumb}">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{esc(HERO_ALT)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(desc)}">\n<meta name="twitter:image" content="{thumb}">\n'
            + '<link rel="icon" href="data:image/svg+xml,%3Csvg viewBox=\'0 0 64 64\' xmlns=\'http://www.w3.org/2000/svg\' fill=\'none\' stroke=\'%231c6a3d\' stroke-width=\'4\'%3E%3Cpath d=\'M24 22L12 18L6 28L10 40L18 44M40 22L52 18L58 28L54 40L46 44M24 22L26 38L32 48L38 38L40 22\'/%3E%3C/svg%3E">\n')
    out = page(title, desc, body, head=head + VIEW_HEAD, script=VIEW_JS,
               search="A two-part explainer of why the mathematics under RSA, Diffie-Hellman and elliptic curves is under threat. "
                      "A short story under a photo collage of Diffie and Hellman holding up the world, "
                      "then the detail: key exchange against signatures, factoring 21 and 15 by period finding, the quantum "
                      "measurement spikes, Grover, error correction and logical qubits, the week of 30 November to 5 December "
                      "2026 sorted into shown, claimed and guessed, what a hybrid key exchange buys, ML-KEM's lattices, "
                      "falling resource estimates, harvest now decrypt later, and goat's status by layer.")
    out = out.replace("</head>", f"{FONTS_HEAD}<style>{EDITORIAL_CSS}{primes.CSS}</style>\n</head>", 1)
    write_or_check(os.path.join(HERE, "index.html"), out)


if __name__ == "__main__":
    build()
    for k, v in {**FACTS, **primes.FACTS}.items():
        print(f"{k}: {v}")
