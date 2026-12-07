#!/usr/bin/env python3
"""Build elliptic-curves/index.html. Every number and every plotted point comes from ecmath.py.

Run: python3 -I docs/goat/elliptic-curves/build.py           (writes index.html beside this file, prints the computed facts)
     python3 -I docs/goat/elliptic-curves/build.py --check   (fails if index.html is not current)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crypto-kit"))
sys.path.insert(0, HERE)
from kit import write_or_check, Svg, figure, page, esc, f  # noqa: E402
import ecmath as M  # noqa: E402

HYBRID = "https://usareur-af.github.io/goatdocs/goat/hybrid-encryption/"
SECURITY = "https://usareur-af.github.io/goatdocs/goat/security/"
DH = "../diffie-hellman/"


class Plot:
    """Maps curve coordinates into a pixel box. Any affine map keeps lines straight, so chords stay chords."""

    def __init__(self, px0, py0, px1, py1, x0, x1, y0, y1):
        self.px0, self.py0, self.px1, self.py1 = px0, py0, px1, py1
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    def X(self, x):
        return self.px0 + (x - self.x0) * (self.px1 - self.px0) / (self.x1 - self.x0)

    def Y(self, y):
        return self.py1 - (y - self.y0) * (self.py1 - self.py0) / (self.y1 - self.y0)

    def pt(self, p):
        return self.X(p[0]), self.Y(p[1])

    def curve_d(self):
        """The real curve as one path: lower branch out to the edge, back through the root, upper branch."""
        xmax = M.x_at_height(self.y1)
        n = 160
        xs = [M.ROOT + (xmax - M.ROOT) * (i / n) ** 2 for i in range(n + 1)]
        up = [(x, math.sqrt(max(M.fx(x), 0.0))) for x in xs]
        pts = [(x, -y) for x, y in reversed(up)] + up[1:]
        return "M" + "L".join(f"{f(self.X(x))} {f(self.Y(y))}" for x, y in pts)

    def line_d(self, p, lam=None, vertical=False):
        """The full line through p with slope lam, clipped to the plot box."""
        if vertical:
            return f"M{f(self.X(p[0]))} {f(self.py0)}V{f(self.py1)}"
        u = (self.x0, lam * (self.x0 - p[0]) + p[1])
        v = (self.x1, lam * (self.x1 - p[0]) + p[1])

        def clip(u, v):
            if self.y0 <= u[1] <= self.y1:
                return u
            lim = self.y1 if u[1] > self.y1 else self.y0
            t = (lim - u[1]) / (v[1] - u[1])
            return (u[0] + t * (v[0] - u[0]), lim)
        (xa, ya), (xb, yb) = clip(u, v), clip(v, u)
        return f"M{f(self.X(xa))} {f(self.Y(ya))}L{f(self.X(xb))} {f(self.Y(yb))}"

    def axes(self, s):
        s.path(f"M{f(self.px0)} {f(self.Y(0))}H{f(self.px1)}", "axis")
        s.path(f"M{f(self.X(0))} {f(self.py0)}V{f(self.py1)}", "axis")


def r4(v):
    return f"{v:.2f}"


# ---- figures --------------------------------------------------------------------------------------------
HERO_BOX = (24, 14, 586, 406, -3.0, 3.6, -5.4, 5.4)


def fig_chord():
    P, Q, R, S = M.P_HERO, M.Q_HERO, M.R_HERO, M.S_HERO
    s = Svg("fig-chord", 600, 420,
            f"The curve y squared = x cubed minus 3x plus 6, drawn over the real numbers: one smooth branch, mirror-"
            f"symmetric about the x-axis. A straight line through P = (-2, 2) and Q = (1, -2) meets the curve at a third "
            f"point R = ({r4(R[0])}, {r4(R[1])}). Reflecting R across the x-axis gives P + Q = ({r4(S[0])}, {r4(S[1])}).")
    pl = Plot(*HERO_BOX)
    pl.axes(s)
    s.text(pl.px1 - 4, pl.Y(0) - 8, "x", 13, 700, "tq", "end")
    s.text(pl.X(0) + 8, pl.py0 + 14, "y", 13, 700, "tq")
    s.path(pl.curve_d(), "cv", extra=' id="hc-curve"')
    s.raw(f'<path id="hc-chord" d="{pl.line_d(P, M.LAM_HERO)}" class="la" data-lint="nohead"/>')
    sx, sy = pl.pt(S); rx, ry = pl.pt(R)
    s.raw(f'<path id="hc-refl" d="M{f(rx)} {f(ry)}L{f(sx)} {f(sy)}" class="lnd" data-lint="nohead"/>')
    for name, p, cls, dx, dy, anchor in (("P", P, "ptk", 8, 34, "start"), ("Q", Q, "ptk", 0, -18, "middle"),
                                         ("R", R, "doto", -12, 6, "end"), ("S", S, "pta", -12, 6, "end")):
        x, y = pl.pt(p)
        s.circle(x, y, 7 if name in "PQ" else 6.5, cls, extra=f' id="hc-{name}"')
        label = "P + Q" if name == "S" else name
        s.text(x + dx, y + dy, label, 16, 700, "ta" if name == "S" else "t", anchor, id=f"hc-t{name}", halo=True)
    s.text(40, 40, "y² = x³ − 3x + 6", 16, 700, "t", mono=False, halo=True)
    s.text(40, 62, "over the real numbers", 13, 400, "tq", halo=True)
    for name, p in (("P", P), ("Q", Q)):
        x, y = pl.pt(p)
        s.raw(f'<circle id="hc-h{name}" cx="{f(x)}" cy="{f(y)}" r="13" class="hit drag" tabindex="0" '
              f'role="slider" aria-label="point {name}: drag along the curve, or use the arrow keys"/>')
    return s


def fig_name():
    s = Svg("fig-name", 600, 236,
            "Three panels. The arc length of an ellipse leads to elliptic integrals, which contain the square root of a "
            "cubic in x. The curve y squared = x cubed + ax + b is where that square root lives: y is the square root. "
            "The curve took its name from the integrals, and it is not an ellipse.")
    # panel 1: the ellipse, a quarter of its arc highlighted
    cx, cy, a, b = 104, 92, 80, 40
    s.raw(f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" class="cvq"/>')
    s.path(f"M{cx + a} {cy}A{a} {b} 0 0 0 {cx} {cy - b}", "ks")
    s.text(cx, 168, "length of an arc", 14, 700, "t", "middle")
    s.text(cx, 186, "of an ellipse", 14, 700, "t", "middle")
    s.text(cx, 206, "no elementary formula", 13, 400, "tq", "middle")
    s.arrow([(196, 92), (230, 92)])
    # panel 2: the integral
    s.rect(230, 54, 164, 84, "bx")
    s.text(312, 80, "elliptic integral", 15, 700, "t", "middle")
    s.text(312, 108, "∫ dx / √(x³ + ax + b)", 14, 400, "t", "middle", mono=False)
    s.text(312, 128, "a square root of a cubic", 13, 400, "tq", "middle")
    s.arrow([(394, 92), (420, 92)])
    # panel 3: the curve, where y is that square root
    pl = Plot(436, 22, 580, 162, -3.0, 3.6, -5.4, 5.4)
    pl.axes(s)
    s.path(pl.curve_d(), "cv")
    s.text(508, 186, "y = √(x³ + ax + b)", 14, 700, "t", "middle")
    s.text(508, 206, "the elliptic curve", 13, 400, "tq", "middle")
    return s


def fig_double():
    P, S, R = M.P_DBL, M.S_DBL, M.R_DBL
    s = Svg("fig-double", 600, 316,
            f"Two panels. Left: to add P to itself, take the tangent line at P = (0.5, {r4(P[1])}); it meets the curve again "
            f"at R, and the reflection of R is 2P = ({r4(S[0])}, {r4(S[1])}). Right: the vertical line through P and its mirror "
            f"image -P meets the curve nowhere else, so P + (-P) is the point at infinity, written O, which acts as zero.")
    for k, (title, sub) in enumerate((("doubling: P + P", "use the tangent at P"), ("P + (−P) = O", "a vertical line"))):
        x0 = 16 + k * 296
        s.rect(x0, 10, 272, 296, "bx", rx=12)
        s.text(x0 + 14, 34, title, 15, 700)
        s.text(x0 + 14, 54, sub, 13, 400, "tq")
        pl = Plot(x0 + 10, 66, x0 + 262, 298, -3.0, 3.6, -5.4, 5.4)
        pl.axes(s)
        s.path(pl.curve_d(), "cv")
        if k == 0:
            s.path(pl.line_d(P, M.LAM_DBL), "la")
            (px, py), (rx, ry), (sx, sy) = pl.pt(P), pl.pt(R), pl.pt(S)
            s.path(f"M{f(rx)} {f(ry)}L{f(sx)} {f(sy)}", "lnd")
            s.circle(px, py, 6.5, "ptk"); s.circle(rx, ry, 6, "doto"); s.circle(sx, sy, 6, "pta")
            s.text(px + 4, py - 14, "P", 15, 700, "t", "start", halo=True)
            s.text(rx, ry - 14, "R", 15, 700, "t", "middle", halo=True)
            s.text(sx, sy + 24, "2P", 15, 700, "ta", "middle", halo=True)
        else:
            xp = 1.6
            yp = math.sqrt(M.fx(xp))
            s.path(pl.line_d((xp, yp), vertical=True), "la")
            (px, py), (qx, qy) = pl.pt((xp, yp)), pl.pt((xp, -yp))
            s.circle(px, py, 6.5, "ptk"); s.circle(qx, qy, 6.5, "ptk")
            s.text(px + 12, py + 5, "P", 15, 700, "t", "start", halo=True)
            s.text(qx + 12, qy + 5, "−P", 15, 700, "t", "start", halo=True)
    return s


def scatter_plot():
    return Plot(56, 20, 520, 356, 0, 96, 0, 96)


def scatter_axes(s, pl):
    s.path(f"M{pl.px0} {pl.py1 + 6}H{pl.px1}", "axis")
    s.path(f"M{pl.px0 - 6} {pl.py0}V{pl.py1}", "axis")
    for v in (0, 24, 48, 72, 96):
        s.text(pl.X(v), pl.py1 + 24, str(v), 13, 400, "tq", "middle")
        s.text(pl.px0 - 12, pl.Y(v) + 5, str(v), 13, 400, "tq", "end")
    s.text(pl.px1, pl.py1 + 44, "x", 13, 700, "tq", "end")


def fig_field():
    s = Svg("fig-field", 600, 410,
            f"The {len(M.POINTS)} whole-number solutions of y squared = x cubed - 3x + 6 mod 97, plotted for x and y from 0 "
            f"to 96. They look scattered. The pattern is mirror symmetry about the line y = 48.5: each point (x, y) has a "
            f"partner (x, 97 - y), for example (3, 11) and (3, 86). With the point at infinity, the curve has {M.ORDER} points.")
    pl = scatter_plot()
    scatter_axes(s, pl)
    s.path(f"M{pl.px0} {f(pl.Y(48.5))}H{pl.px1}", "lnd")
    for p in M.POINTS:
        s.circle(*pl.pt(p), 3.4, "ptk")
    for p in ((3, 11), (3, 86)):
        s.circle(*pl.pt(p), 9, "ringa")
    x, y = pl.pt((3, 86))
    s.text(x + 14, y + 5, "(3, 86)", 14, 700, "t", halo=True)
    x, y = pl.pt((3, 11))
    s.text(x + 14, y + 5, "(3, 11)", 14, 700, "t", halo=True)
    s.text(pl.px1 + 14, pl.Y(48.5) - 4, "mirror", 13, 700, "tq")
    s.text(pl.px1 + 14, pl.Y(48.5) + 14, "y = 48.5", 13, 700, "tq")
    return s


def fig_hops():
    s = Svg("fig-hops", 600, 410,
            "The same scattered points, faint, with G = (3, 11) and its first multiples marked: 2G = (0, 54), 3G = (30, 85), "
            "4G = (61, 42), 5G = (2, 28), 6G = (90, 13), 7G = (70, 80), 8G = (71, 29). Each step jumps to an unrelated-"
            "looking place, so seeing kG gives no hint of k.")
    pl = scatter_plot()
    scatter_axes(s, pl)
    for p in M.POINTS:
        s.circle(*pl.pt(p), 3.2, "dotq")
    pts = [pl.pt(p) for p in M.MULTS]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        s.arrow([(x1 + ux * 9, y1 + uy * 9), (x2 - ux * 9, y2 - uy * 9)], "ls", "fs", 8)
    offs = {1: (12, 16, "start"), 2: (12, -8, "start"), 3: (12, -6, "start"), 4: (12, 18, "start"),
            5: (12, 18, "start"), 6: (-12, 20, "end"), 7: (12, -6, "start"), 8: (-12, 20, "end")}
    for k, (x, y) in enumerate(pts, 1):
        s.circle(x, y, 6.5, "pta")
        dx, dy, an = offs[k]
        s.text(x + dx, y + dy, "G" if k == 1 else f"{k}G", 15, 700, "t", an, halo=True)
    return s


def fig_sizes():
    rows = M.SIZES
    s = Svg("fig-sizes", 600, 304,
            "Bar chart of key sizes for equal security, from NIST SP 800-57 Part 1. At 112-bit security: RSA 2048 bits, curve "
            "224 bits. At 128: RSA 3072, curve 256. At 192: RSA 7680, curve 384. At 256: RSA 15360, curve 512. The curve "
            "key is 9 to 30 times shorter.")
    x0, x1 = 150, 496
    scale = (x1 - x0) / 15360
    y = 30
    for sec, rsa, ec in rows:
        ecb = int(ec.split("-")[0].rstrip("+"))
        s.text(x0 - 14, y + 26, f"{sec}-bit security", 14, 700, "t", "end")
        s.rect(x0, y, rsa * scale, 18, "ba", rx=3)
        s.text(x0 + rsa * scale + 8, y + 14, f"RSA {rsa:,}", 13, 400, "t")
        s.rect(x0, y + 24, max(ecb * scale, 3), 18, "fs", rx=2)
        s.text(x0 + ecb * scale + 10, y + 38, f"curve {ecb}", 13, 700, "ta")
        y += 64
    s.path(f"M{x0} 20V{y - 10}", "axis")
    s.text(584, 60, "curve keys are 9 to 30", 15, 700, "t", "end")
    s.text(584, 80, "times shorter", 15, 700, "t", "end")
    s.text(x0, y + 6, "key size in bits, same scale for both", 13, 400, "tq")
    return s


def fig_ecdh():
    G, (a, b), A, B, S = M.GEN, (M.EA, M.EB), M.PA, M.PB, M.SA
    ab = a * b
    s = Svg("fig-ecdh", 600, 374,
            f"Diffie-Hellman on the toy curve mod 97. Everyone knows the curve and the point G = {G}. Alice keeps a = {a} and "
            f"sends A = {a}G = {A}. Bob keeps b = {b} and sends B = {b}G = {B}. Alice computes {a}B and Bob computes {b}A; "
            f"both get {S}, which is {ab}G = {ab % M.ORDER}G.")
    LX, LW, RX = 16, 200, 384
    s.text(LX + LW / 2, 26, "Alice", 16, 700, "ta", "middle")
    s.text(300, 26, "public wire", 15, 700, "t", "middle")
    s.text(RX + LW / 2, 26, "Bob", 16, 700, "tb", "middle")
    s.rect(16, 40, 568, 40, "bx", rx=10)
    s.text(300, 66, f"everyone knows the curve mod 97 and G = {G}", 15, 400, "t", "middle")
    s.rect(LX, 96, LW, 52, "bs"); s.rect(RX, 96, LW, 52, "ba")
    s.text(LX + 14, 118, "secret number", 13, 400, "tq"); s.text(LX + 14, 138, f"a = {a}", 15, 700)
    s.text(RX + 14, 118, "secret number", 13, 400, "tq"); s.text(RX + 14, 138, f"b = {b}", 15, 700)
    s.text(300, 127, "never sent", 13, 400, "tq", "middle")
    s.rect(LX, 164, LW, 72, "bx"); s.rect(RX, 164, LW, 72, "bx")
    s.text(LX + 14, 186, "public point", 13, 400, "tq"); s.text(LX + 14, 219, f"A = {a}G = {A}", 14)
    s.text(RX + 14, 186, "public point", 13, 400, "tq"); s.text(RX + 14, 219, f"B = {b}G = {B}", 14)
    s.rect(240, 166, 120, 32, "chip", rx=16); s.text(300, 187, f"A = {A}", 14, 700, "t", "middle")
    s.rect(240, 202, 120, 32, "chipa", rx=16); s.text(300, 223, f"B = {B}", 14, 700, "t", "middle")
    s.path(f"M{LX + LW} 182H240", "ls"); s.arrow([(360, 182), (RX, 182)], "ls", "fs")
    s.path(f"M{RX} 218H360", "la"); s.arrow([(240, 218), (LX + LW, 218)], "la", "fa")
    s.rect(LX, 252, LW, 62, "bs"); s.rect(RX, 252, LW, 62, "ba")
    s.text(LX + 14, 271, "Alice computes", 13, 400, "tq"); s.text(LX + 14, 301, f"{a}B = {S}", 15, 700)
    s.text(RX + 14, 271, "Bob computes", 13, 400, "tq"); s.text(RX + 14, 301, f"{b}A = {S}", 15, 700)
    s.text(300, 289, "never sent", 13, 400, "tq", "middle")
    s.rect(16, 328, 568, 34, "bx", rx=10)
    s.text(300, 350, f"both hold {S} = {ab}G; with {M.ORDER} points, {ab}G = {ab % M.ORDER}G", 14, 700, "t", "middle")
    return s


# ---- page -----------------------------------------------------------------------------------------------
def build():
    figs = dict(chord=fig_chord(), name=fig_name(), double=fig_double(), field=fig_field(), hops=fig_hops(),
                sizes=fig_sizes(), ecdh=fig_ecdh())
    R, S = M.R_HERO, M.S_HERO
    sizes_rows = "".join(
        f'<tr><td class="n">{sec}</td><td class="n">{rsa:,}</td><td class="n">{ec}</td><td class="n">{rsa / int(ec.split("-")[0].rstrip("+")):.0f}×</td></tr>'
        for sec, rsa, ec in M.SIZES)
    g, two_g = M.GEN, M.TWO_G
    body = f"""
