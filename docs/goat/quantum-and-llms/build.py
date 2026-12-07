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
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crypto-kit"))
from kit import write_or_check, Svg, figure, page, sup, esc, f  # noqa: E402

HYBRID = "https://usareur-af.github.io/goatdocs/goat/hybrid-encryption/"
DH = "../diffie-hellman/"
EC = "../elliptic-curves/"
SITE = "https://usareur-af.github.io/goatdocs/goat/"
PAGE_URL = SITE + "quantum-and-llms/"
SECURITY = SITE + "security/"
# The hero is a raster comic in a superhero-comic style, shipped beside index.html:
# hero.jpg (1600x840) on the page, thumb.jpg (1200x630) as the link preview. The two JPEGs are the source.
HERO_IMG, HERO_W, HERO_H, THUMB = "hero.jpg", 1600, 840, "thumb.jpg"
HERO_ALT = ("Cartoon in a superhero-comic style: two brawny old men in hero suits, labelled Diffie and Hellman, hold up a "
            "crackling globe of padlocks and internet traffic while a smug golden quantum computer in sunglasses and a "
            "grinning server-rack robot tie their bootlaces together.")


def hero_img():
    return f'<img src="{HERO_IMG}" width="{HERO_W}" height="{HERO_H}" alt="{esc(HERO_ALT)}">'



# the AI-models record (section 7): a vertical timeline, date on the left rail, one line per event
TIMELINE_CSS = """<style>
.tlsum { font-weight: 700; font-size: 19px; line-height: 1.45; margin: 0 0 12px; }
.tlkey { font-size: 15px; color: var(--quiet); line-height: 1.9; margin: 0 0 18px; }
.tlkey .tag { margin-left: 4px; }
.tag { display: inline-block; font-size: 12.5px; font-weight: 700; letter-spacing: .02em; line-height: 1.5;
  padding: 0 9px; border-radius: 999px; border: 1.5px solid var(--line); color: var(--ink); white-space: nowrap; }
.t-demo { background: var(--sym-soft); border-color: var(--sym); }
.t-claim { background: var(--asym-soft); border-color: var(--asym); }
.t-inf { background: transparent; border-style: dashed; }
.t-pol { background: var(--panel); }
ol.tl { list-style: none; margin: 0 0 24px; padding: 0; }
ol.tl > li { display: grid; grid-template-columns: 7.4em 1fr; column-gap: 20px; margin: 0; }
ol.tl .d { text-align: right; font-size: 15px; font-weight: 700; color: var(--quiet); line-height: 1.3; padding-top: 3px; }
ol.tl .e { position: relative; border-left: 2px solid var(--rule); padding: 0 0 22px 22px; min-width: 0; }
ol.tl .e::before { content: ""; position: absolute; left: -8px; top: 7px; width: 10px; height: 10px; border-radius: 50%;
  background: var(--paper); border: 2px solid var(--accent); }
ol.tl h3 { font-size: 18px; line-height: 1.35; margin: 0 0 4px; }
ol.tl .e > p { font-size: 16px; line-height: 1.5; margin: 0 0 6px; }
ol.tl .st { font-size: 14px; color: var(--quiet); }
ol.tl .st .tag { margin-right: 6px; }
ol.tl details { margin: 0 0 8px; font-size: 15px; }
ol.tl summary { cursor: pointer; color: var(--accent); font-size: 14px; font-weight: 600; }
ol.tl details p { margin: 6px 0 0; padding: 10px 14px; background: var(--panel); border: 1px solid var(--rule); border-radius: 10px; line-height: 1.5; }
@media (max-width: 640px) {
  ol.tl > li { grid-template-columns: 1fr; }
  ol.tl .d { text-align: left; border-left: 2px solid var(--rule); padding: 0 0 4px 22px; position: relative; }
  ol.tl .d::before { content: ""; position: absolute; left: -8px; top: 4px; width: 10px; height: 10px; border-radius: 50%;
    background: var(--paper); border: 2px solid var(--accent); }
  ol.tl .e::before { display: none; }
}
</style>
"""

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
    "dlog hits x per row y": HITS, "LWE b (with e), A s (no e)": (LB, LB0), "ML-KEM-768 dimension": MLKEM_DIM,
}


def p2(v):
    """2 to a power, written with a superscript, rounded to whole bits."""
    return "2" + sup(int(round(v)))


# ---- figures --------------------------------------------------------------------------------------------
def fig_oneway():
    s = Svg("fig-oneway", 600, 210,
            f"Two rows. Easy direction: multiplying the primes {HP} and {HQ} gives {HN} in one step. Hard direction: "
            f"given {HN}, finding the two primes means searching for a divisor; trial division finds {HQ} on its "
            f"{TRIES}th try, and the search grows exponentially with the length of the number.")
    s.text(16, 26, "easy direction", 14, 700, "tq")
    y = 44
    s.rect(16, y, 84, 48, "bx"); s.text(58, y + 31, str(HP), 18, 700, "t", "middle")
    s.text(116, y + 31, "×", 18, 400, "t", "middle")
    s.rect(132, y, 84, 48, "bx"); s.text(174, y + 31, str(HQ), 18, 700, "t", "middle")
    s.arrow([(228, y + 24), (372, y + 24)], "ln", "fl")
    s.text(300, y + 14, "multiply", 14, 700, "t", "middle")
    s.text(300, y + 44, "one step", 13, 400, "tq", "middle")
    s.rect(384, y, 200, 48, "ba"); s.text(484, y + 31, str(HN), 18, 700, "t", "middle")
    s.text(16, 128, "hard direction", 14, 700, "tq")
    y = 146
    s.rect(16, y, 200, 48, "ba"); s.text(116, y + 31, str(HN), 18, 700, "t", "middle")
    s.arrow([(228, y + 24), (372, y + 24)], "la", "fa")
    s.text(300, y + 14, "factor", 14, 700, "t", "middle")
    s.text(300, y + 44, f"search: {TRIES} tries here", 13, 400, "tq", "middle")
    s.rect(384, y, 84, 48, "bxd"); s.text(426, y + 31, "?", 18, 700, "t", "middle")
    s.text(484, y + 31, "×", 18, 400, "t", "middle")
    s.rect(500, y, 84, 48, "bxd"); s.text(542, y + 31, "?", 18, 700, "t", "middle")
    return s


