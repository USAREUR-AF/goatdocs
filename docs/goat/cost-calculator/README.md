# cost-calculator

The goat cost calculator, served at <https://usareur-af.github.io/goatdocs/goat/cost-calculator/>. It prices a
goat site, a three-environment lab or a federated pair (one-time hardware, monthly links and firewall subscriptions,
each goatnet's cloud relays, and the 3-year total), and works out cloud relay cost as traffic grows, step by step,
from producers, consumers, message rate and size. Every default price is a typical list price for its hardware class, with the
date it was read; hardware is described by class and specification. `index.html` is one self-contained file: its styles, script and data are inline, so a saved copy
works offline (without the site bar's own stylesheet the bar shows as a plain list of links).

## What it models

| Part | Model |
|---|---|
| Environment | goat's standard site formation: four fanless industrial PCs (core A, core B, obs A, obs B), a next-generation firewall appliance with its subscriptions, a managed switch, a network-gear jump box, a break-glass node with its own LTE line and power, a rack and a UPS, and three internet links (commercial ISP, satellite, LTE backup). Every environment is identical; the calculator prices one and multiplies |
| One-time | the sum of the environment's hardware, times the number of environments, plus the spares percentage |
| Monthly | links and firewall subscriptions per environment, plus each goatnet's cloud line |
| Cloud line, per goatnet | relays × (instance price + 20 GB disk + public IPv4) + one relay health host + boundary hosts + data out at AWS's volume tiers |
| Cloud at scale | ingress = producers × messages/s × bytes × 8; delivered = ingress × consumers × share received; relayed = delivered × share relayed; data out = relayed × 328.5 GB per Mbps-month, priced by tier; relays = max(minimum per region, ⌈peak ÷ planned capacity per relay⌉) spread evenly over regions |
| 3-year total | one-time + 36 × monthly |

Relay capacity is measured goat-relay throughput: 871 Mbps on a compute-optimized 8 vCPU instance (QUIC, 16 flows) and
about 190 Mbps on a burstable 2 vCPU, 1 GiB instance (30-second runs; burstable instances slow under sustained load). The planned load per relay (default 50%) leaves headroom.

## Where the default prices come from

All read on 7 December 2026: typical list prices for each class, rounded (machines to the nearest $100). `defaults.json`
holds each item's price and description.

| Item | Default |
|---|---:|
| Fanless industrial PC, core: 16-core low-power CPU, 32 GB ECC, 2 TB self-encrypting NVMe, TPM 2.0 | $7,900 |
| Fanless industrial PC, obs: same CPU, 64 GB, 2 TB self-encrypting NVMe, TPM 2.0 | $11,100 |
| Fanless industrial PC, lean: 16 GB, 1 TB | $5,300 |
| Fanless industrial PC, second model, core and obs | $7,900, $11,100 |
| Small two-port industrial PC: 4-core, 8 GB, 256 GB self-encrypting NVMe, two 1 GbE, TPM 2.0; jump box or break-glass node | $1,200 |
| Compact fanless industrial PC, jump box alternative | $1,500 |
| Single-board x86 server, 4-core, 16 GB; break-glass node | $400 |
| Next-generation firewall appliance, small branch class | $1,800 |
| Firewall security subscriptions, 3 years | about $3,200 ($89 a month) |
| Managed switches: compact 12 × 1G with 2 × 10G; 24 × 1G with 4 × 10G; 16-port small-office | $1,600, $900, $300 |
| Industrial LTE router (US bands), LTE backup and break-glass line | $240 |
| LTE business backup data plan | $30 a month |
| Rack UPS, 1500 VA, 2U; 12U wall-mount open-frame rack; desktop battery backup, 600 VA | $1,100, $130, $80 |
| Commercial ISP, business fiber 1 Gbps; business cable 1.25 Gbps | $160, $150 a month |
| AWS relay instances, disks, addresses, data out | per `aws_list_prices` in `defaults.json`: AWS Price List API, on-demand in a European region, effective 1 December 2026; data transfer list effective 1 November 2026 |

Items with no public price take your price on the page and count as $0 until you enter one: firewall premium support,
satellite internet (LEO) terminal and service, a blade chassis, and a rugged short-depth server.

## Changing the defaults

1. Edit `defaults.json`: an item's `one` (one-time USD) or `mo` (USD a month), its `src` and the `checked`
   date; `text` holds the page's sentences that describe the hardware; `slots` sets which items a dropdown offers (the first is the default); `presets` sets the three shapes;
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

`build.py --defaults <file> --out <page.html>` writes one self-contained page, calculator and charts together, from
another defaults file of the same shape; it applies no site bar and loads nothing from outside the file.