<header class="hero">
  <div class="wrap">
    <p class="kicker">Elliptic-curve cryptography</p>
    <h1>Elliptic-curve cryptography, and why it is called that</h1>
    <p class="lede">The points on a certain kind of curve can be added together like numbers. Adding a point to itself many times is fast, and working out afterward how many times it was added is, for the curves in use, beyond any computer. That one-way step gives the same protection as RSA, the older public-key system, with keys about a twelfth the size.</p>
    <div class="btns"><a class="btn fill" href="#curve">Start reading</a><a class="btn" href="#sizes">For readers who know cryptography</a><a class="btn" href="#ecdh">Diffie-Hellman on a curve</a></div>
    {figure(figs['chord'], 'Adding two points: draw the line through them, find where it meets the curve a third time, and reflect that point across the x-axis.<span id="hc-hint" hidden> Drag P or Q along the curve, or focus one and use the arrow keys.</span>')}
  </div>
</header>

<section id="curve">
  <div class="wrap">
    <p class="num">1 · The curve</p>
    <h2>An elliptic curve is the set of points that solve y² = x³ + ax + b</h2>
    <p>Pick two numbers <span class="math">a</span> and <span class="math">b</span>. Every point <span class="math">(x, y)</span> that makes <span class="math">y² = x³ + ax + b</span> true lies on the curve. This page uses <span class="math">a = −3</span> and <span class="math">b = 6</span> throughout. Over ordinary real numbers the result is the smooth line in the figure above: it comes in from the lower right, turns at <span class="math">x ≈ {M.ROOT:.3f}</span>, and goes back out to the upper right.</p>
    <p>Because only <span class="math">y²</span> appears, the curve is mirror-symmetric across the x-axis: if <span class="math">(x, y)</span> is on it, so is <span class="math">(x, −y)</span>. One condition rules out a few bad choices of <span class="math">a</span> and <span class="math">b</span>: <span class="math">4a³ + 27b² ≠ 0</span>, which guarantees the curve has no sharp point or self-crossing. Here <span class="math">4·(−3)³ + 27·6² = {4 * M.A ** 3 + 27 * M.B ** 2}</span>.</p>
  </div>
