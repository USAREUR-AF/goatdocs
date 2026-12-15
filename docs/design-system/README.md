# GOAT-Net Design System

> An opinionated open-source data substrate for sovereign edge deployments.
> This is the design system that dresses it.

GOAT-Net — Geo-distributed Open Architecture Transformation Network — is the
software-defined tactical data fabric assembled from Netbird (identity-based
WireGuard mesh), Eclipse Zenoh (partition-tolerant pub/sub), an offline-CA
enrollment chain, and phoenix-native peer discipline.

This design system describes the **visual + verbal language** the project uses
when it shows up as an artifact — a brief, a runbook, a status console, a
landing page, a slide. It is **not** the product UI itself; the product surface
is an operator's dashboard, a CLI, and a catalog. This system makes design
artifacts for the project read as one thing.

## Sources

Everything here was derived from material the user attached. If you have access,
read these directly — they're the ground truth and we're downstream of them.

- **The project source repository.**
  Source of the project's voice (root `README.md`, `docs/manifesto/`, `docs/briefs/`),
  the green brand mark (`docs/assets/goat-logo.svg` → `assets/goat-logo.svg`), and
  the diagram library (`docs/briefs/assets/zenoh-in-goat-net/` → `assets/diagrams/`).
- **`raw/zenoh-brief.md`** — the prose tour of how GOAT-Net uses Zenoh. The
  best single sample of the voice.
- **`raw/zenoh-brief.html`** — a 12-slide presentation built around that brief.
  Original is paper-warm + serif; this design system **does not** carry that
  treatment forward. The dark/tactical aesthetic in this kit overrides the brief's
  softer print look.
- **`raw/manifesto.md`** — short summary of the manifesto series. Position
  papers in the source repo at `docs/manifesto/`.

The repo has a lot more — ADRs (`docs/adr/`), runbooks (`docs/operations/`),
findings (`docs/findings/`), and a research backlog (`docs/research/`). If you
need to design something that touches a specific subsystem, go read the
corresponding ADR before designing. The decisions are dense and the language is
specific; the design will be better for matching them.

## Manifest

| File | Role |
|---|---|
| `README.md` | This file. Read first. |
| `SKILL.md` | Cross-compatible skill entry point for Agent Skills / Claude Code. |
| `colors_and_type.css` | All design tokens — primitives + semantic vars + base typography. Import this. |
| `components.css` | Reusable component classes — buttons, chips, inputs, tables, banners, etc. |
| `sitebar.py`, `sitebar.css`, `sitebar.js` | The site bar: the one navigation of every goat page goatdocs serves (see SITE BAR). |
| `sitenav.css`, `sitenav.js` | The top bar of a landing page in its own repository, copied by the splash-page skill (see SITE NAVIGATION). |
| `fonts/geist-latin.woff2` | Geist, Latin subset, variable weight (SIL OFL 1.1, `fonts/LICENSE-OFL-Geist.txt`), loaded by `sitebar.css` and `sitenav.css`. |
| `assets/goat-logo.svg` | The original goat-head mark from the repo (single-path, `#20964f`). |
| `assets/goat-mark.svg` | **Working default mark** — geometric horns + wedge, uses `currentColor`. |
| `assets/goat-mark-curve.svg` | Alternative mark — spiral horns, monoline. |
| `assets/goat-mark-solid.svg` | Alternative mark — filled tactical badge. |
| `assets/diagrams/*.svg` | Stock illustrative diagrams from the Zenoh brief. |
| `preview/*.html` | Design-system tab cards: type, color, spacing, components, brand. |
| `ui_kits/console/` | Operator console UI kit — catalog, peer drawer, command palette. |
| `ui_kits/brief/` | Brief / deck UI kit — 6 slide-type patterns, deck-stage shell. |
| `raw/` | Source documents this system was extracted from. |

---

## CONTENT FUNDAMENTALS

The voice is the single most distinctive thing about this project. Match it
before you match a color.

### Posture

- **Matter-of-fact, technical, specific about failures.**
- **No marketing warmth.** No "we're excited to," no "delighted," no
  "world-class," no "seamless." When something is good, the writing lets
  the reader notice — it doesn't announce.
