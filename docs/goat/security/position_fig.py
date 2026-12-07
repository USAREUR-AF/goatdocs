"""The position figure. Above: one boundary with a single door, and inside it one fully connected network
whose links are all alike, a few carrying an application's own lock. Below: a network the internet cannot
see at all, made of small separate groups that are mostly joined into one, where every link is its own
colour and pattern, a few show their own key, and two are refused because no rule allows them.
Fixed layout; colours are the page's tokens plus eight link tones."""
import itertools, math

STYLE = """<style>
.pf{--l0:#1f8a55;--l1:#11868c;--l2:#2a6fc0;--l3:#6b8f1a;--l4:#5c7183;--l5:#0f7460;--l6:#2f8fb8;--l7:#7f8f2a;--pf-net:#e4e6da;--pf-zone:#e6ecdf;--pf-one:#4d564f}
@media (prefers-color-scheme: dark){.pf{--l0:#6fd39a;--l1:#4fc3c8;--l2:#6aa9ee;--l3:#a7d15a;--l4:#9fb4c6;--l5:#3fae86;--l6:#8fd0f0;--l7:#c5d98a;--pf-net:#232a20;--pf-zone:#1c2619;--pf-one:#b9c0b8}}
.pf text{font-family:var(--sans)}
</style>"""
DASH = ["2 6", "9 5", "1 5", "12 4 2 4", "5 4", "3 3", "14 5", "7 3 1 3"]
ALT = ("Two drawings, one above the other. Above, a few fixed boundaries: one closed boundary with a single "
       "door to the public internet, and one path in through it; inside, every party is joined to every other "
       "by the same solid grey line, and three of those lines carry a padlock added by an application. Inside "
       "a boundary everything is trusted, and one way in reaches all of it. Below, no inside and no outside: "
       "the public internet ends at an unbroken edge and nothing listens to it; below it, small separate groups "
       "of parties, most joined into one network by a few links and one group standing apart; every link is "
       "dotted or dashed in its own colour, a few show their own key, and two are cut because no rule allows "
       "them. Each connection has its own keys and its own rule.")


def _lock(o, x, y, stroke, fill):
    o.append(f'<g transform="translate({x:.1f} {y:.1f})"><circle r="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
             f'<rect x="-5" y="-1.5" width="10" height="8" rx="2" fill="{stroke}"/>'
             f'<path d="M-3.1 -1.5 v-2.6 a3.1 3.1 0 0 1 6.2 0 v2.6" fill="none" stroke="{stroke}" stroke-width="1.9"/></g>')


def _key(o, x, y, col):
    o.append(f'<g transform="translate({x:.1f} {y:.1f})"><circle r="12.5" fill="var(--paper)" stroke="{col}" stroke-width="2.2"/>'
             f'<circle cx="-3.6" cy="0" r="3.4" fill="none" stroke="{col}" stroke-width="2.2"/>'
             f'<path d="M-0.2 0 H7 M4.4 0 V3.6 M6.6 0 V2.8" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/></g>')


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