</section>

<section id="name">
  <div class="wrap">
    <p class="num">2 · The name</p>
    <h2>The name comes from the arc length of an ellipse, and the curve is not an ellipse</h2>
    <p>Measuring the distance around an ellipse that is not a circle turns out to have no formula built from ordinary functions such as roots, powers, sines and logarithms. An ellipse twice as wide as it is tall, with half-axes 2 and 1, has a perimeter of {M.PERIM_2_1:.4f}, and that number can only be computed by approximation. The integrals that arise here, studied from the 1700s on, are called <dfn>elliptic integrals</dfn> after the ellipse where they first appeared. Their defining feature is the square root of a cubic or quartic polynomial, such as <span class="math">√(x³ + ax + b)</span>.</p>
    {figure(figs['name'], 'The curve is the graph of the square root that sits inside an elliptic integral.')}
    <p>The curve <span class="math">y² = x³ + ax + b</span> is exactly where that square root lives: on it, <span class="math">y = ±√(x³ + ax + b)</span>. The connection runs deeper. Abel and Jacobi studied the inverse functions of elliptic integrals, now called <dfn>elliptic functions</dfn>, and the Weierstrass elliptic function <span class="math">℘</span> together with its derivative satisfies <span class="math">(℘′)² = 4℘³ − g₂℘ − g₃</span>, an equation of the same form. So the curve carries the ellipse's name through two steps, and shares none of its shape.</p>
  </div>
