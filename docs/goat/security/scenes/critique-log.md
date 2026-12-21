# Critique log: scene modules

Rendered with `preview.py` at 1120 and 464 wide, light and dark, and read at real size.

## Round 1
| Figure | Defect | Fix |
|---|---|---|
| layers, wide | The last status line left one word alone on its second line | Wider wrap for the text beside a badge |
| layers | Grant encryption graded "built" | Graded in use, where an owner turns it on for a data set (decided 28 Nov 2026) |
| path, wide | The title sat on the open-lock marks of the top stops | Title moved up, stops moved down |
| path, narrow | The "Here" heading was cut after its first line | Two lines above the direct line |
| custody, wide | The heading "YOUR HARDWARE..." was crossed by the sealed connection | Heading moved under the two sites, centered |
| boundary, federation | The tunnel arrived at check 2, not check 1 | Checks placed in reading order after the tunnel |
| boundary, simple | A label crossed the edge of the environment plate; the node's name touched its box | Label moved outside the plate; box widened |
| self-documenting, wide | "reads the same files" ran over the declaration's edge; "an audit trail" broke badly | Label set on two lines above its arrow; short names kept on one line |
| preview | Light and dark renders were identical on a machine set to dark | The preview rewrites the theme media query, so each theme renders whatever the machine is set to |

## Round 2
| Figure | Defect | Fix |
|---|---|---|
| estimate | The fourth label ran into its bar; rows 3 and 4 were crowded; the stop marks were too small; a value sat on a grid line | Wider rows, a three-line label, larger stop marks, the long bar's value set inside its right end |
| throughput | The small bar was a dashed sliver | Solid; both bars on the same origin as the estimate |
| layers, narrow | The record was clipped by its card; three orphan words | Wider card, smaller record type, wider wrap |
| custody, narrow | The lists sat on the connection; the tiles overflowed the sites | Lists moved under the sites; tiles in one column |
| boundary, federation, narrow | "does not cross" was hidden by the node; the line from the receiving node ended in nothing | Node moved down; the line now runs to check 1 |
| boundary, simple, wide | A label crossed the plate edge | Moved outside the plate |
| air gap | A label was clipped at the left; the boats were too small; the right side read as a known symbol | Shorter label, island moved, larger boats, a different arrangement of links |
| boundary mark | Four strokes of three kinds, unreadable at tile size | A wall with a wide opening (two lines) and a narrow one (one arrow) |

## Round 3
| Figure | Defect | Fix |
|---|---|---|
| boundary, federation, narrow | The tunnel's label was hidden under the second environment | The gap between the two environments widened, label set in the gap |

Not checked by a script: contrast of each tone against the page background (the figures use only the page's
tokens, which the page's own checks cover), and the scene sections at 1440 and 390 px inside the page
(`SCENE_SHOTS=1 python3 scenes/preview.py` renders them; the first lane's fitcheck should run after wiring).

## Round 4: less prose
The operator's rule of 28 Nov: a scene is a heading, the "Known as" line, three short blocks, the figure and the
status rows; about 70 words of prose at most; everything else goes to an appendix. Every scene was cut to that
(40 to 65 words each) and its leftover material moved to `notes()`. The path scene keeps its bars and loses its
five paragraphs; the timing scene keeps one line per case and moves the sources to the appendix.

| Figure | Defect | Fix |
|---|---|---|
| timing, wide | "416 days, 2011" was clipped at the right edge; the last value touched the band | Label anchored to its marker's left near the edge; taller band |
| timing | Case marks on the axis would crowd the figure | Kept off the figure; the cases are one line each under it |

## Round 5: sources read, and the last unread renders
Every timing value and case was read in its primary document (`timing-sources.md`). Labels changed to the documents'
own words; "nearly 14 months" dropped (neither source states it); the SAP line cut to what the
company itself said.

## Round 6: the mutual TLS scene
Rendered with `preview.py mtls` at 1120 and 464 wide, light and dark, and the section inside the built page at 1440 and 390 px.

| Figure | Defect | Fix |
|---|---|---|
| map, wide | The fourth legend label ran off the right edge; the first two overlapped | Legend in two rows of four columns, shorter labels |
| map, wide | "inside a WireGuard tunnel" crossed the inter-site link and the site's edge | Label set on three lines left of the link, with its number |
| map, narrow | Only a list at phone width | The map folded to one column above the list |
| map, narrow | "ONE SITE" and two numbers sat on lines | Moved clear of the lines |
| handshake | "encrypted from here on" was far from its line, and in the narrow figure crossed a record name | Set on the line, with a halo |
| chain | The second leaf of the site's authority read as signed by the first | A trunk from the root with one branch into each leaf |
| chain | "trusted by" text overflowed its pill | Two-line pill, wrapped value |
| chain | Last text lines touched their box edges | More bottom padding |
| FIPS | "not validated" touched the left edge | Session drawing moved inward |

## Round 7: what protects each hop
Each hop of the map now carries a principle in bold behind an accent rule, and the notes a table of what confines each
hop, what an attacker would need, the identity check and the reason on record. Rendered with `preview.py mtls` at 1120 and
464 wide, light and dark.

| Figure | Defect | Fix |
|---|---|---|
| FIPS, wide | The third line of each "Designed, not built" box ran over its dashed edge | One box height for the row, from its longest text |

## Round 8: one figure in the section, the rest on the connections page
The section keeps one figure: a chain of four boxes in which every hop that leaves a machine is the same drawing, a line
(mutual TLS) inside a tube (the tunnel), in one color, with no dashed or dotted line and a two-row key. The hop on one
machine is a short line inside the machine box. The connection diagram, the hop tables, the handshake, the issuing
authorities and the FIPS 140-3 figure are on `connections/`. In the hop table the tunnel column names the tunnel, so the
link to a partner reads as a tunnel of its own by design. Rendered at 1120 and 464 wide, light and dark, and in the built
page at 1440 px.

| Figure | Defect | Fix |
|---|---|---|
| quick view, wide | "A partner's" touched the box edges | Wider box, hops 170 units |
| quick view, narrow | The first tube covered the machine's label | Label moved right of the tube |
| section | The figure sat below the status rows, off the first screen | Figure directly under the statement; status rows and links after it |

## Round 9: one set of marks for both connection figures

The quick view and the connection diagram are redrawn on one set of marks, each with one meaning: a box is a person, a
program or another machine; an enclosure labeled in capitals is a boundary; a tube is an encrypted tunnel between two
machines; a green line is an encrypted connection that proves both ends, named in words beside it; a dark line has no
encryption of its own; dashed means built or designed, not yet in use; a numbered dot is a row in the tables. The quick
view shows one machine drawn open with every kind of connection it has, and every box is joined to another. The
connection diagram is the same drawing with the site's network, the three site management links and every connection
numbered. The hop tables carry no line swatches. Rendered at 1120 and 464 wide, light and dark, and in the built pages at
1440 px.

| Figure | Defect | Fix |
|---|---|---|
| quick view and diagram, wide | The words under the incoming tunnels touched the boxes at each end | Narrower boxes, longer tunnels |
| diagram, wide | "Break-glass node" touched its box edges | Wider boxes in that column |
| diagram, narrow | The goatnet's label was cut after its first line | Label on two lines |
| diagram, narrow | Two labels on the site management links overlapped | Set at different heights |
| diagram, narrow | "boundary node" touched its box edges | Wider boxes in the two bottom rows |
