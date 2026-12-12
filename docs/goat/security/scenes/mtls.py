"""Scene: how each connection in goat is protected, drawn on a map of one site; then the TLS 1.3 handshake with a client
certificate, who issues each certificate, and which encryption runs in a FIPS 140-3 validated module. The map's hop table
follows goatcore main: docs/design/validated-encryption-every-hop.md sections 0, 1, 4.1, 6.1 and 7, ADR 1302, ADR 1303,
ADR 1305, ADR 1323, ADR 1157 and ADR 1219. The notes page records each hop as read from goatcore at commit b1746542
(7 December 2026); every claim in notes() links to the line it rests on.

Hops are in two categories (ADR 1323): a hop that leaves the machine, and a hop between two services on the same machine.
The connection diagram draws four nested boundaries (one machine, the site's network, the sovereign environment that is
the goatnet, and the world outside it), the federation boundary node and the simple boundary node on the goatnet's edge,
and one line style per protocol: green rails HTTPS and sign-in, green mutual TLS, green dots SSH, blue replication and
monitoring, a dark double line with the badge "best practice: kernel-isolated" for a same-machine link, a dark dashed line
for data leaving the goatnet. An NB capsule on a line marks a NetBird tunnel; an "own" capsule the boundary node's own
tunnel. Status is in the tables, not on the drawing."""
import textwrap
from _kit import Fig, INK, QUIET, PAPER, PANEL, ACC, SOFT, ONACC, RULE, LINE, MONO, mark as _mark, scene, esc, glance, status_tag

COMMIT = "b174654255451103cf4da8742589ef2b402a272a"
REPO = "https://github.com/USAREUR-AF/goatcore"

INFO, INFOBG, WHITE, GRID = "var(--info)", "var(--info-bg)", "var(--wire-white)", "var(--grid)"
HOST = LINE     # the same-machine category's color

# ---- the color language, used by the map, its legend and the hop table ------------------------------
# kind -> (color, dash). "signin" (HTTPS) is drawn as two green rails, the post-quantum color, with an open core:
# only the server shows a certificate; "ssh" dotted.
KIND = {
    "pq": (ACC, None),
    "classic": (INFO, None),
    "signin": (ACC, None),
    "ssh": (ACC, "0.5 9"),
    "host": (INK, None),
    "out": (INK, "14 5"),
    "enroll": (QUIET, "10 6"),
}
SW = 6          # every hop line has one weight


def wire(f, d, kind, on=True, bg=PAPER):
    """One hop. on: running today, a solid line. Not on: an outline in the color it will have."""
    color, dash = KIND[kind]
    n = len(f.o)
    _wire(f, d, kind, on, bg, color, dash)
    for k in range(n, len(f.o)):       # a hop joins two boxes; it has no arrowhead by design
        f.o[k] = f.o[k].replace("/>", ' data-lint="nohead"/>')


def _wire(f, d, kind, on, bg, color, dash):
    if not on:
        f.path(d, stroke=color, sw=SW + 5, dash="8 5", cap="butt")
        f.path(d, stroke=bg, sw=SW - 1.5, cap="butt")
    elif kind == "signin":
        f.path(d, stroke=ACC, sw=SW + 2.5, cap="butt")
        f.path(d, stroke=bg, sw=SW - 2.5, cap="butt")
    elif kind == "host":
        f.path(d, stroke=INK, sw=SW + 3, cap="butt")
        f.path(d, stroke=PANEL, sw=SW - 2.5, cap="butt")
    elif kind == "out":
        f.path(d, stroke=INK, sw=SW - 2, dash=dash, cap="butt")
    elif kind == "enroll":
        f.path(d, stroke=QUIET, sw=3, dash=dash, cap="butt")
    else:
        f.path(d, stroke=color, sw=SW, dash=dash, cap="round" if dash else "butt")


def mesh_band(f, x, y, w, h):
    f.rect(x, y, w, h, min(w, h) / 2, INFOBG, INFO, 2.4)


def node(f, x, y, w, h, title, sub=(), size=16, fill=PANEL, stroke=INK, sw=2, subsize=13.5):
    """A box. A title with a "|" is set on two bold lines."""
    f.rect(x, y, w, h, 9, fill, stroke, sw)
    heads = title.split("|")
    ty = y + h / 2 - (len(sub) * 17 + (len(heads) - 1) * 19) / 2 + 5
    for k, s in enumerate(heads):
        f.t(x + w / 2, ty + k * 19, s, size, 700, INK, "middle")
    ty += (len(heads) - 1) * 19
    for k, s in enumerate(sub):
        f.t(x + w / 2, ty + 19 + k * 17, s, subsize, 400, QUIET, "middle")


# ---- the enclosures: one machine inside the site's network, inside the goatnet, inside the world outside it ----
SOV_LABEL = "THE SOVEREIGN ENVIRONMENT: THE GOATNET (ITS SITES, MACHINES AND PEOPLE)"
SOV_LABEL_N = ["THE SOVEREIGN ENVIRONMENT:", "THE GOATNET (ITS SITES,", "MACHINES AND PEOPLE)"]
OUT_LABEL = "OUTSIDE THE GOATNET"
LAN_LABEL = "THE SITE'S NETWORK (LAN)"
HOST_LABEL = "ONE MACHINE: CORE A, THE SITE'S CORE HOST"
BADGE = ("best practice:", "kernel-isolated")


def world(f, x, y, w, h):
    f.rect(x, y, w, h, 16, "none", QUIET, 1.4)


def sovereign(f, x, y, w, h, right=(), bottom=()):
    """The goatnet's boundary. right, bottom: (from, to) spans left open where a boundary node sits on the edge."""
    r, X, Y = 16, x + w, y + h
    d = [f"M{x + r} {y} H{X - r} Q{X} {y} {X} {y + r}"]
    for a, b in right:
        d.append(f"V{a} M{X} {b}")
    d.append(f"V{Y - r} Q{X} {Y} {X - r} {Y}")
    for a, b in sorted(bottom, reverse=True):
        d.append(f"H{b} M{a} {Y}")
    d.append(f"H{x + r} Q{x} {Y} {x} {Y - r} V{y + r} Q{x} {y} {x + r} {y}")
    f.path(" ".join(d), stroke=ACC, sw=3.4, cap="butt")


def lan_area(f, x, y, w, h):
    f.rect(x, y, w, h, 14, GRID, QUIET, 2.2)


def machine(f, x, y, w, h):
    f.rect(x, y, w, h, 14, PAPER, INK, 2.6)


def tag(f, x, y, s, size=14, fill=QUIET):
    f.t(x, y, s, size, 700, fill, mono=True, ls="0.8")


def nb(f, x, y):
    """On a line: the connection travels inside a NetBird WireGuard tunnel. Drawn over the line, so the line passes behind."""
    f.raw('<g data-lint="halo">')
    f.rect(x - 18, y - 11, 36, 22, 11, INFOBG, INFO, 2)
    f.t(x, y + 4.5, "NB", 12, 700, INFO, "middle")
    f.raw('</g>')


def num(f, x, y, n, r):
    """A hop number, drawn over its line."""
    f.raw('<g data-lint="halo">')
    f.num(x, y, n, r)
    f.raw('</g>')


def own(f, x, y):
    """On a line: the boundary node's own tunnel to the far side, outside NetBird."""
    f.raw('<g data-lint="halo">')
    f.rect(x - 21, y - 11, 42, 22, 11, PANEL, ACC, 2)
    f.t(x, y + 4.5, "own", 12, 700, ACC, "middle")
    f.raw('</g>')


def shield(f, cx, cy, w=84):
    """The badge on a same-machine link: best practice, kernel-isolated. Drawn over the link."""
    f.raw('<g data-lint="halo">')
    f.raw(f'<path d="M{cx - w / 2:.1f} {cy - 17:.1f} H{cx + w / 2:.1f} V{cy + 9:.1f} Q{cx + w / 2:.1f} {cy + 17:.1f} {cx:.1f} '
          f'{cy + 22:.1f} Q{cx - w / 2:.1f} {cy + 17:.1f} {cx - w / 2:.1f} {cy + 9:.1f} Z" fill="{INK}"/>')
    f.t(cx, cy - 4, BADGE[0], 11, 700, PAPER, "middle")
    f.t(cx, cy + 9.5, BADGE[1], 11, 700, PAPER, "middle")
    f.raw('</g>')


# ---- the hops --------------------------------------------------------------------------------------
# (number, title, category, line kind, running today, [inside the mesh], [both ends identified], [post-quantum], today)
# category: "leaves" (the hop leaves its machine) or "host" (both ends on one machine).
# Each answer is (tone, lead, rest): the tone colors its swatch in the table, the lead is the plain answer.
# Tones: mesh / none for the mesh column; pq, classic, signin, ssh, host, none for the identity column; pq, classic, host
# for the post-quantum column. later, laterc, laterh: an outline, green, blue or gray, for protection not running yet.
HOPS = [
    ("1", "Browser to front door", "leaves", "signin", True,
     [("mesh", "The mesh:", "every person reaches the front door through it, from a computer joined to it."),
      ("later", "Next step, designed:", "before a device joins the mesh, it reaches enrollment only, nothing else.")],
     [("signin", "Server certificate, then sign-in:", "the front door shows its certificate and the browser checks it; the person then signs in.")],
     [("pq", "Yes:", "X25519MLKEM768, the hybrid key current browsers offer.")],
     "In use"),
    ("2", "Front door to web services", "host", "host", True, [], [], [],
     "In use. Next step: designed; sign-in's mutual TLS built, off by default"),
    ("3", "Web services to database", "host", "host", True, [], [], [],
     "In use. Next step: in review (goatcore #3297)"),
    ("4", "Data publisher to data router", "leaves", "pq", True,
     [("mesh", "The mesh,", "from a data publisher joined to it, over the LAN or the internet."),
      ("mesh", "Mesh address only:", "the router listens on its mesh address and on loopback only; a device on the site's "
       "network that cannot join the mesh reaches the fabric through an octopod or a tactical pod (decision record 1326, "
       "goatcore #3328). A goatlite on a LAN adds a listener on its own LAN address for the goat programs on that box.")],
     [("pq", "Mutual TLS:", "the router requires the program's certificate and shows its own.")],
     [("pq", "Yes, when the program offers a hybrid key:", "goat's client library offers SecP256r1MLKEM768 first, and so do "
       "goat's other programs in a deployed image that dial the router; grant-keyd's FIPS build offers it alone (goatcore #3332).")],
     "In use"),
    ("5", "Data router to data router", "leaves", "pq", True,
     [("mesh", "The mesh:", "between two sites, and from the federation boundary node's router to the site's own router.")],
     [("pq", "Mutual TLS:", "each router shows a certificate from goat's own authority and checks the other's.")],
     [("pq", "Yes:", "a hybrid key with ML-KEM: SecP256r1MLKEM768 when the dialing router runs the FIPS image, "
       "X25519MLKEM768 otherwise.")],
     "In use"),
    ("6", "Federation boundary node to a partner's goatnet", "leaves", "pq", False,
     [("own", "A tunnel of its own, by design:", "a partner is another sovereign, so neither goatnet joins the other's mesh. "
       "The federation boundary node holds one tunnel to that partner's, WireGuard or IPsec as the two goatnets agree.")],
     [("pq", "Mutual TLS:", "the federation boundary node's router trusts only that partner's authority and one certificate "
       "name, and shows ours.")],
     [("pq", "Yes, when the partner offers a hybrid key with ML-KEM.", "Refusing any other key is built, off by default.")],
     "Built; runs once a goatnet has a partner"),
    ("7", "Machine to machine: the NetBird tunnel", "leaves", "classic", True,
     [("mesh", "This is the tunnel:", "a NetBird WireGuard tunnel between each pair of a goatnet's machines, under every line "
       "marked NB.")],
     [("classic", "Yes, by key:", "each machine has its own WireGuard key, registered when it joined.")],
     [("later", "Not yet:", "X25519 today. NetBird's hybrid ML-KEM-1024 key (ADR 1303): built except goat-clientd's states and the "
       "host agents on v0.85.0; set to permissive for the development goatnet only, not yet deployed there.")],
     "In use: X25519"),
    ("8", "Administrator to machine", "leaves", "ssh", True,
     [("mesh", "The mesh:", "SSH runs over it, a separate session to each machine."),
      ("later", "Next step, designed:", "on the site's network, SSH from the break-glass node, keys at each end (decision record 1326, goatcore #3313).")],
     [("ssh", "SSH keys:", "the machine proves its host key; the administrator proves a key on the administrators' list.")],
     [("pq", "Yes, by default:", "a hybrid key, NTRU Prime with X25519 on Ubuntu 24.04. The small computers' image allows "
       "only approved classical keys, to stay inside its validated module.")],
     "In use"),
    ("9", "Database to database: replication between machines", "leaves", "classic", True,
     [("mesh", "Between sites, the mesh:", "replication runs inside the NetBird tunnel."),
      ("none", "Core A to Core B:", "on the site's network (decision record 1326, goatcore #3313).")],
     [("later", "Design:", "decision record 1326.")],
     [("later", "Between sites:", "the NetBird tunnel's key (hop 7). Design: decision record 1326."),
      ("later", "Built, off by default:", "the replication client offers SecP256r1MLKEM768 first, from OpenSSL 3.5, "
       "not a validated module (decision record 1325, goatcore #3310).")],
     "In use. Design: decision record 1326"),
    ("10", "Machine to monitoring host", "leaves", "classic", True,
     [("none", "On the site's network:", "metrics and logs reach the monitoring hosts, Obs A and Obs B (decision record "
       "1326, goatcore #3313).")],
     [("later", "Design:", "decision record 1326.")],
     [("later", "Design:", "decision record 1326.")],
     "In use. Design: decision record 1326"),
    ("11", "Simple boundary node and a system that is not goat", "leaves", "out", False,
     [("own", "A tunnel of its own, by design:", "one link to one known far end, WireGuard (stage 1) or IPsec (stage 2), so a "
       "system that is not goat never joins the mesh; outbound, inbound or both, as declared per link (decision record 1327, in review, goatcore #3330). Outbound reads its feeds from the data router inside "
       "the mesh, with mutual TLS."),
      ("later", "Inbound, designed:", "messages enter only through the link's tunnel, from the one declared sender, "
       "format-checked and rate-limited, and are published under the outside system's own slot.")],
     [("classic", "By the tunnel:", "its key or IPsec authentication at each end; the receiver sees no goat certificate "
       "or mesh address.")],
     [("laterc", "No:", "IPsec's key exchange is classical: P-384 by default (decision record 1263).")],
     "Outbound built, synthetic data only so far; inbound designed"),
]
CATEGORY = {"leaves": "Leaves the machine", "host": "Same machine"}

# The connections inside one machine (ADR 1323): how each is isolated, how its caller is identified, and what the
# caller can reach. No post-quantum column: the traffic never leaves the machine. Answers as in HOPS.
HOST_ROWS = {
    "2": ([("host", "In use:", "the front door routes each request to its web service on the same machine."),
           ("later", "Next step, designed:", "each web service joins a network that only it and the front door join, and "
            "publishes no port.")],
          [("host", "In use:", "each service checks the person's session, carried in the request."),
           ("later", "Next step, designed:", "being one of that network's two members identifies the front door."),
           ("later", "Sign-in, the identity console and the admit door:", "they trust the front door's identity headers, "
            "so their hop is mutual TLS, each end showing its SPIFFE certificate; built, and off until a goatnet turns it on."),
            ("later", "Authenticated doors:", "each door's sign-in proxy (oauth2-proxy) has a mutual-TLS listener on port 4443 "
             "for the front door, one switch per door: built, off by default (goatcore #3364). The front door's routes "
             "to it: designed.")],
          [("later", "Next step, designed:", "the front door reaches each service on that service's own network; a service "
            "reaches no other service's network, and one that needs to reach out gets a network of its own for that alone.")]),
    "3": ([("host", "In use:", "each service uses the database on the same machine."),
           ("later", "Next step, in review:", "the database's Unix socket only, mounted into each service that uses it "
            "(goatcore #3297).")],
          [("later", "Next step, in review:", "each service signs in over the socket as its own database user, with its own "
            "password; only PostgreSQL's own operating-system user signs in without a password, and every other caller is "
            "refused (goatcore #3297).")],
          [("later", "Next step, designed:", "each database user holds only its own database or schema.")]),
}
HOST_HEADS = ["Hop", "How it is isolated", "How the caller is identified", "What it can reach", "Today"]

