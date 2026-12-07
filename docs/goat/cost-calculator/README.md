# cost-calculator

The goat cost calculator, served at <https://usareur-af.github.io/goatdocs/goat/cost-calculator/>. It prices a
goat site, a three-environment lab or a federated pair (one-time hardware, monthly links and firewall subscriptions,
each goatnet's cloud relays, and the 3-year total), and works out cloud relay cost as traffic grows, step by step,
from producers, consumers, message rate and size. Every default price is a public list price with its source and the
date it was read. `index.html` is one self-contained file: its styles, script and data are inline, so a saved copy
works offline (without the site bar's own stylesheet the bar shows as a plain list of links).

## What it models

| Part | Model |
|---|---|
| Environment | goat's standard site formation: four OnLogic machines (core A, core B, obs A, obs B), a Palo Alto PA-440 with its subscriptions, a managed switch, a network-gear jump box, a break-glass node with its own LTE line and power, a rack and a UPS, and three internet links (commercial ISP, satellite, LTE backup). Every environment is identical; the calculator prices one and multiplies |
| One-time | the sum of the environment's hardware, times the number of environments, plus the spares percentage |
| Monthly | links and firewall subscriptions per environment, plus each goatnet's cloud line |
| Cloud line, per goatnet | relays × (instance price + 20 GB disk + public IPv4) + one relay health host + boundary hosts + data out at AWS's volume tiers |
| Cloud at scale | ingress = producers × messages/s × bytes × 8; delivered = ingress × consumers × share received; relayed = delivered × share relayed; data out = relayed × 328.5 GB per Mbps-month, priced by tier; relays = max(minimum per region, ⌈peak ÷ planned capacity per relay⌉) spread evenly over regions |
| 3-year total | one-time + 36 × monthly |

Relay capacity is measured goat-relay throughput: 871 Mbps on a c7i.2xlarge (QUIC, 16 flows) and about 190 Mbps on a
t3.micro (30-second runs; t3 instances are burstable). The planned load per relay (default 50%) leaves headroom.

## Where the default prices come from

All read on 7 December 2026. `defaults.json` holds each item's price, source name and link.

| Item | Default | Source |
|---|---:|---|
| OnLogic Karbon 802, core (i7-13700TE, 32 GB ECC, 2 TB NVMe, TPM) | $7,888 | onlogic.com/store/k802, configurator part prices |
| OnLogic Karbon 802, obs (i7-13700TE, 64 GB, 2 TB NVMe, TPM) | $11,132 | onlogic.com/store/k802 |
| OnLogic Karbon 802, lean (16 GB, 1 TB) | $5,275 | onlogic.com/store/k802 |
| OnLogic Karbon 801, core and obs | $7,860, $11,104 | onlogic.com/store/k801 |
| OnLogic CL260 (N250, 8 GB, 256 GB NVMe, two 1 GbE, TPM), jump box or break-glass node | $1,172 | onlogic.com/store/cl260 |
| OnLogic Helix 330, jump box alternative | $1,504 | onlogic.com/store/hx330 |
| ZimaBoard 2 (N150, 16 GB), break-glass node | $399 | shop.zimaspace.com |
| Palo Alto PA-440 | $1,797.28 | networkdevicesinc.com (reseller) |
| PA-440 subscription bundle, 3 years | $3,220.50 ($89.46 a month) | networkdevicesinc.com (reseller) |
| Cisco Catalyst 9200CX-12T-2X2G-E, 1300-24T-4X; UniFi USW-Pro-Max-16 | $1,585, $866, $279 | networkdevicesinc.com (reseller); store.ui.com |
| Teltonika RUT241 LTE router, LTE backup and break-glass line | $237 | 5gstore.com (reseller) |
| LTE data plan | $30 a month | phonearena.com (secondary, 2024) |
| APC SMT1500RM2UC UPS; StarTech RK12WALLO rack; APC BE600M1 | $1,100, $128.95, $83.99 | markertek.com, staples.com (resellers) |
| Commercial ISP, AT&T Business Fiber 1 GIG; Comcast Business 1.25 Gbps | $160, $150 a month | business.att.com, business.comcast.com |
| AWS relay instances, disks, addresses, data out | per `aws_list_prices` in `defaults.json` | AWS Price List API, on-demand in eu-central-1, effective 1 December 2026; data transfer list effective 1 November 2026 |

Items with no public price take your price on the page and count as $0 until you enter one: PA-440 Premium support,
satellite internet (LEO) terminal and service, a blade chassis, and a rugged short-depth server.

## Changing the defaults

1. Edit `defaults.json`: an item's `one` (one-time USD) or `mo` (USD a month), its `src`, `url` and the `checked`
   date; `slots` sets which items a dropdown offers (the first is the default); `presets` sets the three shapes;
   `relay_classes` and `support_per_month` hold the cloud prices; `scale_defaults` the traffic example.
2. Run `python3 -I docs/goat/cost-calculator/build.py`. It writes `index.html`, applies the site bar and prints the
   headline numbers. The pages workflow runs it with `--check`.
3. Shared look and behaviour are in `calc.css` and `calc.js`.

The formulas live in `model.py`, which both `build.py` and `projections/build.py` import. `projections/` is the page
"How cost scales" (<https://usareur-af.github.io/goatdocs/goat/cost-calculator/projections/>): six charts of cost
against sites, users, data volume, relay regions and integrations, and the 3-year total, written by
`python3 -I docs/goat/cost-calculator/projections/build.py` from the same defaults. Change a price and run both
scripts; the pages workflow checks both with `--check`.

A reader's own changes on the page (choices, prices entered, goatnets added) stay in their browser only.
