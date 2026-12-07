#!/usr/bin/env python3
"""Writes the goat cost calculator page, index.html, from defaults.json, calc.css and calc.js.

  python3 -I docs/goat/cost-calculator/build.py           write index.html and print the headline numbers
  python3 -I docs/goat/cost-calculator/build.py --check   fail when index.html is not what this writes

Every price, source and date is in defaults.json; change a price there and run this script.
The site bar, "On this page" row and pager come from the design system's sitebar.py.
Standard library only.
"""
import html
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "design-system"))
import sitebar  # noqa: E402

OUT = os.path.join(HERE, "index.html")
J = json.load(open(os.path.join(HERE, "defaults.json"), encoding="utf-8"))
D = J["checked"]
HORIZON = J["horizon_months"]
ITEMS = J["items"]
for i in ITEMS:
    i["approx"] = False
ITEM = {i["id"]: i for i in ITEMS}
SLOTS, FIXED, TOGGLES, QUOTES = J["slots"], [tuple(f) for f in J["fixed"]], J["toggles"], J["your_prices"]
PUB_TIERS = [{k: t[k] for k in ("id", "short", "name", "type", "per", "regions")} for t in J["relay_classes"]]
TIERS = J["relay_classes"]
TIER = {t["id"]: t for t in TIERS}
SPEC = {t["id"]: t["spec"] for t in TIERS}
CAP = J["relay_capacity_mbps"]
SUPPORT = J["support_per_month"]
DTO_TIERS = [tuple(t) for t in J["data_out_tiers"]]
DTO = DTO_TIERS[0][1]
GB_PER_MBPS_MONTH = J["gb_per_mbps_month"]
GP3 = J["aws_list_prices"]["gp3_usd_per_gb_month"]
IPV4 = J["aws_list_prices"]["public_ipv4_usd_per_hour"]
PRESETS = J["presets"]
SCALE_DEF = J["scale_defaults"]
SPARES = J["spares_percent"]
DEFAULT_SEL = {s["k"]: s["choices"][0] for s in SLOTS}


def dto_cost(gb):
    c, left = 0.0, gb
    for size, rate in DTO_TIERS:
        take = left if size is None else min(left, size)
        c += take * rate
        left -= take
        if left <= 0:
            break
    return c


def env_lines():
    return [(DEFAULT_SEL[s["k"]], s["qty"]) for s in SLOTS] + FIXED


def net_mo(n):
    return n["relays"] * (TIER[n["tier"]]["per"] + SUPPORT["relay_extra"]) + SUPPORT["health"] + n["bn"] * SUPPORT["boundary"] + dto_cost(n["tb"] * 1024)


def totals(p, spares=SPARES):
    L = env_lines()
    one = sum(ITEM[i]["one"] * q for i, q in L) * p["envs"] * (1 + spares / 100)
    mo = sum(ITEM[i]["mo"] * q for i, q in L) * p["envs"] + sum(net_mo(n) for n in p["nets"])
    return dict(one=one, mo=mo, tco=one + HORIZON * mo)


def scale(i):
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


T = {k: totals(p) for k, p in PRESETS.items()}
EX = scale(SCALE_DEF)
EX50 = scale(dict(SCALE_DEF, f=50))
DATA = dict(items={i["id"]: {k: i[k] for k in ("name", "short", "one", "mo", "quote", "approx", "g")} for i in ITEMS}, slots=SLOTS, fixed=FIXED,
            toggles=TOGGLES, quotes=QUOTES, tiers=PUB_TIERS, support=SUPPORT, dto=DTO, presets=PRESETS, horizon=HORIZON, dev=0,
            dtoTiers=DTO_TIERS, scaleDef=SCALE_DEF, gbpm=GB_PER_MBPS_MONTH, cap=CAP, tierPer={t["id"]: t["per"] for t in TIERS})


def usd(v): return f"${v:,.0f}"
def esc(s): return html.escape(str(s), quote=True)