def fig_period():
    n = len(SEQ1)
    s = Svg("fig-period", 600, 318,
            f"A dot chart of 2 to the power x, mod 21, for x from 0 to {n - 1}. The values run 1, 2, 4, 8, 16, 11 and "
            f"then repeat, so the sequence returns to 1 at x = 0, 6 and 12: the period is r = {R1}.")
    x0, x1, y0, y1 = 64, 580, 252, 60
    X = lambda x: x0 + x * (x1 - x0) / (n - 1)
    Y = lambda v: y0 - v * (y0 - y1) / 20
    for v in (0, 5, 10, 15, 20):
        s.path(f"M{x0} {f(Y(v))}H{x1}", "grid")
        s.text(x0 - 12, Y(v) + 5, str(v), 13, 400, "tq", "end")
    for x in range(0, n, 3):
        s.text(X(x), y0 + 22, str(x), 13, 400, "tq", "middle")
    s.text(x1, y0 + 46, "exponent x", 13, 700, "tq", "end")
    s.text(16, 22, "2ˣ mod 21", 13, 700, "tq")
    s.poly([(X(x), Y(v)) for x, v in enumerate(SEQ1)], "cvq")
    for x, v in enumerate(SEQ1):
        s.circle(X(x), Y(v), 6, "ptb" if v == 1 else "ptk")
        if x < R1:
            s.text(X(x) + (10 if x else 12), Y(v) - 10, str(v), 13, 700, "t", halo=True)
    # period brackets
    for k in range(2):
        a, b = X(k * R1), X((k + 1) * R1)
        yb = 40
        s.path(f"M{f(a)} {yb + 8}V{yb}H{f(b)}V{yb + 8}", "la")
        s.text((a + b) / 2, yb - 8, f"period r = {R1}", 14, 700, "t", "middle", halo=True)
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
    s = Svg("fig-scale", 600, 360,
            f"A chart of work against key length, from 64 to 4096 bits, on a log scale. Trial division doubles its work with "
            f"every two bits and leaves the chart at 400 bits. The number field sieve grows more slowly: about "
            f"{p2(GNFS2048)} operations at 2048 bits. Shor's algorithm grows as the cube of the length: about "
            f"{p2(SHOR2048)} quantum gates at 2048 bits. Two real factoring records, RSA-250 and RSA-896, sit on the sieve curve.")
    x0, x1, yb, yt = 76, 488, 296, 40
    bmin, bmax, vmax = 64, 4096, 200
    X = lambda b: x0 + (b - bmin) * (x1 - x0) / (bmax - bmin)
    Y = lambda v: yb - v * (yb - yt) / vmax
    for v in (0, 50, 100, 150, 200):
        s.path(f"M{x0} {f(Y(v))}H{x1}", "grid")
        s.text(x0 - 12, Y(v) + 5, p2(v), 13, 400, "tq", "end")
    for b in (64, 1024, 2048, 3072, 4096):
        s.text(X(b), yb + 22, str(b), 13, 400, "tq", "middle")
    s.text(x1, yb + 46, "length of N in bits", 13, 700, "tq", "end")
    s.text(16, 22, "work (operations or gates)", 13, 700, "tq")
    bs = list(range(bmin, bmax + 1, 16))
    td = [(X(b), Y(log2_trial(b))) for b in bs if log2_trial(b) <= vmax]
    s.poly(td, "cvq")
    s.poly([(X(b), Y(log2_gnfs(b))) for b in bs], "seriesb")
    s.poly([(X(b), Y(math.log2(toffoli_ge2019(b)))) for b in bs], "cv")
    # labels at the right end of each curve
    s.text(X(400) + 12, Y(200) + 14, "trial division", 14, 700, "tq")
    s.text(x1 + 8, Y(log2_gnfs(bmax)) + 5, "number field", 14, 700, "tb")
    s.text(x1 + 8, Y(log2_gnfs(bmax)) + 23, "sieve", 14, 700, "tb")
    s.text(x1 + 8, Y(math.log2(toffoli_ge2019(bmax))) + 5, "Shor", 14, 700, "t")
    # the 2048-bit line
    s.path(f"M{f(X(2048))} {f(Y(vmax))}V{yb}", "lnd")
    s.text(X(2048) + 8, Y(GNFS2048) - 18, f"{p2(GNFS2048)}", 14, 700, "tb", halo=True)
    s.text(X(2048) + 8, Y(SHOR2048) - 10, f"{p2(SHOR2048)}", 14, 700, "t", halo=True)
    # factoring records on the sieve curve
    for b in (829, 896):
        s.circle(X(b), Y(log2_gnfs(b)), 5, "ptb")
    lx, ly = X(420), Y(128)
    s.path(f"M{f(X(860))} {f(Y(GNFS829) - 8)}L{f(X(860))} {f(ly + 24)}", "ln")
    s.text(lx, ly, "records: RSA-250 (2020)", 13, 700, "t")
    s.text(lx, ly + 18, "and RSA-896 (2026)", 13, 700, "t")
    return s


def fig_dlog():
    s = Svg("fig-dlog", 600, 330,
            f"A grid of dots for x from 0 to {DORD - 1} across and y from 0 to {DROWS - 1} down, marking where "
            f"5 to the x times 8 to the y is 1 mod 23. One dot per row is marked, and each row's dot sits {DS} places to "
            f"the left of the row above, wrapping round. That fixed step is the secret exponent {DS}.")
    x0, y0, dx, dy = 70, 52, 24, 28
    for x in (0, 5, 10, 15, DORD - 1):
        s.text(x0 + x * dx, 30, str(x), 13, 400, "tq", "middle")
    s.text(16, 30, "x →", 13, 700, "tq")
    for y in range(DROWS):
        s.text(40, y0 + y * dy + 5, f"y = {y}", 13, 400, "tq", "end")
        for x in range(DORD):
            if x in HITS[y]:
                s.circle(x0 + x * dx, y0 + y * dy, 7, "ptb")
            else:
                s.circle(x0 + x * dx, y0 + y * dy, 2.5, "dotq")
    for y in range(DROWS - 1):
        xa, xb = HITS[y][0], HITS[y + 1][0]
        if xb < xa:
            s.arrow([(x0 + xa * dx - 8, y0 + y * dy + 6), (x0 + xb * dx + 9, y0 + (y + 1) * dy - 5)], "la", "fa", 7)
    yl = y0 + (DROWS - 1) * dy + 40
    s.text(x0, yl, f"marked: 5ˣ · 8ʸ mod 23 = 1", 14, 700, "t")
    s.text(x0, yl + 20, f"each row steps {DS} to the left, wrapping at {DORD}", 13, 400, "tq")
    return s


def fig_margin():
    s = Svg("fig-margin", 600, 300,
            "A bar chart of work in bits. AES-128: 128 bits classically, 64 with Grover's algorithm. AES-256: 256 and 128. "
            f"RSA-2048: 112 bits classically, about {round(math.log2(GID25_T))} with Shor's algorithm. A 256-bit elliptic curve: "
            f"128 bits classically, about {round(math.log2(BAB26_T))} with Shor's algorithm.")
    x0, wmax = 150, 380
    sc = wmax / 256
    y = 40
    s.rect(x0, 12, 14, 12, "fl", rx=2); s.text(x0 + 20, 23, "best classical attack", 13, 400, "tq")
    s.rect(x0 + 200, 12, 14, 12, "fa", rx=2); s.text(x0 + 220, 23, "with a quantum computer", 13, 400, "tq")
    for name, c, qv, alg in MARGIN:
        s.text(x0 - 14, y + 28, name, 14, 700, "t", "end")
        s.rect(x0, y + 4, c * sc, 18, "fl", rx=3)
        s.text(x0 + c * sc + 8, y + 18, p2(c), 13, 700, "t")
        s.rect(x0, y + 26, max(qv * sc, 3), 18, "fa", rx=3)
        s.text(x0 + qv * sc + 8, y + 40, f"{p2(qv)}  {alg}", 13, 700, "tb")
        y += 60
    s.path(f"M{x0} 34V{y - 6}", "axis")
    s.text(x0, y + 12, "work in bits: each extra bit doubles the effort", 13, 400, "tq")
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


def fig_hndl():
    s = Svg("fig-hndl", 600, 232,
            "A timeline starting today. The first bar is the time needed to migrate to post-quantum cryptography. The "
            "second bar, starting where migration ends, is how long the data recorded up to then must stay secret. A dashed "
            "line marks the unknown day a quantum computer can break today's keys. The part of the secrecy bar past that line "
            "is exposed.")
    x0, x1 = 40, 584
    s.arrow([(x0, 196), (x1, 196)], "axis", "fl")
    s.path(f"M{x0} 188V204", "axis")
    s.text(x0, 222, "today", 13, 700, "tq", "middle")
    ym, ys = 54, 116
    mig_end, sec_end, z = 200, 570, 420
    s.rect(x0, ym, mig_end - x0, 30, "ba", rx=6)
    s.text(x0 + 10, ym + 20, "y: time to migrate", 14, 700, "t")
    s.rect(mig_end, ys, sec_end - mig_end, 30, "bx", rx=6)
    s.rect(z, ys, sec_end - z, 30, "chipa", rx=0)
    s.text(mig_end + 10, ys + 20, "x: data must stay secret", 14, 700, "t")
    s.text(z + 10, ys + 52, "exposed", 14, 700, "tb")
    s.path(f"M{z} 30V188", "lnd")
    s.text(z + 8, 26, "z: a quantum computer arrives", 13, 700, "t", "middle")
    s.path(f"M{mig_end} {ym + 30}V{ys}", "rule")
    return s