# Each hop's key exchange as read in goatcore at COMMIT, for the notes page's record of that commit.
PQ_AT_COMMIT = {
    "1": "post-quantum today: X25519MLKEM768 with current browsers, which Traefik negotiates by default; it also negotiates SecP256r1MLKEM768 with a client in FIPS mode (a probe in CI). No FIPS claim on this hop.",
    "2": "none needed: same machine, the traffic never leaves it. Next step, designed: one network per service, kernel-isolated, the caller identity checked. Sign-in, the identity console and the admit door keep mutual TLS from the front door, built and off by default. Each authenticated door's sign-in proxy (oauth2-proxy) has a mutual-TLS listener on port 4443 for the front door, one switch per door: built, off by default (goatcore #3364). The front door's routes to it: designed.",
    "3": "none needed: same machine, the traffic never leaves it. Next step, in review: the database's Unix socket only (goatcore #3297).",
    "4": "X25519MLKEM768 when the program offers it. Built, not deployed: the routers accept SecP256r1MLKEM768, and every goat program in a deployed image that dials the router offers it first: goat's client library, the federation republisher, the ingress gateways and the consistency console and health meter (goatcore #3332); grant-keyd's FIPS build offers it alone. Designed: the program's end on a validated module.",
    "5": "X25519MLKEM768. Built, not deployed: the FIPS router offers SecP256r1MLKEM768 first when it dials another router. Built, off by default: SecP256r1MLKEM768 as the only group, behind the switch goat_zenoh_kx_pq_only. Designed: turning it on.",
    "6": "X25519MLKEM768 when the partner offers it. Built, not deployed: the router end accepts SecP256r1MLKEM768. Built, off by default: the federation boundary node's router keeps it as its only group, behind the switch goat_zenoh_edge_kx_pq_only. Designed: the partner end offering it first, then turning the switch on.",
    "7": "none: WireGuard's X25519 is not post-quantum. NetBird's hybrid ML-KEM-1024 key (ADR 1303): built, with goat's NetBird fork and goat-client on v0.85.0; not built: goat-clientd's states, and the host agents on v0.85.0 (pinned on every development-goatnet site with hosts of its own (one site whose hosts serve another goatnet's bench keeps its earlier pin), not yet deployed there); the key set to permissive for the development goatnet only, not yet deployed there.",
    "8": "a post-quantum hybrid by default (Ubuntu 24.04: sntrup761x25519; 26.04: mlkem768x25519), not an approved (FIPS) key exchange. The small-computer image allows only approved, classical exchanges.",
    "9": "between sites, the NetBird tunnel's key (hop 7). Design: decision record 1326. Built, off by default: the replication client offers SecP256r1MLKEM768 first, from OpenSSL 3.5, not a validated module (decision record 1325, goatcore #3310); the receiving database ends on it from Postgres 18, and on P-256 on Postgres 16.",
}

TITLE = "Connection diagram: every connection between the goatnet's machines travels inside a NetBird tunnel"
SUBTITLE = ("Data crosses the goatnet's edge only through a federation boundary node or a simple boundary node, in its own tunnel.")
RULE = ("Every connection between the goatnet's machines travels inside a NetBird tunnel, over the LAN or the internet; "
        "three site management links run on the site's own network: replication and failover between its core hosts, "
        "collection by its monitoring hosts, and SSH from its break-glass node (decision record 1326). "
        "Data crosses the goatnet's edge only through a federation boundary node or a simple boundary node, in its own "
        "tunnel; a simple boundary node carries outbound, inbound or both, as each link declares.")

# The legend: what runs inside each line, then the two tunnel markers. (kind, text)
LEGEND = [
    ("signin", "HTTPS and sign-in: the browser checks the server's certificate; the key exchange is a post-quantum hybrid "
               "(X25519MLKEM768 in current browsers); the person then signs in"),
    ("pq", "Mutual TLS: both ends show a certificate; the key is a post-quantum hybrid with ML-KEM"),
    ("ssh", "SSH: a key at each end; its default key is a post-quantum hybrid"),
    ("classic", "Database replication and monitoring: decision record 1326, in the table below"),
    ("host", "Same machine: a Unix socket or a network only the two ends join; the kernel isolates it and checks the "
             "caller. Best practice for services on one host, stronger than TLS on loopback"),
    ("out", "Data crossing the goatnet's edge with a system that is not goat: outbound, inbound or both, as each link declares"),
    ("enroll", "Enrollment only, before a device joins the mesh"),
    ("nb", "NB on a line: inside a NetBird WireGuard tunnel, over the LAN or the internet"),
    ("own", "own on a line: the boundary node's own tunnel to the far side (WireGuard or IPsec), outside NetBird"),
]


def _answers(cells):
    return " ".join(f"{lead} {rest}" for _, lead, rest in cells)


MAP_ALT = (f"{TITLE}. {SUBTITLE} A connection diagram drawn as four nested boundaries. Outermost, outside the goatnet: a "
           "partner's goatnet and a system that is not goat. Inside it, the sovereign environment, the goatnet: users, "
           "administrators away from the site, another site of this goatnet and data publishers. Inside that, the site's "
           "network (LAN): the break-glass node, an administrator's way in on a bad day, Core B, the site's second core host, and two "
           "monitoring hosts, Obs A and Obs B. Inside that, one machine, Core A, the site's core host: the front door "
           "(Traefik), the sign-in services, the other web services, the database (PostgreSQL) and the data router "
           "(zenohd). On the goatnet's edge sit the federation boundary node, toward a partner's goatnet, and the simple "
           "boundary node, toward a system that is not goat. Every line between two machines is marked NB, inside a "
           "NetBird tunnel; the two lines that leave the goatnet are marked own, the boundary node's own tunnel. Each "
           "same-machine link carries the badge best practice: kernel-isolated. Line styles: " +
           "; ".join(t for _, t in LEGEND) + ". " + RULE + " " +
           " ".join(f"Hop {n}, {t.lower()}: inside the mesh: {_answers(m)} Both ends identified: "
                    f"{_answers(i)} Post-quantum: {_answers(q)} {s}." for n, t, c, _, _, m, i, q, s in HOPS if c == "leaves") +
           " " + " ".join(f"Hop {n}, {t.lower()}, same machine: isolated: {_answers(HOST_ROWS[n][0])} Caller identified: "
                          f"{_answers(HOST_ROWS[n][1])} Reaches: {_answers(HOST_ROWS[n][2])} {s}."
                          for n, t, c, _, _, _, _, _, s in HOPS if c == "host"))


def _legend(f, x, y, narrow=False):
    """The one key, under the drawing, then the rule. Wide: two columns; narrow: one. Returns the y below."""
    col, chars = (0, 48) if narrow else (548, 56)
    half = len(LEGEND) if narrow else 5
    ys = [y, y]
    for k, (kind, label) in enumerate(LEGEND):
        c = 0 if k < half else 1
        lx, ly = x + c * col, ys[c]
        if kind == "nb":
            nb(f, lx + 24, ly)
        elif kind == "own":
            own(f, lx + 24, ly)
        else:
            wire(f, f"M{lx + 2} {ly} H{lx + 46}", kind)
        rows = textwrap.wrap(label, chars)
        f.lines(lx + 58, ly + 5, rows, 14, fill=QUIET)
        ly += 14 * 1.38 * (len(rows) - 1) + 30
        if kind == "host":
            shield(f, lx + 58 + 44, ly + 6)
            ly += 44
        ys[c] = ly
    y = max(ys) + 6
    return f.lines(x, y, textwrap.wrap(RULE, 54 if narrow else 130), 15, weight=700)


def map_wide():
    f = Fig(1120, 1400, MAP_ALT, uid="mtm")
    f.t(24, 34, TITLE, 19, 700)
    f.t(24, 58, SUBTITLE, 15, 400, QUIET)
    world(f, 6, 76, 1108, 836)
    tag(f, 930, 100, OUT_LABEL, 13)
    sovereign(f, 16, 112, 870, 790, right=((404, 508), (566, 670)))
    tag(f, 32, 136, SOV_LABEL, 13, ACC)
    # the goatnet's people and machines away from the site
    T = 152
    node(f, 32, T, 150, 66, "Users", ["people, browsers"])
    node(f, 196, T, 150, 66, "Administrators", ["away from the site"])
    node(f, 380, T, 270, 66, "Another site of this goatnet", ["its data router, its database"])
    node(f, 664, T, 200, 66, "Data publishers", ["programs on other machines"])
    # the site's network, and on it core A
    lan_area(f, 28, 286, 722, 604)
    tag(f, 200, 884, LAN_LABEL, 13)
    machine(f, 44, 326, 694, 392)
    tag(f, 160, 712, HOST_LABEL, 13)
    S0, S1 = 370, 700
    node(f, 56, S0, 90, S1 - S0, "Front door", ["Traefik"])
    node(f, 236, S0, 144, 120, "Sign-in services", ["Kratos, Hydra,", "ID console, admit door"])
    node(f, 236, S1 - 120, 144, 120, "Other web|services", ["portal, consoles"])
    node(f, 470, S0, 120, S1 - S0, "Database", ["PostgreSQL"])
    node(f, 624, S0, 98, S1 - S0, "Data router", ["zenohd"], fill=SOFT)
    B0 = 790
    node(f, 44, B0, 180, 80, "Break-glass node", ["an administrator's way", "in on a bad day"])
    node(f, 430, B0, 150, 80, "Core B", ["the site's second", "core host"])
    node(f, 590, B0, 72, 80, "Obs A", ["monitoring"])
    node(f, 668, B0, 72, 80, "Obs B", ["monitoring"])
    # the boundary nodes on the goatnet's edge, and what lies beyond them
    node(f, 796, 404, 170, 104, "Federation|boundary node", ["a router for one", "partner's goatnet"], stroke=ACC, sw=3)
    node(f, 796, 566, 170, 104, "Simple|boundary node", ["outbound, inbound", "or both, per link"], stroke=ACC, sw=3)
    node(f, 1008, 404, 104, 104, "A partner's", ["goatnet, its own", "federation", "boundary node"], stroke=LINE)
    node(f, 1008, 566, 104, 104, "A system", ["that is not goat:", "a receiver"], stroke=LINE)
    # lines between machines, each inside a NetBird tunnel
    wire(f, f"M100 {T + 66} V{S0}", "signin"); nb(f, 100, 252); num(f, 76, 252, "1", 11)
    wire(f, f"M128 {T + 66} V{S0}", "enroll")
    wire(f, f"M270 {T + 66} V326", "ssh"); nb(f, 270, 252); num(f, 294, 252, "8", 11)
    wire(f, f"M520 {T + 66} V{S0}", "classic"); nb(f, 520, 252); num(f, 496, 252, "9", 11)
    wire(f, f"M600 {T + 66} V250 H650 V{S0}", "pq"); nb(f, 600, 236); num(f, 624, 236, "5", 11)
    wire(f, f"M700 {T + 66} V{S0}", "pq"); nb(f, 700, 252); num(f, 724, 252, "4", 11)
    wire(f, f"M134 {B0} V718", "ssh"); num(f, 158, 754, "8", 11)
    wire(f, f"M530 {S1} V{B0}", "classic"); num(f, 506, 754, "9", 11)
    wire(f, f"M626 718 V{B0}", "classic"); 
    wire(f, f"M704 718 V{B0}", "classic"); num(f, 665, 754, "10", 11)
    wire(f, "M722 440 H796", "pq"); wire(f, "M722 618 H796", "pq")
    nb(f, 772, 440); nb(f, 772, 618); num(f, 772, 416, "5", 11); num(f, 772, 594, "4", 11)
    wire(f, "M966 456 H1008", "pq"); own(f, 987, 456); num(f, 987, 484, "6", 11)
    wire(f, "M966 618 H1008", "out"); own(f, 987, 618); num(f, 987, 646, "11", 11)
    # same-machine links, each with its badge
    wire(f, f"M146 420 H236", "pq"); num(f, 191, 404, "2", 11)
    for a, b, yy, n in ((146, 236, 640, "2"), (380, 470, 420, "3"), (380, 470, 640, "3")):
        wire(f, f"M{a} {yy} H{b}", "host")
        shield(f, (a + b) / 2, yy - 2, 88)
    f.t(136, 272, "enrollment only", 12.5, 400, QUIET)
    y = _legend(f, 24, 952)
    f.h = round(y + 12)
    return f.svg()


def map_narrow():
    f = Fig(464, 2400, MAP_ALT, narrow=True, uid="mtmn")
    y = f.lines(14, 30, textwrap.wrap(TITLE, 40), 19, 1.3, weight=700)
    y = f.lines(14, y + 4, textwrap.wrap(SUBTITLE, 54), 15, fill=QUIET)
    n = dict(size=14, subsize=13)
    top = y + 20
    sov = top + 38
    R0 = sov + 84
    L0 = R0 + 64 + 84                    # the site's network
    M0 = L0 + 36                         # core A
    SI, DB, OW = M0 + 40, M0 + 160, M0 + 270
    DR = OW + 96
    M1 = DR + 110
    B0 = M1 + 70                         # the site's other machines
    LB = B0 + 84                         # the bottom of the site's network
    E = LB + 70                          # the goatnet's bottom edge, where the boundary nodes sit
    world(f, 2, top, 460, E + 210 - top)
    tag(f, 14, top + 22, OUT_LABEL, 13)
    sovereign(f, 8, sov, 448, E - sov, bottom=((20, 220), (244, 444)))
    f.lines(20, sov + 24, SOV_LABEL_N, 13, 1.3, weight=700, fill=ACC, mono=True, ls="0.8")
    # the goatnet's people and machines away from the site
    for x, t, sub in ((14, "Users", "browsers"), (124, "Administrators", "away"), (234, "Data", "publishers"),
                      (344, "Another site", "of this goatnet")):
        node(f, x, R0, 106, 64, t, [sub], **n)
    lan_area(f, 14, L0, 436, LB - L0)
    tag(f, 26, LB - 6, LAN_LABEL, 13)
    machine(f, 20, M0, 424, M1 - M0)
    tag(f, 30, M1 - 12, "ONE MACHINE: CORE A", 13)
    # core A: the front door on the left, the web services and the database in a column, the data router below
    node(f, 30, SI, 84, OW + 66 - SI, "Front|door", ["Traefik"], **n)
    node(f, 200, SI, 120, 66, "Sign-in", ["Kratos, Hydra,", "console, door"], **n)
    node(f, 200, DB, 120, 56, "Database", ["PostgreSQL"], **n)
    node(f, 200, OW, 120, 66, "Other web|services", [], **n)
    node(f, 30, DR, 290, 80, "Data router", ["zenohd"], fill=SOFT, **n)
    # the site's other machines
    for x, w, t, sub in ((20, 92, "Break-glass", "bad day"), (118, 82, "Obs A", "monitoring"), (206, 82, "Obs B", "monitoring"),
                         (350, 94, "Core B", "second core")):
        node(f, x, B0, w, 64, t, [sub], **n)
    # the boundary nodes on the goatnet's bottom edge, and beyond them
    node(f, 20, E - 44, 200, 88, "Federation|boundary node", ["for one partner"], stroke=ACC, sw=3, **n)
    node(f, 244, E - 44, 200, 88, "Simple|boundary node", ["in, out or both, per link"], stroke=ACC, sw=3, **n)
    node(f, 20, E + 100, 200, 66, "A partner's goatnet", ["its federation boundary node"], stroke=LINE, size=14, subsize=12.5)
    node(f, 244, E + 100, 200, 66, "A system", ["that is not goat"], stroke=LINE, **n)
    # lines from away from the site
    K = L0 - 42
    wire(f, f"M67 {R0 + 64} V{SI}", "signin"); nb(f, 67, K); num(f, 67, K - 26, "1", 12)
    wire(f, f"M100 {R0 + 64} V{SI}", "enroll")
    wire(f, f"M177 {R0 + 64} V{M0}", "ssh"); nb(f, 177, K); num(f, 177, K - 26, "8", 12)
    wire(f, f"M300 {R0 + 64} V{L0 + 8} H340 V{DR + 22} H320", "pq"); nb(f, 300, K); num(f, 274, K, "4", 12)
    wire(f, f"M380 {R0 + 64} V{DB + 20} H320", "classic"); nb(f, 380, K); num(f, 380, K - 26, "9", 12)
    wire(f, f"M420 {R0 + 64} V{DR + 50} H320", "pq"); nb(f, 420, K); num(f, 420, K - 26, "5", 12)
    # same-machine links, each with its badge
    wire(f, f"M114 {SI + 33} H200", "pq"); num(f, 157, SI + 12, "2", 12)
    wire(f, f"M114 {OW + 33} H200", "host"); shield(f, 157, OW + 31, 82)
    for a, b in ((SI + 66, DB), (DB + 56, OW)):
        wire(f, f"M260 {a} V{b}", "host"); shield(f, 260, (a + b) / 2 - 2, 84)
    # lines to the site's other machines
    wire(f, f"M66 {B0} V{M1}", "ssh"); 
    wire(f, f"M159 {B0} V{M1}", "classic"); 
    wire(f, f"M247 {B0} V{M1}", "classic"); num(f, 247, (M1 + B0) / 2 - 24, "10", 12)
    wire(f, f"M397 {B0} V{DB + 40} H320", "classic"); num(f, 397, (M1 + B0) / 2 - 24, "9", 12)
    # the data router to the boundary nodes, down the channel between the monitoring hosts and core B
    wire(f, f"M300 {DR + 80} V{E - 60} H120 V{E - 44}", "pq"); nb(f, 300, B0 + 32); num(f, 300, B0 + 6, "5", 12)
    wire(f, f"M330 {DR + 80} V{E - 44}", "pq"); nb(f, 330, B0 + 72); num(f, 330, B0 + 98, "4", 12)
    wire(f, f"M120 {E + 44} V{E + 100}", "pq"); own(f, 150, E + 72); num(f, 90, E + 72, "6", 12)
    wire(f, f"M344 {E + 44} V{E + 100}", "out"); own(f, 374, E + 72); num(f, 314, E + 72, "11", 12)
    y = _legend(f, 14, E + 210 + 40, narrow=True)
    f.h = round(y + 12)
    return f.svg()


# ---- the hop table, under the map: one row per hop, its category, three plain answers and whether it runs today ----
SWATCH = {"mesh": "hsw-mesh", "pq": "hsw-pq", "classic": "hsw-classic", "signin": "hsw-signin", "ssh": "hsw-ssh",
          "host": "hsw-host", "later": "hsw-later", "laterc": "hsw-classic hsw-out", "laterh": "hsw-host hsw-out",
          "none": "hsw-none", "own": "hsw-own", "out": "hsw-leave", "enroll": "hsw-enroll"}
