"""The cost calculator's model: defaults.json and the formulas the calculator page uses.

build.py (the calculator) and projections/build.py (the charts) both compute from here, so the two
pages cannot disagree. calc.js carries the same formulas for the page's live inputs.
Standard library only.

The defaults file is defaults.json beside this file; `--defaults <path>` on the command line of either build script
reads another file of the same shape instead.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULTS = (os.path.abspath(sys.argv[sys.argv.index("--defaults") + 1]) if "--defaults" in sys.argv
            else os.path.join(HERE, "defaults.json"))
J = json.load(open(DEFAULTS, encoding="utf-8"))
D = J["checked"]
HORIZON = J["horizon_months"]
ITEMS = J["items"]
for i in ITEMS:
    i["approx"] = False
ITEM = {i["id"]: i for i in ITEMS}
SLOTS, FIXED, TOGGLES, QUOTES = J["slots"], [tuple(f) for f in J["fixed"]], J["toggles"], J["your_prices"]
TIERS = J["relay_classes"]
TIER = {t["id"]: t for t in TIERS}
CAP = J["relay_capacity_mbps"]
SUPPORT = J["support_per_month"]
DTO_TIERS = [tuple(t) for t in J["data_out_tiers"]]
GB_PER_MBPS_MONTH = J["gb_per_mbps_month"]
PRESETS = J["presets"]
SCALE_DEF = J["scale_defaults"]
SPARES = J["spares_percent"]
DEFAULT_SEL = {s["k"]: s["choices"][0] for s in SLOTS}
TEXT = J["text"]
CAP_PROD = next(k for k, v in CAP.items() if v["tier"] == "prod")
CAP_DEV = next(k for k, v in CAP.items() if v["tier"] == "dev")


def dto_cost(gb):
    """Data out to the internet for a month, priced at AWS's volume tiers."""
    c, left = 0.0, gb
    for size, rate in DTO_TIERS:
        take = left if size is None else min(left, size)
        c += take * rate
        left -= take
        if left <= 0:
            break
    return c


def env_lines(sel=None):
    sel = sel or DEFAULT_SEL
    return [(sel[s["k"]], s["qty"]) for s in SLOTS] + FIXED


def net_mo(n):
    """One goatnet's cloud line a month: relays, disks and addresses, the relay health host, boundary hosts, data out."""
    return n["relays"] * (TIER[n["tier"]]["per"] + SUPPORT["relay_extra"]) + SUPPORT["health"] + n["bn"] * SUPPORT["boundary"] + dto_cost(n["tb"] * 1024)


def totals(p, spares=SPARES, sel=None):
    L = env_lines(sel)
    one = sum(ITEM[i]["one"] * q for i, q in L) * p["envs"] * (1 + spares / 100)
    mo = sum(ITEM[i]["mo"] * q for i, q in L) * p["envs"] + sum(net_mo(n) for n in p["nets"])
    return dict(one=one, mo=mo, tco=one + HORIZON * mo)


def env_parts(sel=None):
    """One environment split the way the calculator's bars split it (calc.js calc()): one-time computers, network gear
    and link equipment; monthly links and firewall subscriptions. Spares are not applied here."""
    p = dict(computers=0.0, gear=0.0, link_equipment=0.0, links_mo=0.0, subs_mo=0.0)
    for i, q in env_lines(sel):
        it = ITEM[i]
        if it["g"] == "Computers":
            p["computers"] += it["one"] * q
        elif it["g"] == "Links":
            p["link_equipment"] += it["one"] * q
            p["links_mo"] += it["mo"] * q
        else:
            p["gear"] += it["one"] * q
            p["subs_mo"] += it["mo"] * q
    return p


def scale(i):
    """Cloud relays at scale: data out from producers, consumers, rate and size; relay count from the peak."""
    ing = i["P"] * i["r"] * i["s"] * 8 / 1e6
    dlv = ing * i["C"] * i["f"] / 100
    rel = dlv * i["h"] / 100
    gb = rel * GB_PER_MBPS_MONTH
    dto = dto_cost(gb)
    peak = rel * i["k"]
    cap = CAP[i["cls"]]["mbps"] * i["u"] / 100
    need = math.ceil(peak / cap) if peak else 0
    per = max(i["m"], math.ceil(need / i["R"]) if need else 0)
    relays = per * i["R"]
    comp = relays * (TIER[CAP[i["cls"]]["tier"]]["per"] + SUPPORT["relay_extra"]) + SUPPORT["health"]
    return dict(ing=ing, dlv=dlv, rel=rel, gb=gb, dto=dto, peak=peak, cap=cap, need=need, relays=relays, comp=comp, total=dto + comp)