rows = []
for g in ["Computers", "Network gear", "Links", "Optional, later"]:
    rows.append(f'<tr class="grp"><td colspan="5">{g}</td></tr>')
    for i in [x for x in ITEMS if x["g"] == g]:
        price = '<span class="qn">your price</span>' if i["quote"] else (usd(i["one"]) if i["one"] else "")
        mo = "" if i["quote"] else (f'{usd(i["mo"])}/mo' if i["mo"] else "")
        note = esc(i["spec"]) + (f'<br>{esc(i["how"])}' if i["how"] else "")
        src = f'<a href="{esc(i["url"])}">{esc(i["src"])}</a>' if i["url"] else esc(i["src"])
        rows.append(f'<tr><td>{esc(i["name"])}<br><span class="how">{note}</span></td><td class="num">{price}</td><td class="num">{mo}</td><td>{src}</td><td class="nw">{"" if i["quote"] else D}</td></tr>')
cloud_rows = "".join(f'<tr><td>{esc(t["name"])}<br><span class="how">{SPEC[t["id"]]}; eu-central-1 on-demand</span></td><td class="num">{usd(t["per"])}/mo per relay</td></tr>' for t in TIERS)
cloud_rows += (f'<tr><td>Relay disk and public address<br><span class="how">20 GB gp3 at ${GP3}/GB-month, one IPv4 address at ${IPV4}/hour</span></td><td class="num">{usd(SUPPORT["relay_extra"])}/mo per relay</td></tr>'
               f'<tr><td>Relay health host<br><span class="how">t3.small, 20 GB, one address</span></td><td class="num">{usd(SUPPORT["health"])}/mo per goatnet</td></tr>'
               f'<tr><td>Boundary host<br><span class="how">t3.small, 16 GB, one address</span></td><td class="num">{usd(SUPPORT["boundary"])}/mo each</td></tr>'
               f'<tr><td>Data out to the internet, first 10 TB a month<br><span class="how">eu-central-1 and us-east-1; then $0.085 to 50 TB, $0.07 to 150 TB, $0.05 beyond</span></td><td class="num">${DTO}/GB</td></tr>')
quotes = [i["name"] for i in ITEMS if i["quote"]]
DATA = dict(items={i["id"]: {k: i[k] for k in ("name", "short", "one", "mo", "quote", "approx", "g")} for i in ITEMS}, slots=SLOTS, fixed=FIXED,
            toggles=TOGGLES, quotes=QUOTES, tiers=PUB_TIERS, support=SUPPORT, dto=DTO, presets=PRESETS, horizon=HORIZON, dev=0,
            dtoTiers=DTO_TIERS, scaleDef=SCALE_DEF, gbpm=GB_PER_MBPS_MONTH, cap=CAP, tierPer={t["id"]: t["per"] for t in TIERS})

css = open(os.path.join(HERE, "calc.css"), encoding="utf-8").read()
js = open(os.path.join(HERE, "calc.js"), encoding="utf-8").read()
DATA["checked"] = D

s, l, p = T["site"], T["lab"], T["pair"]
L1 = sum(ITEM[i]["one"] * q for i, q in env_lines()) * 1.1
SHARE = sum(ITEM[DEFAULT_SEL[k]]["one"] * 2 for k in ("core", "obs")) / (L1 / 1.1)
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>goat cost calculator</title>
<meta name="description" content="What a goat site, a three-environment lab or a federated pair costs: hardware, links, firewall subscriptions and cloud relays, with every price sourced and dated.">
<!-- sitebar:head --><!-- /sitebar:head -->
<style>
{css}
.sitebar ~ main .band:first-child {{ padding-top:clamp(20px,3vw,40px); }}
textarea {{ width:100%; min-height:220px; font:14px/1.45 var(--mono); padding:10px; border:1px solid var(--line); border-radius:8px; background:var(--paper); color:var(--ink); }}
</style>
</head>
<body>
<!-- sitebar:top --><!-- /sitebar:top -->
<main>
<header class="band top">
  <h1>A goat site costs {usd(s['one'])} up front and {usd(s['mo'])} a month before satellite service; a three-environment lab costs {usd(l['one'])} and {usd(l['mo'])}</h1>
  <p class="tagline">Hardware, links, firewall subscriptions and cloud relays for a goatnet, priced from public list prices.</p>
  <p class="lede">Choose a shape, change any part, and read one-time, monthly and 3-year cost. Four OnLogic Karbon 802 machines are {SHARE:.0%} of a site's hardware. Satellite internet and a few other items have no public price: enter yours. Prices checked {D}.</p>
  <div class="kpis">
    <div class="kpi"><span>Single site</span><b>{usd(s['one'])}</b><i>+ {usd(s['mo'])}/mo · 3 years {usd(s['tco'])}</i></div>
    <div class="kpi"><span>Three-environment lab</span><b>{usd(l['one'])}</b><i>+ {usd(l['mo'])}/mo · 3 years {usd(l['tco'])}</i></div>
    <div class="kpi"><span>Federated pair</span><b>{usd(p['one'])}</b><i>+ {usd(p['mo'])}/mo · 3 years {usd(p['tco'])}</i></div>
    <div class="kpi"><span>Cloud at scale</span><b>{usd(EX['total'])}/mo</b><i>200 producers, 50 consumers, worked below</i></div>
  </div>