HOP_HEADS = ["Hop", "Tunnel", "Both ends identified", "Post-quantum key", "Today"]


def _cell(cells):
    sw = lambda t: "" if t == "none" else f'<i class="hsw {SWATCH[t]}" aria-hidden="true"></i>'
    return "".join(f'<span class="ans">{sw(t)}<b>{esc(lead)}</b> {esc(rest)}</span>' for t, lead, rest in cells)


def _hop_head(n, title, cat, kind, on):
    line = f'<i class="hsw {SWATCH[kind] if on or cat == "host" else SWATCH[kind] + " hsw-out"}" aria-hidden="true"></i>' if n != "7" else \
           '<i class="hsw hsw-mesh" aria-hidden="true"></i>'
    kb = (f'<span class="kbadge">{BADGE[0]} {BADGE[1]}</span>' if cat == "host" else "")
    return (f'<td data-l=""><span class="hn">{n}</span>{line}<b>{esc(title)}</b>'
            f'<span class="cat cat-{cat}">{CATEGORY[cat]}</span>{kb}</td>')


def hop_table():
    """Two tables: the connections that leave a machine, then the connections inside one machine."""
    leave, inside = [], []
    for n, title, cat, kind, on, mesh, ident, pq, today in HOPS:
        mark = "run" if on else "notyet"
        last = f'<td data-l="Today"><span class="today {mark}">{esc(today)}</span></td>'
        if cat == "leaves":
            leave.append(f'<tr>{_hop_head(n, title, cat, kind, on)}'
                         f'<td data-l="{HOP_HEADS[1]}">{_cell(mesh)}</td><td data-l="{HOP_HEADS[2]}">{_cell(ident)}</td>'
                         f'<td data-l="{HOP_HEADS[3]}">{_cell(pq)}</td>{last}</tr>')
        else:
            iso, who, reach = HOST_ROWS[n]
            inside.append(f'<tr>{_hop_head(n, title, cat, kind, on)}'
                          f'<td data-l="{HOST_HEADS[1]}">{_cell(iso)}</td><td data-l="{HOST_HEADS[2]}">{_cell(who)}</td>'
                          f'<td data-l="{HOST_HEADS[3]}">{_cell(reach)}</td>{last}</tr>')
    head = lambda hs: "<tr>" + "".join(f"<th>{h}</th>" for h in hs) + "</tr>"
    return ('<p class="hops-cap"><b>Connections that leave a machine.</b> Each numbered line on the connection diagram that '
            'crosses a machine\'s edge: three plain answers, and its status (solid mark: in use; outlined mark: built or '
            'designed). The federation boundary node and the simple boundary node are named as in decision record 1326 '
            '(goatcore #3313).</p>\n'
            '<table class="hops">\n' + head(HOP_HEADS) + "\n" + "\n".join(leave) + "\n</table>\n"
            '<p class="hops-cap"><b>Connections inside one machine.</b> Their traffic never leaves the machine, so what '
            'protects them is how each is isolated, how its caller is identified and what the caller can reach '
            '(decision record 1323). The design is best practice for services on one host: the kernel isolates each hop and '
            'checks the caller, which is stronger than TLS on loopback.</p>\n'
            '<table class="hops">\n' + head(HOST_HEADS) + "\n" + "\n".join(inside) + "\n</table>\n"
            '<p class="hops-cap">LAN-only goatlite installs also serve the front door on their own LAN; on every other site a '
            'person reaches it through the mesh.</p>\n')


# ---- the handshake ------------------------------------------------------------------------------
# TLS 1.3 with a client certificate (RFC 8446, section 2). The server's CertificateRequest is what
# makes it mutual. (direction, records, plain words, accent)
HANDSHAKE = [
    (">", "ClientHello + key_share", "hello, and my half of a new key", False),
    ("<", "ServerHello + key_share", "hello, and my half of it", False),
    ("<", "CertificateRequest", "show me your certificate too", True),
    ("<", "Certificate + CertificateVerify", "my certificate, and a signature made with its private key", False),
    ("<", "Finished", "", False),
    (">", "Certificate + CertificateVerify", "my certificate, and a signature made with its private key", True),
    (">", "Finished", "", False),
]

HS_ALT = ("A handshake between a program and a data router, in seven steps from top to bottom. The program says hello with its "
          "half of a new key; the router answers with its half, and everything after that is encrypted. The router then asks "
          "for the program's certificate, which is the step that makes the connection mutual, and sends its own certificate "
          "with a signature made with its private key. The program sends its certificate and signature. Then each side checks "
          "the other: the program checks that the router's certificate chains to goat's own authority; the router checks that "
          "the program's certificate chains to a root in its bundle, goat's own authority and on the lite preset (goatlite) also SPIRE, and its access rules read "
          "the certificate's name.")


def _hs(f, xl, xr, top, row, rs, ss, wrap):
    cx = (xl + xr) / 2
    n = len(HANDSHAKE)
    end = top + row * n
    for x in (xl, xr):
        f.path(f"M{x} {top - 26} V{end - 10}", stroke=LINE, sw=2, dash="2 6")
    y = top
    for i, (d, rec, say, acc) in enumerate(HANDSHAKE):
        a, b = (xl + 6, xr - 8) if d == ">" else (xr - 6, xl + 8)
        if acc:
            f.rect(xl + 14, y - rs - 14, xr - xl - 28, row - 8, 7, SOFT, "none", 0)
        f.path(f"M{a} {y} H{b}", stroke=ACC if acc else INK, sw=3.4 if acc else 2, arrow=True)
        f.t(cx, y - 9, rec, rs, 700, INK, "middle", mono=True)
        if say:
            for k, s in enumerate(textwrap.wrap(say, wrap)):
                f.t(cx, y + ss + 7 + k * (ss + 4), s, ss, 400, QUIET, "middle", italic=True)
        if i == 1:     # after ServerHello, everything is encrypted
            ly = y + row / 2 + 2
            f.path(f"M{xl - 30} {ly} H{xr + 30}", stroke=ACC, sw=1.6, dash="3 4")
            f.lock(xr + 30, ly, 0.75, ACC)
        y += row
    return end


def _check(f, x, y, w, title, rows, size=15, chars=40):
    yy = y + 30
    body = []
    for r in rows:
        body.append(textwrap.wrap(r, chars))
    hgt = 44 + sum(len(b) for b in body) * size * 1.38 + len(body) * 6
    f.rect(x, y, w, hgt, 9, PANEL, INK, 2)
    f.t(x + 16, yy, title, 16.5, 700)
    yy += 26
    for b in body:
        f.circle(x + 22, yy - 5, 3.2, fill=ACC, stroke="none", sw=0)
        yy = f.lines(x + 34, yy, b, size) + 6
    return y + hgt


def handshake_wide():
    f = Fig(1120, 900, HS_ALT, uid="mth")
    f.t(24, 34, "How both ends show a certificate: TLS 1.3 with a client certificate", 20, 700)
    xl, xr = 230, 890
    node(f, xl - 120, 58, 240, 56, "a program", ["fabric-health, for example"])
    node(f, xr - 120, 58, 240, 56, "data router", ["zenohd"], fill=SOFT)
    f.t(xr + 50, 267, "encrypted", 13.5, 700, ACC)
    f.t(xr + 50, 284, "from here on", 13.5, 400, QUIET)
    end = _hs(f, xl, xr, 170, 66, 15.5, 14, 60)
    y = end + 12
    b1 = _check(f, 24, y, 520, "The program checks the router", [
        "The router's certificate chains to goat's own authority.",
        "The router signed the handshake with the private key of that certificate."], chars=56)
    b2 = _check(f, 576, y, 520, "The router checks the program", [
        "The program's certificate chains to a root in the router's bundle: goat's own authority, and on the lite preset (goatlite) also SPIRE.",
        "The program signed with the private key of that certificate.",
        "The access rules read the certificate's name (CN) and allow or refuse each topic."], chars=56)
    y = max(b1, b2) + 30
    f.lines(24, y, ["Key exchange: X25519MLKEM768 is preferred, a classical exchange combined with one built to resist a quantum computer.",
                    "A program that does not offer it falls back to a classical exchange. With no certificate, or one from another authority, the handshake fails."], 15, fill=QUIET)
    f.h = round(y + 40)
    return f.svg()


def handshake_narrow():
    f = Fig(464, 1400, HS_ALT, narrow=True, uid="mthn")
    f.lines(14, 30, ["How both ends show a certificate:", "TLS 1.3 with a client certificate"], 19, 1.3, weight=700)
    xl, xr = 44, 420
    node(f, 8, 72, 150, 56, "a program", ["fabric-health"], size=15)
    node(f, 306, 72, 150, 56, "data router", ["zenohd"], size=15, fill=SOFT)
    end = _hs(f, xl, xr, 196, 70, 14, 14, 58)
    ly = 196 + 70 + 35 + 2
    f.raw(f'<text x="{xl + 8}" y="{ly + 5}" font-size="14" font-weight="700" fill="{ACC}" class="halo">encrypted from here on</text>')
    y = end + 10
    y = _check(f, 8, y, 448, "The program checks the router", [
        "The router's certificate chains to goat's own authority.",
        "The router signed with the private key of that certificate."], chars=46) + 16
    y = _check(f, 8, y, 448, "The router checks the program", [
        "The program's certificate chains to a root in the router's bundle: goat's own authority, and on the lite preset (goatlite) also SPIRE.",
        "The program signed with the private key of that certificate.",
        "The access rules read the certificate's name (CN) and allow or refuse each topic."], chars=46) + 28
    y = f.lines(14, y, textwrap.wrap("Key exchange: X25519MLKEM768 is preferred, a classical exchange combined with one built to resist a "
                                     "quantum computer. With no certificate, or one from another authority, the handshake fails.", 54), 15, fill=QUIET)
    f.h = round(y + 10)
    return f.svg()


# ---- who issues each certificate ----------------------------------------------------------------
# (authority, root lines, leaves [(name, lines)], trusted by)
CHAIN = [
    ("goat's own authority",
     ["<site> goatlite CA", "ECDSA P-256 · 10 years", "key in an encrypted file", "or on a hardware token"],
     [("goat-zenoh-router", ["server and client · 1 year", "names and mesh address"]),
      ("fabric-health-trial-peer", ["client · 1 year"])],
     "every data router's bundle"),
    ("SPIRE",
     ["the site's SPIRE server", "its own authority,", "rotated within 90 days"],
     [("spiffe://<site>.<zone>/…", ["a workload's identity", "1 hour, renewed by", "the SPIRE agent"])],
     "data routers of the lite preset (goatlite), refreshed every 15 minutes"),
    ("A partner's authority",
     ["the partner's own CA", "on our federation", "boundary node only"],
     [("<agreed name>", ["server and client · 90 days", "goatbuilder federate rotate"])],
     "that partner's federation boundary node alone"),
    ("A public authority",
     ["Let's Encrypt", "DNS-01 challenge", "never grants access"],
     [("the front door's name", ["server only · sites", "reached from the internet"])],
     "browsers"),
]

CHAIN_ALT = ("Four authorities issue goat's certificates. goat's own authority, an ECDSA P-256 root valid ten years whose key "
             "is kept in an encrypted file or on a hardware token, signs leaves directly with no intermediate: the data "
             "router's certificate, named goat-zenoh-router, for server and client use, one year; and each program's client "
             "certificate, one year. Every data router trusts it. SPIRE, the site's workload identity service, has its own "
             "authority rotated within 90 days and issues one-hour identities named spiffe://<site>.<zone>/...; its authority "
             "is added to the data router's bundle on the lite preset (goatlite) every 15 minutes; the role's default adds none. A partner's own authority signs its 90-day peering "
             "certificate and is trusted by that partner's federation boundary node alone, never by a core router. A public authority, "
             "Let's Encrypt, issues the front door's server certificate on sites reached from the internet, and is trusted "
             "by browsers; it never grants access.")


def _authority(f, x, y, w, a, size=14.5):
    name, root, leaves, trusted = a
    f.t(x + w / 2, y, name.upper(), 13, 700, QUIET, "middle", mono=True, ls="0.6")
    ry = y + 14
    rh = 40 + len(root) * 19
    f.rect(x, ry, w, rh, 9, SOFT, INK, 2.6)
    f.t(x + w / 2, ry + 26, root[0], 15.5, 700, INK, "middle", mono=root[0].startswith("<"))
    for k, s in enumerate(root[1:]):
        f.t(x + w / 2, ry + 47 + k * 19, s, size, 400, QUIET, "middle")
    y = ry + rh
    if len(leaves) == 1:
        lname, lines = leaves[0]
        f.path(f"M{x + w / 2} {y + 2} V{y + 30}", stroke=INK, sw=2, arrow=True)
        f.t(x + w / 2 + 10, y + 22, "signs", 13.5, 400, QUIET, italic=True)
        y += 34
        return _leaf(f, x + 8, y, w - 16, lname, lines, size)
    # several leaves, each signed by the root itself: a trunk down the left, a branch into each leaf
    tx, top = x + 16, y
    f.t(tx + 10, y + 22, "signs each", 13.5, 400, QUIET, italic=True)
    y += 34
    mids = []
    for lname, lines in leaves:
        lh = 40 + len(lines) * 19
        mids.append(y + lh / 2)
        y = _leaf(f, x + 34, y, w - 34, lname, lines, size) + 14
    f.path(f"M{tx} {top + 2} V{mids[-1]}", stroke=INK, sw=2)
    for m in mids:
        f.path(f"M{tx} {m} H{x + 32}", stroke=INK, sw=2, arrow=True)
    return y - 14


def _leaf(f, x, y, w, lname, lines, size):
    lh = 40 + len(lines) * 19
    f.rect(x, y, w, lh, 7, PANEL, INK, 2)
    f.t(x + w / 2, y + 24, lname, 14.5 if len(lname) < 25 else 13.5, 700, INK, "middle", mono=True)
    for k, s in enumerate(lines):
        f.t(x + w / 2, y + 45 + k * 19, s, size, 400, QUIET, "middle")
    return y + lh


def _trusted(f, x, y, w, text, chars):
    ls = textwrap.wrap(text, chars)
    h = 34 + len(ls) * 19
    f.rect(x, y, w, h, 14, PAPER, ACC, 2)
    f.t(x + w / 2, y + 21, "TRUSTED BY", 12.5, 700, QUIET, "middle", mono=True, ls="0.8")
    for k, s in enumerate(ls):
        f.t(x + w / 2, y + 41 + k * 19, s, 14.5, 700, INK, "middle")
    return y + h


def chain_wide():
    f = Fig(1120, 640, CHAIN_ALT, uid="mtc")
    f.t(24, 34, "Who issues each certificate, and who trusts it", 20, 700)
    w, gap, x0 = 254, 18, 24
    bottoms = [_authority(f, x0 + k * (w + gap), 82, w, a) for k, a in enumerate(CHAIN)]
    yb = max(bottoms) + 30
    ends = []
    for k, a in enumerate(CHAIN):
        x = x0 + k * (w + gap)
        f.path(f"M{x + w / 2} {bottoms[k] + 4} V{yb + 6}", stroke=LINE, sw=1.6, dash="2 5")
        ends.append(_trusted(f, x, yb + 8, w, a[3], 30))
    y = max(ends) + 40
    f.lines(24, y, ["A data router trusts goat's own authority; on the lite preset (goatlite), SPIRE as well. Its access rules match the certificate's name,",
                    "not its issuer, so a partner's root is kept off it: added there, that root could issue any name the rules allow."], 15, fill=QUIET)
    f.h = round(y + 40)
    return f.svg()


def chain_narrow():
    f = Fig(464, 2000, CHAIN_ALT, narrow=True, uid="mtcn")
    f.lines(14, 30, ["Who issues each certificate,", "and who trusts it"], 19, 1.3, weight=700)
    y = 96
    for a in CHAIN:
        b = _authority(f, 52, y, 360, a, size=14.5)
        f.path(f"M232 {b + 4} V{b + 22}", stroke=LINE, sw=1.6, dash="2 5")
        y = _trusted(f, 52, b + 24, 360, a[3], 40) + 70
    y = f.lines(14, y - 20, textwrap.wrap("A data router trusts goat's own authority; on the lite preset (goatlite), SPIRE as well. Its access rules match the "
                                          "certificate's name, not its issuer, so a partner's root is kept off it: added there, that "
                                          "root could issue any name the rules allow.", 54), 15, fill=QUIET)
    f.h = round(y + 10)
    return f.svg()


# ---- the FIPS boundary ----------------------------------------------------------------------------
# Two columns, Validated and Not validated. The definition is the maintainers' sentence, kept word for word.
FIPS_DEFINITION = ("Validated means three things together: the encryption runs in a module NIST has certified, the "
                   "software is forced to use that module and cannot fall back to anything else, and the module's "
                   "certificate number is recorded.")
FIPS_COLUMNS = ["Validated", "Not validated"]
FIPS_TONE = [ACC, RULE]

