# Critique log: goat/security

Each round: render the page, look at it at 1440 and 390 px in light and dark, list defects,
fix, render again. Gates: `build.py --check`, `.github/pages/fitcheck.py`, and the
visualization skill's `figlint.mjs` at 1440 and 390 px in both schemes.

## Round 1: the first version (a page about rebuild time only)

| Item | Defect | Fix |
|---|---|---|
| whole page | one property, shown as tiles and tables of small text with one figure | rebuilt as a page about the whole design, one section an idea |
| the run section | a record of one test run | removed; the page shows the stages of a build and two measured times |
| first screen | three bars | a drawing of a site that builds itself stage by stage, then is taken down and built again |

## Round 2: the figures alone, 400 px wide, light and dark

| Item | Defect | Fix |
|---|---|---|
| intruder figure | lines from one point to a 3 by 2 grid crossed boxes and labels | redrawn, then removed in round 5 |
| identity | three arrows met at one point on the gate | one bar collects them, one arrow enters |
| readers | a lock sat on the arrow line; "a named reader" touched its box | locks above the arrows; label shortened |
| decoy | the bell floated above the alert box | bell inside the box |
| three sites | the cut link was not readable | later split into two figures (round 5) |

## Round 3: the marks, at 176, 96, 64 and 40 px

| Item | Defect | Fix |
|---|---|---|
| hidden overlay | the tunnel arc left the grid at the bottom | ground line raised, arc kept inside |
| all | none of the others at 64 px | kept: one line weight (5), one corner radius (6), ink, map green, dashes for what is absent |

## Round 4: the page, 1440 px, light

| Item | Defect | Fix |
|---|---|---|
| rebuild section | text, numbers and figure drawn over each other: a class name, `top`, was the template's header class | renamed `lead` |
| four habits | "A common open protocol" and "Ordinary small computers" ran out of their boxes | right column widened; titles at 15 |
| first screen | a chip label touched its box | label shortened |

## Round 5: one idea a figure (operator's review)

| Item | Defect | Fix |
|---|---|---|
| position figure | both sides were the same list of boxes; it also carried decoys and rebuild | redrawn as areas against links: shaded enclosures with free lines inside, against open space where each link carries its own mark |
| hidden overlay section | carried the protocol point as a second idea | split: "A scan finds nothing listening" with its own figure |
| sites section | cut off, removed and rebuilt in one figure | split: a site by itself; the hub removes a site and it returns by being built again |
| wording | boundary drawn as a single barrier | replaced by "No inside, no outside" |

## Round 6: figlint, 1440 and 390 px, light and dark

First run: 7 errors, 210 warnings. Last run: 0 errors.

