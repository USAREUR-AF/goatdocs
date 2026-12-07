"""The patterns in the primes: a gallery of figures computed from a sieve, for the factoring section of the quantum page.

Every point is computed here from the primes; no image is copied. Each figure redraws a known picture from its
definition: Ulam's square spiral, Sacks's Archimedean spiral, the primes as polar points (p, p), the Gaussian primes,
and the prime counting function against x / ln x and li(x). Dots are one path each: zero-length strokes with round
caps, coordinates rounded to a fine grid, sorted by row and written as short relative moves, so a figure of a few
thousand primes stays a few tens of kilobytes.
"""
import math
import re

from kit import Svg, esc, f


def sieve(n):
    s = bytearray([1]) * (n + 1)
    s[0] = s[1] = 0
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return s


LIMIT = 1_000_000
IS_P = sieve(LIMIT)


def phi(n):
    return sum(1 for a in range(1, n + 1) if math.gcd(a, n) == 1)


# ---- the numbers ---------------------------------------------------------------------------------------
# Ulam: a square spiral of side 2K + 1 with 1 at the center
UK = 60
UN = (2 * UK + 1) ** 2


def ulam_xy(n):
    """Position of n on the square spiral: 1 at (0, 0), 2 to its right, then counterclockwise (y grows downward)."""
    if n == 1:
        return 0, 0
    k = (math.isqrt(n - 1) + 1) // 2
    m, t = (2 * k + 1) ** 2, 2 * k
    if n >= m - t:
        return k - (m - n), k
    m -= t
    if n >= m - t:
        return -k, k - (m - n)
    m -= t
    if n >= m - t:
        return -k + (m - n), -k
    return k, -k + (m - n - t)


assert all(abs(ulam_xy(n)[0] - ulam_xy(n + 1)[0]) + abs(ulam_xy(n)[1] - ulam_xy(n + 1)[1]) == 1 for n in range(1, UN))
U_PTS = [(n, ulam_xy(n)) for n in range(2, UN + 1) if IS_P[n]]
_diag = {}
for _n, (_x, _y) in U_PTS:
    _diag[("d", _x - _y)] = _diag.get(("d", _x - _y), 0) + 1
    _diag[("a", _x + _y)] = _diag.get(("a", _x + _y), 0) + 1
U_BEST = max(sorted(_diag), key=lambda k: _diag[k])
U_BEST_N = _diag[U_BEST]


def on_best(x, y):
    kind, c = U_BEST
    return (x - y if kind == "d" else x + y) == c


# Sacks: n at radius sqrt(n), angle 2 pi sqrt(n); the squares k^2 land on the ray at angle 0
SN = 10_000
EULER = []
k = 0
while k * k + k + 41 <= SN:
    EULER.append(k * k + k + 41)
    k += 1
EULER_RUN = next(k for k, v in enumerate(EULER) if not IS_P[v])
assert EULER_RUN == 40

# polar points (p, p): spirals from 44 ~ 7 turns of 2 pi, rays from 710 ~ 113 turns
PA, PB = 20_000, 150_000
ARMS_44, RAYS_710 = phi(44), phi(710)
assert (ARMS_44, RAYS_710) == (20, 280)
assert abs(44 - 7 * 2 * math.pi) < 0.02 and abs(710 - 113 * 2 * math.pi) < 1e-4

# Gaussian primes a + bi, |a|, |b| <= GR


def gauss_prime(a, b):
    if a and b:
        return bool(IS_P[a * a + b * b])
    m = abs(a or b)
    return bool(IS_P[m]) and m % 4 == 3


GR = 40
G_PTS = [(a, b) for a in range(-GR, GR + 1) for b in range(-GR, GR + 1) if gauss_prime(a, b)]
assert all(gauss_prime(b, a) and gauss_prime(-a, b) for a, b in G_PTS)          # the eight-fold symmetry