</header>

<section class="band" id="calc">
  <h2>Calculator</h2>
  <div class="presets" role="group" aria-label="Shape">
    <button data-p="site">Single site</button><button data-p="lab">Three-environment lab</button><button data-p="pair">Federated pair</button>
  </div>
  <div class="calc">
    <div class="inputs">
      <fieldset><legend>Each environment</legend>
        <label class="row">Environments <input type="number" id="envs" min="1" max="20" step="1"></label>
        <div id="slots"></div>
        <div id="toggles"></div>
        <label class="row">Spares on hardware, % <input type="number" id="spares" min="0" max="100" step="1"></label>
      </fieldset>
      <fieldset><legend>Your prices</legend>
        <p class="small">Items with no public price count as $0 until you enter a price.</p>
        <div id="quotes"></div>
      </fieldset>
      <fieldset><legend>Cloud relays, per goatnet</legend>
        <div id="nets"></div>
        <button id="addnet" class="ghost">Add a goatnet</button>
      </fieldset>
    </div>
    <aside class="result" aria-live="polite">
      <div class="big"><span>One-time</span><b id="r1"></b></div>
      <div class="big"><span>Monthly</span><b id="r2"></b></div>
      <div class="big tco"><span>3-year total</span><b id="r3"></b></div>
      <div id="bars"></div>
      <p class="small" id="qnote"></p>
      <button id="reset" class="ghost">Reset to defaults</button>
    </aside>
  </div>
  <details><summary>Bill of materials for this shape</summary><div class="scroll"><table id="bom"></table></div></details>
  <h3>Copy this estimate</h3>
  <button id="copyest">Copy the estimate as text</button> <span class="small" id="copynote"></span>
  <textarea id="esttext" readonly aria-label="The current estimate as text"></textarea>
</section>

<section class="band alt" id="scale">
  <h2>Cloud relays at scale: data out grows with producers times consumers, relay count with the peak</h2>
  <p>Relays carry the traffic between peers that cannot reach each other directly. What a goatnet pays for them is mostly data out to the internet, which grows with every producer's stream multiplied by every consumer that receives it; relay hosts are a smaller, step-wise cost set by the peak. The defaults are planning values to replace with your own: a message of about 1,000 bytes, one quarter of traffic relayed, and a peak of twice the average. One Mbps for a 730-hour month is 328.5 GB. Relay capacity is measured: goat-relay carried 871 Mbps on a c7i.2xlarge and about 190 Mbps on a t3.micro in short runs.</p>
  <div class="calc">
    <div class="inputs"><fieldset><legend>Traffic</legend><div class="sgrid" id="sin"></div></fieldset></div>
    <aside class="result" aria-live="polite">
      <div class="big"><span>Data out</span><b id="s1"></b></div>
      <div class="big"><span>Relays</span><b id="s2"></b></div>
      <div class="big tco"><span>Cloud per month</span><b id="s3"></b></div>
      <button id="sadd">Add to the calculator as a goatnet</button>
      <p class="small" id="saddnote"></p>
    </aside>
  </div>
  <h3>The arithmetic, with your numbers</h3>
  <div class="scroll"><table class="steps"><thead><tr><th>Step</th><th>Formula</th><th class="num">Result</th></tr></thead><tbody id="ssteps"></tbody></table></div>
  <h3>Worked example: 200 producers, 50 consumers</h3>
  <p>Each producer sends 10 messages a second of 1,000 bytes, and every consumer receives every producer. Ingress is 200 × 10 × 1,000 bytes × 8 = {EX['ing']:,.0f} Mbps. Each consumer gets its own copy, so 50 consumers receive {EX['dlv']:,.0f} Mbps. One quarter is relayed: {EX['rel']:,.0f} Mbps through the relays on average, {EX['gb']:,.0f} GB a month, which costs {usd(EX['dto'])} in data out at AWS's tiers. At twice the average for the peak, the relays must carry {EX['peak']:,.0f} Mbps; planned at half of the measured 871 Mbps, a c7i.2xlarge takes {EX['cap']:,.0f} Mbps, so {EX['need']} relay covers the load and the one-per-region minimum across 3 regions sets {EX['relays']} relays at {usd(EX['comp'])} a month with the relay health host. Total: about {usd(EX['total'])} a month, {EX['dto']/EX['total']:.0%} of it data out. Halving the share of producers each consumer receives roughly halves the data out (to {usd(EX50['dto'])} here); it is the lever that matters most.</p>
  <h3>When to add relays in more regions</h3>
  <p>Add regions for distance, add relays for capacity. A relayed packet travels peer → relay → peer, so a relay far from both ends adds its distance twice; place relays in the regions where producers and consumers sit, so the relay hop stays inside the delay the data can bear (an object moving at 50 m/s moves 5 m in 100 ms). Within a region, add relays when the peak exceeds the planned load per relay; the calculator spreads relays evenly over regions and keeps the minimum per region for redundancy.</p>
  <p class="small">The model assumes each consumer receives its own copy of each stream it subscribes to, data entering AWS is free, and only relayed traffic leaves AWS; direct peer-to-peer traffic costs nothing in the cloud. The t3.micro figure comes from 30-second runs; t3 instances are burstable and slow to a lower baseline under sustained load, so use the c7i.2xlarge for sustained traffic.</p>
  <h3>Relay and cloud prices</h3>
  <div class="scroll"><table class="stack"><thead><tr><th>Item</th><th class="num">Price</th></tr></thead><tbody>{cloud_rows}</tbody></table></div>
  <p class="small">AWS Price List API, on-demand Linux in eu-central-1, effective 1 December 2026; data out from the AWS data transfer price list, effective 1 November 2026.</p>