- **No exclamation points.** Not in headlines, not in CTAs, not in error
  messages. None.
- **No emoji.** Two exceptions in the source: a `⚠` in a migration banner and
  a section pin in the manifesto. If you reach for an emoji, write a sentence
  instead.
- **Acronyms before flourish.** STUN, NAT, PACE, ACME, CGNAT, ML-KEM. Define
  them once in a glossary, then use them straight. The audience knows them
  or will learn.
- **First-person plural for the project, second-person for the reader.**
  *"We keep the old names in these docs so the history still reads."* / *"If you already have a local clone and active work in flight,
  hold your changes locally."*

### Casing

- **Sentence case** for headlines and titles. Not Title Case, not ALL CAPS.
  *"Why splitting things up matters"* — not *"Why Splitting Things Up
  Matters."*
- **UPPERCASE** is reserved for system labels rendered in monospace (e.g.
  `STATUS`, `PEER`, `BLOCK 22`). It signals "this is a tag the machine
  knows," not emphasis.
- **Block-N** convention for in-flight work. Block 22, Block 30, Wave 33.
  When you reference one, it usually links to the implementation plan.

### Sentence shapes

- **Lead with the position, not the context.** From the manifesto authoring
  rules verbatim — and it generalizes. State the claim, then defend it.
- **Allow the long sentence.** The brief writing is dense, with clauses that
  carry conditions: *"Mesh-internal services live at `*.mesh.example`.
  The records resolve only inside the mesh — Cloudflare's public zone holds
  no `A`/`AAAA` records for service hostnames."* Don't shorten by removing
  the qualifying clause.
- **Em-dash is fine; semicolons are common.** Both connect related thoughts
  without ceremony.
- **Numbers stay numerals when they are technical.** "10 systems → 45
  conversations." Spell out only in fully prose passages.

### A few canonical examples

> "If the internet goes down, peers keep talking."

> "A vendor-owned bus is a gilded cage — not the pattern."

> "Status: pre-1.0, pre-tagged-release, in rapid single-contributor
> development."

> "Phoenix-native: peers should rebuild themselves from declarative
> supply-chain artifacts; persistent identity belongs to the operator,
> not the peer."

If your draft reads like marketing, rewrite the sentence as a fact.

---

## VISUAL FOUNDATIONS

The aesthetic is **tactical-console**: near-black backgrounds, a single
phosphor-green accent used sparingly, monospace for anything the machine
considers a value, and sharp corners throughout. The reference frame is a
night-watch terminal, not a SaaS dashboard.

### Two modes

The system ships **dark** (default) and **light** (paper-warm) modes,
matching the two-mode aesthetic of the Zenoh brief
(`raw/zenoh-brief.html`). Toggle via the `data-theme` attribute:

```html
<html data-theme="light">   <!-- paper-warm -->
<html data-theme="dark">    <!-- tactical default -->
<html>                       <!-- follows OS preference, defaults to dark -->
```

The console UI kit ships a `☾ DARK / ☀ LIGHT` toggle in the top bar.
Pages without a toggle default to dark and follow `prefers-color-scheme`
when `data-theme` is unset.

**Only backgrounds, foregrounds, borders, and status-tints shift between
modes.** The brand-green palette (`--c-green-mid` `#20964f` and its hi/flare
derivatives) stays constant; the spacing scale, shape tokens, and timing
tokens do not change.

### Color

- **Two palettes, one accent.**
  - **Dark mode** (default): primary surface `#06090a` (`--bg-page`),
    stepping up through three cooler-than-black greys to `#1e272c` for
    raised cards. No pure black; no white.
  - **Light mode**: primary surface `#fbf8f3` (paper from the Zenoh brief),
    stepping down through `#f0eade` (paper-soft) to `#ddd0b1` for wells.
    Borders use `#c8bfb0` (brief rule). Text is `#1f1d1a` (brief ink).