</section>

<section id="add">
  <div class="wrap">
    <p class="num">3 · Adding points</p>
    <h2>A straight line through two points finds a third, and its reflection is their sum</h2>
    <p>Draw a straight line through two points <span class="math">P</span> and <span class="math">Q</span> on the curve. Because the equation is a cubic, the line meets the curve at exactly one more point, <span class="math">R</span>. Reflect <span class="math">R</span> across the x-axis, and the result is defined as <span class="math">P + Q</span>. In the figure at the top, <span class="math">P = (−2, 2)</span> and <span class="math">Q = (1, −2)</span>, the line meets the curve again at <span class="math">R = ({R[0]:.2f}, {R[1]:.2f})</span>, and <span class="math">P + Q = ({S[0]:.2f}, {S[1]:.2f})</span>.</p>
    <p>Two cases need their own rule. To add a point to itself there is no second point to draw through, so the line is the tangent at <span class="math">P</span>. And a point plus its mirror image has a vertical line, which meets the curve nowhere else; the sum is defined as an extra point, the <dfn>point at infinity</dfn> <span class="math">O</span>, which plays the part of zero: <span class="math">P + O = P</span>.</p>
    {figure(figs['double'], 'Left: the tangent rule gives 2P. Right: the vertical line gives O, the zero of this addition.')}
    <p>This addition behaves like ordinary addition. The order does not matter, <span class="math">P + Q = Q + P</span>; grouping does not matter, <span class="math">(P + Q) + T = P + (Q + T)</span>; and every point has a negative, its mirror image: <span class="math">−(x, y) = (x, −y)</span>. The geometry turns into formulas. For two different points, the slope is <span class="math">λ = (y₂ − y₁) / (x₂ − x₁)</span>; for doubling, <span class="math">λ = (3x₁² + a) / (2y₁)</span>. Then</p>
    <div class="eq">x₃ = λ² − x₁ − x₂<br>y₃ = λ(x₁ − x₃) − y₁</div>
  </div>