# A block: (what it is, what it protects or carries, its state, what closes the gap, status word or None,
#           words after the status word, details: certificate numbers, methods and libraries).
FIPS = [
    [("Data router (Zenoh, FIPS image)",
      "Protects every program's link into the data fabric, and the links between sites.",
      "Validated on each goatnet in the fleet pin table that sets no other image; a site outside the table gets the "
      "default image, which is not validated.",
      "Closes the gap: nothing to close here; the deploy fails unless the router reports the module active.",
      "in use", "",
      "AWS-LC 3 Cryptographic Module, NIST CMVP (Cryptographic Module Validation Program) certificates 5298 and 5314; the X25519MLKEM768 key exchange runs inside the module"),
     ("Sign-in (Ory Kratos and Hydra)",
      "Protects sign-in, and the sessions and tokens it issues.",
      "The images the fleet pins select are built with Go's validated module, with a check that the module is in use: "
      "Kratos in its strict mode, Hydra in its approved mode.",
      "Closes the gap: nothing to close here; each image's check runs when it is built.",
      "in use", "the fleet pins' images",
      "Go Cryptographic Module, NIST CMVP certificate 5247; Kratos runs with fips140=only, Hydra with fips140=on"),
     ("Machine identities (SPIRE)",
      "Protects the certificates each service proves its identity with, and their issue.",
      "The server and agent images the fleet pins select are built with Go's validated module, with a check that the "
      "module is in use in each running process; both ends of the agent-to-server connection accept only "
      "SecP256r1MLKEM768, P-256 and P-384.",
      "Closes the gap: nothing to close here; the server runs in the approved mode, as the strict mode stops it at its "
      "first certificate, which names its key with a SHA-1 hash.",
      "in use", "the fleet pins' images",
      "Go Cryptographic Module, NIST CMVP certificate 5247; SPIRE v1.11.2, the agent with fips140=only, the server "
      "with fips140=on")],

    [("Partner network link (strongSwan IPsec)",
      "Protects data crossing between two organizations' goatnets.",
      "Runs Ubuntu Pro fips-updates, which adds patches on top of the certified packages, so it is not the "
      "certified module; no certificate number is recorded.",
      "Closes the gap: strongSwan's key exchange and authentication move to the OpenSSL FIPS Provider 3.1.2, built "
      "from source and enforced, as built for the boundary host; the per-packet encryption in the Linux kernel "
      "stays not validated until a certified kernel ships for the release the edge runs.",
      "designed", "decision record 1304, proposed",
      "OpenSSL FIPS Provider 3.1.2, NIST CMVP certificate 4985; today Ubuntu Pro fips-updates; the setting is "
      "peering_edge_cmvp_certificate"),
     ("Small computers (Raspberry Pi base image)",
      "Protects the small computer's own connections: SSH, and programs that use the system library.",
      "The base image now builds OpenSSL's certified FIPS provider, makes it the only one programs can use, checks "
      "that at runtime, and records its number. The Pi is not one of the platforms NIST tested that certificate "
      "on, so the certificate does not cover it.",
      "Closes the gap: a certified module whose tested platforms include the Pi's 64-bit Arm Linux; until then the "
      "Pi runs the certified code, enforced, without the certificate's coverage.",
      "built", "in the base image; the Pi is not a platform the certificate covers",
      "OpenSSL FIPS Provider 3.1.2, NIST CMVP certificate 4985 (tested on 64-bit Intel/AMD Linux, Windows and "
      "FreeBSD, and Apple M1); only the fips and base providers load, default_properties fips=yes; record "
      "/etc/goat/fips-module; goat-fips-check runs when the image's FIPS step runs it, and again after the reboot that follows"),
     ("Mesh tunnels between machines (WireGuard)",
      "Protects every link between two machines; all other traffic rides inside it.",
      "Its encryption methods are not on the approved list, so no change of library can validate it.",
      "Closes the gap: no library can. It stays as the mesh and is not counted as validated encryption: every "
      "service connection inside it gets its own TLS on a validated module.",
      None, "",
      "ChaCha20-Poly1305, Curve25519, BLAKE2s"),
     ("Boundary host (simple boundary node)",
      "Protects both boundary monitors (TLS 1.3 only, client certificate required) and strongSwan's key exchange "
      "and authentication.",
      "Built on the OpenSSL FIPS Provider 3.1.2, loaded and enforced, with a probe; two switches keep it off until "
      "deployment after goatbuilder 1.0.",
      "Closes the gap: the kernel's ESP encryption stays outside the module until a certified kernel is offered for "
      "the release; an arm64 host runs the module on a platform its certificate does not list.",
      "built", "not yet deployed",
      "OpenSSL FIPS Provider 3.1.2, NIST CMVP certificate 4985 (tested on x86-64 and Apple M1); the host must "
      "carry the module, built from OpenSSL's 3.1.2 release; Ubuntu Pro fips-updates is not it"),
     ("Grant encryption (grant-crypto)",
      "Protects data streams sealed for the machines granted them.",
      "The running grant encryption uses an ordinary library, RustCrypto, not a validated module.",
      "Closes the gap: a build of the Rust core and grant-keyd with the fips feature, and the Go reference, run "
      "envelope suite v1 entirely in a validated module; they are built, and no goatnet runs them yet. Suite v2 is "
      "not validated: X25519 is not an approved method, and expanding a reader's key seed runs outside the module.",
      "built", "not yet deployed",
      "Rust: AWS-LC 3 Cryptographic Module, NIST CMVP certificates 5298 and 5314, through aws-lc-rs 1.17.1 and "
      "aws-lc-fips-sys 0.13.11; the default build stays on RustCrypto. Go reference: Go Cryptographic Module, "
      "NIST CMVP certificate 5247, with fips140=only"),
     ("Front door (Traefik)",
      "Protects browser sessions into a site, and the client-certificate gates.",
      "The running front door uses the standard upstream image, whose encryption library is not switched to its validated mode.",
      "Closes the gap: an image of the same Traefik version built with Go's validated module, with a check that the "
      "module is in use and that unapproved methods are refused, is built; no goatnet runs it yet.",
      "built", "not yet deployed",
      "Go Cryptographic Module, NIST CMVP certificate 5247; Traefik v3.7.16 with fips140=only, image goat-traefik-fips"),
     ("Console sign-in proxy (oauth2-proxy)",
      "Protects sign-in to each console, and the session cookie it sets.",
      "The running proxy uses the standard upstream image, whose encryption library is not switched to its validated mode.",
      "Closes the gap: an image of the same version built with Go's validated module and run in its strict mode, "
      "with its cookies encrypted with AES-GCM and a check that the module is in use and that unapproved methods are "
      "refused, is built; no goatnet runs it yet. Deploying it signs everyone out once.",
      "built", "not yet deployed",
      "Go Cryptographic Module, NIST CMVP certificate 5247; oauth2-proxy v7.6.0 with fips140=only, image goat-oauth2-proxy-fips"),
     ("Mesh setup (NetBird)",
      "Protects the mesh's setup: which machines may join, and how they find each other.",
      "The running management and signal servers use standard builds whose encryption library is not switched to its validated mode.",
      "Closes the gap: a management image of the same version built with Go's validated module, with a check that the "
      "module is in use and that unapproved methods are refused on its TLS, is built; no goatnet runs it yet. It runs "
      "in the module's approved mode, not its strict one: it still seals stored fields with AES-GCM under a nonce it "
      "draws itself and seals messages to peers with NaCl box, both outside approved mode. admit-audit, the sidecar that reports machines admitted to the mesh, is built on "
      "the module in its strict mode and is not yet deployed either. NetBird's own relay is built on the module "
      "in its approved mode, accepting only approved key exchanges, and is not yet deployed. The signal server is designed.",
      "built", "management and relay; not yet deployed",
      "Go Cryptographic Module, NIST CMVP certificate 5247; NetBird management v0.85.0 with fips140=on, image netbird-mgmt-fips"),
     ("Programs, tools and the mesh relay (goat's own software)",
      "Protects each program's end of its link to the data router, and relayed mesh traffic.",
      "They use ordinary encryption libraries, so their end of each session is not validated.",
      "Closes the gap: goat's own programs move to the validated mode of their library, so both ends of a session are "
      "validated. goat's own Go services move one at a time to Go's validated module in its strict mode; the pod "
      "runtime, the onboarding runner, the vendor portal, the mesh account tool, the clock-health agent and the "
      "mesh health collector are built that way, and none is deployed yet.",
      "designed", "decided, being built",
      "aws-lc-rs without its FIPS feature, or ring; goat's Go services: Go Cryptographic Module, NIST CMVP certificate 5247, fips140=only"),
     ]
]
# Hops between two services on the same machine carry no cryptography of their own, so they are neither validated nor not
# validated: they are their own group, in the category of goatcore ADR 1323.
FIPS_HOST_HEAD = "Same machine"
FIPS_HOST_DEF = "Kernel-isolated, caller identity checked: the hop has no encryption of its own, so there is nothing on it to validate."
FIPS_HOST = [
    ("Front door to web services (Traefik to each service)",
     "Carries every request the front door passes on, sign-in included.",
     "Designed: each web service joins a network that only it and the front door join, and publishes no port.",
     "Sign-in, the identity console and the admit door trust the front door's identity headers, so they keep mutual TLS "
     "from it, on a validated module; built, off by default.",
     "designed", "",
     "designed: each service on its own internal: true network"),
    ("Web services to database (PostgreSQL)",
     "Carries what the web services store and read, sign-in records included.",
     "Designed: each service reaches the database through its Unix socket, as its own database user with its own "
     "password, holding only its own tables; only PostgreSQL's own operating-system user signs in without a password.",
     "Replication between machines leaves the machine (hop 9).",
     "designed", "",
     "designed: a local line per database and user in pg_hba.conf"),
]
FIPS_SESSION = ("One session, two ends: a connection is only as validated as its weaker end; today a program talking to "
                "the data router is validated only at the router end.")
FIPS_DESIGNED = ["Every connection that leaves its machine encrypted, and both ends authenticated, on a validated module.",
                 "Every connection between two services on the same machine kernel-isolated, with the caller's identity checked."]


def _fips_alt():
    parts = ["Which of goat's encryption runs in a FIPS 140-3 validated module, in two columns.", FIPS_DEFINITION]
    for term, blocks in zip(FIPS_COLUMNS, FIPS):
        parts.append(f"{term}:")
        for name, prot, state, closes, word, after, _det in blocks:
            status = ", ".join(s for s in ((word or ""), after) if s)
            parts.append(f"{name}. {prot} {state} {closes}" + (f" Status: {status}." if status else ""))
    parts.append(f"{FIPS_HOST_HEAD}: {FIPS_HOST_DEF}")
    for name, prot, state, closes, word, after, _det in FIPS_HOST:
        parts.append(f"{name}. {prot} {state} {closes} Status: {word}.")
    parts.append(FIPS_SESSION)
    parts.append("Designed, parts built and off by default: " + " ".join(FIPS_DESIGNED))
    return " ".join(parts)


FIPS_ALT = _fips_alt()


def _wrap(text, chars):
    return textwrap.wrap(text, chars, break_on_hyphens=False)


def _fips_definition(f, x, y, chars, size, lead=1.36):
    """The one sentence defining validated, wrapped, its first word in bold. Returns the y below it."""
    rows = _wrap(FIPS_DEFINITION, chars)
    head = FIPS_COLUMNS[0]
    for k, row in enumerate(rows):
        yy = y + k * size * lead
        if k == 0:
            f.raw(f'<text x="{x:.1f}" y="{yy:.1f}" font-size="{size}" fill="{QUIET}"><tspan font-weight="700" fill="{INK}">'
                  f'{esc(head)}</tspan>{esc(row[len(head):])}</text>')
        else:
            f.t(x, yy, row, size, 400, QUIET)
    return y + len(rows) * size * lead


def _fips_block(f, x, y, w, b, chars, size, dsize, dchars):
    """One block: what it is, what it protects, its state, what closes the gap and its status, then the details."""
    name, prot, state, closes, word, after, det = b
    rows = _wrap(name, chars - 5)
    lead = size * 1.33
    yy = y + 26
    body = []                                   # (y, text, size, weight, fill)
    for r in rows:
        body.append((yy, r, size + 1, 700, INK))
        yy += lead + 1
    yy += 4
    for part in (prot, state, closes):
        for r in _wrap(part, chars):
            body.append((yy, r, size, 400, INK))
            yy += lead
        yy += 5
    badge_y = None
    arows = []
    alead = (size - 1) * 1.32
    if word or after:
        badge_y = yy + 4
        if after:
            # The note beside the badge wraps within the space the badge leaves, so a long note stays in the box.
            room = w - 28 - ((Fig(w, 0, "").badge(0, 0, word) + 10) if word else 0)
            arows = _wrap(after, max(12, int(chars * room / (w - 28) * size / (size - 1))))
        yy += 26 + max(0, len(arows) - 1) * alead
    drows = _wrap(det, dchars)
    yy += 4
    for r in drows:
        body.append((yy, r, dsize, 400, QUIET))
        yy += dsize * 1.32
    h = yy - y + 4
    f.rect(x, y, w, h, 8, PANEL, INK, 2)
    if drows:
        dy = y + h - len(drows) * dsize * 1.32 - 4 - dsize - 2
        f.path(f"M{x + 14} {dy:.1f} H{x + w - 14}", stroke=RULE, sw=1)
    for ty, r, s, wt, fill in body:
        f.t(x + 14, ty, r, s, wt, fill)
    if badge_y is not None:
        bx = x + 14
        if word:
            bx += f.badge(bx, badge_y, word) + 10
        for i, r in enumerate(arows):
            f.t(bx, badge_y + 1.5 + i * alead, r, size - 1, 400, QUIET, italic=not word)
    return y + h


def _fips_session(f, x, y, w, chars, size):
    """One session, drawn: only the router's end is in the module."""
    head, rest = FIPS_SESSION.split(": ", 1)
    f.t(x, y + 6, head + ":", size + 0.5, 700)
    y = f.lines(x, y + 30, _wrap(rest[0].upper() + rest[1:], chars), size, 1.33, fill=INK)
    cy = y + 22
    f.circle(x + 44, cy, 15, PAPER, INK, 2.4)
    f.circle(x + w - 44, cy, 15, ACC, INK, 2.4)
    f.path(f"M{x + 60} {cy} H{x + w - 60}", stroke=ACC, sw=4.2)
    f.t(x + 44, cy + 38, "program", size, 400, QUIET, "middle")
    f.t(x + 44, cy + 56, "not validated", size, 700, INK, "middle")
    f.t(x + w - 44, cy + 38, "router", size, 400, QUIET, "middle")
    f.t(x + w - 44, cy + 56, "validated", size, 700, INK, "middle")
    return cy + 66


def _fips_designed(f, x, y, w, chars, size):
    f.t(x, y, "Designed, parts built and off by default", size + 1.5, 700)
    y += 14
    for s in FIPS_DESIGNED:
        ls = _wrap(s, chars)
        h = 20 + len(ls) * size * 1.33
        f.rect(x, y, w, h, 8, "none", INK, 1.6, dash="6 5")
        f.lines(x + 14, y + 24, ls, size, 1.33)
        y += h + 10
    return y


def _fips_host(f, x, y, w, chars, size, dsize, dchars, head=18):
    """The same-machine group: its bar in the category's color, its one-line definition, then its blocks."""
    f.rect(x - 8, y, w + 16, 10, 3, HOST, "none", 0)
    f.t(x, y + 40, FIPS_HOST_HEAD, head, 700)
    y = f.lines(x, y + 66, _wrap(FIPS_HOST_DEF, chars), size, 1.33, fill=QUIET) + 6
    for b in FIPS_HOST:
        y = _fips_block(f, x, y, w, b, chars, size, dsize, dchars) + 14
    return y


def _fips_split(blocks, w, chars, size, dsize, dchars):
    """Where to cut a column of blocks into two, in order, so the taller half is as short as it can be."""
    hs = [_fips_block(Fig(w, 0, ""), 0, 0, w, b, chars, size, dsize, dchars) + 14 for b in blocks]
    return min(range(1, len(blocks)), key=lambda k: max(sum(hs[:k]), sum(hs[k:])))


def fips_wide():
    f = Fig(1120, 2000, FIPS_ALT, uid="mtf")
    f.t(24, 34, "Which encryption runs in a FIPS 140-3 validated module", 20, 700)
    y = _fips_definition(f, 24, 70, 132, 15) + 2
    f.path(f"M24 {y:.1f} H1096", stroke=RULE, sw=1.2)
    top = y + 22
    w = 348
    # Validated: one column; under it the session and the designed changes
    f.rect(16, top, w + 16, 10, 3, FIPS_TONE[0], "none", 0)
    f.t(24, top + 40, FIPS_COLUMNS[0], 18, 700)
    y = top + 58
    for b in FIPS[0]:
        y = _fips_block(f, 24, y, w, b, 45, 14.5, 13.5, 47) + 14
    y = _fips_session(f, 24, y + 8, w, 46, 14.5) + 18
    y = _fips_designed(f, 24, y + 10, w, 45, 14.5)
    left = _fips_host(f, 24, y + 26, w, 45, 14.5, 13.5, 47)
    # Not validated: twice as wide, its blocks in two runs, in order
    f.rect(378, top, 726, 10, 3, FIPS_TONE[1], "none", 0)
    f.t(386, top + 40, FIPS_COLUMNS[1], 18, 700)
    blocks = FIPS[1]
    cut = _fips_split(blocks, w, 45, 14.5, 13.5, 47)
    bottoms = []
    for x, run in ((386, blocks[:cut]), (748, blocks[cut:])):
        y = top + 58
        for b in run:
            y = _fips_block(f, x, y, w, b, 45, 14.5, 13.5, 47) + 14
        bottoms.append(y)
    f.h = round(max(left, *bottoms) + 8)
    return f.svg()