- **One accent — green.** Brand mark `#20964f` (matches
  `assets/goat-logo.svg`). Two derivatives carry weight in dark mode:
  `#34d97e` (active) and `#6cf5a8` (peak / links). In light mode the
  accent collapses to the brand `#20964f` for contrast and the glow
  effects dim by ~30%. The accent **glows** via a soft drop-shadow
  approximation (`--glow-accent`) on focus rings, live counters, the
  cursor in a terminal. Do not flood with green — it should feel precious.
- **Status colors are desaturated.** Amber for warn, red for fail, blue
  for info, violet for "experimental / pre-1.0". Each pairs a deep tint
  (dark) or a wash (light) with a deeper foreground for contrast.

### Typography

- **Geist + Geist Mono.** Sans for everything human-reading, mono for
  anything the machine knows (IDs, IPs, peer names, durations, command
  output, ADR numbers).
- **No serif.** The original Zenoh brief uses Charter and that aesthetic
  is **not** part of this system going forward.
- **UPPERCASE MONO** is reserved for labels — small, tracked +6%, never
  larger than 13px. Decorative all-caps in sans is forbidden.
- **No display-italic.** The matter-of-fact voice does not lean into things.
- **Tabular numerals everywhere.** Numbers in tables and dashboards must
  align vertically; `font-variant-numeric: tabular-nums` is on every
  mono token.

### Backgrounds

- **No photography.** No stock imagery, no hero shots, no people. The
  product is a substrate; rendering its visuals as a sunset is a
  category error.
- **No gradients as decoration.** A `--glow-accent` is a focused emission,
  not a fill. The only large gradient we ship is a near-imperceptible
  vertical fade on page backgrounds to mark depth.
- **Scanlines and a 24px grid** are available as overlays
  (`--scanline`, `--grid-overlay`) for hero surfaces and live-data
  panels. Use one or the other, not both. Both should sit at low
  opacity — the moment they're noticeable, they're too strong.
- **Diagrams from the brief library** (`assets/diagrams/*.svg`) are
  acceptable as full-bleed illustration, recolored to system tokens.

### Borders, corners, shadows

- **Sharp corners are the default.** `border-radius: 0` for cards,
  panels, sections. `2px` (`--r-1`) is acceptable for inputs and
  buttons. **Pill (`999px`) is allowed only for status chips.**
- **Borders are 1px hairlines.** `--c-line` for ambient, `--c-line-2`
  for visible separation, `--c-line-3` for focus. No double borders;
  no inset borders.
- **No drop shadows in the casual sense.** Dark UI doesn't need them.
  The only `box-shadow` we use is the green focus/glow ring
  (`--glow-accent`, `--glow-soft`, `--glow-text`).

### Hover, press, focus

- **Hover** raises surface lightness by one step (e.g. `--bg-card` →
  `--bg-hover`). It does not change color hue. Links flip to
  `--accent-flare` and pick up `--glow-text`.
- **Press** uses `--bg-active` plus a 1px inset border in
  `--c-line-2`. No scale or shrink — that's a consumer-app gesture.
- **Focus** is always the green ring: `box-shadow: var(--glow-accent)`.
  Visible at all times for keyboard users; never removed.
- **Disabled** drops to `--fg-disabled` text on `--bg-card` with no
  hover response.

### Motion

- **Linear and short.** `--dur-fast` (90ms) for state changes,
  `--dur-base` (140ms) for surfaces, `--dur-slow` (240ms) for entry
  of new panels. Ease is a near-linear `cubic-bezier(0.2, 0, 0.2, 1)`.
- **No bounce, no spring, no overshoot.** This isn't a consumer app.
- **Cursor blink** at 1.0s is acceptable on terminal-like surfaces.
- **Data updates flash green for one beat** then settle to default.
  A "tick" on a live counter — barely noticeable, never strobing.
- **No entrance animations on page load** beyond a 90ms fade-in.

### Transparency + blur

- **Used only for modals and overlays.** Page-level transparency is a
  marketing aesthetic and doesn't belong here.
- **Backdrop blur** is fine on a focused dialog (8–12px), against a
  dimmed (`rgba(0,0,0,0.6)`) scrim.