</section>

<section id="field">
  <div class="wrap">
    <p class="num">4 · Whole numbers only</p>
    <h2>Over whole numbers mod a prime, the curve becomes a scatter of points</h2>
    <p>Cryptography cannot use real numbers, which need infinite precision. It uses the same equation with whole numbers from 0 to <span class="math">p − 1</span>, keeping only remainders after division by a prime <span class="math">p</span> (the same "mod" as on <a href="{DH}">the Diffie-Hellman page</a>). With <span class="math">p = 97</span>, the equation <span class="math">y² = x³ − 3x + 6 (mod 97)</span> has {len(M.POINTS)} solutions. Adding the point at infinity makes {M.ORDER}, a prime number.</p>
    {figure(figs['field'], 'The same equation as the smooth curve, solved in whole numbers mod 97. The mirror symmetry survives: −y becomes 97 − y.')}
    <p>The addition formulas carry over unchanged, with one adjustment: division becomes multiplication by an inverse mod 97. For example, doubling <span class="math">G = {g}</span> needs <span class="math">λ = (3·3² − 3) / (2·11) = {M.NUM_2G} / {M.DEN_2G}</span>. The inverse of {M.DEN_2G} mod 97 is {M.INV_DEN}, because <span class="math">{M.DEN_2G}·{M.INV_DEN} = {M.DEN_2G * M.INV_DEN} = {M.DEN_2G * M.INV_DEN // 97}·97 + 1</span>. So <span class="math">λ = {M.NUM_2G}·{M.INV_DEN} mod 97 = {M.LAM_2G}</span>, and the formulas give <span class="math">2G = {two_g}</span>.</p>
  </div>
</section>

<section id="multiply">
  <div class="wrap">
    <p class="num">5 · The one-way step</p>
    <h2>Adding a point to itself k times is fast; recovering k is the hard problem</h2>
    <p>Write <span class="math">kG</span> for <span class="math">G + G + … + G</span>, with <span class="math">k</span> copies. This is <dfn>scalar multiplication</dfn>, and <span class="math">k</span> is the <dfn>scalar</dfn>. Computing it does not take <span class="math">k</span> additions. Doubling repeatedly gives <span class="math">2G, 4G, 8G, …</span>, and adding the right ones together reaches any <span class="math">k</span> with at most two operations per binary digit, so a 256-bit <span class="math">k</span> costs a few hundred operations.</p>
    {figure(figs['hops'], 'The first eight multiples of G on the mod-97 curve. Each step lands somewhere that gives no hint of the step count.')}
    <p>Going backward, from <span class="math">kG</span> to <span class="math">k</span>, is the <dfn>elliptic-curve discrete logarithm problem</dfn>. On the toy curve someone can try all {M.ORDER - 1} values. On a real curve the number of points is roughly <span class="math">2²⁵⁶</span>, and the best known method still has to take on the order of <span class="math">2¹²⁸</span> steps. That is the source of the shorter keys: a 256-bit curve key resists attack about as well as a 3072-bit RSA key, because RSA and ordinary Diffie-Hellman can be attacked with cleverer methods that have no counterpart on a well-chosen curve.</p>
  </div>
</section>

<section id="sizes" class="expert-start">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">6 · Key sizes</p>
    <h2>A 256-bit curve matches 3072-bit RSA because the best attack on a curve is generic</h2>
    <p>For RSA and for Diffie-Hellman mod <span class="math">p</span>, the general number field sieve runs in subexponential time, <span class="math">L_N[1/3, (64/9)^(1/3)]</span> in the usual notation, which written out is</p>
    <p class="eq">exp((64/9)^(1/3) · (ln N)^(1/3) · (ln ln N)^(2/3))</p>
    <p>The modulus therefore has to grow quickly with the security target. For a prime-order elliptic-curve group with no special structure, the best known attack is Pollard's rho, a generic method that needs about <span class="math">√(πn/4)</span> group operations for a group of order <span class="math">n</span>. For the subgroup of Curve25519 (section 7) that is <span class="math">2<sup>{M.RHO_25519:.1f}</sup></span> operations; for the NIST curve P-256, <span class="math">2<sup>{M.RHO_P256:.1f}</sup></span>. Security in bits is about half the key length in bits, so a 256-bit curve gives about 128 bits of security.</p>
    {figure(figs['sizes'], 'Key sizes for equal security, drawn to one scale. Source: NIST SP 800-57 Part 1 Rev. 5, Table 2.')}
    <div class="tw"><table><thead><tr><th>Security strength (bits)</th><th>RSA modulus (bits)</th><th>Elliptic-curve key (bits)</th><th>RSA modulus ÷ shortest curve key</th></tr></thead><tbody>{sizes_rows}</tbody></table></div>
    <p>On the wire the difference is larger still. An X25519 public key is {M.X25519_PUB} bytes, a P-256 public point is {M.P256_COMP} bytes compressed or {M.P256_UNCOMP} uncompressed, and an RSA-3072 modulus alone is {M.RSA3072_MOD} bytes.</p>
    <p>"No special structure" excludes known weak classes: <dfn>anomalous</dfn> curves, whose number of points equals <span class="math">p</span> (solved in polynomial time by Smart's attack), and curves with a small <dfn>embedding degree</dfn>, such as supersingular curves, whose discrete logs map into a finite field by the Menezes-Okamoto-Vanstone (MOV) attack. The toy curve has {M.ORDER} points over a field of 97 elements, so it is not anomalous.</p>
  </div>
</section>

<section id="curves">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">7 · Two named curves</p>
    <h2>Two curves in wide use: Curve25519 and P-256</h2>
    <div class="tw"><table><thead><tr><th></th><th>Curve25519 (X25519)</th><th>P-256 (secp256r1)</th></tr></thead><tbody>
      <tr><td>Equation</td><td class="mono">y² = x³ + 486662x² + x</td><td class="mono">y² = x³ − 3x + b</td></tr>
      <tr><td>Form</td><td>Montgomery</td><td>short Weierstrass</td></tr>
      <tr><td>Field prime</td><td class="mono">2²⁵⁵ − 19</td><td class="mono">2²⁵⁶ − 2²²⁴ + 2¹⁹² + 2⁹⁶ − 1</td></tr>
      <tr><td>Base point</td><td>x = 9</td><td>a fixed point G</td></tr>
      <tr><td>Group order</td><td>8 · ℓ, with <code>ℓ = 2²⁵² + 27742317777372353535851937790883648493</code></td><td>n, prime (cofactor 1)</td></tr>
      <tr><td>Defined in</td><td>Bernstein, 2006; RFC 7748</td><td>NIST SP 800-186 (earlier FIPS 186), SEC 2</td></tr>
      <tr><td>Used in</td><td>TLS 1.3, SSH, WireGuard, age, Signal</td><td>TLS, WebAuthn, smart cards, goat's current envelope for sealed data (<code>v1-ecdh-p256</code>)</td></tr>
    </tbody></table></div>
    <p>For P-256, <code>b = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b</code>. The curve is in short Weierstrass form, the form used on this page, with the same <span class="math">a = −3</span> as the toy curve; that choice speeds up point doubling.</p>
    <p>Curve25519 is written in Montgomery form, <span class="math">By² = x³ + Ax² + x</span> with <span class="math">A = 486662</span> and <span class="math">B = 1</span>, which a change of variables converts to short Weierstrass form. X25519, the Diffie-Hellman function defined in RFC 7748, uses only x-coordinates and computes <span class="math">kP</span> with the Montgomery ladder, which runs the same sequence of operations for every scalar. It also fixes three bits of every private scalar ("clamping"): the low three bits are cleared, so the scalar is a multiple of the cofactor 8 and any small-order part of the input point drops out; bit 255 is cleared and bit 254 set, so every scalar has the same bit length.</p>
  </div>
</section>

<section id="ecdh">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">8 · Elliptic-curve Diffie-Hellman (ECDH)</p>
    <h2>Elliptic-curve Diffie-Hellman is Diffie-Hellman with points in place of powers</h2>
    <p><a href="{DH}">Diffie-Hellman</a> works in any group where the discrete logarithm is hard. On a curve, <span class="math">gᵃ mod p</span> becomes <span class="math">aG</span>. Alice publishes <span class="math">A = aG</span>, Bob publishes <span class="math">B = bG</span>, and both compute <span class="math">abG</span>: Alice as <span class="math">aB</span>, Bob as <span class="math">bA</span>. The security argument is the elliptic-curve version of computational Diffie-Hellman: from <span class="math">G</span>, <span class="math">aG</span> and <span class="math">bG</span>, computing <span class="math">abG</span> is hard.</p>
    {figure(figs['ecdh'], 'The exchange on the toy curve. Only the curve, G and the two public points cross the wire.')}
    <p>In practice the shared value is the x-coordinate of <span class="math">abG</span>, passed through a key-derivation function such as HKDF (RFC 5869). A receiver of a P-256 point checks that it lies on the curve before using it; skipping that check lets an attacker send points on weaker curves and learn the private key a few bits at a time (an invalid-curve attack). X25519 needs no such check, because Curve25519 is twist-secure: any 32-byte input names an x-coordinate on either the curve or its twist, a companion curve, and both have a large prime-order subgroup. RFC 7748 lets a protocol reject an all-zero output, which only an input of small order produces.</p>
  </div>
</section>

<section id="quantum">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">9 · Quantum computers</p>
    <h2>Shor's algorithm breaks curves and RSA alike</h2>
    <p>A large fault-tolerant quantum computer running Shor's algorithm would solve the elliptic-curve discrete logarithm, ordinary discrete logarithms and factoring in polynomial time, so no curve size protects against it. That is why current key exchanges such as X25519MLKEM768 combine X25519 with the lattice-based ML-KEM; the combination stays secure while either half holds (<a href="{HYBRID}#pq">hybrid encryption, post-quantum section</a>).</p>
  </div>
</section>

<section id="next">
  <div class="wrap">
    <p class="num">Read next</p>
    <h2>Where this goes</h2>
    <p><a href="{DH}">Diffie-Hellman: agreeing on a secret in public</a>: the exchange that ECDH runs on a curve, worked with small numbers.</p>
    <p><a href="{HYBRID}">Hybrid encryption: one message, encrypted once, readable by many people</a>: how X25519 and P-256 lock a content key for each reader.</p>
    <p><a href="{SECURITY}">goat security: hard to get into, easy to rebuild</a>: where goat uses Curve25519: in its mesh tunnels and in the data it seals for named readers.</p>
  </div>
</section>
"""
    cfg = dict(box=HERO_BOX, a=M.A, b=M.B, root=M.ROOT, xmax=M.x_at_height(HERO_BOX[7]),
               P=list(M.P_HERO), Q=list(M.Q_HERO))
    script = INTERACTIVE.replace("__CFG__", json.dumps(cfg))
    out = page("Elliptic-curve cryptography, and why it is called that",
               "What an elliptic curve is, why it is named after the ellipse, how points are added, the same curve over a "
               "finite field, scalar multiplication and the discrete logarithm, key sizes against RSA, Curve25519 and P-256, "
               "and ECDH.", body, script,
               search="An illustrated explainer of elliptic-curve cryptography and the origin of its name in elliptic integrals. The reader drags two points on a plotted curve to see chord-and-tangent addition, then sees the curve mod 97 as a scatter of points, scalar multiplication, a key-size chart against RSA, Curve25519 and P-256, and elliptic-curve Diffie-Hellman. Line figures on a pale sheet, light and dark.")
    write_or_check(os.path.join(HERE, "index.html"), out)


INTERACTIVE = r"""
(function () {
  var C = __CFG__, bx = C.box, px0 = bx[0], py0 = bx[1], px1 = bx[2], py1 = bx[3], x0 = bx[4], x1 = bx[5], y0 = bx[6], y1 = bx[7];
  var svg = document.getElementById('fig-chord'); if (!svg) return;
  document.getElementById('hc-hint').hidden = false;
  function X(x) { return px0 + (x - x0) * (px1 - px0) / (x1 - x0); }
  function Y(y) { return py1 - (y - y0) * (py1 - py0) / (y1 - y0); }
  function fx(x) { return x * x * x + C.a * x + C.b; }
  function onCurve(x, sign) { x = Math.max(C.root + 1e-4, Math.min(C.xmax, x)); return [x, sign * Math.sqrt(Math.max(fx(x), 0))]; }
  var pts = { P: C.P.slice(), Q: C.Q.slice() };
  function el(id) { return document.getElementById(id); }
  function put(name, p, show) {
    var c = el('hc-' + name), t = el('hc-t' + name), vis = show && p[1] >= y0 && p[1] <= y1 && p[0] <= x1;
    c.style.display = t.style.display = vis ? '' : 'none';
    if (!vis) return;
    var x = X(p[0]), y = Y(p[1]);
    c.setAttribute('cx', x); c.setAttribute('cy', y);
    var right = x < (px0 + px1) / 2;
    t.setAttribute('x', right ? x + 16 : x - 16); t.setAttribute('text-anchor', right ? 'start' : 'end');
    t.setAttribute('y', y + (p[1] >= 0 ? -12 : 22));
  }
  function clipLine(p, lam) {
    var a = [x0, lam * (x0 - p[0]) + p[1]], b = [x1, lam * (x1 - p[0]) + p[1]];
    function cl(u, v) {
      if (u[1] > y1 || u[1] < y0) { var lim = u[1] > y1 ? y1 : y0, t = (lim - u[1]) / (v[1] - u[1]); return [u[0] + t * (v[0] - u[0]), lim]; }
      return u;
    }
    var a2 = cl(a, b), b2 = cl(b, a);
    return 'M' + X(a2[0]) + ' ' + Y(a2[1]) + 'L' + X(b2[0]) + ' ' + Y(b2[1]);
  }
  function draw() {
    var P = pts.P, Q = pts.Q, lam, R = null, S = null, chord = el('hc-chord'), refl = el('hc-refl'), sumT = el('hc-tS');
    put('P', P, true); put('Q', Q, true);
    el('hc-hP').setAttribute('cx', X(P[0])); el('hc-hP').setAttribute('cy', Y(P[1]));
    el('hc-hQ').setAttribute('cx', X(Q[0])); el('hc-hQ').setAttribute('cy', Y(Q[1]));
    if (Math.abs(P[0] - Q[0]) < 1e-3 && Math.abs(P[1] + Q[1]) < 1e-3) {
      chord.setAttribute('d', 'M' + X(P[0]) + ' ' + py0 + 'V' + py1); refl.setAttribute('d', '');
      put('R', [0, 0], false); put('S', [0, 0], false); return;
    }
    if (Math.abs(P[0] - Q[0]) < 1e-3) lam = (3 * P[0] * P[0] + C.a) / (2 * P[1]); else lam = (Q[1] - P[1]) / (Q[0] - P[0]);
    var x3 = lam * lam - P[0] - Q[0], y3 = lam * (P[0] - x3) - P[1];
    R = [x3, -y3]; S = [x3, y3];
    chord.setAttribute('d', clipLine(P, lam));
    var both = R[1] >= y0 && R[1] <= y1 && S[1] >= y0 && S[1] <= y1 && x3 <= x1;
    refl.setAttribute('d', both ? 'M' + X(R[0]) + ' ' + Y(R[1]) + 'L' + X(S[0]) + ' ' + Y(S[1]) : '');
    put('R', R, true); put('S', S, true);
  }
  function toData(evt) {
    var m = svg.getScreenCTM().inverse(), q = new DOMPoint(evt.clientX, evt.clientY).matrixTransform(m);
    return [x0 + (q.x - px0) * (x1 - x0) / (px1 - px0), y0 + (py1 - q.y) * (y1 - y0) / (py1 - py0)];
  }
  ['P', 'Q'].forEach(function (name) {
    var h = el('hc-h' + name), dragging = false;
    h.addEventListener('pointerdown', function (e) { dragging = true; h.setPointerCapture(e.pointerId); e.preventDefault(); });
    h.addEventListener('pointermove', function (e) {
      if (!dragging) return; var d = toData(e); pts[name] = onCurve(d[0], d[1] >= 0 ? 1 : -1); draw();
    });
    h.addEventListener('pointerup', function () { dragging = false; });
    h.addEventListener('keydown', function (e) {
      var p = pts[name], sign = p[1] >= 0 ? 1 : -1, step = 0.05;
      if (e.key === 'ArrowRight') pts[name] = onCurve(p[0] + step, sign);
      else if (e.key === 'ArrowLeft') pts[name] = onCurve(p[0] - step, sign);
      else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') pts[name] = onCurve(p[0], -sign);
      else return;
      e.preventDefault(); draw();
    });
  });
  svg.style.touchAction = 'none';
})();
"""

if __name__ == "__main__":
    build()
    for k, v in M.FACTS.items():
        print(f"{k}: {v}")