def fig_lattice():
    s = Svg("fig-lattice", 600, 300,
            "A two-dimensional lattice of points made from two basis arrows. A public target point sits a short distance "
            "from one lattice point, displaced by small noise. Finding that nearest lattice point is easy by eye in two "
            "dimensions and believed hard in the hundreds of dimensions ML-KEM uses.")
    b1, b2 = (46, 12), (14, 40)
    ox, oy = 300, 160
    pts = []
    for i in range(-8, 9):
        for j in range(-6, 7):
            x = ox + i * b1[0] + j * b2[0]
            y = oy - (i * b1[1] + j * b2[1])
            if 20 <= x <= 580 and 16 <= y <= 284:
                pts.append((i, j, x, y))
    near = (1, 1)
    nx = ox + near[0] * b1[0] + near[1] * b2[0]
    ny = oy - (near[0] * b1[1] + near[1] * b2[1])
    tx, ty = nx + 15, ny + 10
    labels_zone = lambda x, y: (x > 396 and y < 74) or (x < 196 and y > 226)
    for i, j, x, y in pts:
        if labels_zone(x, y):
            continue
        s.circle(x, y, 3.5, "dot")
    s.arrow([(ox, oy), (ox + b1[0], oy - b1[1])], "la", "fa", 8)
    s.arrow([(ox, oy), (ox + b2[0], oy - b2[1])], "la", "fa", 8)
    s.circle(nx, ny, 9, "ringb")
    s.text(nx - 14, ny - 12, "hidden point", 14, 700, "tb", "end", halo=True)
    s.circle(tx, ty, 18, "cvq")
    s.path(f"M{tx - 5} {ty - 5}l10 10M{tx + 5} {ty - 5}l-10 10", "xmark")
    s.path(f"M{f(tx + 14)} {f(ty - 12)}L432 52", "ln")
    s.text(436, 46, "public point b", 14, 700, "t")
    s.text(436, 64, "= hidden point + noise", 13, 400, "tq")
    s.path(f"M{ox - 6} {oy + 6}L190 236", "ln")
    s.text(24, 252, "two basis arrows", 14, 700, "t")
    s.text(24, 270, "generate every point", 13, 400, "tq")
    return s


