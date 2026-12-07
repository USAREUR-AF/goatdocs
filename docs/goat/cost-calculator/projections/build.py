#!/usr/bin/env python3
"""Writes the cost calculator's projections page, index.html: six charts of how goat's cost scales.

  python3 -I docs/goat/cost-calculator/projections/build.py           write index.html and print each chart's finding
  python3 -I docs/goat/cost-calculator/projections/build.py --check   fail when index.html is not what this writes

Every number is computed from ../defaults.json with the calculator's own formulas (../model.py), so the charts
and the calculator agree. The charts are inline SVG drawn here: bars and areas start at zero, log axes are labeled
as log, every chart carries its source and date, and each has a table view. Controls are radio buttons that work
without JavaScript. Standard library only.
"""
import html
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(CALC, "..", "..", "design-system"))
sys.path.insert(0, CALC)
import sitebar  # noqa: E402
from model import (CAP, TEXT, D, DEFAULT_SEL, DTO_TIERS, GB_PER_MBPS_MONTH, HORIZON, ITEM, PRESETS, SCALE_DEF, SLOTS, SPARES,  # noqa: E402
                   SUPPORT, TIER, dto_cost, env_parts, net_mo, scale, totals)

OUT = os.path.join(HERE, "index.html")
AWS = f"AWS Price List API, on-demand in {TEXT['region']}, effective 1 December 2026; data out list effective 1 November 2026"
HW = TEXT["hw_source"]


# ---------------------------------------------------------------- formatting

def esc(s):
    return html.escape(str(s), quote=True)


def usd(v):
    return f"${v:,.0f}"


def short_usd(v):
    """Tick and label money: $950, $12k, $2.5M."""
    a = abs(v)
    sign = "-" if v < 0 else ""
    if a >= 1e6:
        s = f"{a / 1e6:.1f}".rstrip("0").rstrip(".")
        return f"{sign}${s}M"
    if a >= 1e3:
        s = f"{a / 1e3:.1f}".rstrip("0").rstrip(".") if a < 1e4 else f"{a / 1e3:.0f}"
        return f"{sign}${s}k"
    if a and a < 1:
        return f"{sign}${a:.2f}"
    return f"{sign}${a:,.0f}"


def num(v):
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v)):,}"
    return f"{v:,.1f}"


def vol(gb):
    if gb >= 1024:
        tb = gb / 1024
        return f"{tb:,.0f} TB" if tb >= 10 else f"{f2(tb)} TB"
    return f"{gb:,.0f} GB"