# prime counting: pi(x) from the sieve, li(x) from Ramanujan's series
def li(x):
    lx = math.log(x)
    tot, term = 0.0, 1.0
    for n in range(1, 200):
        term *= lx / n
        inner = sum(1 / (2 * j + 1) for j in range((n - 1) // 2 + 1))
        tot += (-1) ** (n - 1) * term / (2 ** (n - 1)) * inner
    return 0.5772156649015329 + math.log(lx) + math.sqrt(x) * tot


PI_AT = []
_c = 0
for _n in range(LIMIT + 1):
    _c += IS_P[_n]
    if _n % 5000 == 0:
        PI_AT.append((_n, _c))
PI_1M = PI_AT[-1][1]
LI_1M, XLN_1M = li(LIMIT), LIMIT / math.log(LIMIT)
assert PI_1M == 78498 and round(LI_1M) == 78628 and round(XLN_1M) == 72382

FACTS = {
    "Ulam: integers, primes, densest diagonal": (UN, len(U_PTS), U_BEST, U_BEST_N),
    "Sacks: Euler k^2+k+41 prime run": EULER_RUN,
    "arms mod 44, rays mod 710": (ARMS_44, RAYS_710),
    "Gaussian primes |a|,|b| <= 40": len(G_PTS),
    "pi, li, x/ln x at 10^6": (PI_1M, round(LI_1M), round(XLN_1M)),
}


# ---- drawing --------------------------------------------------------------------------------------------
def dots(pts, cls, r, q=4):
    """One path of round dots of radius r at pts (figure units), on a 1/q grid, as relative moves sorted by row."""
    cells = sorted({(round(y * q), round(x * q)) for x, y in pts})
    out, px, py = [], None, None
    for y, x in cells:
        if px is None:
            out.append(f"M{x} {y}h0")
        else:
            dx, dy = x - px, y - py
            out.append(f"m{dx}{'' if dy < 0 else ' '}{dy}h0")
        px, py = x, y
    return (f'<path transform="scale({f(1 / q)})" class="{cls}" stroke-width="{f(2 * r * q)}" '
            f'd="{"".join(out)}" data-lint="nohead"/>')


W = 400            # every panel is 400 units wide; the square drawing is 400 x 400, labels go in a strip below


def fig_ulam():
    kind, c = U_BEST
    s = Svg("fig-ulam", W, 440,
            f"The integers 1 to {UN:,} wound outward on a square spiral from 1 at the center, a dot at each of the "
            f"{len(U_PTS):,} primes. The dots line up along many diagonal lines; the densest diagonal, marked in blue, "
            f"holds {U_BEST_N} primes.")
    cell = 384 / (2 * UK + 1)
    P = lambda x, y: (200 + x * cell, 200 + y * cell)
    plain = [P(x, y) for n, (x, y) in U_PTS if not on_best(x, y)]
    best = [P(x, y) for n, (x, y) in U_PTS if on_best(x, y)]
    s.raw(dots(plain, "pdot", 1.7))
    s.raw(dots(best, "pdotb", 1.9))
    s.circle(200, 200, 3.2, "pring")
    s.text(16, 428, f"blue: the densest diagonal, {U_BEST_N} primes", 13, 700, "tb")
    s.text(W - 16, 428, "center: 1", 13, 400, "tq", "end")
    return s


def fig_sacks():
    s = Svg("fig-sacks", W, 440,
            f"The integers 1 to {SN:,} on an Archimedean spiral, n at radius square root of n, so that each perfect square "
            f"completes one turn and all of them lie on the ray to the right. The primes trace curves; the blue dots are "
            f"Euler's numbers k squared plus k plus 41, prime for every k from 0 to 39, lying on one of those curves.")
    sc = 190 / math.sqrt(SN)
    P = lambda n: (200 + sc * math.sqrt(n) * math.cos(2 * math.pi * math.sqrt(n)),
                   200 - sc * math.sqrt(n) * math.sin(2 * math.pi * math.sqrt(n)))
    eul = set(EULER[:EULER_RUN])
    s.path(f"M200 200H{f(200 + 196)}", "pray")
    s.raw(dots([P(n) for n in range(2, SN + 1) if IS_P[n] and n not in eul], "pdot", 1.15))
    s.raw(dots([P(n) for n in sorted(eul)], "pdotb", 1.9))
    s.text(16, 428, f"blue: k² + k + 41, k = 0 to {EULER_RUN - 1}", 13, 700, "tb")
    s.text(W - 16, 428, "gray ray: squares", 13, 400, "tq", "end")
    return s


def fig_polar(fid, top, label):
    pr = [p for p in range(2, top + 1) if IS_P[p]]
    s = Svg(fid, W, 440,
            f"Every prime p below {top:,} drawn at distance p from the center and angle p radians. {label}.")
    sc = 192 / top
    r, q = (1.1, 4) if top <= 30_000 else (0.6, 2)
    s.raw(dots([(200 + sc * p * math.cos(p), 200 - sc * p * math.sin(p)) for p in pr], "pdot", r, q))
    s.text(16, 428, f"primes below {top:,}", 13, 700, "t")
    s.text(W - 16, 428, label, 13, 700, "ta", "end")
    return s


def fig_gauss():
    s = Svg("fig-gauss", W, 440,
            f"The Gaussian integers a + bi with a and b from -{GR} to {GR}, a square dot at each of the {len(G_PTS):,} "
            "Gaussian primes. The pattern is the same under a quarter turn and under reflection in either axis or "
            "either diagonal; on the axes the only primes are the ordinary primes 3, 7, 11, 19 and so on that leave "
            "remainder 3 when divided by 4.")
    cell = 384 / (2 * GR + 1)
    s.path(f"M8 200H392M200 8V392", "paxis")
    s.raw(dots([(200 + a * cell, 200 - b * cell) for a, b in G_PTS], "pdotsq", 1.75))
    s.text(16, 428, f"{len(G_PTS):,} Gaussian primes, |a|, |b| ≤ {GR}", 13, 700, "t")
    return s


def fig_count():
    s = Svg("fig-count", W, 440,
            f"A chart of how many primes there are up to x, for x from 0 to one million. The count reaches {PI_1M:,}. "
            f"The curve li(x) runs on top of it, {round(LI_1M):,} at one million; x divided by the natural log of x runs "
            f"below, {round(XLN_1M):,} at one million.")
    x0, x1, yb, yt = 62, 268, 372, 40
    ymax = 80_000
    X = lambda x: x0 + x * (x1 - x0) / LIMIT
    Y = lambda v: yb - v * (yb - yt) / ymax
    for v in range(0, ymax + 1, 20_000):
        s.path(f"M{x0} {f(Y(v))}H{x1}", "grid")
        s.text(x0 - 8, Y(v) + 5, f"{v:,}", 13, 400, "tq", "end")
    for x, lab in [(0, "0"), (500_000, "500,000"), (LIMIT, "1,000,000")]:
        s.text(X(x), yb + 22, lab, 13, 400, "tq", "middle")
    s.text(x1, yb + 48, "x", 13, 700, "tq", "end")
    s.text(16, 14, "primes up to x", 13, 700, "tq")
    xs = [x for x, _ in PI_AT if x >= 5000]
    s.poly([(X(x), Y(x / math.log(x))) for x in xs], "lxln")
    s.poly([(X(x), Y(c)) for x, c in PI_AT], "lpi")
    s.poly([(X(x), Y(li(x))) for x in xs], "lli")
    s.text(x1 + 10, Y(PI_1M) - 12, f"count: {PI_1M:,}", 13, 700, "t")
    s.text(x1 + 10, Y(PI_1M) + 6, f"li(x): {round(LI_1M):,}", 13, 700, "ta")
    s.text(x1 + 10, Y(XLN_1M) + 22, f"x / ln x: {round(XLN_1M):,}", 13, 700, "tb")
    return s


PANELS = [
    ("ulam", fig_ulam, "Ulam spiral: wound on a square spiral, the primes gather along diagonals",
     "Stanisław Ulam, 1963. Each diagonal is a quadratic such as $4k^2 + 2k + 1$; some quadratics give primes far more often "
     "than others."),
    ("sacks", fig_sacks, "Sacks spiral: the perfect squares fall on one ray, and the primes trace curves",
     "Robert Sacks, 1994. One turn of the spiral per perfect square; the curves are quadratics, and Euler's $k^2 + k + 41$ "
     "(1772) is one of them."),
    ("gauss", fig_gauss, "Gaussian primes: a lattice pattern with the symmetry of a square",
     "Gaussian integers: Carl Friedrich Gauss, 1832. A Gaussian prime cannot be split into a product of smaller "
     "Gaussian integers; turning one by a quarter or reflecting it gives another."),
    ("count", fig_count, r"Counting primes: $\operatorname{li}(x)$ tracks the count closely, $x / \ln x$ runs below it",
     "The prime number theorem: guessed by Gauss and Legendre around 1800, proved by Hadamard and de la Vallée Poussin "
     "in 1896. The primes thin out at a known average rate."),
]
POLAR = ("Primes as polar points $(p, p)$: spiral arms at one zoom, straight rays at a larger one",
         f"Popularized by 3Blue1Brown, 2019. 44 radians is close to 7 turns and 710 close to 113, so primes that share a "
         f"remainder modulo 44 line up in the first view and modulo 710 in the second; only the {ARMS_44} and {RAYS_710} remainders sharing no "
         f"factor with 44 and 710 can hold primes, and Dirichlet's theorem fills them evenly.")


def plain(t):
    """A title with its LaTeX read out as plain text, for an aria-label."""
    return re.sub(r"\\operatorname\{(\w+)\}|\\(\w+)", lambda m: m.group(1) or m.group(2), t).replace("$", "")


def panel(svg, title, caption, cls="pg"):
    return (f'<div class="{cls}" role="group" aria-label="{esc(plain(title))}"><p class="pg-t">{title}</p>'
            f'<div class="pg-s">{svg.render()}</div><p class="pg-c">{caption}</p></div>')


def gallery():
    """The figure gallery: Ulam and Sacks, the two polar zooms across the width, Gaussian primes and the count."""
    a, b = (panel(fn(), t, c) for _, fn, t, c in PANELS[:2])
    c_, d = (panel(fn(), t, c) for _, fn, t, c in PANELS[2:])
    left = fig_polar("fig-polar-a", PA, f"{ARMS_44} spiral arms")
    right = fig_polar("fig-polar-b", PB, f"{RAYS_710} near-straight rays")
    polar = (f'<div class="pg pg-w" role="group" aria-label="{esc(plain(POLAR[0]))}"><p class="pg-t">{POLAR[0]}</p>'
             f'<div class="pg-two"><div class="pg-s">{left.render()}</div><div class="pg-s">{right.render()}</div></div>'
             f'<p class="pg-c">{POLAR[1]}</p></div>')
    return f'<figure class="wide pgal"><div class="pgrid">{a}{b}{polar}{c_}{d}</div></figure>'


CSS = """
/* ---- the patterns in the primes: a gallery of computed figures ---------------------------------- */
.pgrid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 30px; }
.pg { margin: 0; min-width: 0; }
.pg-t { font: 600 15px/1.35 var(--sans); color: var(--ink); margin: 0 0 10px; }
.pg-s { background: var(--panel); border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); padding: 14px 12px 6px; }
.pg-s svg { display: block; width: 100%; height: auto; max-width: 520px; margin: 0 auto; }
.pg-c { font: 400 14px/1.5 var(--sans); color: var(--quiet); margin: 10px 0 0; }
.pg-two { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0; }
@media (min-width: 640px) {
  .pgrid { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 34px 26px; }
  .pg-w { grid-column: 1 / -1; }
  .pg-two { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); background: var(--panel); border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); }
  .pg-two .pg-s { border: 0; }
}
@media (max-width: 560px) {
  figure.pgal { margin-left: -22px; margin-right: -22px; }
  .pg-t, .pg-c { padding: 0 22px; }
  .pg-s { padding: 10px 6px 4px; }
}
@media print {
  .pgrid, .pg-two { grid-template-columns: minmax(0, 1fr) !important; }
  .pg { break-inside: avoid; }
}
svg .pdot { fill: none; stroke: var(--sym); stroke-linecap: round; }
svg .pdotb { fill: none; stroke: var(--asym); stroke-linecap: round; }
svg .pdotsq { fill: none; stroke: var(--sym); stroke-linecap: square; }
svg .pring { fill: none; stroke: var(--ink); stroke-width: 1.5; }
svg .pray { fill: none; stroke: var(--line); stroke-width: 1.5; opacity: .8; }
svg .paxis { fill: none; stroke: var(--rule); stroke-width: 1; }
svg .lpi { fill: none; stroke: var(--ink); stroke-width: 5; stroke-linejoin: round; opacity: .35; }
svg .lli { fill: none; stroke: var(--sym); stroke-width: 2; }
svg .lxln { fill: none; stroke: var(--asym); stroke-width: 2.5; stroke-dasharray: 6 4; }
"""