# ---- tables ---------------------------------------------------------------------------------------------
def worked_table():
    rows = [
        ("1. pick a", f"a = {A1}, which shares no factor with {N1}", f"a = {A2}"),
        ("2. powers of a mod N", ", ".join(map(str, SEQ1[:R1 + 1])) + ", …", ", ".join(map(str, SEQ2[:R2 + 1])) + ", …"),
        ("3. the period r", f"r = {R1}: 2{sup(R1)} = 64 = 3·21 + 1", f"r = {R2}: 7{sup(R2)} = 2401 = 160·15 + 1"),
        ("4. half-way value", f"a^(r/2) = 2³ = {H1}", f"a^(r/2) = 7² = 49 → {H2}"),
        ("5. two gcds", f"gcd({H1 - 1}, {N1}) = {G1M},  gcd({H1 + 1}, {N1}) = {G1P}", f"gcd({H2 - 1}, {N2}) = {G2M},  gcd({H2 + 1}, {N2}) = {G2P}"),
        ("result", f"{N1} = {G1M} × {G1P}", f"{N2} = {G2M} × {G2P}"),
    ]
    body = "".join(f"<tr><td>{esc(a)}</td><td class=\"mono\">{esc(b)}</td><td class=\"mono\">{esc(c)}</td></tr>" for a, b, c in rows)
    return ('<div class="tw"><table><thead><tr><th>Step</th><th>N = 21</th><th>N = 15</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


def lwe_eq():
    rows = []
    for row, e, b0, b in zip(LA, LE, LB0, LB):
        rows.append(f"[{' '.join(f'{a:>2}' for a in row)}]")
    a_txt = "  ".join(rows)
    return (f'<div class="eq">A = {esc(a_txt)}<br>secret s = ({", ".join(map(str, LS))}),  small noise e = ({", ".join(map(str, LE))})<br>'
            f'A·s mod {LQ} = ({", ".join(map(str, LB0))})<br>published b = A·s + e mod {LQ} = ({", ".join(map(str, LB))})</div>')


# ---- page -----------------------------------------------------------------------------------------------
def build():
    figs = dict(oneway=fig_oneway(), period=fig_period(), qft=fig_qft(), scale=fig_scale(), dlog=fig_dlog(),
                margin=fig_margin(), bugmath=fig_bugmath(), hndl=fig_hndl(), lattice=fig_lattice())
    good_frac = f"{len(GOOD21)} of the {len(COPRIME21)}"
    body = f"""
<header class="hero">
  <div class="wrap">
    <div class="hero-art">{hero_img()}</div>
    <p class="kicker">Quantum computers, AI models and public-key cryptography</p>
    <h1>Why today's public-key math is under threat</h1>
    <p class="lede">Every time a browser shows a padlock, two computers that have never met agree on a secret while anyone can listen. The trick behind it is fifty years old, and this month it met two new challengers.</p>
  </div>
</header>

<section id="story" class="story">
  <div class="wrap">
    <h2>Two math problems keep internet traffic private, and two new kinds of machine are coming for them</h2>
    <p>Whitfield Diffie and Martin Hellman published the trick in 1976. It works because some arithmetic is easy one way and hard the other. Multiply two large prime numbers and a computer has the answer at once. Hand someone only the answer and ask for the two primes, and every method known takes longer than anyone can wait. A second problem, undoing a kind of repeated multiplication, is hard in the same way. Almost everything private on the internet, from a bank login to a text message, starts by leaning on one of those two.</p>
    {figure(figs['oneway'], f"Multiplying is one step. Undoing it is a search, and real keys use numbers {DIGITS_2048} digits long.")}
    <p>Two challengers now come at those problems from different sides. A quantum computer would not search faster. It would use physics to pick out a hidden rhythm in the numbers, and the rhythm gives the answer away. A frontier AI model does something else again: it reads and writes mathematics, and might find a shortcut people missed for half a century.</p>
    <p>The quantum side is still small. The largest numbers factored on real quantum hardware this way are 15 and 21, and both experiments needed help. The AI side moved this month. On 2 December, three US agencies said AI companies had disclosed discoveries that affect some cryptography in use, with no immediate, widespread threat. On 5 December, OpenAI and Anthropic said their unreleased models had found weaknesses in the mathematics itself. Neither said which algorithms.</p>
    <p>Anyone can record encrypted traffic today and keep it until one of the challengers succeeds. So goat does not rely on one lock. It wraps every key twice, once with the familiar elliptic-curve math and once with ML-KEM, a newer standard built on a different kind of problem, which the labs say their findings do not touch. A recording stays sealed while either lock holds.</p>
    <p>What nobody outside the labs and the government knows yet is which algorithms are weaker, by how much, and when a quantum computer big enough to matter will exist. The old locks held for fifty years; the safe course is to stop trusting them alone, and goat already has.</p>
    <p class="handoff"><b>The rest of this page is the detailed version.</b> It works the mathematics through with small numbers, sets out what each challenger has shown and what is only claimed, and gives the current estimates, each with its source. <a href="#problems">Start the detailed version</a>.</p>
  </div>
</section>

<section id="problems" class="expert-start">
  <div class="wrap">
    <p class="layer">The detailed version</p>
    <p class="num">1 · The two problems</p>
    <h2>Public-key cryptography rests on factoring and on the discrete logarithm</h2>
    <p>A public-key system publishes one number and keeps a related number secret. The security claim is that nobody can get from the public number to the secret one. In practice that claim rests on one of two problems.</p>
    <p><dfn>Factoring</dfn>. An RSA public key contains a large number <span class="math">N</span> made by multiplying two secret primes, <span class="math">N = p × q</span>. Whoever knows <span class="math">p</span> and <span class="math">q</span> can compute the private key; whoever knows only <span class="math">N</span> has to find them. One factors a large composite number into its primes; a prime itself has no smaller factors. The hard part is finding which two primes were multiplied.</p>
    <p>The <dfn>discrete logarithm</dfn>. Diffie-Hellman publishes <span class="math">gᵃ mod p</span> and keeps the exponent <span class="math">a</span> secret; finding <span class="math">a</span> from the result is the discrete logarithm (<a href="{DH}">the Diffie-Hellman page</a> works it through with <span class="math">p = 23</span>). Elliptic-curve cryptography, including X25519 and P-256, is the same problem with points on a curve in place of numbers, written <span class="math">A = aG</span> (<a href="{EC}">the elliptic-curve page</a>).</p>
  </div>
</section>

<section id="classical">
  <div class="wrap">
    <p class="num">2 · Why ordinary computers fail</p>
    <h2>The best known classical methods grow faster than any computer can keep up with</h2>
    <p>The obvious method is <dfn>trial division</dfn>: divide <span class="math">N</span> by 2, 3, 5, 7 and so on up to <span class="math">√N</span>. For {HN} that is at most {TRIES} tries. For a 2048-bit <span class="math">N</span>, <span class="math">√N</span> is a 1024-bit number, and the search takes on the order of <span class="math">2¹⁰²⁴</span> steps: every two extra bits double the work.</p>
    <p>The best known classical method, the <dfn>general number field sieve</dfn>, is far cleverer and still grows faster than any power of the length. Its cost is roughly</p>
    <p class="eq">exp((64/9)^(1/3) · (ln N)^(1/3) · (ln ln N)^(2/3))</p>
    <p>For a 2048-bit modulus that is about {p2(GNFS2048)} operations by the formula alone; the US National Institute of Standards and Technology (NIST) rates RSA-2048 at 112 bits of security. The largest RSA challenge numbers factored in public are RSA-250 (829 bits, February 2020) and RSA-896 (896 bits, announced 19 September 2026, about 30 GPU-years with the open-source CADO-NFS sieve). The discrete logarithm modulo a prime falls to a similar sieve; on a well-chosen elliptic curve no sieve is known at all, and the best attack takes about the square root of the group size, <span class="math">2¹²⁸</span> for a 256-bit curve.</p>
    {figure(figs['scale'], "Work against key length, computed from each method's formula (the sieve's lower-order term dropped; Shor's count is the Gidney-Ekerå 2019 Toffoli formula). The sieve curve bends but keeps climbing; Shor's stays near the floor.")}
  </div>
</section>

<section id="period">
  <div class="wrap">
    <p class="num">3 · Factoring as a rhythm</p>
    <h2>Factoring N reduces to finding how often the powers of a number repeat</h2>
    <p>Peter Shor's 1994 insight turns factoring into a question about rhythm. Pick any number <span class="math">a</span> that shares no factor with <span class="math">N</span>, and list <span class="math">a¹, a², a³, …</span> mod <span class="math">N</span>. The list always comes back to 1 and then repeats. The number of steps before it repeats is the <dfn>period</dfn>, <span class="math">r</span>. Once <span class="math">r</span> is known, factoring is a few lines of school arithmetic.</p>
    {figure(figs['period'], f"The powers of 2 mod 21 repeat every {R1} steps. Finding that rhythm is the whole of the hard work.")}
    <p>The recipe: if <span class="math">r</span> is even, compute <span class="math">h = a^(r/2) mod N</span>. Then <span class="math">h² − 1 = (h − 1)(h + 1)</span> is a multiple of <span class="math">N</span>, so the greatest common divisor (gcd) of <span class="math">h − 1</span> with <span class="math">N</span>, and of <span class="math">h + 1</span> with <span class="math">N</span>, usually splits <span class="math">N</span> into its two factors. The gcd is quick to compute, even for numbers hundreds of digits long. Both small examples work:</p>
    {worked_table()}
    <p>Not every <span class="math">a</span> works. With <span class="math">N = 15</span> and <span class="math">a = 14</span>, the period is {RF} and <span class="math">h = 14</span>, which is <span class="math">−1 mod 15</span>; the gcds come out as {GFM} and {GFP}, which say nothing. Then one picks another <span class="math">a</span>. For <span class="math">N = 21</span>, {good_frac} usable choices of <span class="math">a</span> work, and in general at least half do.</p>
    <p>The catch is step 3. For a 2048-bit <span class="math">N</span>, the period can be almost as large as <span class="math">N</span> itself, a number with {DIGITS_2048} digits. Listing powers until they repeat would take longer than the sieve. No classical shortcut to the period is known; that is where the quantum computer comes in.</p>
  </div>
</section>

<section id="shor">
  <div class="wrap">
    <p class="num">4 · What the quantum computer does</p>
    <h2>A quantum computer finds the period by interference, not by listing powers</h2>
    <p>A register of <span class="math">m</span> qubits can hold a <dfn>superposition</dfn> of all <span class="math">2ᵐ</span> values at once, each with an amplitude, a number that can be positive, negative or complex. Shor's algorithm loads every exponent <span class="math">x</span> from 0 to <span class="math">Q − 1</span> into such a register, computes <span class="math">aˣ mod N</span> on all of them in one pass of the circuit, and then applies the <dfn>quantum Fourier transform</dfn>. That transform makes the amplitudes of wrong answers cancel and the amplitudes that fit the rhythm add up, the way waves on water reinforce where crests meet crests.</p>
    <p>Measuring the register then gives one number <span class="math">y</span>, almost always close to a multiple of <span class="math">Q/r</span>. The figure is the exact probability of each result for <span class="math">N = 21</span>, <span class="math">a = 2</span>, with <span class="math">Q = 2⁹ = {Q}</span> (the algorithm needs <span class="math">Q ≥ N²</span>), computed by the build script. {NEAR:.0%} of the probability lies within one step of the six spikes.</p>
    {figure(figs['qft'], f"Six spikes at the multiples of {Q}/6. The spikes at 0 and 256 each hold {P0:.3f} of the probability; the others split theirs between two neighbouring values because {Q}/6 is not a whole number.")}
    <p>An ordinary computer finishes the job. The fraction <span class="math">85/512</span> is closest to <span class="math">1/6</span> among fractions with a small denominator (the continued-fraction expansion finds it), so <span class="math">r = 6</span>. A reading of 171 gives <span class="math">1/3</span>, a divisor of the period; checking <span class="math">2³ mod 21 = 8 ≠ 1</span> and trying twice that recovers 6. A few runs settle it.</p>
    <p>The cost is what changes. The circuit needs on the order of <span class="math">n³</span> gates for an <span class="math">n</span>-bit number: about {p2(SHOR2048)} for 2048 bits by the 2019 Gidney-Ekerå formula, against about {p2(GNFS2048)} for the sieve. The gates have to run on qubits protected by error correction, which multiplies the physical hardware by hundreds or thousands; section 10 gives the current estimates. On real hardware, the largest numbers factored by running Shor's algorithm are 15 (2001) and 21 (2012), and both experiments used shortcuts that depend on knowing the answer in advance.</p>
  </div>
</section>

<section id="dlog">
  <div class="wrap">
    <p class="num">5 · Discrete logarithms</p>
    <h2>The same trick finds a secret exponent: the period is in two dimensions</h2>
    <p>For a discrete logarithm the hidden rhythm lies in a grid. Take the Diffie-Hellman page's numbers: <span class="math">g = {DG}</span>, <span class="math">p = {DP}</span>, and the public value <span class="math">h = 5⁶ mod 23 = {DH_}</span>. Look at <span class="math">5ˣ · 8ʸ mod 23</span> for every pair <span class="math">(x, y)</span>. Because <span class="math">8 = 5⁶</span>, the product is <span class="math">5^(x + 6y)</span>, which equals 1 exactly when <span class="math">x + 6y</span> is a multiple of {DORD}. The pairs where it equals 1 form a slanted, repeating pattern, and its slant is the secret.</p>
    {figure(figs['dlog'], f"Every row's marked dot sits {DS} places left of the one above. A quantum computer reads that step with a two-dimensional Fourier transform, the same way it read the period for factoring.")}
    <p>Shor's algorithm loads a superposition of all pairs <span class="math">(x, y)</span>, computes <span class="math">gˣhʸ</span>, and applies the Fourier transform in both directions; the measurement gives a pair from which the slope, and so the secret exponent, follows. On an elliptic curve the multiplication is replaced by point addition and nothing else changes. Elliptic curves need fewer qubits and far fewer gates than RSA at the same classical strength, because their numbers are much shorter: 256 bits where RSA uses 2048 to 3072. The current estimates put a 256-bit curve at under 90 million Toffoli gates against about 6.5 billion for RSA-2048 (section 10), so on a quantum computer curves fall first.</p>
  </div>
</section>

<section id="grover">
  <div class="wrap">
    <p class="num">6 · Symmetric keys and hashes</p>
    <h2>AES-256 and SHA-256 are weakened by a square root, not broken</h2>
    <p>Symmetric ciphers such as the Advanced Encryption Standard (AES) have no period to find. The best known quantum attack on them is <dfn>Grover's algorithm</dfn> (1996), which searches <span class="math">2ᵏ</span> possible keys in about <span class="math">2^(k/2)</span> steps: a square-root speedup. It is proven that no quantum algorithm does better on unstructured search. A 256-bit key keeps <span class="math">2¹²⁸</span> work against Grover, the same margin AES-128 has today against ordinary computers. Grover's steps also have to run one after another; splitting the search across many machines saves far less than it does classically.</p>
    {figure(figs['margin'], "Work in bits before and after a quantum computer. Grover halves the bits; Shor turns the hard problem into a modest circuit. The units differ (a Grover step is a full AES evaluation, a Shor count is Toffoli gates), so read the bars for the size of the drop.")}
    <p>Hash functions are affected the same way: finding an input for a given output of the hash function SHA-256 takes about <span class="math">2¹²⁸</span> Grover steps. NIST's transition plan, NIST IR 8547 (final version 27 October 2026), schedules the quantum-vulnerable public-key algorithms for deprecation after 2030 and disallowal after 2035.</p>
  </div>
</section>

<section id="llm">
  <div class="wrap">
    <p class="num">7 · What AI models have shown</p>
    <h2>AI models have found bugs, weakened candidate schemes and cut quantum-attack estimates; the labs say they found more and have not said what</h2>
    <p>Two different things are being called "breaking cryptography". A <dfn>bug</dfn> is a mistake in one program: a library frees memory twice, or leaks timing. It is fixed by patching that program, and the mathematics is untouched. A <dfn>mathematical break</dfn> is a faster way to solve the hard problem itself. Every correct program built on that problem is affected, and the fix is to replace the algorithm.</p>
    {figure(figs['bugmath'], "A bug breaks one program; a mathematical break breaks every program built on the same problem.")}
    <p>Frontier models have been shown doing both kinds of work, on targets that matter less than RSA and elliptic curves. On 5 December 2026 OpenAI and Anthropic said their unreleased models had gone further, on the mathematics of some deployed cryptography, and published no details.</p>
    <p class="tlsum">In short: in public, AI models have found bugs and weakened lesser targets but broken nothing deployed; two labs and three US agencies say weaknesses in some deployed cryptography exist, and have not shown them.</p>
    <p class="tlkey">The record, by date (all 2026). Each event is tagged
      <span class="tag t-demo">Demonstrated</span> shown in public: a patch, code, a paper or a proof others can check;
      <span class="tag t-claim">Claimed, not shown</span> stated, with no details published;
      <span class="tag t-inf">Inference</span> a reading of someone else's words;
      <span class="tag t-pol">Policy action</span> a rule change that names no attack.</p>
    <ol class="tl">
      <li><time class="d" datetime="2026-06-09">9 June</time><div class="e">
        <h3>OpenSSL fixes a memory bug found with Claude</h3>
        <p>CVE-2026-45447, in <code>PKCS7_verify()</code>. A bug in one program, not in the mathematics.</p>
        <details><summary>Full statement</summary><p>OpenSSL patched CVE-2026-45447, a use-after-free in <code>PKCS7_verify()</code> that a crafted signed message can trigger. Credited to a researcher working with Claude and Anthropic Research. An implementation bug.</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> patched · <a href="https://www.securityweek.com/openssl-patches-high-severity-vulnerability-found-with-ai/">SecurityWeek</a></p>
      </div></li>
      <li><time class="d" datetime="2026-07-28">28 July</time><div class="e">
        <h3>Claude finds cheaper attacks on HAWK and on weakened AES</h3>
        <p>HAWK, a candidate post-quantum signature, is not deployed; full AES is unaffected.</p>
        <details><summary>Full statement</summary><p>Anthropic: Claude Mythos Preview cut the cost of key recovery for HAWK-256, a candidate in NIST's additional post-quantum signature process, from about 2⁶⁴ to about 2³⁸, with attack code released; and found a 200 to 800 times faster attack on AES-128 reduced to 7 of its 10 rounds. Anthropic: "neither of these results has a practical impact on today's computer systems".</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> attack code released · <a href="https://www.anthropic.com/research/discovering-cryptographic-weaknesses">Anthropic</a></p>
      </div></li>
      <li><time class="d" datetime="2026-09-19">19 September</time><div class="e">
        <h3>RSA-896 factored with Claude's help, by the classical method</h3>
        <p>Claude moved the sieve software to GPUs and ran it. The sieve's running time was not meaningfully improved.</p>
        <details><summary>Full statement</summary><p>RSA-896 factored with the classical number field sieve; Claude ported CADO-NFS to GPUs and ran the computation. The announcement says the sieve's running time was not meaningfully improved.</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> engineering, not new mathematics · <a href="https://postquantum.com/security-pqc/rsa-896-factored-claude-gpus/">postquantum.com</a>, <a href="https://saweis.net/posts/rsa-896.html">announcement</a></p>
      </div></li>
      <li><time class="d" datetime="2026-10-16">16 October</time><div class="e">
        <h3>Claude traces the origin of the NIST curves' seeds</h3>
        <p>A C library random-number generator, seeded with 1997 and 1998 timestamps. No weakness follows.</p>
        <details><summary>Full statement</summary><p>Anthropic: Claude traced the published seeds of the NIST curves P-192 to P-521 to a C library random-number generator seeded with timestamps from 1997 and 1998. Anthropic: "This is not a cryptographic break, new attack, or weakness in the ECDSA curves."</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> no weakness · <a href="https://www.anthropic.com/research/ecdsa-curve-origins">Anthropic</a></p>
      </div></li>
      <li><time class="d" datetime="2026-11-06">6 to 27 November</time><div class="e">
        <h3>Preprints shrink the quantum circuit to break RSA-2048</h3>
        <p>Under one billion gates, against 6.5 billion in Gidney's 2025 estimate. One used an AI model.</p>
        <details><summary>Full statement</summary><p>Preprints from Singapore Management University (6 November, revised 27 November) and a Tsinghua University group (23 November) cut the gate count of Shor's circuit for RSA-2048, the Tsinghua one using a "large language model (LLM)-driven search" over circuit compilations: under one billion Toffoli gates at about 2,400 logical qubits, against 6.5 billion at 1,399 logical qubits in Gidney's 2025 estimate.</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> published, not peer reviewed; on paper only · <a href="https://arxiv.org/abs/2611.08907">Sharma, Lau</a>, <a href="https://arxiv.org/abs/2611.31158">Li et al.</a>, <a href="https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/">summary</a></p>
      </div></li>
      <li><time class="d" datetime="2026-11-30">30 November</time><div class="e">
        <h3>Claude proves new lattice attacks, impractical in use</h3>
        <p>Lattices underlie NIST's post-quantum standards. A panel of cryptographers: not a practical break.</p>
        <details><summary>Full statement</summary><p>Anthropic published four lattice papers whose results were "discovered by an internal research Claude model", with machine-checked Lean proofs. The first gives a quantum algorithm for module lattices, the structure under ML-KEM and ML-DSA (NIST's post-quantum key-exchange and signature standards), that is quasi-polynomial in the limit; "the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA". The Cryptography Incident Review Group, a panel of cryptographers, assessed it as not a practical break.</p></details>
        <p class="st"><span class="tag t-demo">Demonstrated</span> proven; impractical at deployed sizes · <a href="https://github.com/anthropics/formal-math/tree/main/lattices">papers and proofs</a>, <a href="https://aiweekly.co/alerts/anthropic-lattice-finding-not-a-practical-break-cirg-says">review group</a></p>
      </div></li>
      <li><time class="d" datetime="2026-12-02">2 December</time><div class="e">
        <h3>US agencies say AI firms disclosed weaknesses in some cryptography in use</h3>
        <p>The National Cyber Director's office, the National Security Agency (NSA) and the cybersecurity agency CISA: no immediate, widespread threat.</p>
        <details><summary>Full statement</summary><p>The Office of the National Cyber Director (ONCD), the NSA and the Cybersecurity and Infrastructure Security Agency (CISA): frontier AI models have "demonstrated the capability to solve some of the most complex and previously unsolved problems in the field of mathematics"; "American SI companies have disclosed discoveries that impact the security of some cryptography currently in use", and these advances "do not present an immediate and widespread threat". SI is the statement's term, superintelligence.</p></details>
        <p class="st"><span class="tag t-claim">Claimed, not shown</span> stated by the government; findings not public · <a href="https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities">joint statement</a></p>
      </div></li>
      <li><time class="d" datetime="2026-12-02">2 December</time><div class="e">
        <h3>NSA tells national security systems to hurry to post-quantum</h3>
        <p>Inventory algorithms outside its approved suites (CNSA), such as EdDSA and curves other than P-384 and P-521.</p>
        <details><summary>Full statement</summary><p>The NSA told operators of national security systems to accelerate the move to post-quantum cryptography and to inventory algorithms outside CNSA 1.0 and 2.0 (its approved algorithm suites), naming among its examples, as quoted by Valsorda, elliptic curves other than the larger NIST curves P-384 and P-521, and EdDSA, the signature family that includes Ed25519.</p></details>
        <p class="st"><span class="tag t-pol">Policy action</span> <a href="https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/">NSA</a>, <a href="https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance">The Record</a></p>
      </div></li>
      <li><time class="d" datetime="2026-12-02">2 December</time><div class="e">
        <h3>A cryptographer reads the NSA list as aimed at 256-bit curves</h3>
        <p>Filippo Valsorda: P-256, X25519 and Ed25519 broken or weaker than thought, most likely by a classical attack.</p>
        <details><summary>Full statement</summary><p>Cryptographer Filippo Valsorda read the advisory's list as a sign that 256-bit curves (P-256, X25519, Ed25519) are broken or weaker than thought, most likely by a classical attack.</p></details>
        <p class="st"><span class="tag t-inf">Inference</span> from the advisory's wording · <a href="https://words.filippo.io/nsa-advisory/">Valsorda</a></p>
      </div></li>
      <li><time class="d" datetime="2026-12-04">4 December</time><div class="e">
        <h3>Chrome will stop trusting P-256 keys in certificate authorities</h3>
        <p>From 15 March 2027. Website (leaf) keys are not affected for now.</p>
        <details><summary>Full statement</summary><p>The Chrome Root Program announced it will reject certificate chains with an ECDSA P-256 key in any certificate-authority (CA) certificate from 15 March 2027, citing "the increasing urgency to move to post-quantum cryptography and, in the meantime, stronger classical algorithms". Leaf keys are not affected for now.</p></details>
        <p class="st"><span class="tag t-pol">Policy action</span> gives no attack · <a href="https://groups.google.com/a/ccadb.org/g/public/c/E4M_IG6VT_o">CCADB public list</a></p>
      </div></li>
      <li><time class="d" datetime="2026-12-05">5 December</time><div class="e">
        <h3>OpenAI and Anthropic say unreleased models found weaknesses</h3>
        <p>In the mathematics of some internet cryptography, not NIST's post-quantum standards. Which algorithms: withheld.</p>
        <details><summary>Full statement</summary><p>OpenAI and Anthropic, jointly: researchers at both companies, testing unreleased models, "separately found weaknesses in some of the cryptography that protects the internet". The weaknesses "are in the underlying mathematics and have always existed", "do not affect NIST's post-quantum standards", are not an immediate public threat and are unrelated to the lattice papers. Methods, timelines and the algorithms affected are withheld.</p></details>
        <p class="st"><span class="tag t-claim">Claimed, not shown</span> reported to the US government; not public · <a href="https://www.anthropic.com/news/joint-statement-cryptography">joint statement</a>, <a href="https://openai.com/index/joint-statement-recent-advances-cryptography/">openai.com</a>, <a href="https://techcrunch.com/2026/12/05/openai-and-anthropic-say-newfound-cryptography-vulnerabilities-arent-an-immediate-threat/">TechCrunch</a></p>
      </div></li>
    </ol>
    <p>Taken together, as of 7 December 2026, the record splits three ways. In public, models have found implementation bugs in widely used cryptographic code, new mathematical attacks on a candidate post-quantum signature (HAWK) and on reduced-round AES, and machine-checked theorems about lattice problems that outside cryptographers judged impractical at deployed sizes. They have also helped shrink quantum-attack circuits on paper and run a classical factoring record. None of it breaks RSA, Diffie-Hellman, elliptic curves, full AES, ML-KEM or ML-DSA as deployed.</p>
    <p>Then there is what is claimed but not shown. Two labs say their models found weaknesses in the mathematics of some deployed, non-post-quantum cryptography, and three US agencies say such findings were disclosed to them. No algorithm, method or cost has been published, so nobody outside the labs and the government can yet say how large the weakness is.</p>
    <p>The rest is inference. The NSA's removal list and Chrome's P-256 decision fit the reading that 256-bit elliptic curves are the target; neither says so. Rumours in the weeks before 30 November that RSA-2048 had been broken have no source behind them.</p>
    <p>Whatever the undisclosed weakness is, the response named by every party is the same one the quantum threat already required: move to post-quantum key exchange, in hybrid form.</p>
  </div>
</section>

<section id="hndl">
  <div class="wrap">
    <p class="num">8 · Harvest now, decrypt later</p>
    <h2>Traffic recorded today is exposed on the day the math breaks, so key exchange has to move first</h2>
    <p>An adversary can record encrypted traffic now and keep it. The NSA's 2 December advisory says adversaries are "already collecting encrypted information to decrypt once the capabilities become available". Whether the capability comes from a quantum computer or from new mathematics, recorded traffic protected only by RSA or elliptic-curve key exchange opens on that day. Michele Mosca put the arithmetic in one line: if <span class="math">x</span> is how long the data must stay secret, <span class="math">y</span> how long migration takes and <span class="math">z</span> how long until the attack exists, then <span class="math">x + y &gt; z</span> means data is exposed.</p>
    {figure(figs['hndl'], "Mosca's inequality. Nobody knows z; it can be shortened by better quantum hardware, by cheaper circuits, or by a new classical attack. Shortening y is the only part anyone controls.")}
    <p>That is why goat's post-quantum suite pairs X25519 with ML-KEM-768: each recipient's key is wrapped by both, and the combined secret stays safe while either one holds (<a href="{HYBRID}#pq">the hybrid-encryption page</a>). If the elliptic-curve half falls, to a quantum computer or to the weakness the labs describe, ML-KEM still protects the key. If a flaw ever appears in ML-KEM, X25519 still does, against anyone without a quantum computer. goat's earlier suite wrapped keys with ECDH P-256 alone; <a href="{HYBRID}#goat">the hybrid page</a> lists both suites.</p>
  </div>
</section>

<section id="lattice">
  <div class="wrap">
    <p class="num">9 · What ML-KEM rests on</p>
    <h2>ML-KEM's security rests on finding a point hidden by noise in a lattice of hundreds of dimensions</h2>
    <p>A <dfn>lattice</dfn> is a regular grid of points built by adding whole-number multiples of a few basis vectors. Hide a lattice point by moving it a small random distance, publish the result, and ask for the original point: in two dimensions the eye does it at once; in hundreds of dimensions, with a skewed basis, no practical method is known, classical or quantum. Unlike factoring, the problem has no repeating rhythm for Shor's algorithm to find.</p>
    {figure(figs['lattice'], "Two dimensions make the nearest lattice point obvious. ML-KEM-768 works in 768.")}
    <p>The form ML-KEM uses is <dfn>Module Learning With Errors</dfn> (Module-LWE): publish a matrix <span class="math">A</span> and <span class="math">b = A·s + e mod q</span>, where <span class="math">s</span> is the secret and <span class="math">e</span> is small noise. Without <span class="math">e</span>, ordinary linear algebra would recover <span class="math">s</span>; the noise is what makes it hard. A miniature with <span class="math">q = {LQ}</span>:</p>
    {lwe_eq()}
    <p>In ML-KEM-768 (FIPS 203, August 2024) the entries of <span class="math">A</span> are polynomials of degree {MLKEM_N} and the module has rank {MLKEM_K}, which gives a lattice of dimension {MLKEM_DIM}, with <span class="math">q = {MLKEM_Q}</span>. The structure that keeps keys small, polynomials instead of plain numbers, is the structure Anthropic's 30 November algorithm uses; at ML-KEM's sizes it is impractical, and it gives no classical speedup. That structure is one more reason to keep the X25519 half of the hybrid.</p>
  </div>
</section>

<section id="estimates">
  <div class="wrap">
    <p class="num">10 · Resource estimates</p>
    <h2>RSA-2048 needs about 1,400 logical qubits and billions of Toffolis; a 256-bit curve about 1,200 and tens of millions</h2>
    <p>Estimates count <dfn>logical qubits</dfn> (error-corrected qubits seen by the algorithm), Toffoli gates (the expensive non-Clifford operation in a surface-code machine), and, where stated, physical qubits and run time under assumed hardware, usually a 10⁻³ physical error rate and a 1 µs surface-code cycle. Rows marked "formula" are computed here from the paper's published expression.</p>
    <div class="tw"><table><thead><tr><th>Source, date</th><th>Target</th><th>Logical qubits</th><th>Toffoli gates</th><th>Physical qubits, time</th></tr></thead><tbody>
      <tr><td>Roetteler, Naehrig, Svore, Lauter (June 2017)</td><td>256-bit curve</td><td class="n">≤ {ROET_Q} (formula)</td><td class="n">≤ {ROET_T:.2e} (formula)</td><td>not given</td></tr>
      <tr><td>Gidney, Ekerå (May 2019; <i>Quantum</i> 2021)</td><td>RSA-2048</td><td class="n">{GE_Q2048:,} (formula)</td><td class="n">{GE_T2048:.2e} (formula, leading terms)</td><td>20 million, 8 hours</td></tr>
      <tr><td>Chevignard, Fouque, Schrottenloher (ePrint 2024/222)</td><td>RSA-2048</td><td class="n">1,730</td><td class="n">2³⁶ per run, about 40 runs</td><td>not given</td></tr>
      <tr><td>Gidney (21 May 2025)</td><td>RSA-2048</td><td class="n">{GID25_LQ:,}</td><td class="n">6.5 × 10⁹ expected</td><td>under 1 million, under a week</td></tr>
      <tr><td>Chevignard, Fouque, Schrottenloher (ePrint 2026/280, Feb 2026)</td><td>P-256</td><td class="n">1,193</td><td class="n">2³⁸·⁹⁸ per run, {CFS26_RUNS} runs</td><td>not given</td></tr>
      <tr><td>Babbush, Zalcman, Gidney et al. (30 March 2026)</td><td>256-bit curve (secp256k1)</td><td class="n">&lt; 1,200 or &lt; 1,450</td><td class="n">&lt; 90 or &lt; 70 million</td><td>under 500,000, minutes</td></tr>
      <tr><td>Sharma, Lau (6 Nov 2026, revised 27 Nov)</td><td>RSA-2048</td><td class="n">1,450 / 2,998</td><td class="n">2.99 × 10⁹ / 0.828 × 10⁹</td><td>not given</td></tr>
      <tr><td>Li, Wang, Chen, Tang, Chen, Zhang (23 Nov 2026)</td><td>RSA-2048</td><td class="n">about 2,433</td><td class="n">under 10⁹; up to 78.6% fewer than Gidney 2025</td><td>not given</td></tr>
    </tbody></table></div>
    <p>Babbush et al. withheld their circuits and published a zero-knowledge proof that the circuits exist; an independent open construction with fewer gates was reported in June 2026 (<a href="https://postquantum.com/security-pqc/google-ecdlp-circuits-reproduced-open/">postquantum.com</a>). The Li et al. figure of 2,433 logical qubits is from postquantum.com's reading of the paper; the abstract gives the percentage reductions. No machine today can run any of these circuits; the largest numbers factored by Shor's algorithm on hardware remain 15 and 21.</p>
  </div>
</section>

<section id="fell">
  <div class="wrap">
    <p class="num">11 · Why the estimates fell</p>
    <h2>The estimates fell through better arithmetic, cheaper error correction and, now, machine-searched circuits</h2>
    <p>The algorithm is unchanged since 1994; the cost of running it has fallen by a factor of more than 20 in physical qubits between 2019 and 2025. Gidney's 2025 abstract credits three sources: approximate residue arithmetic (Chevignard, Fouque and Schrottenloher), storing idle logical qubits in yoked surface codes, and magic state cultivation in place of most distillation. Earlier gains came from windowed arithmetic and from Ekerå and Håstad's variant, which suits RSA's structure. For curves, the 2026 papers attack the point-addition circuit, where modular inversion dominates the cost; trading more runs for fewer qubits (22 runs in Chevignard, Fouque and Schrottenloher's 2026 curve paper) is a recurring move.</p>
    <p>The newest source of savings is search by AI agents over circuit compilations that a classical computer can check. Khattar, Rubin, Gidney et al. (October 2026) describe the method: the bottleneck subroutines are reversible classical logic, so a candidate circuit can be verified by simulation on classical inputs, and an agent can propose many. The Li et al. preprint applies an LLM-driven version of this to RSA-2048. Babbush et al. also separate fast-clock machines (superconducting, photonic) from slow-clock ones (neutral atoms, trapped ions); the first fast-clock machines are the ones that could attack a key within minutes.</p>
  </div>
</section>

<section id="known">
  <div class="wrap">
    <p class="num">12 · Known and not known</p>
    <h2>Shor's threat is proven but no machine can run it; the AI labs' findings are claimed but not public</h2>
    <div class="tw"><table><thead><tr><th>Question</th><th>As of 7 December 2026</th></tr></thead><tbody>
      <tr><td>Does Shor's algorithm break RSA, finite-field Diffie-Hellman and elliptic curves?</td><td>Yes, given a fault-tolerant quantum computer of roughly 1,200 to 1,500 logical qubits and enough gates. Proven since 1994.</td></tr>
      <tr><td>Does such a computer exist?</td><td>No. No public machine can run the circuits above.</td></tr>
      <tr><td>Have AI models broken RSA, Diffie-Hellman or elliptic curves in public?</td><td>No. No published attack, paper or proof shows it.</td></tr>
      <tr><td>Have AI labs said they found weaknesses in the mathematics of deployed cryptography?</td><td>Yes, on 5 December, without naming algorithms; ONCD, NSA and CISA confirm disclosures were made to them and assess no immediate and widespread threat.</td></tr>
      <tr><td>Which algorithms?</td><td>Not disclosed. The NSA's examples for removal include elliptic curves other than P-384 and P-521, and EdDSA; RSA is not named. Chrome is removing P-256 CA keys. Both stop short of saying why.</td></tr>
      <tr><td>Are NIST's post-quantum standards affected?</td><td>The labs say the 5 December weaknesses do not affect them. The 30 November lattice algorithm is impractical at ML-KEM and ML-DSA sizes and gives no classical speedup.</td></tr>
      <tr><td>Are AES-256 and SHA-256 affected?</td><td>Grover halves their security in bits; 2¹²⁸ remains. Reduced-round AES-128 results do not reach the full cipher.</td></tr>
    </tbody></table></div>
  </div>
</section>

<section id="sources">
  <div class="wrap">
    <p class="num">Sources</p>
    <h2>Every cited number, with its source and date</h2>
    <div class="tw"><table><thead><tr><th>Date</th><th>Source</th></tr></thead><tbody>
      <tr><td>1994-11</td><td>Shor, <a href="https://arxiv.org/abs/quant-ph/9508027">Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer</a> (FOCS 1994; this link is the expanded 1995 version)</td></tr>
      <tr><td>1996-05</td><td>Grover, <a href="https://arxiv.org/abs/quant-ph/9605043">A fast quantum mechanical algorithm for database search</a> (STOC 1996)</td></tr>
      <tr><td>2001-12-20</td><td>Vandersypen et al., <a href="https://doi.org/10.1038/414883a">Experimental realization of Shor's quantum factoring algorithm using nuclear magnetic resonance</a> (<i>Nature</i> 414, 883; 15 factored)</td></tr>
      <tr><td>2012-10</td><td>Martín-López et al., <a href="https://doi.org/10.1038/nphoton.2012.259">Experimental realization of Shor's quantum factoring algorithm using qubit recycling</a> (<i>Nature Photonics</i> 6, 773; 21 factored)</td></tr>
      <tr><td>2013-07-11</td><td>Smolin, Smith, Vargo, <a href="https://doi.org/10.1038/499163a">Pretending to factor large numbers on a quantum computer</a> (<i>Nature</i> 499, 163; on simplified demonstrations)</td></tr>
      <tr><td>2018</td><td>Mosca, <a href="https://doi.org/10.1109/MSP.2018.3761723">Cybersecurity in an era with quantum computers: will we be ready?</a> (<i>IEEE Security &amp; Privacy</i> 16(5); the inequality)</td></tr>
      <tr><td>2020-02-28</td><td>Boudot et al., RSA-250 factored with the number field sieve (announcement)</td></tr>
      <tr><td>2017-06-21</td><td>Roetteler, Naehrig, Svore, Lauter, <a href="https://arxiv.org/abs/1706.06752">Quantum resource estimates for computing elliptic curve discrete logarithms</a></td></tr>
      <tr><td>2019-05-23</td><td>Gidney, Ekerå, <a href="https://arxiv.org/abs/1905.09749">How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits</a> (<i>Quantum</i> 5, 433, 2021)</td></tr>
      <tr><td>2024-02-13</td><td>Chevignard, Fouque, Schrottenloher, <a href="https://eprint.iacr.org/2024/222">Reducing the Number of Qubits in Quantum Factoring</a></td></tr>
      <tr><td>2024-08-13</td><td>NIST, <a href="https://csrc.nist.gov/pubs/fips/203/final">FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard</a></td></tr>
      <tr><td>2025-05-21</td><td>Gidney, <a href="https://arxiv.org/abs/2505.15917">How to factor 2048 bit RSA integers with less than a million noisy qubits</a></td></tr>
      <tr><td>2026-02-17</td><td>Chevignard, Fouque, Schrottenloher, <a href="https://eprint.iacr.org/2026/280">Reducing the Number of Qubits in Quantum Discrete Logarithms on Elliptic Curves</a> (EUROCRYPT 2026)</td></tr>
      <tr><td>2026-03-30</td><td>Babbush, Zalcman, Gidney et al., <a href="https://arxiv.org/abs/2603.28846">Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities</a></td></tr>
      <tr><td>2026-06-09</td><td>SecurityWeek, <a href="https://www.securityweek.com/openssl-patches-high-severity-vulnerability-found-with-ai/">OpenSSL patches high-severity vulnerability found with AI</a> (CVE-2026-45447)</td></tr>
      <tr><td>2026-07-28</td><td>Anthropic, <a href="https://www.anthropic.com/research/discovering-cryptographic-weaknesses">Discovering cryptographic weaknesses with Claude</a> (HAWK, reduced-round AES)</td></tr>
      <tr><td>2026-09-19</td><td>postquantum.com, <a href="https://postquantum.com/security-pqc/rsa-896-factored-claude-gpus/">RSA-896 factored</a>, reporting S. Weis's <a href="https://saweis.net/posts/rsa-896.html">announcement</a></td></tr>
      <tr><td>2026-10-16</td><td>Anthropic, <a href="https://www.anthropic.com/research/ecdsa-curve-origins">Claude reveals ECDSA curve origins</a></td></tr>
      <tr><td>2026-10-16</td><td>Khattar, Rubin, Gidney, Broughton, Low, Babbush, <a href="https://arxiv.org/abs/2610.23832">Leveraging verifiable structure in quantum circuits to find more efficient compilations with agentic AI</a></td></tr>
      <tr><td>2026-10-27</td><td>NIST, <a href="https://csrc.nist.gov/pubs/ir/8547/final">IR 8547, Transition to Post-Quantum Cryptography Standards</a> (final); dates as reported by <a href="https://www.helpnetsecurity.com/2026/10/28/nist-post-quantum-cryptography-migration-roadmap/">Help Net Security, 28 Oct 2026</a></td></tr>
      <tr><td>2026-11-06, rev. 11-27</td><td>Sharma, Lau, <a href="https://arxiv.org/abs/2611.08907">Shared Lookups and Lazy Residues: Fewer Toffoli Gates for Factoring RSA-2048</a></td></tr>
      <tr><td>2026-11-23</td><td>Li, Wang, Chen, Tang, Chen, Zhang, <a href="https://arxiv.org/abs/2611.31158">Reducing RSA-2048 Factoring Resources Below One Billion Toffolis via LLM-Driven Verifiable Quantum Compilation</a>; summary of both preprints: <a href="https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/">postquantum.com</a></td></tr>
      <tr><td>2026-11-30</td><td>Anthropic, <a href="https://github.com/anthropics/formal-math/tree/main/lattices">lattice papers and Lean formalization</a>; Kobeissi on the RSA rumour: <a href="https://aiweekly.co/alerts/kobeissi-anthropics-cryptanalysis-paper-doesnt-hit-rsa">AI Weekly</a>; the Cryptography Incident Review Group's assessment: <a href="https://aiweekly.co/alerts/anthropic-lattice-finding-not-a-practical-break-cirg-says">AI Weekly</a></td></tr>
      <tr><td>2026-12-02</td><td>ONCD, NSA, CISA, <a href="https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities">Joint statement on recent advances in cryptographic and cybersecurity capabilities</a></td></tr>
      <tr><td>2026-12-02</td><td>NSA, <a href="https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/">NSA advises immediate transition to post-quantum cryptography</a>; quoted as reported by <a href="https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance">The Record</a></td></tr>
      <tr><td>2026-12-02</td><td>Valsorda, <a href="https://words.filippo.io/nsa-advisory/">What to make of the NSA advisory</a></td></tr>
      <tr><td>2026-12-04</td><td>Chrome Root Program, <a href="https://groups.google.com/a/ccadb.org/g/public/c/E4M_IG6VT_o">P-256 CA key distrust</a> (CCADB public list)</td></tr>
      <tr><td>2026-12-04</td><td>Goldwasser, <a href="https://fortune.com/2026/12/04/ai-quantum-computing-cryptography-goldwasser-anthropic-lattice/">Fortune commentary</a></td></tr>
      <tr><td>2026-12-05</td><td>OpenAI and Anthropic, <a href="https://www.anthropic.com/news/joint-statement-cryptography">Joint statement on recent advances in cryptography</a> (also <a href="https://openai.com/index/joint-statement-recent-advances-cryptography/">on openai.com</a>); <a href="https://techcrunch.com/2026/12/05/openai-and-anthropic-say-newfound-cryptography-vulnerabilities-arent-an-immediate-threat/">TechCrunch</a>; <a href="https://www.helpnetsecurity.com/2026/12/07/openai-anthropic-ai-models-cryptography-flaws/">Help Net Security, 7 Dec</a></td></tr>
    </tbody></table></div>
  </div>
</section>

<section id="next">
  <div class="wrap">
    <p class="num">Read next</p>
    <h2>Where this goes</h2>
    <p><a href="{HYBRID}">Hybrid encryption: one message, encrypted once, readable by many people</a>: the envelope, and how X25519 and ML-KEM-768 are combined.</p>
    <p><a href="{DH}">Diffie-Hellman: agreeing on a secret in public</a> and <a href="{EC}">Elliptic-curve cryptography, and why it is called that</a>: the discrete-logarithm systems this page is about.</p>
    <p><a href="{SECURITY}#quantum">goat security: hard to get into, easy to rebuild</a>: what goat does about the quantum threat today, with the status of each part.</p>
  </div>
</section>
"""
    title = "Why today's public-key math is under threat"
    desc = ("Two math problems keep internet traffic private. Quantum computers and frontier AI models are coming at them "
            "in different ways: what has happened so far, why goat pairs the old math with ML-KEM, and the detail for experts.")
    thumb = PAGE_URL + THUMB
    head = (f'<meta property="og:type" content="article">\n<meta property="og:title" content="{esc(title)}">\n'
            f'<meta property="og:description" content="{esc(desc)}">\n<meta property="og:url" content="{PAGE_URL}">\n'
            f'<meta property="og:image" content="{thumb}">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{esc(HERO_ALT)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(desc)}">\n<meta name="twitter:image" content="{thumb}">\n'
            + TIMELINE_CSS)
    out = page(title, desc, body, head=head,
               search="A two-part explainer of why the mathematics under RSA, Diffie-Hellman and elliptic curves is under threat. "
                      "A short plain-language story for anyone, under a comic of Diffie and Hellman holding up the internet, "
                      "then the detailed version: factoring 21 and 15 by period finding, the quantum measurement spikes, "
                      "classical against quantum cost, a dated record of what AI models have shown in cryptography up to "
                      "7 December 2026, harvest now decrypt later, ML-KEM's lattices, and sourced resource estimates.")
    write_or_check(os.path.join(HERE, "index.html"), out)


if __name__ == "__main__":
    build()
    for k, v in FACTS.items():
        print(f"{k}: {v}")