def f2(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- scales

def nice_step(span, target=5):
    raw = span / max(1, target)
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


class Lin:
    def __init__(self, lo, hi, ticks=5, nice=True):
        if hi <= lo:
            raise ValueError("scale domain is empty")
        self.step = nice_step(hi - lo, ticks)
        self.lo = math.floor(lo / self.step) * self.step if nice else lo
        self.hi = math.ceil(hi / self.step) * self.step if nice else hi
        self.log = False

    def ticks(self):
        out, v = [], self.lo
        while v <= self.hi + 1e-9:
            out.append(round(v, 10))
            v += self.step
        return out

    def __call__(self, v, a, b):
        return a + (v - self.lo) / (self.hi - self.lo) * (b - a)


class Log:
    """Log scale over whole decades; ticks at each power of ten."""
    def __init__(self, lo, hi):
        self.lo = 10 ** math.floor(math.log10(lo))
        self.hi = 10 ** math.ceil(math.log10(hi))
        self.log = True

    def ticks(self):
        return [10 ** e for e in range(round(math.log10(self.lo)), round(math.log10(self.hi)) + 1)]

    def __call__(self, v, a, b):
        return a + (math.log10(v) - math.log10(self.lo)) / (math.log10(self.hi) - math.log10(self.lo)) * (b - a)


# ---------------------------------------------------------------- the chart

UID = [0]
SIZES = {"w": dict(W=720, H=380, l=70, r=150, t=26, b=54, fs=13), "n": dict(W=380, H=360, l=56, r=96, t=26, b=54, fs=13)}


def tw(s, fs):
    """Approximate rendered width of sans-serif text."""
    return sum(0.33 if c in "il.,:;' |" else 0.62 if c in "mwMW" else 0.55 for c in s) * fs


class Chart:
    """One SVG chart. x and y are scales; series colors are classes s1 (teal), s2 (blue), s3 (grey)."""

    def __init__(self, size, x, y, title, desc, source, asof, xlabel, ylabel, xfmt=num, yfmt=short_usd, r=None, l=None, h=None):
        if not source or not asof:
            raise ValueError("a chart needs a source and a date")
        g = dict(SIZES[size])
        if r is not None:
            g["r"] = r
        if size == "n":
            g["r"] = 16  # a phone-width chart names its series in the legend above it, not at the line ends
        if l is not None:
            g["l"] = l
        if h is not None:
            g["H"] = h
        self.g, self.size = g, size
        self.x, self.y = x, y
        self.X0, self.X1 = g["l"], g["W"] - g["r"]
        self.Y0, self.Y1 = g["H"] - g["b"], g["t"]
        self.title, self.desc, self.source, self.asof = title, desc, source, asof
        self.xlabel, self.ylabel, self.xfmt, self.yfmt = xlabel, ylabel, xfmt, yfmt
        self.parts, self.labels, self.hits = [], [], []
        if not getattr(y, "log", False) and y.lo > 0:
            raise ValueError("a linear money axis starts at zero")

    def px(self, v):
        return self.x(v, self.X0, self.X1)

    def py(self, v):
        return self.y(v, self.Y0, self.Y1)

    def add(self, s):
        self.parts.append(s)

    def axes(self, xticks=None, grid=True, xfmt=None):
        fs = self.g["fs"]
        if xfmt:
            self.xfmt = xfmt
        for v in self.y.ticks():
            yy = self.py(v)
            if grid:
                self.add(f'<line x1="{self.X0}" y1="{yy:.1f}" x2="{self.X1}" y2="{yy:.1f}" class="grid"/>')
            self.add(f'<text x="{self.X0 - 8}" y="{yy + 4.5:.1f}" class="tick" text-anchor="end">{esc(self.yfmt(v))}</text>')
        for v in (xticks or self.x.ticks()):
            xx = self.px(v)
            self.add(f'<line x1="{xx:.1f}" y1="{self.Y0}" x2="{xx:.1f}" y2="{self.Y0 + 5}" class="axis"/>')
            self.add(f'<text x="{xx:.1f}" y="{self.Y0 + 8 + fs}" class="tick" text-anchor="middle">{esc(self.xfmt(v))}</text>')
        self.add(f'<line x1="{self.X0}" y1="{self.Y0}" x2="{self.X1}" y2="{self.Y0}" class="axis"/>')
        self.add(f'<text x="{self.X1}" y="{self.Y0 + 14 + 2 * fs + 6}" class="alab" text-anchor="end">{esc(self.xlabel)}</text>')
        self.add(f'<text x="{self.X0 - 8}" y="{self.Y1 - 12}" class="alab" text-anchor="start">{esc(self.ylabel)}</text>')

    def area_stack(self, xs, layers, labels=True):
        """layers: [(label, cls, [values])] bottom to top; drawn as stacked areas from zero."""
        base = [0.0] * len(xs)
        for label, cls, vals in layers:
            top = [b + v for b, v in zip(base, vals)]
            up = " ".join(f"{self.px(x):.1f},{self.py(t):.1f}" for x, t in zip(xs, top))
            dn = " ".join(f"{self.px(x):.1f},{self.py(b):.1f}" for x, b in reversed(list(zip(xs, base))))
            self.add(f'<polygon points="{up} {dn}" class="ar {cls}"/>')
            if labels:
                self.labels.append([self.py((base[-1] + top[-1]) / 2), label, self.X1])
            base = top
        return base

    def line(self, pts, cls, label=None, dash=False):
        pts = [(a, b) for a, b in pts if b is not None]
        if not pts:
            return
        d = " ".join(f"{self.px(a):.1f},{self.py(b):.1f}" for a, b in pts)
        self.add(f'<polyline points="{d}" class="ln2 {cls}{" dash" if dash else ""}"/>')
        if label:
            self.labels.append([self.py(pts[-1][1]), label, self.px(pts[-1][0])])

    def vrule(self, xv, text, row=0):
        xx = self.px(xv)
        self.add(f'<line x1="{xx:.1f}" y1="{self.Y0}" x2="{xx:.1f}" y2="{self.Y1}" class="mark"/>')
        self.add(f'<text x="{xx + 4:.1f}" y="{self.Y1 + 12 + row * 16}" class="note halo">{esc(text)}</text>')

    def dot(self, xv, yv, text, dx=8, dy=-8, anchor="start"):
        x, y = self.px(xv), self.py(yv)
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" class="dot"/>')
        if text:
            self.add(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" class="lab halo" text-anchor="{anchor}">{esc(text)}</text>')

    def bars(self, cats, layers, band=0.6, values=True):
        """Stacked columns: cats are category labels evenly spaced; layers [(label, cls, [values])] bottom to top."""
        n, fs = len(cats), self.g["fs"]
        slot = (self.X1 - self.X0) / n
        bw = min(slot * band, 40)
        tops = [0.0] * n
        for li, (label, cls, vals) in enumerate(layers):
            for i, v in enumerate(vals):
                if v <= 0:
                    continue
                x = self.X0 + slot * i + (slot - bw) / 2
                y0, y1 = self.py(tops[i]), self.py(tops[i] + v)
                gap = 1 if tops[i] > 0 else 0
                self.add(f'<rect x="{x:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{max(0.5, y0 - y1 - gap):.1f}" class="br {cls}"/>')
                tops[i] += v
            if label:
                last = [v for v in vals]
                mid = tops[-1] - last[-1] / 2
                self.labels.append([self.py(mid), label, self.X1])
        for i, c in enumerate(cats):
            x = self.X0 + slot * i + slot / 2
            self.add(f'<text x="{x:.1f}" y="{self.Y0 + 8 + fs}" class="tick" text-anchor="middle">{esc(c)}</text>')
            if values:
                self.add(f'<text x="{x:.1f}" y="{self.py(tops[i]) - 6:.1f}" class="val halo" text-anchor="middle">{esc(short_usd(tops[i]))}</text>')
        self.add(f'<line x1="{self.X0}" y1="{self.Y0}" x2="{self.X1}" y2="{self.Y0}" class="axis"/>')
        return slot

    def hit_bands(self, xs, tips):
        """Hover targets: one vertical band per x value, its tooltip the values at that x (native SVG title)."""
        pxs = [self.px(x) for x in xs]
        for i, (p, t) in enumerate(zip(pxs, tips)):
            a = (pxs[i - 1] + p) / 2 if i else self.X0
            b = (pxs[i + 1] + p) / 2 if i + 1 < len(pxs) else self.X1
            self.add(f'<path d="M{a:.1f} {self.Y1}h{max(1, b - a):.1f}v{self.Y0 - self.Y1}h{-max(1, b - a):.1f}z" class="hit"><title>{esc(t)}</title></path>')

    def hit_slots(self, n, tips):
        slot = (self.X1 - self.X0) / n
        for i, t in enumerate(tips):
            self.add(f'<path d="M{self.X0 + slot * i:.1f} {self.Y1}h{slot:.1f}v{self.Y0 - self.Y1}h{-slot:.1f}z" class="hit"><title>{esc(t)}</title></path>')

    def svg(self, label_x=None):
        fs = self.g["fs"]
        lead = fs + 4
        L = sorted(self.labels, key=lambda a: a[0]) if self.size == "w" else []
        for i in range(1, len(L)):
            if L[i][0] - L[i - 1][0] < lead:
                L[i][0] = L[i - 1][0] + lead
        over = (L[-1][0] - self.Y0) if L else 0
        if over > 0:
            for a in L:
                a[0] -= over
        maxw = self.g["W"] - self.X1 - 12
        for y, t, x in L:
            if tw(t, fs) > maxw:
                raise ValueError(f"end label {t!r} is wider than the {maxw:.0f}-unit margin of a {self.size} chart")
            self.add(f'<text x="{(label_x or self.X1) + 10:.1f}" y="{y + fs * 0.35:.1f}" class="lab">{esc(t)}</text>')
        W, H = self.g["W"], self.g["H"]
        UID[0] += 1
        uid = f"c{UID[0]}"
        return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="t{uid} d{uid}" class="ch">'
                f'<title id="t{uid}">{esc(self.title)}</title><desc id="d{uid}">{esc(self.desc)}</desc>' + "".join(self.parts) + "</svg>")


def both(make):
    """The wide and the narrow render of one chart; CSS shows one."""
    return f'<div class="w">{make("w")}</div><div class="n">{make("n")}</div>'


def legend(items):
    return '<ul class="legend">' + "".join(f'<li><i class="sw {c}{" dash" if d else ""}"></i>{esc(t)}</li>' for t, c, d in items) + "</ul>"


def table(head, rows, caption):
    th = "".join(f'<th{" class=num" if i else ""}>{esc(h)}</th>' for i, h in enumerate(head))
    tr = "".join("<tr>" + "".join(f'<td{" class=num" if i else ""}>{esc(c)}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return (f'<details class="tv"><summary>{esc(caption)}</summary><div class="scroll"><table><thead><tr>{th}</tr></thead>'
            f'<tbody>{tr}</tbody></table></div></details>')


def switch(name, label, options, bodies):
    """A control that works without JavaScript: radio buttons ahead of their variants; CSS shows the checked one."""
    if len(options) != len(bodies) or not 2 <= len(options) <= 3:
        raise ValueError("a switch has two or three options")
    inputs = "".join(f'<input type="radio" class="sw-in" name="{name}" id="{name}-{i}"{" checked" if i == 0 else ""}>' for i in range(len(options)))
    labels = "".join(f'<label for="{name}-{i}">{esc(o)}</label>' for i, o in enumerate(options))
    vs = "".join(f'<div class="v">{b}</div>' for b in bodies)
    return f'<div class="switch">{inputs}<div class="ctl" role="group" aria-label="{esc(label)}"><span>{esc(label)}</span>{labels}</div><div class="vars">{vs}</div></div>'


def figure(body, source, assume):
    return f'<figure class="fig">{body}<figcaption><b>Source:</b> {source} <b>Assumptions:</b> {assume}</figcaption></figure>'


# ---------------------------------------------------------------- the numbers

PART = env_parts()
SPARE = 1 + SPARES / 100
ONE_SITE = totals(PRESETS["site"])
SITE_NET = PRESETS["site"]["nets"][0]
NET_SITE = net_mo(SITE_NET)
ENV_MO = PART["links_mo"] + PART["subs_mo"]
ENV_ONE = (PART["computers"] + PART["gear"] + PART["link_equipment"]) * SPARE
RELAY_EACH = TIER[CAP[SCALE_DEF["cls"]]["tier"]]["per"] + SUPPORT["relay_extra"]
assert abs(ONE_SITE["one"] - ENV_ONE) < 0.01 and abs(ONE_SITE["mo"] - (ENV_MO + NET_SITE)) < 0.01, "projections disagree with totals()"
TIER_EDGES = []
acc = 0
for size, rate in DTO_TIERS[:-1]:
    acc += size
    TIER_EDGES.append(acc)

SECTIONS = []


def signed(v):
    return ("+" if v > 0 else "\u2212") + usd(abs(v))


def section(sid, title, takeaway, body):
    SECTIONS.append(f'<section class="band{" alt" if len(SECTIONS) % 2 else ""}" id="{sid}"><h2>{esc(title)}</h2><p class="take">{takeaway}</p>{body}</section>')
    print(f"{sid}: {title}")
    return title


TITLES = []

# 1. Sites ------------------------------------------------------------------
NS = list(range(1, 51))
GEAR = PART["gear"] + PART["link_equipment"]  # the firewall, switch, jump box, break-glass node, rack, UPS and LTE routers
one_layers = [("Computers", "s1", [PART["computers"] * SPARE * n for n in NS]),
              ("Network and link gear", "s2", [GEAR * SPARE * n for n in NS])]
mo_layers = [("Links", "s3", [PART["links_mo"] * n for n in NS]),
             ("Firewall subscriptions", "s2", [PART["subs_mo"] * n for n in NS]),
             ("Cloud relays", "s1", [NET_SITE for n in NS])]
mo50 = ENV_MO * 50 + NET_SITE
cloud_share_1, cloud_share_50 = NET_SITE / (ENV_MO + NET_SITE), NET_SITE / mo50
title1 = (f"Hardware grows in step with sites, {usd(ENV_ONE)} each; the cloud line stays {usd(NET_SITE)} a month "
      f"for one goatnet however many sites it has")


def c1a(sz):
    c = Chart(sz, Lin(1, 50, nice=False), Lin(0, ENV_ONE * 50), "One-time hardware by number of sites",
              f"Stacked area: one-time hardware rises linearly from {usd(ENV_ONE)} at one site to {usd(ENV_ONE * 50)} at 50 sites; "
              f"computers are {PART['computers'] / (ENV_ONE / SPARE):.0%} of it.", HW, D, "Sites", "One-time, USD",
              r=180 if sz == "w" else 24)
    c.axes(xticks=[1, 10, 20, 30, 40, 50])
    c.area_stack(NS, one_layers, labels=(sz == "w"))
    picks = [1, 5, 10, 20, 30, 40, 50]
    c.hit_bands(NS, [f"{n} site{'s' if n > 1 else ''}: computers {usd(PART['computers'] * SPARE * n)}, "
                     f"network and link gear {usd(GEAR * SPARE * n)}, total {usd(ENV_ONE * n)}" for n in NS])
    c.dot(50, ENV_ONE * 50, usd(ENV_ONE * 50), dx=-8, dy=-10, anchor="end")
    del picks
    return c.svg()


def c1b(sz):
    c = Chart(sz, Lin(1, 50, nice=False), Lin(0, mo50), "Monthly recurring cost by number of sites",
              f"Stacked area: monthly cost rises from {usd(ENV_MO + NET_SITE)} at one site to {usd(mo50)} at 50; "
              f"the cloud line is fixed at {usd(NET_SITE)}, {cloud_share_1:.0%} of the monthly cost at one site and {cloud_share_50:.0%} at 50.",
              AWS, D, "Sites", "Monthly, USD", r=180 if sz == "w" else 24)
    c.axes(xticks=[1, 10, 20, 30, 40, 50])
    c.area_stack(NS, mo_layers, labels=(sz == "w"))
    c.hit_bands(NS, [f"{n} site{'s' if n > 1 else ''}: links {usd(PART['links_mo'] * n)}, firewall subscriptions {usd(PART['subs_mo'] * n)}, "
                     f"cloud relays {usd(NET_SITE)}, total {usd(ENV_MO * n + NET_SITE)} a month" for n in NS])
    c.dot(50, mo50, usd(mo50) + "/mo", dx=-8, dy=-10, anchor="end")
    return c.svg()


rows1 = [[n, usd(ENV_ONE * n), usd(ENV_MO * n), usd(NET_SITE), usd(ENV_MO * n + NET_SITE), usd(ENV_ONE * n + HORIZON * (ENV_MO * n + NET_SITE))]
         for n in (1, 2, 5, 10, 20, 30, 40, 50)]
TITLES.append(section("sites", title1,
    f"Each site brings its own four computers, firewall, switch and links, so one-time and link costs scale with sites; "
    f"the cloud relays serve the goatnet, so their share of the monthly bill falls from {cloud_share_1:.0%} at one site to {cloud_share_50:.0%} at 50.",
    figure('<div class="pair">'
           f'<div><h3>One-time hardware</h3>{legend([(t, c, False) for t, c, _ in reversed(one_layers)])}{both(c1a)}</div>'
           f'<div><h3>Monthly</h3>{legend([(t, c, False) for t, c, _ in reversed(mo_layers)])}{both(c1b)}</div></div>'
           + table(["Sites", "One-time", "Links and subscriptions a month", "Cloud a month", "Monthly", "3-year total"], rows1, "Table: cost by number of sites"),
           f"{HW}; {AWS}; prices checked {D}.",
           f"each site is the calculator's standard site with its default choices and {SPARES}% spares on hardware; one goatnet with "
           f"{SITE_NET['relays']} production relays, {SITE_NET['bn']} boundary host and {num(SITE_NET['tb'])} TB of data out a month; "
           f"satellite service and other items with no public price count as $0, as in the calculator.")))

# 2. Users -------------------------------------------------------------------
NU = sorted({max(2, round(10 ** (1 + 3 * i / 160))) for i in range(161)})


def users(n, f):
    p = max(1, round(n * 0.8))
    x = scale(dict(SCALE_DEF, P=p, C=max(1, n - p), f=f))
    return p, max(1, n - p), x


FS = [100, 10, 1]
cross = {}
for f in FS:
    cross[f] = next((n for n in NU if users(n, f)[2]["dto"] > users(n, f)[2]["comp"]), None)
step = {f: next((n for n in NU if users(n, f)[2]["relays"] > SCALE_DEF["R"] * SCALE_DEF["m"]), None) for f in FS}
title2 = (f"Data out grows with producers times consumers and passes the relay hosts at about {cross[100]:,} users; "
      f"relays only step up past {step[100]:,}")


def c2(sz, f):
    pts_d, pts_r = [], []
    for n in NU:
        _, _, x = users(n, f)
        pts_d.append((n, x["dto"] if x["dto"] >= 1 else None))
        pts_r.append((n, x["comp"]))
    c = Chart(sz, Log(10, 10000), Log(1, 1e7), f"Monthly cloud cost by number of users, each consumer receiving {f}% of producers",
              f"Log-log lines. Relay hosts stay at {usd(pts_r[0][1])} a month until about {step[f] or 'beyond 10,000'} users; data out grows with the "
              f"square of users and reaches {usd(users(10000, f)[2]['dto'])} a month at 10,000 users.",
              AWS, D, "Users: producers and consumers, 4 to 1 (log scale)", "USD a month (log scale)",
              r=118 if sz == "w" else 84)
    c.axes(xfmt=lambda v: num(v))
    c.line(pts_r, "s2", "Relay hosts")
    c.line(pts_d, "s1", "Data out")
    n = cross[f]
    if n:
        _, _, x = users(n, f)
        c.dot(n, x["dto"], f"{n:,} users", dx=-8, dy=-10, anchor="end")
    tips = []
    for n in NU[::4] + [NU[-1]]:
        p, cc, x = users(n, f)
        tips.append((n, f"{n:,} users ({p:,} producers, {cc:,} consumers): data out {vol(x['gb'])}, {usd(x['dto'])}; {x['relays']} relays, {usd(x['comp'])}; total {usd(x['total'])} a month"))
    c.hit_bands([a for a, _ in tips], [b for _, b in tips])
    return c.svg()


def body2(f):
    rows = []
    for n in (10, 30, 100, 300, 1000, 3000, 10000):
        p, cc, x = users(n, f)
        rows.append([f"{n:,}", f"{p:,}", f"{cc:,}", vol(x["gb"]), usd(x["dto"]), x["relays"], usd(x["comp"]), usd(x["total"])])
    return both(lambda sz: c2(sz, f)) + table(["Users", "Producers", "Consumers", "Data out a month", "Data out cost", "Relays", "Relay hosts", "Cloud a month"],
                                             rows, f"Table: cloud cost by users, each consumer receiving {f}% of producers")


TITLES.append(section("users", title2,
    f"Every consumer gets its own copy of every stream it receives, so data out grows with the square of users. "
    f"Receiving 10% of producers instead of all of them moves the crossover from about {cross[100]:,} users to about {cross[10]:,}.",
    figure(legend([("Data out", "s1", False), ("Relay hosts", "s2", False)])
           + switch("u", "Each consumer receives", [f"{f}% of producers" for f in FS], [body2(f) for f in FS]),
           f"the calculator's cloud-at-scale formulas; {AWS}; checked {D}.",
           f"users split 4 producers to 1 consumer, as in the worked example (200 and 50); each producer sends {num(SCALE_DEF['r'])} messages a second "
           f"of {SCALE_DEF['s']:,} bytes; {SCALE_DEF['h']}% of traffic relayed; peak {num(SCALE_DEF['k'])} times the average; {SCALE_DEF['R']} regions, "
           f"at least {SCALE_DEF['m']} relay each; {SCALE_DEF['cls']} relays planned at {SCALE_DEF['u']}% of the measured {CAP[SCALE_DEF['cls']]['mbps']} Mbps. "
           f"Data out below $1 a month is not drawn.")))

# 3. Data volume ---------------------------------------------------------------
MAXTB = 300
TBS = list(range(0, MAXTB + 1, 2))  # every tier edge (10, 50, 150 TB) is a sample
flat = DTO_TIERS[0][1]
cost300 = dto_cost(MAXTB * 1024)
saved = 1 - cost300 / (MAXTB * 1024 * flat)
title3 = (f"Data out gets cheaper per GB past 10, 50 and 150 TB a month: 300 TB costs {usd(cost300)}, "
      f"{saved:.0%} less than at the first-tier price")


def gb_per_msg(s):
    return scale(dict(SCALE_DEF, r=1, s=s))["gb"]


RATES = {100: [50, 100, 200, 400], 1000: [5, 10, 20, 40], 10000: [0.5, 1, 2, 4]}


def c3a(sz, s):
    c = Chart(sz, Lin(0, MAXTB), Lin(0, MAXTB * 1024 * flat), "Monthly data out cost by data out volume",
              f"Line with kinks at 10, 50 and 150 TB where the price per GB falls; 300 TB costs {usd(cost300)} against "
              f"{usd(MAXTB * 1024 * flat)} at the first-tier price.", AWS, D, "Data out, TB a month", "USD a month",
              r=150 if sz == "w" else 96)
    c.axes()
    c.line([(t, t * 1024 * flat) for t in (0, MAXTB)], "s3", "At $0.09 flat" if sz == "w" else "$0.09 flat", dash=True)
    c.line([(t, dto_cost(t * 1024)) for t in TBS], "s1", "AWS tiers")
    for i, e in enumerate(TIER_EDGES):
        c.vrule(e / 1024, f"{e // 1024} TB", row=0 if sz == "w" else i)
    per = gb_per_msg(s)
    for r in (RATES[s] if sz == "w" else RATES[s][1:]):
        tb = r * per / 1024
        if tb <= MAXTB:
            right = c.px(tb) > c.X0 + 0.7 * (c.X1 - c.X0)
            c.dot(tb, dto_cost(tb * 1024), f"{f2(r)} msg/s", dx=-8 if right else 8, dy=20, anchor="end" if right else "start")
    c.hit_bands([t for t in TBS[::5]], [f"{num(t)} TB a month: {usd(dto_cost(t * 1024))} at the tiers, {usd(t * 1024 * flat)} at $0.09 flat; "
                                         f"{f2(t * 1024 / per)} messages a second per producer at {s:,} bytes" for t in TBS[::5]])
    return c.svg()


GBL = [10 ** (i / 20) for i in range(0, 20 * 6 + 1)]  # 1 GB to 1 PB in log steps
GBL = [g for g in GBL if g <= 512000]


def c3b(sz):
    c = Chart(sz, Log(1, 1e6), Lin(0, 0.1), "Average price per GB of data out by monthly volume",
              "Log x axis from 1 GB to about 1,000 TB, drawn to 500 TB. The average price per GB holds at $0.09 to 10 TB, then falls at each tier edge "
              f"to ${dto_cost(512000) / 512000:.3f} at 500 TB.", AWS, D, "Data out a month (log scale)", "Average USD per GB",
              yfmt=lambda v: f"${v:.2f}", r=40 if sz == "w" else 24)
    c.axes(xticks=[1, 10, 100, 1024, 10240, 102400] if sz == "w" else [1, 100, 10240], xfmt=lambda v: vol(v) if v >= 1024 else f"{v:,.0f} GB")
    c.line([(g, dto_cost(g) / g) for g in GBL], "s1")
    for i, e in enumerate(TIER_EDGES):
        c.vrule(e, f"{e // 1024} TB", row=0 if sz == "w" else i)
    c.hit_bands(GBL[::4], [f"{vol(g)} a month: {usd(dto_cost(g))}, ${dto_cost(g) / g:.4f} per GB on average" for g in GBL[::4]])
    return c.svg()


def body3(s):
    per = gb_per_msg(s)
    rows = [[f"{num(tb)} TB", f2(tb * 1024 / per), usd(dto_cost(tb * 1024)), f"${dto_cost(tb * 1024) / (tb * 1024):.4f}"] for tb in (1, 10, 50, 100, 150, 300)]
    return (both(lambda sz: c3a(sz, s))
            + table(["Data out a month", "Messages a second per producer", "Data out cost", "Average per GB"], rows,
                    f"Table: data out cost, with the message rate that produces it at {s:,} bytes"))


SIZES_B = [100, 1000, 10000]
TITLES.append(section("data", title3,
    "Message rate and size matter only as their product: the dots mark the same volumes at 100 bytes and 10 times the rate, or "
    "10,000 bytes and a tenth of it. Below 10 TB a month every GB costs $0.09.",
    figure(legend([("AWS tiers", "s1", False), ("At $0.09 flat, for comparison", "s3", True)])
           + switch("d", "Message size", [f"{s:,} bytes" for s in SIZES_B], [body3(s) for s in SIZES_B])
           + f'<h3>Average price per GB, 1 GB to 500 TB a month</h3>{both(c3b)}',
           f"AWS data transfer price list, data out to the internet from {TEXT['dto_regions']}, effective 1 November 2026: "
           f"$0.09 per GB to 10 TB, $0.085 to 50 TB, $0.07 to 150 TB, $0.05 beyond; checked {D}.",
           f"the dots use the worked example: {SCALE_DEF['P']} producers, {SCALE_DEF['C']} consumers each receiving every producer, "
           f"{SCALE_DEF['h']}% relayed; one Mbps for a 730-hour month is {GB_PER_MBPS_MONTH} GB; data entering AWS is free.")))

# 4. Regions -------------------------------------------------------------------
RS = list(range(1, 9))
PRODS = [200, 1000, 2000]
reg = {p: [scale(dict(SCALE_DEF, P=p, R=r)) for r in RS] for p in PRODS}
reg_max = max(x["comp"] for p in PRODS for x in reg[p])
title4 = (f"Each region adds at least one relay, {usd(RELAY_EACH)} a month; data out stays the same, "
      f"so regions buy shorter paths, not capacity")
FIBER_KM_S = 200000


def c4(sz, p):
    xs = reg[p]
    c = Chart(sz, Lin(0, 1), Lin(0, reg_max), f"Relay hosts a month by number of regions, {p:,} producers",
              f"Columns for 1 to 8 regions: relays needed for the peak are {xs[0]['need']}; with at least one per region and an even spread, "
              f"relay hosts cost from {usd(min(x['comp'] for x in xs))} to {usd(max(x['comp'] for x in xs))} a month.",
              AWS, D, "Relay regions", "Relay hosts, USD a month", r=24 if sz == "w" else 12)
    for v in c.y.ticks():
        yy = c.py(v)
        c.add(f'<line x1="{c.X0}" y1="{yy:.1f}" x2="{c.X1}" y2="{yy:.1f}" class="grid"/>')
        c.add(f'<text x="{c.X0 - 8}" y="{yy + 4.5:.1f}" class="tick" text-anchor="end">{esc(short_usd(v))}</text>')
    c.add(f'<text x="{c.X1}" y="{c.Y0 + 14 + 2 * c.g["fs"] + 6}" class="alab" text-anchor="end">{esc(c.xlabel)}</text>')
    c.add(f'<text x="{c.X0 - 8}" y="{c.Y1 - 12}" class="alab" text-anchor="start">{esc(c.ylabel)}</text>')
    c.bars([str(r) for r in RS], [(None, "s2", [x["comp"] for x in xs])], values=(sz == "w"))
    c.hit_slots(len(RS), [f"{r} region{'s' if r > 1 else ''}: {x['relays']} relays ({x['relays'] // r} each), relay hosts {usd(x['comp'])} a month; "
                          f"data out {usd(x['dto'])} a month at any region count" for r, x in zip(RS, xs)])
    return c.svg()


def body4(p):
    xs = reg[p]
    rows = [[r, x["need"], x["relays"], usd(x["comp"]), usd(x["dto"]), usd(x["total"])] for r, x in zip(RS, xs)]
    return both(lambda sz: c4(sz, p)) + table(["Regions", "Relays the peak needs", "Relays", "Relay hosts a month", "Data out a month", "Cloud a month"],
                                              rows, f"Table: relays by region count, {p:,} producers")


KM = [0, 8000]


def c4b(sz):
    c = Chart(sz, Lin(0, 8000), Lin(0, 2 * 8000 / FIBER_KM_S * 1000), "Delay the relay detour adds, by distance to the relay",
              "Straight line: a relay d kilometers from both peers adds about 2d of fiber, 10 ms per 1,000 km each way, 80 ms at 8,000 km.",
              "speed of light in optical fiber, about 200,000 km/s", D, "Distance from the peers to the relay, km", "Added delay each way, ms",
              yfmt=lambda v: f"{v:,.0f}", r=24 if sz == "w" else 12, h=300 if sz == "w" else 300)
    c.axes(xfmt=lambda v: f"{v:,.0f}")
    c.line([(k, 2 * k / FIBER_KM_S * 1000) for k in KM], "s1")
    c.dot(1000, 10, "1,000 km: 10 ms", dx=10, dy=20)
    c.dot(6000, 60, "6,000 km: 60 ms", dx=-10, dy=-8, anchor="end")
    ks = list(range(0, 8001, 500))
    c.hit_bands(ks, [f"{k:,} km: about {2 * k / FIBER_KM_S * 1000:.0f} ms added each way" for k in ks])
    return c.svg()


TITLES.append(section("regions", title4,
    f"With the worked example's traffic one relay carries the peak, so relay count equals region count. With more traffic the count steps: "
    f"at 1,000 producers 5 relays carry the peak, and 2, 3 or 4 regions round that up to 6, 6 and 8.",
    figure(switch("r", "Producers, with 50 consumers", [f"{p:,}" for p in PRODS], [body4(p) for p in PRODS])
           + f'<h3>What a closer relay buys: less delay on every relayed packet</h3>{both(c4b)}',
           f"the calculator's cloud-at-scale formulas; {AWS}; checked {D}. Delay: light in optical fiber travels about 200,000 km a second.",
           f"the worked example's traffic with the producer count shown; relays spread evenly over regions with at least {SCALE_DEF['m']} in each; "
           f"{SCALE_DEF['cls']} relays at {usd(RELAY_EACH)} a month each with disk and address, plus the {usd(SUPPORT['health'])} relay health host. "
           f"The delay line counts fiber distance only, not routing or queueing, and assumes both peers are near each other.")))

# 5. Integrations ----------------------------------------------------------------
NI = list(range(0, 7))
partner = PRESETS["pair"]["nets"][1]
P_NET = net_mo(partner)
P_DTO = dto_cost(partner["tb"] * 1024)
P_HOSTS = P_NET - P_DTO
S_DTO = dto_cost(SITE_NET["tb"] * 1024)
S_HOSTS = NET_SITE - S_DTO
BND = SUPPORT["boundary"]
fed_each = ENV_MO + P_NET
fed_max = ENV_MO + NET_SITE + 6 * fed_each
title5 = (f"Each federated goatnet with its own site adds {usd(fed_each)} a month and {usd(ENV_ONE)} up front; "
      f"a boundary link to a partner's goatnet adds {usd(BND)}")


def layers5(kind):
    if kind == "fed":
        return [("Links and subscriptions", "s3", [ENV_MO * (1 + n) for n in NI]),
                ("Relay and boundary hosts", "s2", [S_HOSTS + n * P_HOSTS for n in NI]),
                ("Data out", "s1", [S_DTO + n * P_DTO for n in NI])]
    return [("Links and subscriptions", "s3", [ENV_MO for n in NI]),
            ("Relay and boundary hosts", "s2", [S_HOSTS + n * BND for n in NI]),
            ("Data out", "s1", [S_DTO for n in NI])]


def c5(sz, kind):
    L = layers5(kind)
    tot = [sum(l[2][i] for l in L) for i in range(len(NI))]
    c = Chart(sz, Lin(0, 1), Lin(0, fed_max), "Monthly cost by number of integrations",
              f"Stacked columns for 0 to 6 integrations on one scale: from {usd(tot[0])} to {usd(tot[-1])} a month.",
              AWS, D, "Integrations", "USD a month", r=200 if sz == "w" else 10)
    for v in c.y.ticks():
        yy = c.py(v)
        c.add(f'<line x1="{c.X0}" y1="{yy:.1f}" x2="{c.X1}" y2="{yy:.1f}" class="grid"/>')
        c.add(f'<text x="{c.X0 - 8}" y="{yy + 4.5:.1f}" class="tick" text-anchor="end">{esc(short_usd(v))}</text>')
    c.add(f'<text x="{c.X1}" y="{c.Y0 + 14 + 2 * c.g["fs"] + 6}" class="alab" text-anchor="end">{esc(c.xlabel)}</text>')
    c.add(f'<text x="{c.X0 - 8}" y="{c.Y1 - 12}" class="alab" text-anchor="start">{esc(c.ylabel)}</text>')
    c.bars([str(n) for n in NI], [(t if sz == "w" else None, cl, v) for t, cl, v in L], values=(sz == "w"))
    c.hit_slots(len(NI), [f"{n} integration{'' if n == 1 else 's'}: links and subscriptions {usd(L[0][2][i])}, hosts {usd(L[1][2][i])}, "
                          f"data out {usd(L[2][2][i])}; total {usd(tot[i])} a month" for i, n in enumerate(NI)])
    return c.svg()


def body5(kind):
    L = layers5(kind)
    rows = [[n, usd(L[0][2][i]), usd(L[1][2][i]), usd(L[2][2][i]), usd(sum(l[2][i] for l in L)),
             usd(ENV_ONE * ((1 + n) if kind == "fed" else 1))] for i, n in enumerate(NI)]
    return both(lambda sz: c5(sz, kind)) + table(["Integrations", "Links and subscriptions", "Relay and boundary hosts", "Data out", "Monthly", "One-time"],
                                                 rows, "Table: cost by number of integrations")


TITLES.append(section("integrations", title5,
    f"A federated goatnet runs its own site and its own relays, so it costs what a single site costs. A boundary link where the partner "
    f"runs its own goatnet adds one boundary host on your side, {usd(BND)} a month: six of them are {usd(6 * BND)}.",
    figure(legend([("Data out", "s1", False), ("Relay and boundary hosts", "s2", False), ("Links and firewall subscriptions", "s3", False)])
           + switch("i", "Each integration is", ["a federated goatnet with its own site", "a boundary link to a partner's goatnet"],
                    [body5("fed"), body5("bnd")]),
           f"{HW}; {AWS}; checked {D}.",
           f"0 integrations is the calculator's single site. A federated goatnet is priced as the second goatnet of the calculator's federated pair: "
           f"one more standard site and a cloud line of {partner['relays']} production relays, {partner['bn']} boundary host and "
           f"{num(partner['tb'])} TB of data out a month. A boundary link is one {TEXT['support_host']} boundary host at {usd(BND)} a month; "
           f"the partner's own costs are theirs. Both views share one scale.")))

# 6. Three-year total ---------------------------------------------------------------
MS = list(range(0, HORIZON + 1))
SHAPES = [("lab", "Three-environment lab", "s2"), ("pair", "Federated pair", "s1"), ("site", "Single site", "s3")]
TT = {k: totals(PRESETS[k]) for k, _, _ in SHAPES}
site_hw_share = TT["site"]["one"] / TT["site"]["tco"]


def CHOICE(k, n):
    """The n-th item a calculator dropdown offers (0 is its default)."""
    return next(s for s in SLOTS if s["k"] == k)["choices"][n]


def SENS_LABEL(k, n):
    it = ITEM[CHOICE(k, n)]
    return it.get("sens", it["short"])


def swap(k, choice):
    sel = dict(DEFAULT_SEL)
    sel[k] = choice
    return totals(PRESETS["site"], sel=sel)["tco"]


def nets(**kw):
    return totals(dict(PRESETS["site"], nets=[dict(SITE_NET, **kw)]))["tco"]


base = TT["site"]["tco"]
SENS = [
    (f"Relays: 6 instead of {SITE_NET['relays']}", nets(relays=6)),
    (f"Data out: 10 TB a month instead of {num(SITE_NET['tb'])}", nets(tb=10)),
    (f"Relay class: standard ({TIER['std']['spec']})", nets(tier="std")),
    (f"Obs machines: {SENS_LABEL('obs', 1)}", swap("obs", CHOICE("obs", 1))),
    (f"Core machines: {SENS_LABEL('core', 1)}", swap("core", CHOICE("core", 1))),
    ("Spares: 25% instead of 10%", totals(PRESETS["site"], spares=25)["tco"]),
    ("Spares: none", totals(PRESETS["site"], spares=0)["tco"]),
    (f"Switch: {SENS_LABEL('sw', 2)}", swap("sw", CHOICE("sw", 2))),
    (f"Break-glass node: {SENS_LABEL('bg', 1)}", swap("bg", CHOICE("bg", 1))),
    (f"Jump box: {SENS_LABEL('jump', 1)}", swap("jump", CHOICE("jump", 1))),
    (f"ISP: {SENS_LABEL('isp', 1)}", swap("isp", CHOICE("isp", 1))),
]
SENS = sorted([(t, v - base) for t, v in SENS], key=lambda a: -abs(a[1]))
top_s = SENS[0]
HW_SWAPS = ("Obs", "Core", "Switch", "Break", "Jump")
assert not SENS[0][0].startswith(HW_SWAPS) and not SENS[1][0].startswith(HW_SWAPS), "the tco title says cloud inputs lead; they no longer do"
hw_max = max((s for s in SENS if s[0].startswith(HW_SWAPS)), key=lambda a: abs(a[1]))
title6 = (f"Over 3 years a single site costs {usd(base)}, {site_hw_share:.0%} of it hardware; "
      f"relay count and data out move that total more than any hardware choice")


def c6a(sz):
    ymax = max(t["tco"] for t in TT.values())
    c = Chart(sz, Lin(0, HORIZON), Lin(0, ymax), "Cumulative cost over 36 months for three shapes",
              "Three straight lines starting at each shape's one-time hardware and rising by its monthly cost: "
              + "; ".join(f"{n} {usd(TT[k]['one'])} to {usd(TT[k]['tco'])}" for k, n, _ in SHAPES) + ".",
              f"{HW}; {AWS}", D, "Months", "Cumulative USD", r=120)
    c.axes(xticks=[0, 6, 12, 18, 24, 30, 36])
    for k, n, cl in SHAPES:
        c.line([(m, TT[k]["one"] + m * TT[k]["mo"]) for m in (0, HORIZON)], cl,
               f"{ {'lab': 'Lab', 'pair': 'Pair', 'site': 'Site'}[k]}: {short_usd(TT[k]['tco'])}")
    c.hit_bands(MS[::3], [f"Month {m}: " + "; ".join(f"{n} {usd(TT[k]['one'] + m * TT[k]['mo'])}" for k, n, _ in SHAPES) for m in MS[::3]])
    return c.svg()


def c6b(sz):
    lo = min(v for _, v in SENS)
    hi = max(v for _, v in SENS)
    W, fs = SIZES[sz]["W"], 13
    wide = sz == "w"
    lw = 270 if wide else 0
    rowh = 26 if wide else 44
    top, bot = 30, 52
    H = top + rowh * len(SENS) + bot
    x = Lin(lo, hi, ticks=6)
    X0, X1 = (lw + 20, W - 60) if wide else (16, W - 50)
    px = lambda v: x(v, X0, X1)  # noqa: E731
    p = []
    for v in x.ticks():
        xx = px(v)
        p.append(f'<line x1="{xx:.1f}" y1="{top - 6}" x2="{xx:.1f}" y2="{H - bot}" class="grid"/>')
        p.append(f'<text x="{xx:.1f}" y="{H - bot + 8 + fs}" class="tick" text-anchor="middle">{esc(short_usd(v))}</text>')
    p.append(f'<text x="{X1}" y="{H - 4}" class="alab" text-anchor="end">Change in the 3-year total, USD</text>')
    for i, (t, v) in enumerate(SENS):
        y = top + i * rowh + (rowh - 12 if not wide else 4)
        bh = 14
        a, b = sorted((px(0), px(v)))
        cl = "s2" if v > 0 else "s1"
        p.append(f'<rect x="{a:.1f}" y="{y:.1f}" width="{max(1, b - a):.1f}" height="{bh}" class="br {cl}"><title>{esc(t)}: {esc(("+" if v > 0 else "") + usd(v))} over 3 years</title></rect>')
        if wide:
            p.append(f'<text x="{lw + 10}" y="{y + 11:.1f}" class="lab" text-anchor="end">{esc(t)}</text>')
        else:
            p.append(f'<text x="{X0}" y="{y - 5:.1f}" class="lab halo">{esc(t)}</text>')
        lab = ("+" if v > 0 else "−") + short_usd(abs(v))
        if v > 0:
            p.append(f'<text x="{b + 6:.1f}" y="{y + 11:.1f}" class="val halo">{esc(lab)}</text>')
        else:
            p.append(f'<text x="{px(0) + 6:.1f}" y="{y + 11:.1f}" class="val halo">{esc(lab)}</text>')
    p.append(f'<line x1="{px(0):.1f}" y1="{top - 10}" x2="{px(0):.1f}" y2="{H - bot}" class="axis"/>')
    if wide and tw(max((t for t, _ in SENS), key=len), fs) > lw:
        raise ValueError("a sensitivity label is wider than its column")
    desc = "Horizontal bars, largest first: " + "; ".join(f"{t} {('+' if v > 0 else '')}{usd(v)}" for t, v in SENS) + "."
    uid = f"s{sz}"
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="t{uid} d{uid}" class="ch"><title id="t{uid}">What moves a single site\'s 3-year total</title>'
            f'<desc id="d{uid}">{esc(desc)}</desc>' + "".join(p) + "</svg>")


rows6 = [[n, usd(TT[k]["one"]), usd(TT[k]["mo"]), usd(TT[k]["tco"]), f"{TT[k]['one'] / TT[k]['tco']:.0%}"] for k, n, _ in SHAPES]
rows6b = [[t, ("+" if v > 0 else "") + usd(v), usd(base + v)] for t, v in SENS]
TITLES.append(section("tco", title6,
    f"Lines start at each shape's hardware and climb by its monthly cost. In the bars, the largest change to the single site's 3-year total "
    f"is \u201c{top_s[0]}\u201d at {signed(top_s[1])}; the largest hardware change, \u201c{hw_max[0]}\u201d, is {signed(hw_max[1])}.",
    figure(legend([(n, c, False) for _, n, c in SHAPES]) + both(c6a)
           + table(["Shape", "One-time", "Monthly", "3-year total", "Hardware share"], rows6, "Table: 3-year totals by shape")
           + '<h3>Which input moves the single site\'s 3-year total most</h3>'
           + legend([("Lowers the total", "s1", False), ("Raises the total", "s2", False)])
           + f'<div class="w">{c6b("w")}</div><div class="n">{c6b("n")}</div>'
           + table(["Change from the default", "Change over 3 years", "3-year total"], rows6b, "Table: sensitivity of the single site's 3-year total"),
           f"{HW}; {AWS}; checked {D}.",
           f"the calculator's three shapes with today's defaults and {SPARES}% spares; 3-year total = one-time + {HORIZON} months. "
           f"Each bar changes one input to another choice the calculator offers and keeps the rest at their defaults. "
           f"Satellite service has no public price and counts as $0, as in the calculator; enter your price there to see its weight.")))

# ---------------------------------------------------------------- the page

css = open(os.path.join(CALC, "calc.css"), encoding="utf-8").read()
CHART_CSS = """
:root { --s1:#0a9cb2; --s2:#1d4ed8; --s3:#a3a9b2; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --s1:#008fa3; --s2:#6f96ff; --s3:#6b727d; } }
[data-theme="light"] { --s1:#0a9cb2; --s2:#1d4ed8; --s3:#a3a9b2; }
:root[data-theme="dark"], [data-theme="dark"] { --s1:#008fa3; --s2:#6f96ff; --s3:#6b727d; }
@media print { :root, :root:not([data-theme]), [data-theme] { --s1:#0a9cb2; --s2:#1d4ed8; --s3:#a3a9b2; } }
.sitebar ~ main .band:first-child { padding-top:clamp(20px,3vw,40px); }
.band > .take { font-size:17px; max-width:1180px; }
h3 { font-size:18px; margin:18px 0 6px; }
.fig { padding:12px clamp(8px,2vw,16px); margin:16px 0 0; max-width:1180px; }
.pair h3 { margin-top:16px; }
svg.ch { display:block; width:100%; max-width:920px; height:auto; font-family:var(--font); font-variant-numeric:tabular-nums; }
svg .grid { stroke:var(--rule); stroke-width:1; }
svg .axis { stroke:var(--line); stroke-width:1; }
svg .mark { stroke:var(--line); stroke-width:1; stroke-dasharray:3 4; }
svg .tick { fill:var(--quiet); font-size:13px; }
svg .alab { fill:var(--quiet); font-size:13px; font-weight:600; }
svg .lab { fill:var(--ink); font-size:13px; }
svg .val { fill:var(--ink); font-size:13px; font-weight:600; }
svg .note { fill:var(--quiet); font-size:13px; }
svg .ar { stroke:var(--paper); stroke-width:1.5; }
svg .ar.s1, svg .br.s1 { fill:var(--s1); } svg .ar.s2, svg .br.s2 { fill:var(--s2); } svg .ar.s3, svg .br.s3 { fill:var(--s3); }
svg .ln2 { fill:none; stroke-width:2; stroke-linecap:round; }
svg .ln2.s1 { stroke:var(--s1); } svg .ln2.s2 { stroke:var(--s2); } svg .ln2.s3 { stroke:var(--s3); }
svg .ln2.dash { stroke-dasharray:6 5; }
svg .dot { fill:var(--ink); stroke:var(--paper); stroke-width:2; }
svg .halo { paint-order:stroke fill; stroke:var(--paper); stroke-width:4px; stroke-linejoin:round; }
svg .hit { fill:transparent; stroke:none; } svg .hit:hover { fill:var(--ink); fill-opacity:.06; }
.legend { list-style:none; display:flex; flex-wrap:wrap; gap:4px 18px; padding:0; margin:6px 0 4px; font-size:14px; color:var(--ink); }
.legend li { display:flex; align-items:center; gap:7px; }
.legend .sw { display:inline-block; width:14px; height:14px; border-radius:3px; }
.legend .sw.s1 { background:var(--s1); } .legend .sw.s2 { background:var(--s2); } .legend .sw.s3 { background:var(--s3); }
.legend .sw.dash { height:0; width:22px; border-radius:0; border-top:2px dashed var(--s3); background:none; }
.n { display:none; }
@media (max-width:640px) { .w { display:none; } .n { display:block; } }
.switch { position:relative; }
.sw-in { position:absolute; opacity:0; width:1px; height:1px; margin:0; }
.ctl { display:flex; flex-wrap:wrap; align-items:center; gap:6px 8px; margin:6px 0 8px; font-size:14px; }
.ctl span { color:var(--quiet); margin-right:4px; }
.ctl label { border:1px solid var(--line); border-radius:999px; padding:8px 14px; min-height:40px; display:inline-flex; align-items:center; cursor:pointer; background:var(--paper); color:var(--ink); }
.vars > .v { display:none; }
.sw-in:nth-of-type(1):checked ~ .vars > .v:nth-child(1), .sw-in:nth-of-type(2):checked ~ .vars > .v:nth-child(2), .sw-in:nth-of-type(3):checked ~ .vars > .v:nth-child(3) { display:block; }
.sw-in:nth-of-type(1):checked ~ .ctl label:nth-of-type(1), .sw-in:nth-of-type(2):checked ~ .ctl label:nth-of-type(2), .sw-in:nth-of-type(3):checked ~ .ctl label:nth-of-type(3) { background:var(--accent); border-color:var(--accent); color:var(--on-accent); font-weight:600; }
.sw-in:nth-of-type(1):focus-visible ~ .ctl label:nth-of-type(1), .sw-in:nth-of-type(2):focus-visible ~ .ctl label:nth-of-type(2), .sw-in:nth-of-type(3):focus-visible ~ .ctl label:nth-of-type(3) { outline:2px solid var(--accent); outline-offset:2px; }
.tv { margin-top:8px; } .tv table { font-size:14px; }
figcaption { font-size:14px; color:var(--quiet); margin-top:10px; line-height:1.5; } figcaption b { color:var(--ink); font-weight:600; }
.back { font-size:15px; margin:0 auto 10px; }
@media print { .ctl, .tv summary { display:none; } .vars > .v { display:block !important; } .w { display:block !important; } .n { display:none !important; } }
"""

LEDE = (f"Every chart is computed from the calculator's prices and formulas: a site is {usd(ENV_ONE)} of hardware and {usd(ENV_MO)} a month in links\n"
        f"  and firewall subscriptions, and one goatnet's cloud line is {usd(NET_SITE)} a month at the defaults. Hover a chart for its values, or open its table.\n"
        f"  Prices checked {D}.")
calc_url = "../"
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>goat cost calculator: how cost scales</title>
<meta name="description" content="Charts of how a goatnet's cost grows with sites, users, data, regions and integrations, computed from the cost calculator's own prices and formulas.">
<!-- sitebar:head --><!-- /sitebar:head -->
<style>
{css}
{CHART_CSS}
</style>
</head>
<body>
<!-- sitebar:top --><!-- /sitebar:top -->
<main>
<header class="band top">
  <p class="back"><a href="{calc_url}">Back to the cost calculator</a></p>
  <h1>Hardware cost grows with sites; cloud cost grows with users times data</h1>
  <p class="tagline">How a goatnet's cost scales with sites, users, data, regions and integrations.</p>
  <p class="lede">{LEDE}</p>
</header>
{''.join(SECTIONS)}
<section class="band alt" id="method">
  <h2>Method</h2>
  <p>The page is written by <code>projections/build.py</code> from the calculator's <code>defaults.json</code> with the formulas in <code>model.py</code>,
  the same ones the <a href="{calc_url}">calculator</a> runs, so a price changed there changes these charts at the next build. Prices exclude tax,
  shipping, installation labor and power; cloud prices are on-demand, which savings plans or reserved instances lower.</p>
</section>
</main>
<!-- sitebar:pager --><!-- /sitebar:pager -->
</body>
</html>
"""
if __name__ == "__main__":  # build.py --out imports this file for its sections and writes nothing here
    out = sitebar.apply(page, sitebar.page_of(OUT))
    if "--check" in sys.argv:
        if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != out:
            raise SystemExit("docs/goat/cost-calculator/projections/index.html is not current: run its build.py and commit the result")
        print("cost-calculator/projections/index.html is current")
    else:
        open(OUT, "w", encoding="utf-8").write(out)