def fips_narrow():
    f = Fig(464, 4000, FIPS_ALT, narrow=True, uid="mtfn")
    f.lines(14, 30, ["Which encryption runs in a FIPS 140-3", "validated module"], 19, 1.3, weight=700)
    y = _fips_definition(f, 14, 96, 52, 15) + 4
    f.path(f"M8 {y:.1f} H456", stroke=RULE, sw=1.2)
    y += 34
    for k, (term, blocks) in enumerate(zip(FIPS_COLUMNS, FIPS)):
        f.rect(8, y - 22, 448, 8, 3, FIPS_TONE[k], "none", 0)
        f.t(14, y + 6, term, 17, 700)
        y += 22
        for b in blocks:
            y = _fips_block(f, 8, y, 448, b, 51, 15, 14, 55) + 14
        if k == 0:
            y = _fips_session(f, 14, y + 6, 436, 52, 15) + 6
        y += 34
    y = _fips_host(f, 8, y - 22, 448, 51, 15, 14, 55, head=17) + 20
    y = _fips_designed(f, 8, y, 448, 52, 15)
    f.h = round(y + 6)
    return f.svg()


# ---- the quick view: one chain, every hop that leaves a machine drawn the same way ------------------
QUICK_ALT = ("Four boxes in a row joined by three identical links: a program on another machine, a data router on one "
             "machine at a site, the site's boundary node, and a partner's goatnet. Each link is a line inside a tube: "
             "the tube is an encrypted tunnel between the two machines, the line is mutual TLS between the two programs. "
             "The first two links run in the goatnet's mesh tunnel; the link to the partner runs in a tunnel of its own. "
             "Inside the site's machine, a service and its database are joined by a short link that never leaves the "
             "machine: kernel-isolated, the caller's identity checked.")
TUBE = 26       # the tunnel's height around the line


def _tube(f, x1, y1, x2, y2):
    """A hop that leaves a machine: an encrypted tunnel, and mutual TLS inside it. Every such hop is drawn this way."""
    if y1 == y2:
        f.rect(x1, y1 - TUBE / 2, x2 - x1, TUBE, TUBE / 2, SOFT, ACC, 1.5)
    else:
        f.rect(x1 - TUBE / 2, y1, TUBE, y2 - y1, TUBE / 2, SOFT, ACC, 1.5)
    f.path(f"M{x1} {y1}L{x2} {y2}", stroke=ACC, sw=5, cap="butt")
    f.o[-1] = f.o[-1].replace("/>", ' data-lint="nohead"/>')


def _inside(f, x1, y1, x2, y2):
    """A hop between two services on one machine: nothing leaves the machine, so there is no tunnel to draw."""
    f.path(f"M{x1} {y1}L{x2} {y2}", stroke=INK, sw=5, cap="butt")
    f.o[-1] = f.o[-1].replace("/>", ' data-lint="nohead"/>')


def _key(f, x, y, rows_outer, rows_inner, size=14):
    """The only key: the two layers of a hop that leaves a machine."""
    f.rect(x, y - TUBE / 2, 56, TUBE, TUBE / 2, SOFT, ACC, 1.5)
    y2 = f.lines(x + 70, y + 5, rows_outer, size, fill=INK) + 8
    f.path(f"M{x} {y2 - 5}L{x + 56} {y2 - 5}", stroke=ACC, sw=5, cap="butt")
    f.o[-1] = f.o[-1].replace("/>", ' data-lint="nohead"/>')
    return f.lines(x + 70, y2, rows_inner, size, fill=INK)


def quick_wide():
    f = Fig(1120, 338, QUICK_ALT, uid="mq")
    y = 82
    f.rect(298, 20, 248, 232, 10, PAPER, LINE, 2)                       # one machine at a site
    tag(f, 314, 42, "ONE MACHINE AT A SITE", 13.5)
    _tube(f, 144, y, 314, y); _tube(f, 530, y, 700, y); _tube(f, 830, y, 980, y)
    node(f, 24, y - 36, 120, 72, "A program", ("another machine",))
    node(f, 314, y - 30, 216, 60, "Data router", ())
    node(f, 700, y - 36, 130, 72, "Boundary node", ("at the same site",))
    node(f, 980, y - 36, 116, 72, "A partner's", ("goatnet",), subsize=16)
    for cx, second in ((229, "in the mesh tunnel"), (615, "in the mesh tunnel"), (905, "in a tunnel of its own")):
        f.t(cx, y + 36, "mutual TLS", 14.5, 700, INK, "middle")
        f.t(cx, y + 55, second, 14.5, 400, INK, "middle")
    _inside(f, 410, 176, 434, 176)
    node(f, 314, 154, 96, 44, "Service", (), size=15)
    node(f, 434, 154, 96, 44, "Database", (), size=15)
    f.t(422, 222, "kernel-isolated,", 14.5, 400, INK, "middle")
    f.t(422, 241, "the caller's identity checked", 14.5, 400, INK, "middle")
    _key(f, 24, 286, ["The tube: an encrypted tunnel between two machines, each with its own key."],
         ["The line: mutual TLS between two programs, each showing a certificate."])
    return f.svg()


def quick_narrow():
    f = Fig(464, 784, QUICK_ALT, narrow=True, uid="mqn")
    x = 146
    f.rect(16, 122, 432, 268, 10, PAPER, LINE, 2)
    tag(f, 176, 146, "ONE MACHINE AT A SITE", 14)
    _tube(f, x, 76, x, 164); _tube(f, x, 300, x, 452); _tube(f, x, 512, x, 610)
    node(f, 46, 16, 200, 60, "A program", ("another machine",), subsize=14)
    node(f, 46, 164, 200, 136, "Data router", ())
    node(f, 46, 452, 200, 60, "Boundary node", ("at the same site",), subsize=14)
    node(f, 46, 610, 200, 60, "A partner's goatnet", ())
    for cy, second in ((96, "in the mesh tunnel"), (414, "in the mesh tunnel"), (554, "in a tunnel of its own")):
        f.t(x + 28, cy, "mutual TLS", 14.5, 700, INK)
        f.t(x + 28, cy + 19, second, 14.5, 400, INK)
    _inside(f, 350, 216, 350, 248)
    node(f, 286, 172, 128, 44, "Service", (), size=15)
    node(f, 286, 248, 128, 44, "Database", (), size=15)
    f.t(350, 320, "kernel-isolated,", 14, 400, INK, "middle")
    f.t(350, 339, "the caller's", 14, 400, INK, "middle")
    f.t(350, 358, "identity checked", 14, 400, INK, "middle")
    _key(f, 16, 706, ["The tube: an encrypted tunnel between", "two machines, each with its own key."],
         ["The line: mutual TLS between two", "programs, each showing a certificate."], 14)
    return f.svg()



def figure_wide():
    return [map_wide(), handshake_wide(), chain_wide(), fips_wide()]


def figure_narrow():
    return [map_narrow(), handshake_narrow(), chain_narrow(), fips_narrow()]


def mark():
    """Two certificates facing each other, each sending a check to the other."""
    return _mark("mtls", "Two certificates facing each other, with an arrow from each to the other.",
                 '<rect x="6" y="28" width="30" height="40" rx="5" class="mk"/>'
                 '<rect x="60" y="28" width="30" height="40" rx="5" class="mka"/>'
                 '<path d="M42 40H54M49 35L54 40L49 45" class="mk mkt"/>'
                 '<path d="M54 56H42M47 51L42 56L47 61" class="mka mkt"/>')


def html():
    """The section on the security page: the quick view, figure first. Everything else is on the connections page."""
    s = scene(
        "mtls", "Mutual TLS", "Every connection: both ends prove who they are",
        "mutual TLS (mTLS), client certificates, SPIFFE, post-quantum key exchange, FIPS 140-3",
        "With ordinary TLS only the server shows a certificate. The site learns who you are later, from a password.",
        "Every connection that leaves a machine has two layers: an encrypted tunnel between the two machines, and inside "
        "it mutual TLS between the two programs. On one machine, the kernel isolates the link and the service checks its "
        "caller. To a partner, the same two layers in a tunnel of its own: a partner is another sovereign, so neither "
        "goatnet joins the other's mesh.",
        None, [], "{F1}", mark())
    status = [("in use", "The mesh tunnel between every pair of a goatnet's machines, and mutual TLS with a post-quantum "
                         "hybrid key on every link to a data router and between data routers."),
              ("built", "The link to a partner's goatnet; it runs once a goatnet has a partner."),
              ("built", "On one machine, the database link: a Unix socket, each service signing in as its own database "
                        "user. The front door's links on one machine are designed (decision record 1323)."),
              ("designed", "Every hop on a FIPS 140-3 validated module (decision records 1302 and 1305).")]
    rows = "\n".join(f'        <li>{status_tag(w)}<span>{esc(t)}</span></li>' for w, t in status)
    after = ('    <div class="say wide">\n      <ul class="ev">\n' + rows + '\n      </ul>\n'
             '      <p class="more">A person\'s browser, an administrator\'s SSH session and a site\'s three management '
             'links follow the same rule by their own means. <a href="connections/">Every connection one by one: the full '
             'connection diagram, the handshake, who issues each certificate, and which encryption runs in a validated '
             'module.</a></p>\n    </div>\n')
    s = s.replace("{F1}", quick_wide() + "\n" + quick_narrow())
    return s.replace("  </div>\n</section>", after + "  </div>\n</section>")


def connections():
    """The connections page: every connection one by one. Four sections in the page's own scene classes."""
    w, n = figure_wide(), figure_narrow()

    def sec(sid, title, lead, body):
        return (f'<section class="scene center" id="{sid}">\n  <div class="wrap">\n    <div class="say wide">\n'
                f'      <h2>{title}</h2>\n      <p class="lead">{lead}</p>\n    </div>\n{body}  </div>\n</section>')

    def fig(k, extra=""):
        return '    <figure class="full"><div class="frame">' + w[k] + "\n" + n[k] + extra + '</div></figure>\n'
    return "\n".join([
        sec("map", "Every connection at one site",
            "One site's core host, the machines around it and the two kinds of boundary node, with every connection "
            "numbered. The tables under the diagram give each connection's tunnel, how its two ends are identified, its "
            "key exchange and its status.", fig(0, "\n" + hop_table())),
        sec("handshake", "The handshake: a certificate from each end",
            "TLS 1.3 with a client certificate, as a program and a data router run it.", fig(1)),
        sec("authorities", "Who issues each certificate",
            "Four authorities issue goat's certificates, each trusted for one purpose.", fig(2)),
        sec("fips", "Which encryption runs in a FIPS 140-3 validated module",
            "Each component, the module it runs on and its status.",
            fig(3) + '    <p class="more"><a href="../notes/#mtls">Every hop with its configuration file, every certificate '
                     'with its lifetime, and the FIPS detail.</a></p>\n'),
    ])


# ---- the notes page: the expert layer --------------------------------------------------------------
EVERY_HOP_ADR = "docs/adr/1302-every-hop-is-encrypted-and-authenticated-on-a-fips-140-3-validated-module.md"
EVERY_HOP_DESIGN = "docs/design/validated-encryption-every-hop.md"
PQ_ADR = "docs/adr/1305-every-mutual-tls-hop-negotiates-a-post-quantum-key-exchange-inside-its-validated-module.md"


def M(label, path):
    """A link to a file on goatcore main, for a decision newer than COMMIT."""
    return f'<a href="{REPO}/blob/main/{path}">{esc(label)}</a>'


# TLS on hops 2 and 3, and the validated builds: goatcore's decision, merged after COMMIT.
ADR1302 = M("the decision that every hop is encrypted and authenticated on a FIPS 140-3 validated module", EVERY_HOP_ADR)
ADR1323 = M("decision record 1323, on same-machine hops between services",
            "docs/adr/1323-hops-on-one-machine-are-kernel-isolated-and-check-the-callers-identity.md")


def L(label, path, a, b=None):
    b = b or a
    return f'<a href="{REPO}/blob/{COMMIT}/{path}#L{a}' + (f"-L{b}" if b != a else "") + f'"><code>{esc(label)}</code></a>'


# The front door's TLS options as goatcore a2c4e639 (#2918) left them: TLS 1.3 only, AES-GCM suites.
TLS13 = "a2c4e639348d8736b2ffbd7116e8ad300e6c3e83"


def LT(label, path, a, b=None):
    """A line link at TLS13, for the front door's TLS options, newer than COMMIT."""
    b = b or a
    return f'<a href="{REPO}/blob/{TLS13}/{path}#L{a}' + (f"-L{b}" if b != a else "") + f'"><code>{esc(label)}</code></a>'


# The relay health host's public Traefik TLS option as goatcore 7ace9e02 (#2968) left it.
RH13 = "7ace9e02470c0cbf5289a6331c83de1ced3bc5b2"


def LR(label, path, a, b=None):
    """A line link at RH13, for the relay health host's TLS option, newer than COMMIT."""
    b = b or a
    return f'<a href="{REPO}/blob/{RH13}/{path}#L{a}' + (f"-L{b}" if b != a else "") + f'"><code>{esc(label)}</code></a>'