| Finding | Fix |
|---|---|
| figure-no-alt (the first screen's drawing) | given its own label |
| html-overflow at 390 px (the stage header) | header shortened; the right-hand label does not shrink |
| low-contrast (status words hidden in the grid's marks) | marks drawn by CSS; the word is shown on a narrow screen |
| small-text, 157 at 390 px | every figure text at 14 units or more; side margins of each drawing cropped; frames full width on a narrow screen |
| text-clearance | boxes made taller; two labels reworded |
| empty-space (decoy) | the real names in one row, the decoy under them |

Accepted warnings:

| Warning | Why it stays |
|---|---|
| `var-fallback --hang` | from the skill's own stylesheet, where the fallback is the design |
| prose-in-box (the deploy checks) | the box is a list of four checks; the list is the figure |

## Compared with the best existing pages

Looked at beside goat-processors and the goat page, first screens, light.

| They do better | What changed here |
|---|---|
| goat-processors: the first screen is a drawing of the thing moving, with its own records beside it | the first screen draws the site and builds it stage by stage |
| goat: the mechanism is drawn, and the caption says what moves | the stage caption says what one command does and that the times are measured |
| goat: four large numbers, each with one plain sentence | the strip keeps four numbers, each with what it is and how it is measured |
| both: one accent color used sparingly | map green only for the idea in each figure; everything else ink and grey |

Still better there: goat-processors replays real records line by line, so a reader can check
each one. This page replays stage times only.


## Later rounds

| Part | Defect seen | Change |
|---|---|---|
| status lines | two statuses in one line read as a broken table | one status a row: a badge column of fixed width, then the text |
| statuses | three words did not separate running by default from built | four words: measured, in use, built, designed |
| position figure | two sides too alike | one boundary with a door, against no boundary and every connection its own tone and dash (`position_fig.py`) |
| the outside view | two moments in one drawing | two figures: joining, and after joining |
| the idea index | a vertical list | a grid of ten tiles, each a mark, a name and one line |
| notes, mutual TLS hop table | six columns in the text column; cells of 30 to 60 words; code names broken mid-word; rows 25 lines tall; "as hop 4" sent the reader back up | one glance table, Hop, Who checks whom, Authority, Status; each hop opens to its whole record (TLS, certificate, issuer, crypto, exposure, reason, configuration links as a list); repeated values written out |
| notes, exposure table | a second five-column table of the same hops | merged into the hop record above |
| notes, certificates and FIPS tables | long "issued by" and "validated module" cells | glance tables: a short summary line, the full text and links open beneath |
| notes, every table | `overflow-wrap: anywhere` broke code names and link text character by character | code and links break only at a `<wbr>` after `_ . / :`, which `build.py` inserts; zebra rows; below 600 px each row is a labeled card |
| notes, real cases | five columns | three: case and year, the clock, what the source states with its source |
| notes, every remaining table | the table checker (unschmuckify-tables) found cells of 21 to 49 words and rows up to 9 lines in the path, cases, rebuild and code tables | path estimate: route arithmetic moved to a list under the table, units in the headers, numbers right-aligned; real cases and the code table: glance rows that open to the statement, links and test; four checks and the two rebuild tables: term-and-meaning lists; a link to one claim opens its row |

## Position figure, lower panel: "No inside, no outside"

Rendered at 1440 px light and dark and 390 px dark, three rounds.

| Part | Defect seen | Change |
|---|---|---|
| lower panel | a public-internet band and a thick unbroken line under it read as a wall | band and line removed; the panel is open space on the page background, and the figure frame has no border |
| lower panel | hidden from the internet was only a label | three faint dotted scans come in from the top edge and stop in empty space at an empty ring, "no answer"; the build fails if a scan ends near a party or a link |
| links | three of about thirty carried a key | every link carries a small key at its midpoint; quad diagonals dropped so keys do not crowd |
| groups | a horizontal chain with large gaps | seven groups spread over the panel, six joined by bridging links, one standing apart behind two links broken with "no rule" |
| narrow | groups cut off; a scan's ring sat on a bridge; the scan label ran to the edge | a staggered two-column grid, checked in the build to stay inside the margins; the scan moved clear of links; the label flips left when it would not fit |
| both panels | the divider line between panels was one more line across the page | removed; the gap and the panel titles separate them |

figlint at 1440 and 390, both schemes: no errors in this figure. Accepted warnings: `small-authored` on
"no answer", "no rule" and "scans from the internet" at the 760 px reference width (14 units; 13.6 px at
1440); the two captions' `label-words`, unchanged from before.

## Mutual TLS map: one design for every connection

Rendered at 1120 and 464 wide, light and dark, two rounds.

| Part | Defect seen | Change |
|---|---|---|
| map | four line kinds, an off-by-default box, locks and certificate cards at each hop | one line style for every connection; the mesh stays a band underneath; legend of two keys |
| hop list | each hop carried a principle, a post-quantum line and status rows | each hop is two or three sentences stating what the connection does in the design; the shared properties are one line under the title; status is one line under the list |
| hop list | `goat-zenoh-router` split at its hyphen | wrapped without breaking on hyphens |
| narrow | the status line ended in an orphan word | rewrapped |
| map, legend | one key exchange claimed for every hop | each kind of connection labelled with its key exchange from goatcore ADR 1305 and validated-encryption-every-hop.md section 7.2: service hops, database hops, the browser hop, SSH, and the mesh band |

## Mutual TLS map: where each hop travels, who is identified, whether it is post-quantum, whether it runs today

Rendered with Playwright at 1440 and 390 px, light and dark, four rounds. Facts per hop from goatcore main:
`docs/design/validated-encryption-every-hop.md` sections 1, 4.1, 6.1 and 7; ADR 1302, 1303 (accepted), 1305, 1157, 1219.

| Round | Part | Defect seen | Change |
|---|---|---|---|
| 1 | map | the mesh was a band under the router-to-router link only | the mesh is one band across the map; every hop from another machine to the core machine crosses it; the hops inside the core machine, the browser on the site network and the partner link do not |
| 1 | map | one color for every connection; hops 2 and 3 drawn as if encrypted | color = protection (green post-quantum mutual TLS, blue classical, white server certificate and sign-in, dotted SSH); an outline in the target color = not running yet |
| 1 | hop list | prose per hop, no status per hop | a table, one row per hop: inside the mesh, both ends identified, post-quantum key, today; each answer in words with the map's swatch |
| 1 | map, wide | the white browser line crossed the core machine's label | label moved to the box's foot |
| 2 | table | the "Today" column wrapped to four lines; a blank swatch indented "No" | shorter words, wider column; no swatch where there is no line |
| 2 | table, phone | the caption squeezed to one word per line | caption is a paragraph above the table |
| 2 | table | hops 2 and 3 "not yet" answers had no color | outline swatch in the target color |
| 3 | map | hop numbers sat on their lines (figlint `line-through-text`) | numbers beside the lines |
| 3 | table | the swatch class `sw` restyled the status grid's own `sw` (figlint `html-overflow`, 46 errors) | swatches renamed `hsw` |
| 3 | map, phone | box sub-labels at 10.4 px (`small-text`) | 15-unit sub-labels, shorter words, a wider left column |
| 4 | table, phone | the stacked labels at 11.5 px (check-page `tiny-text`); the SSH swatch a gradient | 12 px; a dotted border |

figlint at 1440, 900, 680 and 390, both schemes and print: no errors in this figure or its table; the page's other
53 errors are unchanged from before this change. Accepted warnings: `small-authored` on the wide map's labels at the
760 px reference width, as on every 1120-unit figure on this page (at 1440 they render at 15 px and above); `label-words`
on the title and the subtitle, which are sentences. unschmuckify check-page: the same six FAIL rules as before, all in
other parts of the page. Writing check: pass; ML-KEM, FIPS and NTRU are kept as names.

## The FIPS figure and the notes: the same status words as the map

The front door and database blocks of the FIPS figure, the notes rows for those two hops, and the list of hops with no
client certificate said "designed, being built". They now say what goatcore main says: built and off by default for
some services, designed for the rest (validated-encryption-every-hop.md section 1, rows 5 and 7). The database's own
TLS is built and off by default (`postgres_tls`), so the notes no longer say it is not offered. The mesh row of the notes
adds NetBird's ML-KEM-1024 key as accepted and designed, not built (ADR 1303). Rendered with Playwright at 1440 and
390 px, light and dark, with the notes rows opened. figlint: no new errors and no new warning kinds; the changed
labels carry the same `small-authored` warning as every label of this 1120-unit figure. check-page: unchanged.

## The Phoenix page: the site rebuild as a security design

`phoenix/index.html`, written by `build.py` from `phoenix-page.html` and the five figures in `phoenix-figs/`. Each
figure is fixed-layout SVG, 760 units wide with text of 13 units and up; the page maps the figures' classes onto this
page's tokens (map green, the info blue, quiet olive and ink; no warning color). Rendered with Playwright at 1440 and
390 px, light and dark.

| Round | Item | Defect | Fix |
|---|---|---|---|
| 1 | figures, phone | at 390 px the 760-unit figures scaled their smallest text to 6 px | below 740 px a figure keeps 700 px and scrolls sideways, so its smallest text stays at 12 px |
| 1 | step 4 of the seven steps | said a host builds in about an hour, against the 38 min 12 s measured on the security page | the step says the time is measured on real machines; the page links the measurement |
| 1 | status figure | carried a start date for the work items | removed; the items carry their status only |
| 1 | the two modes, hygiene column | said workload identities and service secrets are kept, which no decision states | issued by the deploy, as on any build, and never carried in the extract |
| 2 | tables and lists | one word alone on a cell's last line at several widths (figlint `orphan`) | `text-wrap: pretty` on paragraphs, cells and headings; 11 remain, in table cells |

figlint at 1440, 900, 680 and 390, both schemes and print: no error in the page's own content or figures. The errors it
reports are the site bar's: `html-overflow` on a 1px span, and `low-contrast` 4.43:1 on each label of the margin
contents, which the security page reports for its own labels; the counts differ only by the labels' text. Accepted
warnings: 11 `orphan` in table cells and list items, whose wrap depends on the column width; `var-fallback` on
`--hang`, from the shared stylesheet, as on the security page.

The security page's rebuild section links the new page first among its three links. The page joins the Security menu of
the site bar, after the security page, so every page's bar was written again by `sitebar.py --write` and each page's own
build.

### Claims checked against goatcore main

| Item | Defect | Fix |
|---|---|---|
| machines row | the fabric certificate was said to be carried by serial and fingerprint | serial, generation and expiry, as the extract writes them |
| processes row | listed SPIFFE workload ids and secrets by name as carried | id and name only, with no secret and no reference to one; workload identities are issued again by the deploy |
| step 1 of the figure | the extract command's built form was shortened | `goatbuilder extract <env> --site <site> --signer <handle> --key <key>`; `--mode` designed |
| passkeys section | said in the present tense that a person signs in with a passkey alone | said for a goatnet that has turned passkeys on as the first factor |
| status | work items numbered P1 to P7, which no decision record defines; "everything else is designed" | items named without numbers; every other part of the rebuild is designed |
| root of trust, approver keys | said every key on the approver list is checked as FIDO2 | the extract's signer must be on the list with a FIDO2 key; checking every key on the list is designed |

## Round 12: one pass over the whole page against goatcore main

The connection diagram replaces the hop map. Every claim this pass touched was checked against goatcore `main` at
`d8d1c9c1`: ADRs 1157, 1253, 1263, 1302, 1303 (with #3255), 1305, 1323 (with its amendment, #3268), the design documents
`validated-encryption-every-hop.md`, `netbird-upgrade-and-mlkem.md` and `simple-boundary-node.md`, and
`ops/pins/fleet-pins.yaml`. Status words throughout: measured, in use, built, designed, as the status grid defines them.

| # | Where | Claim as it stood | Source on goatcore main | Fix |
|---|---|---|---|---|
| 1 | diagram | a browser on the site's LAN reaches the front door directly | goatnets: every person reaches the front door through NetBird; the LAN front door exists in LAN-only goatlite installs | no LAN browser; one footnote under the tables |
| 2 | diagram | the mesh drawn as a band inside the LAN box | NetBird sets up a WireGuard tunnel between each pair of machines, over any network | no band; an NB marker on every line between two machines |
| 3 | diagram | "a program", "edge router" undefined; the edge router on the LAN | simple-boundary-node.md §1: a boundary node is the one machine through which data leaves a goatnet; ADR 1157: one router per partner | federation boundary node and simple boundary node on the goatnet's edge; data publishers named |
| 4 | diagram | no outer boundary for the goatnet | ADR 1157 context: each nation runs its own sovereign environment | the sovereign environment drawn as the outer boundary; partners and non-goat systems outside it |
| 5 | diagram | the partner link "its own tunnel", unspecified | federation-plan.md: per agreement, a WireGuard peering tunnel or ipsec-fips | "own" marker: WireGuard or IPsec, outside NetBird |
| 6 | diagram, legend | same-machine links drawn gray, "not running yet" outlines | ADR 1323 decision 1: kernel-isolated, caller identity checked, no TLS needed | own line style and the badge "best practice: kernel-isolated"; status in the tables only |
| 7 | legend | HTTPS drawn white, "server shows a certificate" | ADR 1305; design §7.2 row 1: X25519MLKEM768 with current browsers | green rails, the post-quantum color: certificate checked, post-quantum hybrid, then sign-in |
| 8 | hop table | one table for both categories, a post-quantum column for same-machine hops | ADR 1323 decisions 1, 6 | two tables; the inside-one-machine table has isolation, caller identity, reach and today |
| 9 | hop 2 | "plain HTTP on a shared network today" | ADR 1323 decisions 4, 5 | design stated; sign-in, identity console, admit door keep mutual TLS (built, off by default) |
| 10 | hop 3 | "a shared network and a password today" | ADR 1323 decision 2; goatcore #3297 | Unix socket, a database user and password per service, only Postgres's OS user without a password; #3297 cited |
| 11 | hop 4 | a LAN program "joins the mesh" | goat-zenoh defaults: the router also listens on the LAN | as in use: through the mesh; the LAN path marked designed (through the mesh only) |
| 12 | hop 7 | "accepted and designed, not built" | netbird-upgrade-and-mlkem.md steps 3, 4: built in part, measured in part; no goatnet switched on | "built in part, not yet switched on on any goatnet; the development goatnet goes first" |
| 13 | hop 8 | SSH from the LAN unstated | compose comment: administration over LAN-SSH | designed: from the site's network through the mesh as well |
| 14 | hop 9 | "not post-quantum when built: the module has no ML-KEM" | maintainer decision of 10 December 2026: hybrid SecP256r1MLKEM768 on replication | two layers: the NetBird tunnel (post-quantum once ML-KEM is on, ADR 1303); PostgreSQL's own mutual TLS with SecP256r1MLKEM768, designed; today a password inside the tunnel |
| 15 | hop 10 (new) | monitoring hosts not shown | design row 10: monitoring hops take mutual TLS, designed | Obs A and B drawn; hop 10 designed |
| 16 | hop 11 (new) | the simple boundary node not shown | ADR 1253, ADR 1263; design §4 stages 1, 2 | hop 11: own tunnel, built, synthetic data only so far |
| 17 | hop 6 | "Partner to edge router" | ADR 1157 | "Federation boundary node to a partner's goatnet"; edge-router wording renamed across scene, notes, code links |
| 18 | Today column | "Running today", "Not yet" | the page's status words | in use / built / designed |
| 19 | FIPS figure | sign-in (Ory) "built, not yet deployed" | fleet-pins.yaml: goat-ory-kratos-fips, goat-ory-hydra-fips | in use, the images the fleet pins select; Kratos strict, Hydra approved mode |
| 20 | FIPS figure | SPIRE "built, not yet deployed" | fleet-pins.yaml: goat-spire-server-fips, goat-spire-agent-fips | in use, the images the fleet pins select |
| 21 | FIPS figure | same-machine blocks: plain HTTP and passwords over a shared network today | ADR 1323 | design stated; replication's own TLS with SecP256r1MLKEM768 |
| 22 | notes | hop 2 and 3 records: what an attacker on the shared bridge needs | no unfixed exposure on the page | removed; design stated |
| 23 | notes | hop 9: a standby copy over the LAN with sslmode=prefer, unencrypted | no unfixed exposure on the page | removed; two layers stated |
| 24 | notes | Ory and SPIRE: none deployed, no goatnet negotiates SecP256r1MLKEM768 | fleet pins | the fleet pins' images; FIPS section names three components on a validated module |
| 25 | notes | Rosenpass "built and switched off fleet-wide" | ADR 1303 supersedes ADR 0602; #3255 | off on every goatnet, superseded by ADR 1303 |
| 26 | notes | "What limits exposure on each of these hops today" | no unfixed exposure on the page | removed |
| 27 | status grid | Ory, SPIRE "running on the development goatnet" | fleet pins select them; deployment is not read from main | "the images the fleet pins select" |
| 28 | status grid | mesh ML-KEM row "designed" | netbird-upgrade-and-mlkem.md | built (in part), load tests measured |
| 29 | quantum table | mesh: "an earlier exchange built and switched off", ML-KEM designed | as row 12 | X25519 in use; ML-KEM built in part, not yet switched on |
| 30 | quantum table, notes | "a partner's edge router" | ADR 1157 | federation boundary node |
| 31 | position section | "two hops are not encrypted ... not built yet (map of every hop)" | ADR 1323 | kernel-isolated, best practice, designed; data leaves only through a boundary node; "connection diagram" |
| 32 | notes, quantum | mesh "designed ... taken at the first stable release" | netbird-upgrade-and-mlkem.md | as row 12; load tests measured |
| 33 | position figure text | "grey", "colour" | American spelling | gray, color |

Not changed, checked: hops 1, 5, 6 key exchange (design §7.2); hop 8 SSH defaults (§7.2 row 8); the handshake and
certificate figures; the FIPS figure's data router, boundary host, partner IPsec, grant encryption, Traefik, oauth2-proxy and
NetBird blocks (design §1 rows 2 to 14).

figlint at 1440, 900, 680 and 390, light, dark and print: 47 errors, the same 47 as `main`; none in the connection diagram.

Round 12, second commit: hops 8, 9 and 10 no longer claim that the site's management links (Core A to Core B
replication, collection by Obs A and Obs B, SSH on the site's network) are designed inside NetBird; they are designed with
their own mutual TLS or SSH keys on the LAN (proposed decision record 1326, goatcore #3313), and the diagram draws them
without the NB marker. Hop 9's inner layer cites decision record 1325 in review, goatcore #3310.
