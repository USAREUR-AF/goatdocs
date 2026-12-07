"""The position figure. Above: one boundary with a single door, and inside it one fully connected network
whose links are all alike, a few carrying an application's own lock. Below: open space with no boundary
anywhere. Scans from the internet come in from the top and stop in empty space with no answer; small
separate groups spread over the space, mostly joined into one network; every link is dashed or dotted in
its own colour and carries its own key, and two links are broken because no rule allows them.
Fixed layout; colours are the page's tokens plus eight link tones."""
import itertools, math

STYLE = """<style>
.pf{--l0:#1f8a55;--l1:#11868c;--l2:#2a6fc0;--l3:#6b8f1a;--l4:#5c7183;--l5:#0f7460;--l6:#2f8fb8;--l7:#7f8f2a;--pf-net:#e4e6da;--pf-zone:#e6ecdf;--pf-one:#4d564f;--pf-scan:#8a917f}
@media (prefers-color-scheme: dark){.pf{--l0:#6fd39a;--l1:#4fc3c8;--l2:#6aa9ee;--l3:#a7d15a;--l4:#9fb4c6;--l5:#3fae86;--l6:#8fd0f0;--l7:#c5d98a;--pf-net:#232a20;--pf-zone:#1c2619;--pf-one:#b9c0b8;--pf-scan:#7d866e}}
.pf text{font-family:var(--sans)}
</style>"""
DASH = ["2 6", "9 5", "1 5", "12 4 2 4", "5 4", "3 3", "14 5", "7 3 1 3"]
ALT = ("Two drawings, one above the other. Above, a few fixed boundaries: one closed boundary with a single "
       "door to the public internet, and one path in through it; inside, every party is joined to every other "
       "by the same solid grey line, and three of those lines carry a padlock added by an application. Inside "
       "a boundary everything is trusted, and one way in reaches all of it. Below, no inside and no outside: "
       "open space with no boundary drawn anywhere; scans from the internet come in from the top and stop in "
       "empty space with no answer, because nothing listens; small separate groups of parties spread across "
       "the space, most joined into one network by bridging links and one group standing apart; every link is "
       "dotted or dashed in its own colour and carries its own small key, and two links are broken because no "
       "rule allows them. Each connection has its own keys and its own rule. No rule, no connection.")


def _lock(o, x, y, stroke, fill):
    o.append(f'<g transform="translate({x:.1f} {y:.1f})"><circle r="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
             f'<rect x="-5" y="-1.5" width="10" height="8" rx="2" fill="{stroke}"/>'
             f'<path d="M-3.1 -1.5 v-2.6 a3.1 3.1 0 0 1 6.2 0 v2.6" fill="none" stroke="{stroke}" stroke-width="1.9"/></g>')


def _key(o, x, y, col, s):
    """A small key on a paper disc, s = disc radius."""
    k = s / 8.0
    o.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})"><circle r="8" fill="var(--paper)" stroke="{col}" stroke-width="1.6"/>'
             f'<circle cx="-2.7" cy="0" r="2.3" fill="none" stroke="{col}" stroke-width="1.7"/>'
             f'<path d="M-0.4 0 H5 M3.2 0 V2.5 M4.9 0 V2" fill="none" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/></g>')


def _edge_colours(n_nodes, links):
    """Each link gets a colour no other link at either of its ends has, and a colour+pattern pair no other link has."""
    used = {i: set() for i in range(n_nodes)}
    count = [0] * 8
    out = []
    for a, b in links:
        free = [c for c in range(8) if c not in used[a] and c not in used[b]]
        c = min(free, key=lambda c: (count[c], c))
        used[a].add(c); used[b].add(c)
        out.append((c, (count[c] * 3 + c) % 8))
        count[c] += 1
    assert len(set(out)) == len(out), "two links share a colour and pattern"
    return out