def _protects():
    """For each hop, keyed by its number: where the traffic is confined, what an attacker would already need, which
    identity check applies, and why the hop is built this way. Read at COMMIT."""
    acme = "ops/ansible/templates/traefik-acme/mgmt-dynamic.yml.j2"
    mc = "ops/compose/mgmt-host/docker-compose.yml"
    ory = "ops/compose/mgmt-host/docker-compose.ory.yml"
    kr = "ops/ansible/roles/ory/templates/ory/kratos.yaml.j2"
    a0103 = "docs/adr/0103-crypto-boundary-discipline.md"
    a0607 = "docs/adr/0607-wireguard-fips-waiver.md"
    mj = "ops/ansible/templates/management.json.j2"
    zd = "ops/ansible/roles/goat-zenoh/defaults/main.yml"
    rows = [
        ("1 Browser to front door",
         f"Traefik on the management machine ({L('ports', mc, 529)}). Its web routers answer only "
         f"mesh addresses and the machine's own container network ({L('mesh-source-allowlist', acme, 393, 423)}). From the internet the relay reaches "
         f"only the mesh's enrollment entry point, which serves the mesh management and signal names alone ({L('mgmt-public', acme, 732, 747)})",
         "to reach a page: a machine enrolled in the mesh; then a person's password and second factor, or a "
         "valid session cookie. To read the traffic: the session keys of the TLS connection",
         f"the sign-in service, Ory Kratos: a password of 12 characters or more ({L('min_password_length', kr, 164, 170)}); a second factor, TOTP "
         f"or a security key ({L('webauthn, totp', kr, 194, 206)}), demanded at sign-in from every identity that has enrolled one "
         f"({L('required_aal', kr, 295)}); a 24-hour session cookie for the sign-in name ({L('session', kr, 250, 257)}). The consoles sit behind "
         f"oauth2-proxy, whose cookie is Secure, HttpOnly and SameSite=Lax ({L('COOKIE_SECURE', 'ops/ansible/roles/oauth2-proxy-surface/templates/oauth2-proxy-surface.env.j2', 42, 45)}). "
         "No client certificate by default (hops 1a and 1b)",
         f"the code states the rule for the mesh gate: the web pages are mesh-only, and \"a container running on the mgmt host IS the mgmt host\" "
         f"({L('trust shape', acme, 327, 337)}). A public certificate never grants access (decision record 1140, on which authority issues TLS certificates)"),
        ("1a Smart-card sign-in",
         "nginx in front of the sign-in paths",
         "a card whose certificate verifies against an enabled PKI profile",
         "the card's certificate: US DoD (CAC/PIV) is the one profile with <code>status: live</code>",
         "built, off by default; other national and alliance PKIs are designed"),
        ("1b Public client-certificate gate",
         "Traefik on machines of its own",
         "a certificate from goat's own authority",
         "<code>RequireAndVerifyClientCert</code>",
         "built, off by default"),
        ("2 Front door to web services",
         "one machine; next step, designed: a network only that service and the front door join",
         "designed: a place on that service's own network, which only the service and the front door join",
         "each service checks the person's session, carried in the request; designed: membership of the service's own network identifies the front door",
         f"decision record 0103, on where cryptography sits: \"Cryptography is concentrated at named, narrow boundaries\", and application components \"do not implement "
         f"crypto themselves\". Here the boundary is the front door, where TLS ends. Designed: the hop is in the same-machine category, "
         f"kernel-isolated with the caller's identity checked ({ADR1323}): each web service joins a Docker network with <code>internal: true</code> "
         f"that only it and the front door join, and publishes no port, so a neighbour on the machine has no path to the hop and membership "
         f"of the network identifies the caller. The services that take a person's identity from the front door, Kratos, Hydra, the "
         f"identity console and the admit door, keep the mutual TLS that is built and off by default ({ADR1302})"),
        ("3 Web services to database",
         "one machine; next step, in review: the database's Unix socket only (goatcore #3297)",
         "designed: the service's own database password, and a place inside a container the socket is mounted into",
         "designed: each service as its own database user with its own password; only PostgreSQL's own operating-system user signs in without one (goatcore #3297, in review)",
         f"Designed: the hop is in the same-machine category ({ADR1323}): "
         f"each service reaches the database through its Unix socket, mounted into the service, as its own database user that "
         f"holds only its own tables; <code>pg_hba.conf</code> gives each service a <code>local</code> line and no <code>host</code> line, "
         f"so no service reaches the database over a network, and the traffic never leaves the machine"),
        ("9 Database to database",
         f"between sites, inside the NetBird tunnel; between the site's two core hosts, on the site's network (decision record 1326, <a href=\"{REPO}/pull/3313\">goatcore #3313</a>)",
         "between sites, the two machines' WireGuard keys",
         "design: decision record 1326",
         f"between sites, the NetBird tunnel, post-quantum once NetBird's ML-KEM key is switched on "
         f"({M('decision record 1303', 'docs/adr/1303-the-mesh-takes-netbirds-hybrid-ml-kem-key-after-an-upgrade-and-a-50-peer-load-test.md')}). "
         f"Design: decision record 1326 (<a href=\"{REPO}/pull/3313\">goatcore #3313</a>). "
         f"Built, off by default: with <code>postgres_tls</code> on, the replication client offers SecP256r1MLKEM768 first, from OpenSSL 3.5, "
         f"not a validated module ({M('decision record 1325', 'docs/adr/1325-database-tls-negotiates-secp256r1mlkem768-from-openssl-3-5-starting-with-replication.md')}, <a href=\"{REPO}/pull/3310\">goatcore #3310</a>); "
         f"the receiving database ends on it from Postgres 18, and on P-256 on Postgres 16"),
        ("4 Program to data router",
         f"the mesh: a data publisher reaches the router inside its NetBird tunnel; built, the default: the router listens on its mesh address and on loopback only, and devices on a site's LAN reach the fabric through an octopod or a tactical pod (decision record 1326, <a href=\"{REPO}/pull/3328\">goatcore #3328</a>); a goatlite on a LAN adds a listener on its own LAN address for the goat programs on that box",
         "a private key whose certificate chains to the router's bundle, and a rule granting that certificate's name",
         "mutual TLS; the access rules read the certificate's name",
         f"the router is to \"refuse handshakes that don't present a chain-verifiable client cert\" "
         f"({L('enable_mtls', 'ops/ansible/roles/goat-zenoh/templates/config.json5.j2', 248, 253)})"),
        ("5 Router to router",
         "between sites, inside the mesh tunnel",
         "a mesh peer allowed to reach the router, and a certificate named <code>goat-zenoh-router</code> from goat's own authority",
         "mutual TLS, both ways",
         f"the same reason as for a program: the router is to \"refuse handshakes that don't present a chain-verifiable client cert\" "
         f"({L('enable_mtls', 'ops/ansible/roles/goat-zenoh/templates/config.json5.j2', 248, 253)}); the mesh tunnel lies underneath"),
        ("6 Federation boundary node to a partner's goatnet",
         f"one federation boundary node per partner ({L('goat_zenoh_edge_bind_address', 'ops/ansible/roles/goat-zenoh-edge/defaults/main.yml', 113)})",
         "that partner's certificate authority's key, or the private key of the one agreed name",
         "mutual TLS, that partner's root alone, exact name",
         "a partner's root on a core router could issue any name the rules allow (F-424), so it is kept on that partner's federation boundary node"),
        ("7 Machine to machine",
         "any network: the internet, a LAN, a cloud. The tunnel is the protection",
         f"the private key of an enrolled machine, which WireGuard makes on the machine and which does not leave it ({L('keypair on-device', 'docs/adr/0303-wireguard-data-plane.md', 47, 54)}), "
         f"and an access rule that lets that machine reach the port. Or a setup key to enroll a new machine: one use, one hour, minted on the "
         f"site's first host ({L('create-setup-key', 'ops/ansible/mesh-enroll-host.yml', 16, 20)}). Or control of the NetBird management service or its database",
         f"WireGuard: both ends prove their static Curve25519 keys in every handshake; every packet is encrypted and authenticated with "
         f"ChaCha20-Poly1305, and a packet is accepted only from the key that owns its mesh address; keys are renewed every 2 minutes. "
         f"Access rules by NetBird group; NetBird's default allow-all rule is switched off on every goatnet ({L('DisableDefaultPolicy', mj, 44, 49)}), "
         f"and the rules in force are generated from the deployment's own declaration ({L('warrant', 'ops/warrant/generate.py', 2, 6)})",
         f"decision record 0607, the WireGuard FIPS waiver: WireGuard \"is the right intra-mesh primitive on performance and simplicity grounds\"; it is not a validated "
         f"module, and the waiver lists Rosenpass as a compensating control ({L('0607', a0607, 36, 52)}). Rosenpass, the earlier post-quantum key exchange, "
         f"is off on every goatnet and superseded by decision record 1303 ({L('0602', 'docs/adr/0602-rosenpass-hybrid-rekey.md', 3, 6)}, {L('rosenpass_enabled', 'ops/ansible/group_vars/all.yml', 39)}). "
         f"Its replacement, NetBird's hybrid ML-KEM-1024 key, is built: the setting on every enrollment surface (<a href=\"{REPO}/pull/3156\">goatcore #3156</a>), "
         f"the management's floor (<a href=\"{REPO}/pull/3164\">#3164</a>), <code>goat admin pqc</code> and <code>goat client pqc</code> (<a href=\"{REPO}/pull/3168\">#3168</a>) "
         f"and a probe of every peer (<a href=\"{REPO}/pull/3173\">#3173</a>), and goat's NetBird fork and goat-client are on v0.85.0 (<a href=\"https://github.com/USAREUR-AF/netbird/pull/16\">netbird #16</a>, <a href=\"https://github.com/USAREUR-AF/goat-client/pull/23\">goat-client #23</a>, <a href=\"https://github.com/USAREUR-AF/goat-client/pull/25\">#25</a>). "
         f"Not built: the same states on goat-clientd, and the host agents on v0.85.0, pinned on every development-goatnet site with hosts of its own (one site whose hosts serve another goatnet's bench keeps its earlier pin) and not yet deployed there. The key is set to permissive for the development goatnet only, not yet deployed there ({M('decision record 1303', 'docs/adr/1303-the-mesh-takes-netbirds-hybrid-ml-kem-key-after-an-upgrade-and-a-50-peer-load-test.md')}). "
         f"The outer control-plane tunnel, wg-cp0, is paused; no goatnet runs it ({L('1192', 'docs/adr/1192-wg-cp0-paused-public-dns-entry-point.md', 22, 26)})"),
        ("7a Mesh relay",
         "a relay on a cloud machine; it forwards WireGuard packets it cannot open",
         f"to use the relay: a token signed with the relay's secret, issued by the management service, valid 24 hours ({L('CredentialsTTL', mj, 86, 91)}). "
         f"To read what it carries: the two machines' WireGuard keys",
         f"TLS 1.3, no client certificate; an HMAC-SHA256 token with an expiry ({L('auth.rs', 'goat-relay/src/auth.rs', 15, 26)}). Tokens bound to "
         f"one peer: built, off by default ({L('goat_relay_require_peer_bound', 'ops/ansible/roles/goat-relay/defaults/main.yml', 101, 106)})",
         f"\"relayed payloads ... stay end-to-end WireGuard-encrypted regardless\" ({L('security scope', 'goat-relay/src/auth.rs', 40, 47)})"),
        ("8 Administrator to machine",
         "administrators reach sshd through the mesh; on a bad day through the break-glass node and SSH on the site's network, designed (decision record 1326, goatcore #3313)",
         "the private key of one of the administrators' public keys",
         f"public keys from one roster, <code>PLATFORM_ADMIN_SSH_PUBKEYS</code> ({L('admin_authorized_keys', 'ops/ansible/group_vars/all.yml', 397, 408)}), "
         f"added to the login account at build ({L('authorized_key', 'ops/ansible/mgmt-host-baseline.yml', 185, 200)}); the disk-unlock door "
         f"takes the same roster. No SSH certificate authority. The small-computer image "
         f"limits sshd to FIPS-approved algorithms ({L('10-fips.conf', 'ops/rpi-base-image/05-enable-fips.sh', 223, 232)})",
         "one roster, so a machine built by the standard path can never lock out the administrator who built it (the access invariant in "
         f"{L('all.yml', 'ops/ansible/group_vars/all.yml', 397, 405)})"),
    ]
    return {r[0].split()[0]: r[1:] for r in rows}