</section>

<section class="band" id="prices">
  <h2>Prices and sources</h2>
  <p>Every price was read on the linked page on {D}; reseller and secondary sources are named as such. {len(quotes)} items have no public price and take your price.</p>
  <div class="scroll"><table class="stack prices"><thead><tr><th>Item</th><th class="num">One-time</th><th class="num">Monthly</th><th>Source</th><th>Checked</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
</section>

<section class="band alt" id="assume">
  <h2>Assumptions</h2>
  <ul>
    <li>An environment is goat's standard site formation: three internet links (a commercial ISP circuit, satellite internet and an LTE backup) on its own Palo Alto PA-440 firewall, a managed switch, four OnLogic machines (core A, core B, obs A, obs B), a network-gear jump box, a break-glass node with its own LTE line and power, a rack and a UPS. Every environment is identical, so the calculator prices one set and multiplies.</li>
    <li>Computers: goat's host-class machines are the OnLogic Karbon 802 (preferred) and Karbon 801; both configurations take 2 TB. The jump box is an OnLogic CL260 with two network ports; the break-glass node is a ZimaBoard 2 or a CL260.</li>
    <li>The PA-440 subscription bundle is its 3-year price spread over 36 months.</li>
    <li>Cloud: relays and their support hosts run on-demand in AWS. Savings plans or reserved instances lower this.</li>
    <li>3-year total = one-time hardware with spares + 36 months of recurring cost. Prices exclude tax, shipping, installation labor and power.</li>
  </ul>
  <p class="small">The defaults live in this page's source and in the README beside it, with how to change them.</p>
</section>
</main>
<!-- sitebar:pager --><!-- /sitebar:pager -->
<script id="data" type="application/json">{json.dumps(DATA)}</script>
<script>
{js}
</script>
</body>
</html>
"""
out = sitebar.apply(page, sitebar.page_of(OUT))
if "--check" in sys.argv:
    if open(OUT, encoding="utf-8").read() != out:
        raise SystemExit("docs/goat/cost-calculator/index.html is not current: run its build.py and commit the result")
    print("cost-calculator/index.html is current")
else:
    open(OUT, "w", encoding="utf-8").write(out)
    for k, v in T.items():
        print(f"{k}: one-time {usd(v['one'])}, monthly {usd(v['mo'])}, 3 years {usd(v['tco'])}")
    print(f"scale example: {usd(EX['total'])} a month ({usd(EX['dto'])} data out, {EX['relays']} relays)")