def _seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def _fig(w, top_n, clusters, bridges, refused, refused_label, probes, cap_top, cap_bot, ts, cs, ss, band_h, top_h,
         scan_h, bot_h, r, key_r):
    INK, QUIET, PAPER = "var(--ink)", "var(--quiet)", "var(--paper)"
    o = []
    pad = 16 if w < 600 else 24
    bs = max(14, cs * 0.86)

    def caption(y, lines):
        for i, ln in enumerate(lines):
            o.append(f'<text x="{pad}" y="{y + i * cs * 1.35:.0f}" font-size="{cs}" fill="{QUIET}">{ln}</text>')

    # ---- above: one boundary, one door, everything alike inside ------------------------------------------
    y = ts + 8
    o.append(f'<text x="{pad}" y="{y}" font-size="{ts}" font-weight="700" fill="{INK}">A few fixed boundaries</text>')
    y += 16
    o.append(f'<rect x="0" y="{y}" width="{w}" height="{band_h}" fill="var(--pf-net)"/>')
    o.append(f'<text x="{pad}" y="{y + band_h * 0.5 + bs * 0.36:.0f}" font-size="{bs:.1f}" fill="{QUIET}" letter-spacing="1.4">THE PUBLIC INTERNET</text>')
    by = y + band_h + 40
    bx, bw, bh = (w * 0.2, w * 0.6, top_h) if w > 600 else (pad, w - 2 * pad, top_h)
    gx = bx + bw / 2
    o.append(f'<rect x="{bx:.0f}" y="{by}" width="{bw:.0f}" height="{bh}" rx="30" fill="var(--pf-zone)" stroke="{INK}" stroke-width="5"/>')
    o.append(f'<rect x="{gx - 22:.0f}" y="{by - 6}" width="44" height="12" fill="var(--pf-zone)"/>')
    o.append(f'<path d="M{gx - 22:.0f} {by - 11} v22 M{gx + 22:.0f} {by - 11} v22" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    cx, cy, rx, ry = gx, by + bh / 2 + 14, bw * 0.38, bh * 0.33
    T = [(cx + rx * math.cos(math.radians(k * 360 / top_n - 90)), cy + ry * math.sin(math.radians(k * 360 / top_n - 90))) for k in range(top_n)]
    for a, b in itertools.combinations(range(top_n), 2):
        o.append(f'<line x1="{T[a][0]:.1f}" y1="{T[a][1]:.1f}" x2="{T[b][0]:.1f}" y2="{T[b][1]:.1f}" stroke="var(--pf-one)" stroke-width="1.6"/>')
    # the one way in: from the internet, through the door, to the first party, which reaches every other
    ay0, ay1 = y + band_h + 4, T[0][1] - r - 4
    o.append(f'<line x1="{gx:.1f}" y1="{ay0}" x2="{gx:.1f}" y2="{ay1:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    o.append(f'<path d="M{gx - 7:.1f} {ay1 - 10:.1f} L{gx:.1f} {ay1:.1f} L{gx + 7:.1f} {ay1 - 10:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    for a, b in ((1, 2), (top_n // 2, top_n // 2 + 1), (top_n - 2, top_n - 1)):
        _lock(o, (T[a][0] + T[b][0]) / 2, (T[a][1] + T[b][1]) / 2, "var(--pf-one)", "var(--pf-zone)")
    for x, yy in T:
        o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r}" fill="{INK}"/>')
    y = by + bh + 16 + cs
    caption(y, cap_top)
    y += len(cap_top) * cs * 1.35 + 40

    # ---- below: open space; scans get no answer; small groups, every link its own -------------------------
    y += ts
    o.append(f'<text x="{pad}" y="{y:.0f}" font-size="{ts}" font-weight="700" fill="{INK}">No inside, no outside</text>')
    top = y + 14                       # the panel's top edge: nothing is drawn along it
    g = top + scan_h                   # the groups' origin
    P, idx, k = [], [], 0
    for cxn, cyn, offs in clusters:
        idx.append(list(range(k, k + len(offs)))); k += len(offs)
        P += [(cxn + ox, g + cyn + oy) for ox, oy in offs]
    L = []
    for grp in idx:
        L += list(zip(grp, grp[1:]))
        if len(grp) >= 3: L.append((grp[0], grp[-1]))

    def closest(ca, cb):
        return min(((i, j) for i in idx[ca] for j in idx[cb]), key=lambda p: math.dist(P[p[0]], P[p[1]]))
    nb = len(L)
    L += [closest(ca, cb) for ca, cb in bridges]
    cols = _edge_colours(len(P), L)
    for n, ((a, b), (c, d)) in enumerate(zip(L, cols)):
        wdt = 3.4 if n >= nb else 2.8
        o.append(f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" stroke="var(--l{c})" stroke-width="{wdt}" stroke-dasharray="{DASH[d]}" stroke-linecap="round"/>')
    for n, (a, b) in enumerate(L):
        assert math.dist(P[a], P[b]) >= 2 * (r + key_r) + 16, f"link {n} too short for its key"
        _key(o, (P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2, f"var(--l{cols[n][0]})", key_r)
    # refused: no rule, so the link is broken where it would meet
    segs = [(P[a], P[b]) for a, b in L]
    for m, (ca, cb) in enumerate(refused):
        a, b = closest(ca, cb)
        segs.append((P[a], P[b]))
        (x1, y1), (x2, y2) = P[a], P[b]
        L_ = math.dist(P[a], P[b]); ux, uy = (x2 - x1) / L_, (y2 - y1) / L_
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        for s in (-1, 1):
            ex, ey = mx + s * 11 * ux, my + s * 11 * uy
            sx, sy = (x1, y1) if s < 0 else (x2, y2)
            o.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{QUIET}" stroke-width="2" stroke-dasharray="2 5" stroke-linecap="round"/>')
            o.append(f'<line x1="{ex - 8 * uy:.1f}" y1="{ey + 8 * ux:.1f}" x2="{ex + 8 * uy:.1f}" y2="{ey - 8 * ux:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        dx, dy, anchor = refused_label[m]
        o.append(f'<text x="{mx + dx:.0f}" y="{my + dy:.0f}" font-size="{ss}" fill="{INK}" font-style="italic" text-anchor="{anchor}">no rule</text>')
    for x, yy in P:
        o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r}" fill="{INK}" stroke="{PAPER}" stroke-width="3"/>')
        assert pad <= x - r and x + r <= w - pad, "a node is cut off at the side"
    # scans from the internet: they come in from the top edge and stop in empty space; nothing answers
    SCAN = "var(--pf-scan)"
    for n, (x0, x1, y1, lab) in enumerate(probes):
        ye = g + y1
        tip = (x1, ye)
        L_ = math.dist((x0, top + 4), tip); ux, uy = (x1 - x0) / L_, (ye - top - 4) / L_
        ring = (x1 + 11 * ux, ye + 11 * uy)
        for pt in P:
            assert min(math.dist(pt, tip), math.dist(pt, ring)) > r + 30, f"scan {n} ends near a party"
        for sa, sb in segs:
            assert min(_seg_dist(tip, sa, sb), _seg_dist(ring, sa, sb)) > 24, f"scan {n} ends near a link"
            for t in (0.25, 0.5, 0.75):
                q = (x0 + (x1 - x0) * t, top + 4 + (ye - top - 4) * t)
                assert _seg_dist(q, sa, sb) > 12, f"scan {n} crosses a link"
        o.append(f'<line x1="{x0:.1f}" y1="{top + 4:.1f}" x2="{x1:.1f}" y2="{ye:.1f}" stroke="{SCAN}" stroke-width="1.6" stroke-dasharray="1 4" stroke-linecap="round"/>')
        hx, hy = x1 - 7 * ux, ye - 7 * uy
        o.append(f'<path d="M{hx - 5 * uy - 2 * ux:.1f} {hy + 5 * ux - 2 * uy:.1f} L{x1:.1f} {ye:.1f} L{hx + 5 * uy - 2 * ux:.1f} {hy - 5 * ux - 2 * uy:.1f}" fill="none" stroke="{SCAN}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
        # the no-answer mark: an empty ring with a slash, just past the tip
        nx, ny = ring
        o.append(f'<g transform="translate({nx:.1f} {ny:.1f})" fill="none" stroke="{SCAN}" stroke-width="1.6"><circle r="5.5"/><path d="M-3.9 3.9 L3.9 -3.9"/></g>')
        if lab:
            side = 1 if lab == "right" else -1
            o.append(f'<text x="{nx + side * 11:.0f}" y="{ny + ss * 0.34:.0f}" font-size="{ss}" fill="{QUIET}" font-style="italic" text-anchor="{"start" if side > 0 else "end"}">no answer</text>')
    x0 = probes[0][0]
    fits = x0 + 10 + ss * 0.52 * 23 <= w - pad          # 23 characters; else the label goes left of the scan
    o.append(f'<text x="{x0 + (10 if fits else -10):.0f}" y="{top + ss * 0.9:.0f}" font-size="{ss}" fill="{QUIET}" text-anchor="{"start" if fits else "end"}">scans from the internet</text>')
    y = g + bot_h + cs + 6
    caption(y, cap_bot)
    h = y + len(cap_bot) * cs * 1.35
    return w, round(h), "\n".join(o)


def _tri(s=36): return [(-s, s * 0.55), (0, -s * 0.75), (s, s * 0.55)]
def _quad(s=36): return [(-s, -s * 0.7), (s * 0.8, -s * 0.85), (s, s * 0.6), (-s * 0.7, s * 0.75)]
def _pair(s=30): return [(-s, s * 0.35), (s, -s * 0.35)]

CAP_TOP = "Inside a boundary, everything is trusted. One way in reaches all of it."
CAP_BOT = "Each connection has its own keys and its own rule. No rule, no connection."


def position_svg(wide=True):
    if wide:
        # 0 A, 1 B, 2 C, 3 D, 4 E, 5 F joined into one network; 6 G stands apart
        clusters = [(130, 70, _quad(50)), (390, 150, _tri(50)), (600, 50, _quad(50)), (870, 120, _tri(50)),
                    (190, 250, _tri(50)), (580, 270, _quad(50)), (930, 290, _pair(44))]
        bridges = [(0, 1), (0, 4), (1, 2), (1, 5), (2, 3), (4, 5)]
        refused = [(6, 3), (6, 5)]
        probes = [(300, 290, 40, "right"), (760, 740, 10, "right"), (1030, 1010, 70, "left")]
        w, h, body = _fig(1120, 9, clusters, bridges, refused, refused_label=[(20, 10, "start"), (0, -14, "middle")],
                          probes=probes, cap_top=[CAP_TOP], cap_bot=[CAP_BOT],
                          ts=22, cs=16.5, ss=14, band_h=44, top_h=236, scan_h=70, bot_h=330, r=9, key_r=8)
        cls = "viz wide pf"
    else:
        # a staggered grid of two columns
        clusters = [(96, 40, _tri(40)), (350, 140, _quad(40)), (110, 225, _quad(40)),
                    (352, 305, _tri(40)), (100, 390, _tri(40)), (330, 460, _quad(40)), (110, 540, _pair(36))]
        bridges = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (4, 5), (3, 5)]
        refused = [(6, 4), (6, 5)]
        probes = [(300, 330, 40, "right")]
        w, h, body = _fig(464, 7, clusters, bridges, refused, refused_label=[(-14, 5, "end"), (6, 22, "start")],
                          probes=probes,
                          cap_top=["Inside a boundary, everything is trusted.", "One way in reaches all of it."],
                          cap_bot=["Each connection has its own keys and its own rule.", "No rule, no connection."],
                          ts=17, cs=14, ss=14, band_h=38, top_h=250, scan_h=70, bot_h=575, r=8, key_r=9)
        cls = "viz narrow pf"
    alt = ALT.replace('"', "&quot;")
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}">\n{body}\n</svg>'


def position_figure():
    return STYLE + "\n" + position_svg(True) + "\n" + position_svg(False)