- **Inline transparency** for ambient state (e.g. dim a peer that
  hasn't reported in 5s to 50% opacity).

### Cards

- Flat — `--bg-card` (`#161e22`) on a `--bg-panel` (`#11171a`) page.
- 1px `--c-line` border. Sharp corners.
- Generous internal padding (`--s-6` / 24px minimum).
- Optional 1px top-edge `--accent` strip when the card represents
  a primary action surface or "live" data. Not on every card.
- **Never:** colored left border with everything else neutral. That's
  a SaaS card and it does not appear here.

### Layout rules

- **24-column grid at 1280px and above; 12 at 960; 4 at mobile.**
  Gutters at `--s-6` (24px), margins at `--s-7` (32px).
- **Top nav is sticky**, 56px tall, hairline underline: the site navigation
  component below.
- **Sticky section anchors** for long-form docs (the project's
  natural rhythm is the ADR/runbook page).
- **Footers are minimal:** repo link, license badge, build SHA.

### Imagery

- The diagrams in `assets/diagrams/` are the closest the system gets
  to imagery. They're line-drawings in `currentColor` so they tint to
  whatever surface they sit on.
- **No round avatars.** Peer identity is a fingerprint (mono), not a
  face.
- **No stock photography**, ever. If you find yourself wanting a
  photo, you have not done enough with type.

---

## SITE BAR

**The rules: never more than one horizontal bar; page contents live in the
left-hand list or the Contents menu; the site bar never changes between pages.**
No strip above the site bar, no row of section links under it, no page-local bar,
and on an MkDocs page its theme header is its one bar. Every goat page goatdocs
serves (`docs/goat/**` and `docs/hello-galaxy/`) carries the same bar, with the
same items in the same order, at the same width, in the same colors. Only the
mark of the current page and its group differs.

| File | Role |
|---|---|
| `sitebar.py` | The structure (`GROUPS`, `PAGES`) and the generator. The only place the navigation is written down |
| `sitebar.css` | The look: its own palette, light and dark, Geist from `fonts/` |
| `sitebar.js` | Menus (click, Enter/Space, arrow keys, Home/End, Escape, a click outside), the phone menu, the Contents menu, and the contents' scroll-spy |

The bar, left to right: the goat wordmark (to `goat/`), **Overview**,
**Security** (menu), **Components** (menu), **Guides** (menu), **All pages**,
**Contents** (the page's sections; below 1200 px, where the left-hand list is hidden),
and GitHub at the far right.

| Group | Pages, in previous/next order | Back to |
|---|---|---|
| Security | Security, Security in plain words, Hybrid encryption, Diffie-Hellman, Elliptic curves, Quantum and AI threats, Security notes and sources | `goat/security/` |
| Components | goatbuilder, goat command line, panoscope, Fieldkit feeds, For industry | `goat/#parts` |
| Guides | Hello Galaxy tutorial, Landing pages | `goat/pages/` |

A page never writes this markup. It holds marker pairs, and `sitebar.py` fills them:

```html
<head> … <!-- sitebar:head --><!-- /sitebar:head --></head>          face, sitebar.css, sitebar.js
<body><!-- sitebar:top --><!-- /sitebar:top -->                      the bar and the page's contents list
  … <!-- sitebar:related --><!-- /sitebar:related -->                 optional: "Related explainers" (RELATED)
  <!-- sitebar:pager --><!-- /sitebar:pager --><footer> …            previous / next within the group
    <!-- sitebar:elsewhere --><!-- /sitebar:elsewhere --> …          optional, in the footer: the Elsewhere links
```

The footer's Elsewhere links come from `docs/goat/pages/groups.json` (`elsewhere`): a
few groups, each a short label over at least two links, naming catalogue pages by
slug, or one of four fixed destinations (`@docs`, `@pages`, `@repos`, `@errors`: the
documentation home, the goat pages catalogue, the repository index and the error-code
table). Only top-level pages may be named; the generator refuses a sub-page (an entry
with a `parent` in `catalog.json`) and marks a page not ready for use with its status.

A page with a `build.py` calls `sitebar.apply(html, "goat/<slug>/")` on what it
writes (the crypto explainers through `crypto-kit/kit.py`'s `write_or_check`). A
hand-written page is filled by `python3 -I docs/design-system/sitebar.py --write`.
CI runs `sitebar.py --check`: it fails when any page's markers differ from what
the generator writes, when a page's site bar differs from the canonical one once
the current marks are removed and links resolved, when a contents link
names an id the page lacks, and when a page still carries the old `sitenav` bar
or the goat-tree strip.

CI also runs `.github/pages/navcheck.py site`, which renders every page in Chrome
(Playwright) at 360, 390, 768, 1024, 1280, 1440 and 1920 px, with the menus closed and
then each menu open, and fails on any of these:

| Never | What the check measures |
|---|---|
| More than one horizontal bar | a strip above the site bar, a second bar stuck to the top, the old `sitenav` beside it, the old "On this page" row, or any row of three or more links side by side across the top of the page |
| Contents over the page | the left-hand contents list intersecting any text, figure, image, table or link of the page, at the top, a third, two thirds and the end of the page |
| A restyled bar | any bar item whose type, weight, color, height or width differs from the same item on goat/ at the same width |
| Navigation past the edge | any part of the bar, the contents list or the previous/next row running past the window's right edge |
| A second bar on an MkDocs page | the home page and two documentation pages: their theme header is the one bar; the site bar or any other bar beside it fails |
| A cut label | a label's `scrollWidth` above its `clientWidth`; a label outside the window or outside a box that clips it; a row of links that overflows and hides some |
| A wrapped label | any label laid out on two lines |
| Overlap | two items of the bar, or of one open menu, intersecting |
| An orphan separator | a separator without an item on both sides, or a stray character (a dot, a bar) in the bar outside any item |
| A bare mark | the wordmark not being the goat mark plus the word goat |
| Changed markup | the bar's markup differing from the one `sitebar.py` writes |

What keeps a label whole: the bar's items are a fixed set that fits at 1000 px and
up; below 1000 px the groups move into the Menu panel. Sections never go in the
site bar as links.

Where the contents go: one list, `nav.sitebar-toc`, written once per page.

| Window | Contents |
|---|---|
| 1200 px and up | a vertical list overlaid on the left, in its own 232 px lane, starting 96 px below the bar so it does not read as part of it. Set in a serif in small capitals, 15 px, generously spaced; the section in view gets an accent tick. The page, hero included, moves right by the lane's width, so the list never covers it |
| Below 1200 px | hidden; the **Contents** button in the bar, right side before GitHub, opens the same list as a menu under the bar |

The list is a `nav` with `aria-label="Contents"` and `data-nosnippet`. Print
leaves it out and puts the page back at the left edge. A capture for a preview
(the catalogue's screenshots, taken by `docs/goat/pages/collect.py`) loads the
page with `?preview`, which hides the list and its lane. A page's `og:image` is
its own picture, never a capture with the list in it.

What stays the page's own: its hero, its typography, its colors, its figures.
The design system fixes only what a reader moves between pages with: the one
bar, the one contents pattern, the previous/next row and the shared tokens they
use. A page's own `a`, `button` and `nav` rules never reach the bar: every bar
item takes its type from the bar, and the guard compares each item's type,
weight, color and size across pages.

To add a page: a row in `PAGES` (path, label, sections), its path in one group of
`GROUPS`, the three marker pairs in the page, then `--write` or its `build.py`.

| Rule | How |
|---|---|
| Same everywhere | items, order, width (1200 px, 24 px padding), height (56 px) and palette are fixed in `sitebar.css` and `sitebar.py`, never taken from the page |
| Current page and group | the page's own link gets `aria-current="page"` (accent bar and accent text in its menu); its group's button gets `data-current` (2 px accent underline on the bar's lower edge) |
| Menus | a button with `aria-expanded` and `aria-controls`; one open at a time; Escape returns focus to the button. Without the script a `<noscript>` rule opens them on hover and keyboard focus |
| Phones and narrow windows (below 1000 px) | the wordmark, Contents, the Menu button (an icon below 600 px) and the GitHub mark. Menu opens the same groups as one panel, every group expanded |
| Contents | one list per page: on the left from 1200 px, else a menu from the Contents button. The section in view gets `aria-current="location"`. Without the script the button is a link that opens the list (`:target`) |
| Previous / next | at the end of every page in a group: previous, "Group n of m" back to the group, next. The empty end keeps its space, so the row never shifts |
| Type | Geist, self-hosted and preloaded; the wordmark in the system monospace. No label wraps |
| Light and dark | `prefers-color-scheme`, overridden by a page's `data-theme="light"` or `"dark"` on `<html>` |
| Focus | a 2 px accent ring on every link and button |
| No layout shift | the markup is static HTML; the script only toggles attributes |

## SITE NAVIGATION

`sitenav.css` and `sitenav.js` are the top bar of a landing page that lives in
its own repository and is laid down by the splash-page skill (goatdocs' own
pages use the SITE BAR above). The skill carries a copy in
`templates/site/assets/`, and `docs/goat/splash-page/build.py --check` fails when
the copies differ. Preview: `preview/components-sitenav.html`.

```html
<!-- in <head>; the skill's copy sits in assets/ -->
<link rel="preload" href="assets/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/sitenav.css">
<script src="assets/sitenav.js" defer></script>

<!-- the first element after the goat-tree strip, a direct child of <body> so it can stick -->
<header class="sitenav">
  <div class="sitenav__bar">
    <a class="sitenav__brand" href="#top"><svg>…</svg><span>goat security</span></a>
    <div class="sitenav__links">
      <nav class="sitenav__sections" aria-label="On this page">
        <a class="sitenav__link" href="#position">The idea</a><a class="sitenav__link" href="#rebuild">Rebuild</a>
      </nav>
      <nav class="sitenav__site" aria-label="Other pages">
        <a class="sitenav__link" href="../hybrid-encryption/">Hybrid encryption</a><a class="sitenav__link" href="../">goat</a>
      </nav>
    </div>
    <a class="sitenav__gh" href="https://github.com/USAREUR-AF/goatcore"><svg>…GitHub mark…</svg><span>GitHub</span></a>
  </div>
</header>
```

| Rule | How |
|---|---|
| The face is loaded, never a silent fallback | Geist from `fonts/`, preloaded; same origin, no third-party request. The fallback stack starts at `system-ui`, not Arial |
| A label is one item | `white-space: nowrap`; items 26 px apart (22 px below 1100 px), about six word-spaces of Geist at 15 px |
| Two groups | sections of this page first, in ink; then a short hairline; then other pages and GitHub, in the quiet color. GitHub is the mark plus the word |
| Section in view | `sitenav.js` sets `aria-current="location"` on its link; CSS draws a 2 px accent underline on the bar's lower edge. Without the script the links still work |
| Height and alignment | 56 px bar (52 px below 1100 px), wordmark centered in it, in the page's monospace. A page whose column is not 1200 px with 24 px padding sets `style="--sitenav-max: …; --sitenav-pad: …"` on the header so the wordmark lines up with the content |
| Sticky | `position: sticky`, page background at 86% with a 10 px blur behind it; `scroll-padding-top` keeps anchors clear of it |
| Keyboard | 2 px accent focus ring on every link |
| Below 1100 px | wordmark and GitHub mark on the first row; every other link on a second row that scrolls sideways (scroll-snap, edges faded), never wrapping. The script scrolls the active section into view. A page with no section links keeps one row |
| Colors | only the page's roles (`--paper`, `--ink`, `--quiet`, `--rule`, `--accent`), else this system's semantic tokens; no literal in the file. Light and dark follow the page |
| What goes where | a link to an `#id` on this page is a section; any other page is a site link. At most six sections and four site links; a page with more sections names the major ones |

---

## LINKS

**A link is labelled in a few words; a sentence is never the link.** A link in running
text is the name of what it opens ("decision record 1302", "Hybrid encryption"). Where a
paragraph sends the reader on to another page or section, the sentence stays plain text and
a call-to-action link follows it: a few words, `<a class="cta">`.

```html
<p class="more">The connections page numbers every connection in this figure, and shows the
handshake. <a class="cta" href="connections/">Every connection, one by one</a></p>
```

| Rule | Where |
|---|---|
| `a.cta`: an outlined pill in the page's `--accent` (the field-map green, light and dark, on a page without one), with an arrow; filled on hover | `sitebar.css`, which every goat page goatdocs serves loads, so the look is the same on every page |
| No link in running text (a paragraph, list item or definition) over 8 words | `.github/pages/check-link-text.py`, in `.github/workflows/pages.yml`. Cards, buttons, figures, navigation, tables and lists of links are not running text; a cited work's own title takes `data-title` |

## ICONOGRAPHY

The brand mark is `assets/goat-logo.svg` — the original goat-head from the
source repo. Single path, filled `#20964f`. This is what every artifact in
this system uses, in the console top bar, on the brief deck cover, and on
any chrome that carries identity.

The wordmark is **GOAT-Net** — uppercase GOAT, hyphen, capitalized Net.
Never `goat·net`, `GOATnet`, `Goat-Net`, or `Goat Net`.

> Three minimalist alternates were drafted during system bring-up and live
> at `assets/goat-mark.svg`, `assets/goat-mark-curve.svg`, and
> `assets/goat-mark-solid.svg`. They are not part of the active mark set
> and should not be used in production artifacts.

Other iconography decisions:

1. **The mark.** `assets/goat-logo.svg` (option A) is the default
   mark. It is a single path filled `#20964f`. Use it at 24–96px in UI
   chrome and full-width on landing surfaces. **Do not recolor** outside
   `--c-green-mid`, `--c-green-hi`, or `--c-fog-0` (mono knockout).
   Alternates B/C/D in `assets/` are available for niche contexts.
2. **UI icons → Lucide.** For everything functional (status dots,
   menu, copy, link, terminal, lock, server, network) this system
   uses [Lucide](https://lucide.dev) at stroke width `1.5`, served
   from CDN: `https://unpkg.com/lucide@latest`. This is a **flagged
   substitution** — the source repo does not specify an icon library;
   Lucide was chosen for its thin tactical line weight and
   permissive license. If the project standardizes on a different
   library later, swap the CDN reference.
3. **Diagrams → in-house library.** The Zenoh brief assets in
   `assets/diagrams/` are the in-house illustration style: thin
   strokes, no fills, captions in mono. When designing a new
   diagram, match this style; do not introduce a new illustration
   system.
4. **Emoji and unicode glyphs.** Forbidden in product UI. Acceptable
   in a single banner-warning context (`⚠`) when there is no other
   way to mark danger inline in a markdown stream. Never elsewhere.
5. **Status dots, not icons.** For live state (`online`, `degraded`,
   `offline`, `enrolling`), prefer a 6–8px colored dot with a mono
   label beside it over a glyph. The dot uses the corresponding
   `--status-*-fg` color and `--glow-text` if the state is "live".

---

## Working with this system

1. Import `colors_and_type.css` at the top of any HTML file you author.
2. Reach for the semantic tokens (`--bg-card`, `--fg-accent`,
   `--border`) not the primitives.
3. Use the typography classes (`.t-h1`, `.t-mono`, `.t-label`, `.t-eyebrow`)
   directly, or copy their rules into component CSS.
4. Match the voice. If your draft has an exclamation point or the word
   "seamless," delete and rewrite.
5. When uncertain about a treatment, open the source repo and find the
   analogous surface (a runbook section, an ADR, a brief slide). Match
   it.

---

## Caveats

- **The codebase has no UI to copy from.** This is a backend project — Rust
  crates, Go agents, Ansible playbooks, Terraform. There is no React app,
  no Figma, no marketing site checked in. The UI kits in this system are
  therefore **opinionated reconstructions** of surfaces the project
  *would* have if it had them (operator catalog, brief layout). Treat
  them as proposals, not recoveries.
- **Fonts.** Geist (Latin, variable) is self-hosted in `fonts/` and loaded by
  `sitenav.css`. `colors_and_type.css` names Geist first and loads nothing, so
  surfaces with no route to the internet render platform faces.
- **Lucide is a substitution.** See ICONOGRAPHY above.
- **The Zenoh brief uses a paper-warm aesthetic** that is intentionally
  not adopted here. If the operator wants a paper variant for print
  materials, that's a sibling system — not a fork of this one.