def notes():
    z = "ops/ansible/roles/goat-zenoh/templates/config.json5.j2"
    edge = "ops/ansible/roles/goat-zenoh-edge/templates/config.json5.j2"
    acme = "ops/ansible/templates/traefik-acme/mgmt-dynamic.yml.j2"
    mc = "ops/compose/mgmt-host/docker-compose.yml"
    ory = "ops/compose/mgmt-host/docker-compose.ory.yml"
    kr = "ops/ansible/roles/ory/templates/ory/kratos.yaml.j2"
    pki = "ops/identity/sovereign-pkis.yaml"
    a0103 = "docs/adr/0103-crypto-boundary-discipline.md"
    ex = _protects()
    hop_rows = [
        ("1", [f'''<b>1</b> Browser to front door''', f'''Traefik shows its certificate; no client certificate, the person signs in''', f'''Let's Encrypt on internet sites; goat's own authority on LAN sites''', status_tag("in use")],
         [("TLS opened by", f'''Traefik on the management host; on a site reached from the internet a cloud relay forwards TCP to it and holds no key; what arrives that way reaches only the mesh enrollment names'''), ("Client certificate", f'''none by default; the person signs in through oauth2-proxy and Ory'''), ("Issuer", f'''Let's Encrypt, DNS-01, on internet sites; goat's own authority on LAN sites'''), ("Crypto", f'''Go <code>crypto/tls</code>, upstream Traefik v3.7.16; TLS 1.3 only on internet sites, AES-GCM suites listed; Go applies no TLS 1.3 suite list, so the upstream image still serves ChaCha20-Poly1305'''),
          ("Confined to", ex["1"][0]), ("An attacker would need", ex["1"][1]), ("Identity check", ex["1"][2]),
          ("Why it is built this way", ex["1"][3]), ("Configuration", [f'''{LT("tls.options.default", acme, 144, 148)}''', f'''{L("dnschallenge=true", "ops/ansible/templates/traefik-acme/docker-compose.acme.yml.j2", 86)}''', f'''{L("relay: TLS passthrough", "ops/ansible/templates/haproxy-ingress.cfg.j2", 1, 7)}'''])]),
        ("1a", [f'''<b>1a</b> Smart-card sign-in''', f'''nginx requires the card's certificate on the sign-in paths''', f'''US DoD (CAC/PIV)''', status_tag("built", "off by default")],
         [("TLS opened by", f'''nginx'''), ("Client certificate", f'''required on the sign-in paths; 403 unless verified against an enabled PKI profile'''), ("Issuer", f'''US DoD (CAC/PIV), <code>status: live</code> ({L('us-dod', pki, 56, 59)}); <code>est-id</code> and <code>nato-npki</code> are <code>status: sketch</code>, designed ({L('est-id', pki, 112, 115)}, {L('nato-npki', pki, 170, 173)})'''), ("Crypto", f'''OpenSSL in the nginx image'''),
          ("Confined to", ex["1a"][0]), ("An attacker would need", ex["1a"][1]), ("Identity check", ex["1a"][2]),
          ("Why it is built this way", ex["1a"][3]), ("Configuration", [f'''{L("ssl_verify_client", "ops/ansible/roles/icam-mtls-proxy/templates/nginx.conf.j2", 21, 30)}''', f'''{L("icam_mtls_proxy_enabled: false", "ops/ansible/roles/icam-mtls-proxy/defaults/main.yml", 10)}'''])]),
        ("1b", [f'''<b>1b</b> Public client-certificate gate''', f'''Traefik requires a client certificate''', f'''goat's own authority''', status_tag("built", "off by default")],
         [("TLS opened by", f'''Traefik on its own machines'''), ("Client certificate", f'''<code>RequireAndVerifyClientCert</code>; TLS 1.3'''), ("Issuer", f'''goat's own authority'''), ("Crypto", f'''Go <code>crypto/tls</code>'''),
          ("Confined to", ex["1b"][0]), ("An attacker would need", ex["1b"][1]), ("Identity check", ex["1b"][2]),
          ("Why it is built this way", ex["1b"][3]), ("Configuration", [f'''{L("clientAuthType", "ops/ansible/roles/goat-public-mtls-crutch/templates/traefik-dynamic.yml.j2", 14, 22)}''', f'''{L("crutch_tier_enabled: false", "ops/ansible/roles/goat-public-mtls-crutch/defaults/main.yml", 13)}'''])]),
        ("2", [f'''<b>2</b> Front door to web services''', f'''same machine; each service checks the person's session''', f'''none''', status_tag("in use") + "<br>" + status_tag("designed", "next step: one network per service")],
         [("TLS opened by", f'''none needed inside the machine; sign-in, the identity console and the admit door: mutual TLS from the front door, built, off by default'''), ("Client certificate", f'''none; for those three, the front door's SPIFFE certificate'''), ("Issuer", f'''none'''), ("Crypto", f'''none'''),
          ("Confined to", ex["2"][0]), ("An attacker would need", ex["2"][1]), ("Identity check", ex["2"][2]),
          ("Why it is built this way", ex["2"][3]), ("Configuration", f'''Traefik's dynamic configuration''')]),
        ("3", [f'''<b>3</b> Web services to database''', f'''same machine; next step a database user per service''', f'''none''', status_tag("in use") + "<br>" + status_tag("designed", "next step, in review: Unix socket, a login per service (goatcore #3297)")],
         [("TLS opened by", f'''none'''), ("Client certificate", f'''none; designed: each service its own database user and password'''), ("Issuer", f'''none'''), ("Crypto", f'''none needed on one machine'''),
          ("Confined to", ex["3"][0]), ("An attacker would need", ex["3"][1]), ("Identity check", ex["3"][2]),
          ("Why it is built this way", ex["3"][3]), ("Configuration", f'''the sign-in services' database settings''')]),
        ("9", [f'''<b>9</b> Database to database, between machines''', f'''design: decision record 1326''', f'''none''', status_tag("in use", "between sites inside the NetBird tunnel") + "<br>" + status_tag("designed", "decision record 1326")],
         [("TLS opened by", f'''design: decision record 1326'''), ("Client certificate", f'''design: decision record 1326'''), ("Issuer", f'''none'''), ("Crypto", f'''between sites, the NetBird tunnel'''),
          ("Confined to", ex["9"][0]), ("An attacker would need", ex["9"][1]), ("Identity check", ex["9"][2]),
          ("Why it is built this way", ex["9"][3]), ("Configuration", f'''the replication roles' connection settings''')]),
        ("4", [f'''<b>4</b> Program to data router''', f'''mutual TLS, required''', f'''goat's own authority; on goatlite SPIRE as well''', status_tag("in use")],
         [("TLS opened by", f'''zenohd, TLS; QUIC off'''), ("Client certificate", f'''required: <code>enable_mtls: true</code>, chain to <code>ca-root-cert.pem</code>'''), ("Issuer", f'''goat's own authority; on the lite preset (goatlite) SPIRE as well, appended to the same bundle. The role's default bundle, which every other site gets unless its own settings add SPIRE, holds goat's own authority alone'''), ("Crypto", f'''rustls on aws-lc-rs; on the FIPS image, aws-lc-fips-sys (AWS-LC 3 Cryptographic Module)'''),
          ("Confined to", ex["4"][0]), ("An attacker would need", ex["4"][1]), ("Identity check", ex["4"][2]),
          ("Why it is built this way", ex["4"][3]), ("Configuration", [f'''{L("listen_certificate … enable_mtls", z, 223, 254)}''', f'''{L("goat_zenoh_extra_ca_paths: []", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 11, 15)}''', f'''{L("goatlite: the SPIRE root", "ops/scripts/goatlite-render.py", 1047, 1058)}''', f'''{L("goat_zenoh_quic_enabled: false", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 209)}'''])]),
        ("5", [f'''<b>5</b> Router to router, between sites''', f'''mutual TLS: each router checks the other''', f'''goat's own authority''', status_tag("in use", "two or more sites")],
         [("TLS opened by", f'''the listening router; the dialing router presents <code>connect_certificate</code>'''), ("Client certificate", f'''required where a goatnet has two or more sites: rendered only when <code>goat_zenoh_connect_endpoints</code> is set (empty by default), and join-node refuses a joining site that sets none (GB-602) or a dialed site that sets none (GB-508); subject <code>router-peer</code> matches CN <code>goat-zenoh-router</code>'''), ("Issuer", f'''goat's own authority'''), ("Crypto", f'''rustls on aws-lc-rs; on the FIPS image, aws-lc-fips-sys (AWS-LC 3 Cryptographic Module)'''),
          ("Confined to", ex["5"][0]), ("An attacker would need", ex["5"][1]), ("Identity check", ex["5"][2]),
          ("Why it is built this way", ex["5"][3]), ("Configuration", [f'''{L("connect_certificate", z, 231, 240)}''', f'''{L("router-peer", z, 1715, 1718)}''', f'''{L("goat_zenoh_connect_endpoints: []", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 190, 196)}''', f'''{L("GB-602", "ops/scripts/join-readiness.py", 278)}'''])]),
        ("6", [f'''<b>6</b> Federation boundary node to a partner's goatnet''', f'''mutual TLS: that partner's root alone, one exact name''', f'''each side's own authority''', status_tag("built", "set up by <code>goatbuilder federate</code>")],
         [("TLS opened by", f'''the federation boundary node's zenohd router, one per partner, deployed by <code>goatbuilder federate</code>'''), ("Client certificate", f'''required; the partner's authority is the only root on the listener; exact CN; <code>close_link_on_expiration: true</code>'''), ("Issuer", f'''each side's own authority; 90-day leaves, <code>serverAuth,clientAuth</code>'''), ("Crypto", f'''rustls on aws-lc-rs; on the FIPS image, aws-lc-fips-sys (AWS-LC 3 Cryptographic Module)'''),
          ("Confined to", ex["6"][0]), ("An attacker would need", ex["6"][1]), ("Identity check", ex["6"][2]),
          ("Why it is built this way", ex["6"][3]), ("Configuration", [f'''{L("root_ca_certificate … close_link_on_expiration", edge, 81, 96)}''', f'''{L("partner-peer", edge, 340, 342)}''', f'''{L("DAYS=90", "ops/federation/standup/mint-peering-leaves.sh", 113)}'''])]),
        ("7", [f'''<b>7</b> Machine to machine''', f'''not TLS: both ends prove their WireGuard keys''', f'''each machine makes its own key pair''', status_tag("in use")],
         [("TLS opened by", f'''not TLS: WireGuard, set up by NetBird'''), ("Client certificate", f'''none; both ends prove their WireGuard keys'''), ("Issuer", f'''each machine makes its own key pair'''), ("Crypto", f'''ChaCha20-Poly1305, Curve25519, BLAKE2s'''),
          ("Confined to", ex["7"][0]), ("An attacker would need", ex["7"][1]), ("Identity check", ex["7"][2]),
          ("Why it is built this way", ex["7"][3]), ("Configuration", [f'''{L("intra-mesh data plane: intentional non-FIPS", "docs/adr/0103-crypto-boundary-discipline.md", 62)}'''])]),
        ("7a", [f'''<b>7a</b> Mesh relay''', f'''the relay's own TLS, no client certificate; a token''', f'''self-signed by default; Let's Encrypt when set''', status_tag("in use")],
         [("TLS opened by", f'''goat-relay, its own TLS'''), ("Client certificate", f'''none: <code>with_no_client_auth()</code>; admission by HMAC token'''), ("Issuer", f'''self-signed by default; Let's Encrypt when set'''), ("Crypto", f'''rustls on ring'''),
          ("Confined to", ex["7a"][0]), ("An attacker would need", ex["7a"][1]), ("Identity check", ex["7a"][2]),
          ("Why it is built this way", ex["7a"][3]), ("Configuration", [f'''{L("with_no_client_auth", "goat-relay/src/main.rs", 756, 759)}''', f'''{L("rustls, ring", "goat-relay/Cargo.toml", 22, 23)}'''])]),
        ("8", [f'''<b>8</b> Administrator to machine''', f'''not TLS: SSH public keys''', f'''none: a listed public key''', status_tag("in use")],
         [("TLS opened by", f'''not TLS: sshd'''), ("Client certificate", f'''none; listed public keys, no SSH certificate authority'''), ("Issuer", f'''none'''), ("Crypto", f'''OpenSSH'''),
          ("Confined to", ex["8"][0]), ("An attacker would need", ex["8"][1]), ("Identity check", ex["8"][2]),
          ("Why it is built this way", ex["8"][3]), ("Configuration", [f'''{L("admin_authorized_keys", "ops/ansible/group_vars/all.yml", 406)}'''])]),
    ]
    pq = {k: esc(v) for k, v in PQ_AT_COMMIT.items()}
    for key, _cells, details in hop_rows:      # each hop's post-quantum key exchange, the line the security page gives it
        if key in pq:
            details.insert(4, ("Post-quantum key exchange", pq[key]))
    fips_rows = [
        ("1", [f'''Data router, FIPS image <code>zenoh-pqc-fips</code>''', f'''rustls <code>fips</code> → aws-lc-rs <code>fips</code> → aws-lc-fips-sys 0.13.11, which is the AWS-LC 3 Cryptographic Module''', f'''yes: CMVP 5298 (dynamic), 5314 (static)'''], [("Validated module", f'''yes: CMVP 5298 (dynamic), 5314 (static), with ML-KEM in the boundary. It is the fleet pin, written into every goatnet in the pin table that declares no deviation (fleet table and goatlite sidecar); the standup preflight refuses that image without <code>goat_zenoh_fips_variant: true</code>. A site outside the pin table gets the role's own default image, the non-FIPS <code>zenoh-pqc</code>. The deploy fails unless the router logs that the module is active. X25519MLKEM768 is offered first under SP 800-56C rev2; a classical client falls back to P-256'''), ("Shown in", [f'''{L("Dockerfile.fips", "ops/zenoh/pqc-image/Dockerfile.fips", 1, 9)}''', f'''{L("fleet pin", "ops/pins/fleet-pins.yaml", 109, 118)}''', f'''{L("generate-pins.py: every goatnet in the table", "ops/pins/generate-pins.py", 4, 9)}''', f'''{L("zenoh_router_image: zenoh-pqc", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 48)}''', f'''{L("preflight: image and flag together", "ops/scripts/standup-config-preflight.py", 1215, 1229)}''', f'''{L("FIPS boot marker", "ops/ansible/roles/goat-zenoh/tasks/main.yml", 1150, 1160)}''', f'''{L("negotiation", "docs/design/zenoh-pqc-tls.md", 207, 214)}'''])]),
        ("2", [f'''Programs and tools on the data fabric''', f'''aws-lc-rs without FIPS, or ring''', f'''no'''], [("Validated module", f'''no: the validated end of a session is the router's end only. goat's own Go services: built, not yet deployed, on Go's validated module (NIST CMVP certificate 5247) under <code>fips140=only</code>, each refusing to start unless the module is in FIPS mode and each with a check of its own connections: goat-pod-api, the pod runtime ({M("its check", "ops/goat-pod-api/tests/probe.sh")}); onboard-runner, the onboarding runner ({M("its check", "ops/onboard-runner/tests/probe.sh")}); goat-zenoh-portal, the vendor portal, for its server and its storage migration command ({M("its module setting", "ops/goat-zenoh-portal/cmd/portal/fips.go")}, {M("its check", "ops/goat-zenoh-portal/tests/fips-probe.sh")}); and mgmt-host-bootstrap, the tool that creates mesh accounts and setup keys on the management host ({M("its module setting", "ops/mgmt-host-bootstrap/fips.go")}, {M("its check", "ops/mgmt-host-bootstrap/tests/probe.sh")}); and ntp-health-agent, the agent on each host that reports the clock's state and signs each verdict with Ed25519 ({M("its module setting", "ops/time-hygiene/cmd/ntp-health-agent/fips.go")}, {M("its check", "ops/time-hygiene/tests/probe.sh")}); and snitch, the mesh health collector and the probe each peer runs ({M("its module setting", "ops/snitch/cmd/snitch/fips.go")}, {M("its check", "ops/snitch/tests/probe.sh")}). A goatnet moves when its pin names an image built this way; a host moves to the agent when its role next installs a build, and a peer to the probe when it next downloads it'''), ("Shown in", [f'''{L("decision record 1086: post-quantum adoption, one endpoint at a time", "docs/adr/1086-pqc-adoption-pattern.md", 40, 42)}'''])]),
        ("3", [f'''Front door, Traefik''', f'''Go <code>crypto/tls</code>, upstream image''', f'''no; an image on Go's validated module is built, not yet deployed'''], [("Validated module", f'''no; the running upstream image sets no Go FIPS mode. The option sets serve TLS 1.3 only and list only AES-GCM suites, but Go does not apply a TLS 1.3 suite list, so the upstream image still serves ChaCha20-Poly1305, which is not FIPS-approved; the validated build refuses it. The relay health host's public Traefik, which serves its dashboard, the health reports sent to it and its notifications, does the same: TLS 1.3 only, with the same two AES-GCM suites listed ({LR("minVersion and cipherSuites", "ops/ansible/roles/relay-health/templates/relay-health-traefik-dynamic.yml.j2", 129, 134)}); on the upstream image it too still serves ChaCha20-Poly1305 under TLS 1.3. Built, not yet deployed: Traefik v3.7.16 on Go's validated module, NIST CMVP certificate 5247, run with <code>fips140=only</code> ({M("the image build", "ops/traefik-fips/Dockerfile")}), with a check that the module is in use, that an approved handshake is accepted and that ChaCha20 and X25519 alone are refused ({M("its check", "ops/traefik-fips/tests/probe.sh")}); <code>traefik_image</code> still names the upstream image'''), ("Shown in", [f'''{LT("minVersion and cipherSuites", "ops/ansible/roles/traefik/templates/dynamic.yml.j2", 20, 23)}'''])]),
        ("4", [f'''Ory, SPIRE, oauth2-proxy, NetBird''', f'''Go; Ory and SPIRE on Go's validated module''', f'''Ory and SPIRE: yes, the images the fleet pins select; oauth2-proxy, NetBird management and NetBird relay: built, not yet deployed'''], [("Validated module", f'''In use, the images the fleet pins select: Ory Kratos and Hydra images on Go's validated module, NIST CMVP certificate 5247, with a check that the module is in use ({M("the Ory image build", "ops/ory-fips/Dockerfile")}, {M("its check", "ops/ory-fips/tests/probe.sh")}). In use, the images the fleet pins select: SPIRE v1.11.2 server and agent images on the same module, the agent under <code>fips140=only</code> and the server under <code>fips140=on</code>, with the server's agent port and federation bundle endpoint accepting, and the agent offering, only the key exchanges SecP256r1MLKEM768, P-256 and P-384 ({M("the patch", "ops/spire-fips/tls-groups.patch")}), and with a check that reads the module from each running process, refuses P-521 and SecP384r1MLKEM1024 alone at both server ports, and requires the agent to offer exactly those three ({M("the SPIRE image build", "ops/spire-fips/Dockerfile")}, {M("its check", "ops/spire-fips/tests/probe.sh")}). Built, not yet deployed: an oauth2-proxy v7.6.0 image on the same module under <code>fips140=only</code>, patched to encrypt its cookies with AES-GCM in place of AES-CFB and to compute go-redis's script identifier (a SHA-1) outside enforcement, with a check of its TLS and of sign-in end to end ({M("the oauth2-proxy image build", "ops/oauth2-proxy-fips/Dockerfile")}, {M("its check", "ops/oauth2-proxy-fips/tests/probe.sh")}); a cookie written before the change no longer decodes, so deploying it signs everyone out once. Built, not yet deployed: a NetBird management v0.85.0 image on the same module under <code>fips140=on</code>, with a check of its TLS and an end-to-end test ({M("the NetBird management build", "ops/netbird/Dockerfile")}, {M("its check", "ops/netbird/tests/fips-probe.sh")}); under <code>fips140=only</code> it stops at start (a library hashes the machine ID with MD5), and under <code>fips140=on</code> stored fields sealed with AES-GCM under a nonce it draws itself and messages to peers sealed with NaCl box stay outside approved mode. Built, not yet deployed: admit-audit, the read-only sidecar that reports NetBird peer admits from the management database, on the same module under <code>fips140=only</code>; it refuses to start unless the module is in FIPS mode, signs in to PostgreSQL with SCRAM-SHA-256, and a check runs the program itself ({M("its module setting", "ops/admit-audit/fips.go")}, {M("its check", "ops/admit-audit/tests/probe.sh")}). Built, not yet deployed: a NetBird relay v0.85.0 image on the same module under <code>fips140=on</code>, whose TCP and QUIC listeners accept only the key exchanges SecP256r1MLKEM768, P-256 and P-384, with a check that the module is in use, that an approved handshake is accepted and that ChaCha20-Poly1305 and X25519 alone are refused ({M("the NetBird relay build", "ops/netbird-relay-fips/Dockerfile")}, {M("its check", "ops/netbird-relay-fips/tests/probe.sh")}); under <code>fips140=only</code> no peer connects over WebSocket, because the WebSocket handshake answer carries the SHA-1 hash RFC 6455 requires, and peers keep the relay's shared-secret HMAC-SHA256 token; the relay hosts run the upstream image. Designed, being built for the NetBird signal server, {ADR1302}'''), ("Shown in", [f'''{L("decision record 0411: Ory for sign-in", "docs/adr/0411-ory-idp-mvp.md", 135, 137)}'''])]),
        ("5", [f'''Mesh tunnels''', f'''WireGuard: ChaCha20-Poly1305, Curve25519, BLAKE2s''', f'''no: the algorithms are not FIPS-approved; a written waiver'''], [("Validated module", f'''no: the algorithms are not FIPS-approved, so no library change validates it. A written waiver accepts non-validated encryption inside the mesh, resting on these conditions: data crossing to another organization passes validated cryptography at the boundary node, each pair of machines has its own keys, and a hybrid post-quantum rekey is named as protection inside the mesh. The waiver is re-affirmed periodically and ends when WireGuard's algorithms are validated'''), ("Shown in", [f'''{L("decision record 0607: the WireGuard FIPS waiver", "docs/adr/0607-wireguard-fips-waiver.md", 30, 50)}'''])]),
        ("6", [f'''Mesh relay''', f'''rustls on ring''', f'''no'''], [("Shown in", [f'''{L("Cargo.toml", "goat-relay/Cargo.toml", 22, 23)}'''])]),
        ("7", [f'''Small-computer image''', f'''OpenSSL FIPS Provider 3.1.2, built from source and held to its checksum''', f'''no: certified module, enforced and recorded, on a platform the certificate does not list'''], [("Validated module", f'''no. The image loads only the <code>fips</code> and <code>base</code> providers, with <code>default_properties = fips=yes</code>, so MD5 and other non-approved algorithms are refused; it records the module, version and CMVP certificate 4985 in <code>/etc/goat/fips-module</code>; <code>goat-fips-check</code> proves all of this when the image's FIPS step runs it, and again after the reboot that follows. CMVP 4985 lists 64-bit Intel/AMD and Apple M1 platforms; the Pi's 64-bit Arm is not one of them, so the certificate does not cover the module on a Pi. Outside the module: kernel encryption (LUKS), dropbear, OpenSSH's own ed25519 code, and programs that carry their own cryptography. sshd is limited to approved algorithms'''), ("Shown in", [f'''{M("the image step that enforces and records the module", "ops/rpi-base-image/05-enable-fips.sh")}''', f'''{M("validated-encryption-every-hop.md, row 12", "docs/design/validated-encryption-every-hop.md")}'''])]),
        ("8", [f'''Partner IPsec edge''', f'''strongSwan <code>openssl</code> plugin on Ubuntu Pro <code>fips-updates</code>''', f'''no: <code>fips-updates</code> is not the certified build'''], [("Validated module", f'''no: <code>fips-updates</code> adds security fixes on top of the certified packages, so what runs is not the certified build; no certificate number is recorded. Designed, in {M("decision record 1304, proposed", "docs/adr/1304-the-partner-ipsec-edge-runs-strongswan-on-the-openssl-fips-provider-3-1-2-and-fips-updates-is-not-validated.md")}: strongSwan's key exchange and authentication on the OpenSSL FIPS Provider 3.1.2 (CMVP 4985), built from source and enforced; the per-packet encryption in the Linux kernel stays not validated until a certified kernel ships for the release the edge runs'''), ("Shown in", [f'''{L("peering_edge_cmvp_certificate", "ops/ansible/roles/goat-peering-edge/defaults/main.yml", 246, 254)}''', f'''{L("aesni, aes disabled", "ops/ansible/roles/goat-peering-edge/defaults/main.yml", 236, 240)}'''])]),
        ("9", [f'''Grant encryption, encrypting data streams for the machines granted them (<a href="../../hybrid-encryption/#goat">how it works</a>)''', f'''RustCrypto''', f'''no; validated builds are built, not yet deployed'''], [("Validated module", f'''no. Built, not yet deployed: the Rust core's <code>fips</code> feature runs envelope suite v1 entirely in the AWS-LC 3 Cryptographic Module (NIST CMVP certificates 5298 and 5314) through <code>aws-lc-rs</code> / <code>aws-lc-fips-sys</code>, and the Go reference runs suite v1 in the Go Cryptographic Module (NIST CMVP certificate 5247) under <code>fips140=only</code>, with a check that the module is enabled and enforced ({M("its check", "ops/grant-crypto/envelope/fips140_test.go")}); no goatnet runs either build yet. Suite v2 is not validated: X25519 is not an approved method, and expanding a reader\'s key seed runs outside the module'''), ("Shown in", [f'''{L("grant-crypto-sdk.md", "docs/design/grant-crypto-sdk.md", 67)}'''])]),
        ("10", [f'''Simple boundary node''', f'''strongSwan and the boundary monitors on the OpenSSL FIPS Provider 3.1.2''', f'''built, not yet deployed'''], [("Validated module", f'''built, not yet deployed. Every TLS endpoint the boundary host serves, and strongSwan, run on its OpenSSL FIPS provider (OpenSSL FIPS Provider 3.1.2, CMVP 4985), with a probe in CI. Two switches turn it on per host; both are off until deployment. Not on a validated module: the ESP data path (the kernel's encryption, until a certified kernel is offered for the release), WireGuard, and the Zenoh client in the fabric input mode. CMVP 4985 lists x86-64 and Apple M1, so an arm64 host runs the module on a platform the certificate does not list. Decision record 1263: real data across an organizational boundary needs IPsec on a validated module'''), ("Shown in", [f'''{M("the role's two switches, off by default", "ops/ansible/roles/simple-bn/defaults/main.yml")}''', f'''{M("the probe", "ops/simple-bn/fips-probe/probe.sh")}''', f'''{M("validated-encryption-every-hop.md, row 2", "docs/design/validated-encryption-every-hop.md")}'''])]),
        ("11", [f'''Front door to web services''', f'''none needed inside one machine; mutual TLS to sign-in, built, off by default''', f'''same machine: needs no encryption of its own; kernel isolation designed'''], [("Validated module", f'''the hop needs no encryption of its own: it is in the same-machine category, kernel-isolated with the caller's identity checked ({ADR1323}). Designed: each web service on a network only it and the front door join, publishing no port. The services that act on identity keep mutual TLS from the front door, on a validated module; {ADR1302}. Built, off by default: the console sign-in proxy (oauth2-proxy, FIPS image) holds mutual TLS to the service it fronts when <code>oauth2_proxy_surface_upstream_mtls</code> is on: TLS 1.3, its own SPIFFE certificate, and only an upstream whose certificate chains to the SPIRE bundle and names the one expected SPIFFE ID ({M("the patch", "ops/oauth2-proxy-fips/upstream-mtls.patch")}, {M("the switch", "ops/ansible/roles/oauth2-proxy-surface/defaults/main.yml")}). For the admit door, the goatnet switch <code>door_admit_mtls</code> turns on both ends together: door-admit serves mutual TLS on port 8443, admitting only the sign-in proxy's SPIFFE ID, and the proxy dials it; it is off by default ({M("the door-admit role", "ops/ansible/roles/door-admit/defaults/main.yml")}, {M("external-service.yml", "ops/ansible/external-service.yml")}). Built, off by default, behind the front door's switch <code>traefik_backend_mtls</code> and one switch per backend: Traefik presents its own SPIFFE certificate and accepts only the backend's, through one transport per backend from one map ({M("the map", "ops/ansible/templates/traefik-acme/mgmt-dynamic.yml.j2")}); for the account console's onboarding route (<code>id_admin_console_frontdoor_tls_enabled</code>, {M("its check", "ops/ansible/roles/traefik/tests/backend-mtls-probe.sh")}) and for the relay metrics ingest (<code>relay_metrics_ingest_frontdoor_tls_enabled</code>; its listener serves TLS 1.3 with AES-GCM; {M("its check", "ops/ansible/roles/relay-health/tests/ingest-frontdoor-probe.sh")}). Built, off by default: the sign-in services' validated images, Kratos and Hydra, require a client certificate carrying a listed SPIFFE ID on every TLS listener when two settings are set ({M("the check in the image", "ops/ory-fips/client_auth.go")}). door-admit's mutual-TLS listener accepts the key exchanges SecP256r1MLKEM768, P-256 and P-384, and neither X25519MLKEM768 nor X25519 ({M("its groups", "ops/door-admit/mtls.go")}). The account console's mutual-TLS listeners, for the onboarding route and for the front door, accept the same three and neither X25519MLKEM768 nor X25519, and the onboarding runner offers SecP256r1MLKEM768 first ({M("the console's groups", "ops/goat-id-console/internal/spiffemtls/spiffemtls.go")}, {M("the runner's", "ops/onboard-runner/mtls.go")}). Built in the image, and no role turns it on yet: the console sign-in proxy's validated image can require a client certificate carrying a listed SPIFFE ID on its HTTPS listener, serving TLS 1.3 with the key exchanges SecP256r1MLKEM768, P-256 and P-384, so the hop from the front door into each sign-in proxy can be mutual TLS ({M("the patch", "ops/oauth2-proxy-fips/listener-mtls.patch")})'''), ("Shown in", f'''Traefik's dynamic configuration''')]),
        ("12", [f'''Web services to database (PostgreSQL)''', f'''designed: the Unix socket, a database user per service''', f'''same machine: needs no encryption of its own; the Unix socket designed'''], [("Validated module", f'''the hop needs no encryption of its own on one machine: it is in the same-machine category ({ADR1323}), each service reaching the database through its Unix socket as its own database user. Built, off by default: four clients connect to <code>postgres-a</code> with <code>sslmode=verify-full</code>, present their SPIFFE certificate and verify the database against the SPIRE trust bundle, each behind its own switch: the account console (goat-id-console), <code>id_admin_console_db_tls</code> ({M("the switch", "ops/ansible/roles/id-admin-console-store/defaults/main.yml")}, {M("its render test", "ops/ansible/roles/id-admin-console-store/tests/render-test.yml")}); the data-router portal (goat-zenoh-portal), <code>portal_db_tls</code> (<a href="{REPO}/pull/3008">goatcore #3008</a>); admit-audit, <code>admit_audit_db_tls</code> (<a href="{REPO}/pull/3011">#3011</a>); and the database metrics exporter (postgres-exporter), <code>postgres_exporter_db_tls</code> (<a href="{REPO}/pull/3013">#3013</a>, {M("its test", "tests/test_monitoring_db_tls.py")}). Built, off by default: SPIRE's server reaches its datastore over <code>postgres-a</code>'s Unix socket and signs in by its operating-system user (peer authentication), so no network hop is involved, behind <code>spire_datastore_socket</code> ({M("the role's task", "ops/ansible/roles/spire/tasks/datastore-socket.yml")}, <a href="{REPO}/pull/3036">goatcore #3036</a>, <a href="{REPO}/pull/3321">#3321</a>); <code>postgres-a</code>'s own TLS is built and off by default: its SPIFFE server certificate, written by a helper when the host's <code>postgres_tls</code> is on or required ({M("the spire role's entry", "ops/ansible/roles/spire/tasks/postgres-entry.yml")})'''), ("Shown in", f'''the sign-in services' database settings''')]),
    ]
    cert_rows = [
        ("authority", [f'''goat's own authority''', f'''ECDSA P-256, 10 years, path length 0: it signs leaves directly''', f'''<code>&lt;site&gt; goatlite CA</code>''', f'''<code>ca-init</code>; the key is an age-encrypted file, or on a YubiKey PIV slot'''],
         [("Shown in", [f'''{L("ca-init", "ops/scripts/mint-site-certs.sh", 231, 234)}''', f'''{L("MaxPathLen: 0", "ops/enrollment/x509ca/root.go", 84, 90)}''']),
          ("On the portal host", f'''Where the portal mints vendor certificates, the encrypted key and its age identity are on the portal host ({L("portal_ca_key_src", "ops/ansible/roles/goat-zenoh-portal/defaults/main.yml", 241, 245)})'''),
          ("A joining site", f'''A joining site's machines are given the founder site's root ({L("join_founder_site", "crates/goatbuilder/src/joinnode.rs", 3315)})'''),
          ("Validated module", f'''Built, not yet deployed. The issuing code signs the root, intermediates and leaves inside Go's validated module (NIST CMVP certificate 5247) under <code>fips140=only</code>, checked on every change ({M("the check", ".github/workflows/enrollment.yml")}); each certificate's key identifier is now the leftmost 160 bits of a SHA-256 hash (RFC 7093), since the module refuses SHA-1, and certificates issued before still chain ({M("the identifier", "ops/enrollment/x509ca/skid.go")}). All eight enrollment programs, <code>ca-init</code> and <code>cert-sign</code> among them, are built with the module and check its mode before they read a flag ({M("the start check", "ops/enrollment/internal/fipsmode/fipsmode.go")}, {M("the probe", "ops/enrollment/tests/probe.sh")}). The bundle reader runs in the module's strict mode; the others run in its approved mode, because the encrypted key and bundles at rest use age, whose X25519 the module does not approve, and the mesh tools use Curve25519; the signing of certificates itself runs only in the module, {ADR1302}''')]),
        ("router", [f'''Data router''', f'''ECDSA P-256, 1 year; <code>serverAuth,clientAuth</code>''', f'''CN <code>goat-zenoh-router</code>; DNS names, the mesh address, the loopback address''', f'''<code>cert-sign</code> from the manifest'''],
         [("Shown in", [f'''{L("--validity 1 year", "ops/enrollment/cmd/cert-sign/main.go", 68)}''', f'''{L("router leaf", "ops/enrollment/manifests/TEMPLATE-certs.yaml", 61, 68)}'''])]),
        ("program", [f'''A program''', f'''Ed25519, 1 year; <code>clientAuth</code>''', f'''CN such as <code>fabric-health-trial-peer</code>''', f'''<code>cert-sign</code>; a vendor's leaf is minted by the portal'''],
         [("Shown in", [f'''{L("--key-type auto", "ops/enrollment/cmd/cert-sign/main.go", 73)}''', f'''{L("fabric-health", "ops/enrollment/manifests/TEMPLATE-certs.yaml", 87, 90)}''']),
          ("URI SAN", f'''a URI SAN <code>urn:goat:&lt;site&gt;:infra:…</code> is minted and not read by the rules''')]),
        ("spire", [f'''SPIRE authority and identities''', f'''authority rotated within 90 days; identities 1 hour; agents 15 days''', f'''<code>spiffe://&lt;site&gt;.&lt;zone&gt;/…</code>''', f'''the site's SPIRE server, join-token attestation'''],
         [("Shown in", [f'''{L("spire_default_svid_ttl", "ops/ansible/roles/spire/defaults/main.yml", 39, 42)}''', f'''{L('NodeAttestor "join_token"', "ops/ansible/roles/spire/templates/server.conf.j2", 59)}''']),
          ("On goatlite", f'''on the lite preset (goatlite) its authority is appended to the router's bundle and refreshed every 15 minutes ({L("goatlite: spire.yml", "ops/scripts/goatlite-render.py", 1047, 1058)}, {L("extra trust roots", "ops/ansible/roles/goat-zenoh/tasks/main.yml", 495, 514)}, {L("spire_trust_sync_interval", "ops/ansible/roles/spire/defaults/main.yml", 52)})'''),
          ("A joining site", f'''join-node refuses a joining site that leaves this out (GB-465, {L("site_spire_undeclared", "crates/goatbuilder/src/joinnode.rs", 940, 944)})''')]),
        ("peering", [f'''Peering leaf''', f'''90 days; <code>serverAuth,clientAuth</code>''', f'''the CN agreed with the partner''', f'''each side's own authority; replaced by <code>goatbuilder federate rotate … leaves</code>'''], []),
        ("front-door", [f'''Front door, internet sites''', f'''Let's Encrypt lifetime''', f'''the site's public name''', f'''Let's Encrypt, DNS-01; never used to grant access (decision record 1140, on which authority issues TLS certificates)'''], []),
    ]
    return f"""<section id="mtls"><h2>Mutual TLS, hop by hop</h2>
<p>Read from goatcore at commit <a href="{REPO}/commit/{COMMIT}"><code>{COMMIT[:8]}</code></a> of 7 December 2026. A client certificate is required on every link to the data router (zenohd), and on the router-to-router link where a goatnet has two or more sites. A partner link requires one at its federation boundary node. No other hop checks a client certificate by default. Where the role's default and what the one-box lite preset (goatlite) sets differ, both are given; goatlite is a first goatnet on one box, never a production one ({L('decision record 1213, goatlite as the lite preset', 'docs/adr/1213-goatlite-preset-one-box-one-file.md', 5)}).</p>
<p>Being built: every connection that leaves its machine encrypted, and both ends authenticated, on a FIPS 140-3 validated module. Validated builds of sign-in (Ory) and of SPIRE are the images the fleet pins select; validated builds of grant encryption, of the front door, Traefik, of the console sign-in proxy, oauth2-proxy, of NetBird management and of the boundary host are built, not yet deployed. WireGuard stays as the mesh and is not counted as validated encryption. The decision is goatcore's {M("decision to encrypt and authenticate every hop on a validated module", EVERY_HOP_ADR)}, and the build, one component at a time with a runtime check for each, is in {M("its design", EVERY_HOP_DESIGN)}. Until a component's check passes, the tables below give what is in use today.</p>
<p>Designed: a hop between two services on the same machine is its own category, kernel-isolated with the caller's identity checked ({ADR1323}). The front door reaches each web service over a network only the two join, and keeps mutual TLS to the services that take a person's identity from it (built, off by default); each service reaches the database through its Unix socket as its own database user with its own password, and only PostgreSQL's own operating-system user signs in without one (goatcore <a href="{REPO}/pull/3297">#3297</a>, in review). The traffic of these hops never leaves the machine.</p>
<p>Post-quantum key exchange: every mutual-TLS hop that claims FIPS negotiates SecP256r1MLKEM768 inside its validated module; ML-KEM-1024 where CNSA 2.0 applies; X25519MLKEM768 only where no FIPS claim is made ({M("decision record 1305, accepted 8 Dec 2026", PQ_ADR)}). It is built for the data fabric, where the routers accept SecP256r1MLKEM768 and goat's clients offer it first, the Ory sign-in images built on Go's validated module accept and prefer it, and so does the SPIRE server on the same module, whose agent ends on it with that server; those Ory and SPIRE images are the ones the fleet pins select. Built, off by default: the data routers keeping it as their only group. Built, off by default: database replication's client offers it first, from OpenSSL 3.5, not a validated module ({M("decision record 1325", "docs/adr/1325-database-tls-negotiates-secp256r1mlkem768-from-openssl-3-5-starting-with-replication.md")}, <a href="{REPO}/pull/3310">goatcore #3310</a>). Designed: every other hop that leaves a machine, and turning that on. Each hop's key exchange today, and as designed, is in its record below. goat's own authority and SPIRE sign with ECDSA P-256, and a program's client certificate, issued by goat's authority, holds an Ed25519 key; browsers do not accept ML-DSA certificates yet.</p>
<p>Each hop opens to its whole record: where TLS is opened, the client certificate, its issuer and the crypto; then the network its traffic is confined to, what an attacker would already need to see or change it, the check that identifies the other end, the reason on record, and the configuration that sets it. The principle the security page gives each hop rests on this record.</p>
{glance(["Hop", "Who checks whom", "Authority", "Status"], hop_rows, "hop")}<h3>The certificates</h3>
{glance(["Certificate", "Key and lifetime", "Names", "Issued by"], cert_rows, "cert")}<h3>What the data router's rules read</h3>
<p>zenohd 1.9.0 matches a subject by <code>cert_common_names</code>, <code>link_protocols</code>, <code>interfaces</code>, <code>usernames</code> or <code>zids</code>; it has no matcher for a URI SAN ({L("MATCHER-SYNTAX", z, 614, 623)}). The default permission is deny. On the lite preset (goatlite) (<code>zenoh_identity_model: per-uuid-slot-pool</code>, {L("goatlite-render.py", "ops/scripts/goatlite-render.py", 778, 787)}), read and write go to named certificates only: each slot's subject names its current certificate, and the fabric-wide readers are listed by name in <code>zenoh_universal_read_cns</code>. A certificate that chains to the bundle and has no grant of its own reads nothing, and an earlier certificate of a reassigned slot is refused ({L("trial-peer-read, slot pool", z, 1606, 1634)}; test {L("rr3p-check.py", "ops/ansible/roles/goat-zenoh/tests/rr3p-check.py", 1, 15)}). Writes are granted to one certificate name at a time.</p>
<p>The rules cannot see who issued a certificate, so any root in a router's bundle can issue any name the rules allow ({L("F-424", "ops/ci/check-per-partner-trust-isolation.sh", 4, 8)}). A partner's root is therefore kept off the core routers and goes on the federation boundary node for that partner, and a check in CI fails when an edge trust file holds more than one partner's authority ({L("check-per-partner-trust-isolation.sh", "ops/ci/check-per-partner-trust-isolation.sh", 1, 14)}).</p>
<h3>Where no client certificate is checked</h3>
<ul>
<li>The front door, Traefik, by default: the browser checks the server's certificate and the person signs in. Sign-in with a US DoD smart card (CAC) and the public client-certificate gate are built and off by default; other national and alliance PKIs are designed.</li>
<li>The front door to the web services, and the web services to PostgreSQL: in use, on one machine; next step, the same-machine category, kernel-isolated with the caller's identity checked ({ADR1323}), designed; mutual TLS from the front door to the services that take identity from it, built and off by default ({ADR1302}).</li>
<li>Database replication between machines: in use, between sites inside the NetBird tunnel. Design: decision record 1326 (<a href="{REPO}/pull/3313">goatcore #3313</a>).</li>
<li>The mesh relay: TLS without client authentication; admission by token.</li>
<li>SSH: public keys.</li>
</ul>
</section>
<section id="fips"><h2>FIPS 140-3</h2>
<p>Three components run on a validated module in the images the fleet pins select: the data router on the FIPS image, sign-in (Ory Kratos and Hydra) and SPIRE. The data router's image is the fleet pin, and <code>generate-pins.py</code> writes it into every goatnet in the pin table that declares no deviation; a site outside the pin table gets the role's default image, which is not the FIPS image. Every other hop uses a library that is not a validated module, uses algorithms that are not FIPS-approved, or has no encryption at all.</p>
{glance(["Component", "Crypto", "Validated module"], fips_rows, "fips")}<p>What stands between goat and a validated module on every hop: the WireGuard mesh, whose algorithms are not on the approved list, so no change of library fixes it; the stock Go builds; the clients and the relay on ring or non-FIPS aws-lc-rs; and database replication, whose own TLS is built and off by default and whose key exchange comes from OpenSSL 3.5, not a validated module ({M("decision record 1325", "docs/adr/1325-database-tls-negotiates-secp256r1mlkem768-from-openssl-3-5-starting-with-replication.md")}). The front door to the web services and the web services to PostgreSQL stay on one machine and need no encryption of their own ({ADR1323}).</p>
</section>"""