def _fig(w, top_n, clusters, bridges, refused, keyed, label_refused, cap_top, cap_bot, ts, cs, band_h, top_h, bot_h, r):
    INK, QUIET, PAPER = "var(--ink)", "var(--quiet)", "var(--paper)"
    o = []
    pad = 16 if w < 600 else 24
    bs = max(14, cs * 0.86)

    def band(y, sealed):
        o.append(f'<rect x="0" y="{y}" width="{w}" height="{band_h}" fill="var(--pf-net)"/>')
        o.append(f'<text x="{pad}" y="{y + band_h * 0.5 + bs * 0.36:.0f}" font-size="{bs:.1f}" fill="{QUIET}" letter-spacing="1.4">THE PUBLIC INTERNET</text>')
        if sealed:
            o.append(f'<line x1="0" y1="{y + band_h}" x2="{w}" y2="{y + band_h}" stroke="{INK}" stroke-width="5"/>')
            o.append(f'<text x="{w - pad}" y="{y + band_h * 0.5 + bs * 0.36:.0f}" font-size="{bs:.1f}" fill="{INK}" text-anchor="end" font-style="italic">nothing listens</text>')

    def caption(y, lines):
        for i, ln in enumerate(lines):
            o.append(f'<text x="{pad}" y="{y + i * cs * 1.35:.0f}" font-size="{cs}" fill="{QUIET}">{ln}</text>')

    # ---- above: one boundary, one door, everything alike inside ------------------------------------------
    y = ts + 8
    o.append(f'<text x="{pad}" y="{y}" font-size="{ts}" font-weight="700" fill="{INK}">A few fixed boundaries</text>')
    y += 16
    band(y, False)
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
    y += len(cap_top) * cs * 1.35 + 22
    o.append(f'<line x1="0" y1="{y:.0f}" x2="{w}" y2="{y:.0f}" stroke="var(--rule)" stroke-width="1.5"/>')

    # ---- below: hidden; small groups, every link its own ------------------------------------------------
    y += ts + 18
    o.append(f'<text x="{pad}" y="{y:.0f}" font-size="{ts}" font-weight="700" fill="{INK}">No inside, no outside</text>')
    y += 16
    band(y, True)
    g = y + band_h + 54
    P, idx, k = [], [], 0
    for cxn, cyn, offs in clusters:
        idx.append(list(range(k, k + len(offs)))); k += len(offs)
        P += [(cxn + ox, g + cyn + oy) for ox, oy in offs]
    L = []
    for grp in idx:
        L += list(zip(grp, grp[1:]))
        if len(grp) >= 3: L.append((grp[0], grp[-1]))
        if len(grp) == 4: L.append((grp[0], grp[2]))

    def closest(ca, cb):
        return min(((i, j) for i in idx[ca] for j in idx[cb]), key=lambda p: math.dist(P[p[0]], P[p[1]]))
    nb = len(L)
    L += [closest(ca, cb) for ca, cb in bridges]
    cols = _edge_colours(len(P), L)
    keys = set(keyed)
    for n, ((a, b), (c, d)) in enumerate(zip(L, cols)):
        wdt = 3.6 if n >= nb else 3.0
        o.append(f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" stroke="var(--l{c})" stroke-width="{wdt}" stroke-dasharray="{DASH[d]}" stroke-linecap="round"/>')
    for n in keys:
        a, b = L[n]
        _key(o, (P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2, f"var(--l{cols[n][0]})")
    # refused: no rule, so the link is cut where it would meet
    for m, (ca, cb) in enumerate(refused):
        a, b = closest(ca, cb)
        (x1, y1), (x2, y2) = P[a], P[b]
        L_ = math.dist(P[a], P[b]); ux, uy = (x2 - x1) / L_, (y2 - y1) / L_
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        for s in (-1, 1):
            ex, ey = mx + s * 11 * ux, my + s * 11 * uy
            sx, sy = (x1, y1) if s < 0 else (x2, y2)
            o.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{QUIET}" stroke-width="2" stroke-dasharray="2 5" stroke-linecap="round"/>')
            o.append(f'<line x1="{ex - 8 * uy:.1f}" y1="{ey + 8 * ux:.1f}" x2="{ex + 8 * uy:.1f}" y2="{ey - 8 * ux:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
        if m in label_refused:
            dx, dy, anchor = label_refused[m]
            o.append(f'<text x="{mx + dx:.0f}" y="{my + dy:.0f}" font-size="{cs}" fill="{INK}" font-style="italic" text-anchor="{anchor}">no rule</text>')
    for x, yy in P:
        o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="{r}" fill="{INK}" stroke="{PAPER}" stroke-width="3"/>')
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
        clusters = [(150, 62, _quad(48)), (420, 52, _tri(46)), (690, 70, _quad(48)), (960, 58, _tri(46)),
                    (300, 212, _tri(46)), (590, 214, _quad(48)), (920, 222, _pair(38))]
        bridges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 2)]
        refused = [(6, 3), (6, 5)]
        w, h, body = _fig(1120, 9, clusters, bridges, refused, keyed=(25, 27, 29), label_refused={1: (0, -14, "middle")},
                          cap_top=[CAP_TOP], cap_bot=[CAP_BOT],
                          ts=22, cs=16.5, band_h=44, top_h=236, bot_h=262, r=9)
        cls = "viz wide pf"
    else:
        clusters = [(90, 54, _tri(36)), (362, 58, _quad(36)), (222, 182, _tri(36)),
                    (90, 306, _quad(36)), (366, 306, _tri(36)), (222, 432, _quad(36)), (384, 474, _pair(28))]
        bridges = [(0, 1), (0, 2), (1, 2), (2, 3), (2, 4), (3, 5)]
        refused = [(6, 5), (6, 4)]
        w, h, body = _fig(464, 7, clusters, bridges, refused, keyed=(25, 28, 30), label_refused={1: (-16, 5, "end")},
                          cap_top=["Inside a boundary, everything is trusted.", "One way in reaches all of it."],
                          cap_bot=["Each connection has its own keys and its own rule.", "No rule, no connection."],
                          ts=17, cs=14, band_h=38, top_h=250, bot_h=500, r=8)
        cls = "viz narrow pf"
    alt = ALT.replace('"', "&quot;")
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}">\n{body}\n</svg>'


def position_figure():
    return STYLE + "\n" + position_svg(True) + "\n" + position_svg(False)
