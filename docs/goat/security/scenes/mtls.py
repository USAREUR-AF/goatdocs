"""Scene: how each connection in goat is protected, drawn on a map of one site; then the TLS 1.3 handshake with a client
certificate, who issues each certificate, and which encryption runs in a FIPS 140-3 validated module. The map's hop table
follows goatcore main: docs/design/validated-encryption-every-hop.md sections 0, 1, 4.1, 6.1 and 7, ADR 1302, ADR 1303,
ADR 1305, ADR 1323, ADR 1157 and ADR 1219. The notes page records each hop as read from goatcore at commit b1746542
(7 December 2026); every claim in notes() links to the line it rests on.

Hops are in two categories (ADR 1323): a hop that leaves the machine, and a hop between two services on the same machine.
The quick view and the connection diagram share one set of marks, each with one meaning: a box is a person, a program or
another machine; an enclosure with a label in capitals is a boundary (one machine drawn open, the site's network, the
goatnet, the world outside it); a tube is an encrypted tunnel between two machines; a green line is a connection that is
encrypted and proves both ends, with the method in words beside it; a dark line is a connection with no encryption of its
own; dashed means built or designed, not yet in use; a numbered dot is the connection's row in the tables."""
import textwrap
from _kit import Fig, INK, QUIET, PAPER, PANEL, ACC, SOFT, ONACC, RULE, LINE, MONO, mark as _mark, scene, esc, glance, status_tag

COMMIT = "b174654255451103cf4da8742589ef2b402a272a"
REPO = "https://github.com/USAREUR-AF/goatcore"

GRID = "var(--grid)"
HOST = LINE     # the same-machine category's color, in the validated-module figure

# ---- the drawing rules, the same in the quick view and in the connection diagram ---------------------
# Each mark has one meaning, in both figures:
#   a box                         a person, a program or another machine
#   an enclosure, label in capitals   a boundary: one machine opened up, the site's network, the goatnet, the world outside
#   a tube                        an encrypted tunnel between two machines
#   a green line                  a connection that is encrypted, in which both ends prove who they are
#   a dark line                   a connection with no encryption of its own
#   dashed                        built or designed, not yet in use
#   a numbered dot                the connection's row in the tables
# A line that ends on a machine's edge is to the machine itself (SSH, metrics and logs).
TUBE = 26       # a tunnel's width around its line
DASH = "9 6"


def tunnel(f, x1, y1, x2, y2, on=True):
    """An encrypted tunnel between two machines, along a horizontal or vertical run."""
    dash = None if on else DASH
    if y1 == y2:
        f.rect(min(x1, x2), y1 - TUBE / 2, abs(x2 - x1), TUBE, TUBE / 2, SOFT, ACC, 1.6, dash=dash)
    else:
        f.rect(x1 - TUBE / 2, min(y1, y2), TUBE, abs(y2 - y1), TUBE / 2, SOFT, ACC, 1.6, dash=dash)


def link(f, x1, y1, x2, y2, enc=True, on=True):
    """A connection. enc: encrypted, both ends proving who they are. A connection joins two boxes; it has no arrowhead."""
    f.path(f"M{x1} {y1}L{x2} {y2}", stroke=ACC if enc else INK, sw=5, dash=None if on else DASH, cap="butt")
    f.o[-1] = f.o[-1].replace("/>", ' data-lint="nohead"/>')


def area(f, x, y, w, h, fill="none"):
    """An enclosure: a boundary, named by its label in capitals."""
    f.rect(x, y, w, h, 14, fill, QUIET, 1.6)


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


def tag(f, x, y, s, size=14, fill=QUIET):
    f.t(x, y, s, size, 700, fill, mono=True, ls="0.8")


def num(f, x, y, n, r=11):
    """A connection's number, drawn over its line."""
    f.raw('<g data-lint="halo">')
    f.num(x, y, n, r)
    f.raw('</g>')


def says(f, x, y, rows, anchor="start", size=14):
    """What a connection is, in words beside it: the first row bold."""
    for k, s in enumerate(rows):
        f.t(x, y + k * (size + 4), s, size, 700 if k == 0 else 400, INK, anchor)


def key(f, x, y, rows, chars, size=14):
    """The key: one row per mark. rows: (mark, text). Returns the y below."""
    for kind, text in rows:
        if kind in ("tunnel", "tunnel7"):
            tunnel(f, x, y, x + 56, y)
            if kind == "tunnel7":
                num(f, x + 28, y, "7", 11)
        elif kind == "dot":
            num(f, x + 28, y, "1", 11)
        elif kind != "edge":
            link(f, x, y, x + 56, y, enc=kind != "plain", on=kind != "later")
        y = f.lines(x + 70, y + 5, textwrap.wrap(text, chars), size) + 12
    return y


OUT_LABEL = "OUTSIDE THE GOATNET"
NET_LABEL = "THE GOATNET: ITS SITES, MACHINES AND PEOPLE"
LAN_LABEL = "THE SITE'S NETWORK (LAN)"
HOST_LABEL = "ONE MACHINE: CORE A, THE SITE'S CORE HOST"
STAYS = "stays on the machine"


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
     "In use. Next step: built, a switch per service, off by default"),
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
    ("7", "Machine to machine: the NetBird tunnel", "leaves", "pq", True,
     [("mesh", "This is the tunnel:", "a NetBird WireGuard tunnel between each pair of a goatnet's machines, under every line "
       "marked NB.")],
     [("classic", "Yes, by key:", "each machine has its own WireGuard key, registered when it joined.")],
     [("pq", "Yes, between servers:", "NetBird's hybrid ML-KEM-1024 key (ADR 1303), in use on the development goatnet and a "
       "production goatnet, from both ends of every pair of servers. Refusing a peer without it (strict) waits for older clients."),
      ("later", "Not yet:", "people's computers and phones use X25519 until their client takes the key; goat-clientd's states are not built.")],
     "In use: hybrid ML-KEM-1024 between servers; strict pending older clients"),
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
     [("later", "Design:", "decision record 1326."),
      ("later", "Built, off by default:", "the monitoring hosts' log receiver, Vector with mutual TLS on SPIFFE certificates; "
       "the machines' sending end is designed (goatcore #3424).")],
     [("later", "Design:", "decision record 1326.")],
     "In use. Design: decision record 1326; log receiver built, off by default"),
    ("11", "Data router to simple boundary node, and on to a system that is not goat", "leaves", "out", False,
     [("own", "A tunnel of its own, by design:", "one link to one known far end, WireGuard (stage 1) or IPsec (stage 2), so a "
       "system that is not goat never joins the mesh; outbound, inbound or both, as declared per link (decision record 1327, accepted 10 Dec 2026, goatcore #3330). Outbound reads its feeds from the data router inside "
       "the mesh, with mutual TLS."),
      ("later", "Inbound, built:", "messages enter only through the link's tunnel, from the one declared sender, "
       "format-checked and rate-limited, and are published under the outside system's own slot.")],
     [("pq", "To the data router, mutual TLS:", "the node shows its certificate and checks the router's, as in hop 4."),
      ("classic", "To the outside system, by the tunnel:", "its key or IPsec authentication at each end; the receiver "
       "sees no goat certificate or mesh address.")],
     [("pq", "To the data router:", "as hop 4."),
      ("laterc", "To the outside system, no:", "IPsec's key exchange is classical: P-384 by default (decision record 1263)."),
      ("later", "Built, off by default:", "IPsec's hybrid ML-KEM key exchange, on Ubuntu 26.04.")],
     "Built, both directions; synthetic data only so far"),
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
           ("later", "Built, a switch per service:", "the database's Unix socket, mounted into each service that uses it, "
            "carries that service's own connection; every switch is off by default (goatcore #3440)."),
           ("later", "Next step, designed:", "each service's network sign-in line removed, so that only replication reaches "
            "the database over a network.")],
          [("later", "Built, a switch per service:", "each service signs in over the socket as its own database user, with its "
            "own password, to its own database (goatcore #3325). Only PostgreSQL's own operating-system user, and SPIRE's "
            "server once its switch is on, sign in by their operating-system identity without a password; every other caller "
            "is refused (goatcore #3297).")],
          [("later", "Built:", "each database admits only its owner and the roles named for it, once a site applies the play "
            "that sets it (goatcore #3409).")]),
}
HOST_HEADS = ["Hop", "How it is isolated", "How the caller is identified", "What it can reach", "Today"]

# Each hop's key exchange as read in goatcore at COMMIT, for the notes page's record of that commit.
PQ_AT_COMMIT = {
    "1": "post-quantum today: X25519MLKEM768 with current browsers, which Traefik negotiates by default; it also negotiates SecP256r1MLKEM768 with a client in FIPS mode (a probe in CI). No FIPS claim on this hop.",
    "2": "none needed: same machine, the traffic never leaves it. Next step, designed: one network per service, kernel-isolated, the caller identity checked. Sign-in, the identity console and the admit door keep mutual TLS from the front door, built and off by default. Each authenticated door's sign-in proxy (oauth2-proxy) has a mutual-TLS listener on port 4443 for the front door, one switch per door: built, off by default (goatcore #3364). The front door's routes to it: designed.",
    "3": "none needed: same machine, the traffic never leaves it. Built, a switch per service, off by default: each service's connection over the database's Unix socket, as its own database user (goatcore #3297, #3440). Designed: each service's network sign-in line removed.",
    "4": "X25519MLKEM768 when the program offers it. Built, not deployed: the routers accept SecP256r1MLKEM768, and every goat program in a deployed image that dials the router offers it first: goat's client library, the federation republisher, the ingress gateways and the consistency console and health meter (goatcore #3332); grant-keyd's FIPS build offers it alone. Designed: the program's end on a validated module.",
    "5": "X25519MLKEM768. Built, not deployed: the FIPS router offers SecP256r1MLKEM768 first when it dials another router. Built, off by default: SecP256r1MLKEM768 as the only group, behind the switch goat_zenoh_kx_pq_only. Designed: turning it on.",
    "6": "X25519MLKEM768 when the partner offers it. Built, not deployed: the router end accepts SecP256r1MLKEM768. Built, off by default: the federation boundary node's router keeps it as its only group, behind the switch goat_zenoh_edge_kx_pq_only. Designed: the partner end offering it first, then turning the switch on.",
    "7": "WireGuard's X25519 with NetBird's hybrid ML-KEM-1024 key (ADR 1303). In use, set to permissive, on the development goatnet and a production goatnet: every pair of servers carries the hybrid key from both ends; NetBird 0.85.0 with goat's NetBird fork and goat-client. Not built: goat-clientd's states. People's computers and phones: X25519 until their client takes the key. Designed: strict, refusing a peer without the key, once older clients are gone.",
    "8": "a post-quantum hybrid by default (Ubuntu 24.04: sntrup761x25519; 26.04: mlkem768x25519), not an approved (FIPS) key exchange. The small-computer image allows only approved, classical exchanges.",
    "9": "between sites, the NetBird tunnel's key (hop 7). Design: decision record 1326. Built, off by default: the replication client offers SecP256r1MLKEM768 first, from OpenSSL 3.5, not a validated module (decision record 1325, goatcore #3310); the receiving database ends on it from Postgres 18, and on P-256 on Postgres 16.",
}

TITLE = "Connection diagram: one site of a goatnet, every connection numbered"
SUBTITLE = ("Between two machines, a connection travels inside a NetBird tunnel, or it is one of three site management "
            "links on the site's own network (decision record 1326). Data leaves the goatnet only through a boundary "
            "node, in a tunnel of its own.")
MAP_KEY = [("tunnel7", "Number 7: an encrypted tunnel between two machines, each machine with its own key. Inside the goatnet "
                      "it is a NetBird WireGuard tunnel; a boundary node's tunnel to the outside is its own, WireGuard or IPsec."),
           ("enc", "An encrypted connection in which both ends prove who they are. The words beside it say how."),
           ("plain", "A connection with no encryption of its own: it stays on one machine, on the site's network or "
                     "inside a tunnel."),
           ("later", "Dashed: built or designed, not yet in use."),
           ("dot", "A number: the connection's row in the tables below."),
           ("edge", "A line that ends on a machine's edge goes to the machine itself: SSH, and its metrics and logs.")]
# What the words beside each connection say, by number.
SAYS = {"1": "TLS, then sign-in", "4": "mutual TLS", "5": "mutual TLS", "6": "mutual TLS", "8": "SSH keys",
        "9": "in the tunnel only", "11": "tunnel keys"}
MGMT = {"9": "mutual TLS: designed", "10": "mutual TLS: designed", "8": "SSH keys: designed"}

MAP_ALT = (f"{TITLE}. {SUBTITLE} The diagram is four boundaries, one inside the next: the world outside the goatnet; the "
           "goatnet, its sites, machines and people; the site's network (LAN); and one machine drawn open, Core A, the "
           "site's core host. Inside Core A: the front door (Traefik), the sign-in services, the other web services, the "
           "database (PostgreSQL) and the data router (zenohd). On the site's network beside it: Core B, the second core "
           "host; the monitoring hosts Obs A and Obs B; and the break-glass node. Elsewhere in the goatnet: users, "
           "administrators, data publishers, another site, a federation boundary node and a simple boundary node. "
           "Outside the goatnet: a partner's goatnet and a system that is not goat. "
           "Connection 1, users to the front door: TLS then sign-in, inside a tunnel, in use. "
           "Connection 2, twice, the front door to the sign-in services and to the other web services: stays on the "
           "machine, in use. Connection 3, twice, those services to the database: stays on the machine, in use. "
           "Connection 4, data publishers to the data router: mutual "
           "TLS inside a tunnel, in use. Connection 5, the data router to another site's data router and to the "
           "federation boundary node: mutual TLS inside a tunnel, in use. Connection 6, the federation boundary node to "
           "a partner's goatnet: mutual TLS in a tunnel of its own, built, not yet in use. Connection 7 is the tunnel "
           "itself, between every two machines of the goatnet. Connection 8, administrators to the machine: SSH keys "
           "inside a tunnel, in use; and from the break-glass node on the site's network: SSH keys, designed. "
           "Connection 9, database replication: from another site inside the tunnel only, in use; to Core B on the "
           "site's network, in use, mutual TLS designed. Connection 10, the machine to the monitoring hosts on the "
           "site's network: in use, mutual TLS designed. Connection 11, the data router to the simple boundary node: mutual TLS inside a tunnel, built; "
           "and the simple boundary node to a system that is "
           "not goat: a tunnel of its own, the two ends identified by the tunnel's keys; built, not yet in use.")


def map_wide():
    f = Fig(1120, 1300, MAP_ALT, uid="mtm")
    f.t(24, 34, TITLE, 19, 700)
    f.lines(24, 58, textwrap.wrap(SUBTITLE, 150), 15, fill=QUIET)
    area(f, 6, 96, 1108, 968)                               # the world outside the goatnet
    tag(f, 32, 1016, OUT_LABEL)
    area(f, 16, 108, 1088, 792)                             # the goatnet
    tag(f, 32, 134, NET_LABEL)
    area(f, 290, 234, 804, 478, GRID)                       # the site's network
    tag(f, 306, 257, LAN_LABEL)
    area(f, 320, 270, 560, 410, PAPER)                      # Core A, drawn open
    tag(f, 344, 525, HOST_LABEL)
    ya, yb, yu, yd, yr = 324, 414, 369, 520, 628            # sign-in, other services, users, administrators, router
    # into the machine, each inside a tunnel
    for y in (yu, yd, yr):
        tunnel(f, 164, y, 320, y)
    link(f, 164, yu, 344, yu); link(f, 164, yd, 320, yd); link(f, 164, yr, 344, yr)
    tunnel(f, 805, 200, 805, 270); link(f, 805, 200, 805, 288, enc=False)
    # on the machine
    for y in (ya, yb):
        link(f, 434, y, 524, y, enc=False); link(f, 664, y, 754, y, enc=False)
    # the three site management links, on the site's network
    link(f, 856, 342, 930, 342, enc=False); link(f, 880, 452, 930, 452, enc=False)
    link(f, 880, 550, 930, 550, on=False)
    # onward from the data router, then out of the goatnet
    for cx in (430, 630, 830):
        tunnel(f, cx, 680, cx, 806, on=cx != 830); link(f, cx, 656, cx, 806, on=cx != 830)
    tunnel(f, 630, 878, 630, 980, on=False); link(f, 630, 878, 630, 980, on=False)
    tunnel(f, 830, 878, 830, 980, on=False); link(f, 830, 878, 830, 980, enc=False, on=False)
    node(f, 24, yu - 33, 140, 66, "Users", ["people, in browsers"])
    node(f, 24, yd - 33, 140, 66, "Administrators", ["away from the site"])
    node(f, 24, yr - 33, 140, 66, "Data publishers", ["programs elsewhere"])
    node(f, 730, 144, 150, 56, "Another site", ["its database"])
    node(f, 344, 288, 90, 162, "Front door", ["Traefik"])
    node(f, 524, 288, 140, 72, "Sign-in services", ["Kratos, Hydra,", "console, admit door"])
    node(f, 524, 378, 140, 72, "Other web|services", ["portal, consoles"])
    node(f, 754, 288, 102, 162, "Database", ["PostgreSQL"])
    node(f, 344, 600, 512, 56, "Data router", ["zenohd"])
    node(f, 930, 310, 154, 64, "Core B", ["second core host"])
    node(f, 930, 424, 154, 56, "Obs A, Obs B", ["monitoring hosts"])
    node(f, 930, 522, 154, 56, "Break-glass node", ["the bad-day way in"])
    node(f, 340, 806, 180, 72, "Another site", ["its data router"])
    node(f, 540, 806, 180, 72, "Federation|boundary node", ["for one partner"])
    node(f, 740, 806, 180, 72, "Simple|boundary node", ["for one outside system"])
    node(f, 540, 980, 180, 60, "A partner's goatnet", ["its own boundary node"])
    node(f, 740, 980, 180, 60, "A system", ["that is not goat"])
    # numbers, then the words beside each connection
    for x, y, n in ((188, yu, "1"), (188, yd, "8"), (188, yr, "4"), (805, 222, "9"), (479, ya, "2"), (479, yb, "2"),
                    (709, ya, "3"), (709, yb, "3"), (893, 342, "9"), (905, 452, "10"), (905, 550, "8"),
                    (430, 744, "5"), (630, 744, "5"), (830, 744, "11"), (630, 938, "6"), (830, 938, "11")):
        num(f, x, y, n)
    for y, n in ((yu, "1"), (yd, "8"), (yr, "4")):
        says(f, 228, y + 32, [SAYS[n]], "middle")
    says(f, 827, 227, [SAYS["9"]])
    for cx in (479, 709):
        f.t(cx, yu - 3, "stays on", 13.5, 400, INK, "middle"); f.t(cx, yu + 14, "the machine", 13.5, 400, INK, "middle")
    for y, n in ((392, "9"), (498, "10"), (596, "8")):
        f.t(930, y, MGMT[n], 13.5, 400, INK)
    says(f, 452, 772, [SAYS["5"]]); says(f, 652, 772, [SAYS["5"]]); says(f, 852, 763, ["mutual TLS", "built"])
    says(f, 652, 925, OUT_ROWS[0]); says(f, 852, 918, OUT_ROWS[1])
    ys = [key(f, 24, 1104, MAP_KEY[:3], 66), key(f, 580, 1104, MAP_KEY[3:], 66)]
    f.h = round(max(ys) + 4)
    return f.svg()


def map_narrow():
    """Two drawings, one above the other: the machine and every connection to it, then the site's network."""
    f = Fig(464, 2000, MAP_ALT, narrow=True, uid="mtmn")
    y = f.lines(12, 30, textwrap.wrap(TITLE, 40), 19, 1.3, weight=700)
    y = f.lines(12, y + 4, textwrap.wrap(SUBTITLE, 58), 14, fill=QUIET)
    n = dict(size=15, subsize=14)
    W = y + 14                                              # the world's top
    G = W + 12                                              # the goatnet's top
    T = G + 58                                              # the top row
    M = T + 60 + 96                                         # the machine's top
    A = M + 50                                              # the first row inside it
    R = A + 190                                             # the data router
    MB = R + 56 + 22                                        # the machine's bottom
    B = MB + 104                                            # the row below the machine
    GB = B + 64 + 22                                        # the goatnet's bottom
    O = GB + 84                                             # the row outside the goatnet
    WB = O + 60 + 40
    area(f, 2, W, 460, WB - W)
    tag(f, 14, WB - 14, OUT_LABEL)
    area(f, 6, G, 452, GB - G)
    f.lines(18, G + 22, ["THE GOATNET: ITS SITES,", "MACHINES AND PEOPLE"], 14, weight=700, fill=QUIET, mono=True, ls="0.8")
    area(f, 14, M, 436, MB - M, PAPER)
    tag(f, 138, M + 28, "ONE MACHINE: CORE A")
    a, b, c = 76, 228, 384
    for cx in (a, b, c):
        tunnel(f, cx, T + 60, cx, M)
    link(f, a, T + 60, a, A); link(f, b, T + 60, b, M); link(f, c, T + 60, c, A, enc=False)
    for yy in (A + 33, A + 119):
        link(f, 118, yy, 166, yy, enc=False); link(f, 294, yy, 342, yy, enc=False)
    cols = (60, 174, 288, 402)
    for cx in cols:
        tunnel(f, cx, MB, cx, B, on=cx != 402); link(f, cx, R + 56, cx, B, on=cx != 402)
    tunnel(f, 288, B + 64, 288, O, on=False); link(f, 288, B + 64, 288, O, on=False)
    tunnel(f, 402, B + 64, 402, O, on=False); link(f, 402, B + 64, 402, O, enc=False, on=False)
    node(f, 14, T, 124, 60, "Users", ["in browsers"], **n)
    node(f, 158, T, 140, 60, "Administrators", **n)
    node(f, 320, T, 128, 60, "Another site", ["its database"], **n)
    node(f, 26, A, 92, 152, "Front|door", ["Traefik"], **n)
    node(f, 166, A, 128, 66, "Sign-in", ["Kratos, Hydra,", "console, door"], **n)
    node(f, 166, A + 86, 128, 66, "Other web|services", **n)
    node(f, 342, A, 96, 152, "Database", ["PostgreSQL"], **n)
    node(f, 26, R, 412, 56, "Data router", ["zenohd"], **n)
    node(f, 5, B, 110, 64, "Data|publishers", **n)
    node(f, 119, B, 110, 64, "Another site", ["data router"], **n)
    node(f, 233, B, 110, 64, "Federation|boundary node", size=14)
    node(f, 347, B, 110, 64, "Simple|boundary node", size=14)
    node(f, 233, O, 110, 60, "A partner's|goatnet", **n)
    node(f, 347, O, 110, 60, "A system|not goat", **n)
    for x, yy, k in ((a, T + 88, "1"), (b, T + 88, "8"), (c, T + 88, "9"), (142, A + 33, "2"), (142, A + 119, "2"),
                     (318, A + 33, "3"), (318, A + 119, "3"), (60, MB + 52, "4"), (174, MB + 52, "5"), (288, MB + 52, "5"),
                     (402, MB + 52, "11"), (288, GB + 44, "6"), (402, GB + 44, "11")):
        num(f, x, yy, k, 12)
    f.t(232, A + 176, "2 and 3 stay on the machine", 14, 400, INK, "middle")
    # the site's network
    y = f.lines(12, WB + 40, ["The same site's network:", "three management links"], 17, 1.3, weight=700)
    L = y + 4
    area(f, 2, L, 460, 320, GRID)
    tag(f, 14, L + 24, LAN_LABEL)
    for cx, on, enc in ((82, True, False), (232, True, False), (382, False, True)):
        link(f, cx, L + 96, cx, L + 216, enc=enc, on=on)
    node(f, 14, L + 40, 436, 56, "Core A", ["the machine drawn above"], **n)
    node(f, 14, L + 216, 136, 60, "Core B", ["second core host"], **n)
    node(f, 164, L + 216, 136, 60, "Obs A, Obs B", ["monitoring hosts"], **n)
    node(f, 314, L + 216, 136, 60, "Break-glass|node", **n)
    for cx, k in ((82, "9"), (232, "10"), (382, "8")):
        num(f, cx, L + 124, k, 12)
    says(f, 102, L + 142, ["mutual TLS:", "designed"]); says(f, 252, L + 142, ["mutual TLS:", "designed"])
    says(f, 362, L + 186, ["SSH keys:", "designed"], "end")
    y = key(f, 8, L + 320 + 40, MAP_KEY, 46)
    f.h = round(y + 4)
    return f.svg()


# ---- the hop table, under the map: one row per hop, its category, three plain answers and whether it runs today ----
HOP_HEADS = ["Hop", "Tunnel", "Both ends identified", "Post-quantum key", "Today"]


def _cell(cells):
    return "".join(f'<span class="ans"><b>{esc(lead)}</b> {esc(rest)}</span>' for _, lead, rest in cells)


def _hop_head(n, title, cat):
    return f'<td data-l=""><span class="hn">{n}</span><b>{esc(title)}</b><span class="cat cat-{cat}">{CATEGORY[cat]}</span></td>'


def hop_table():
    """Two tables: the connections that leave a machine, then the connections inside one machine."""
    leave, inside = [], []
    for n, title, cat, kind, on, mesh, ident, pq, today in HOPS:
        mark = "run" if on else "notyet"
        last = f'<td data-l="Today"><span class="today {mark}">{esc(today)}</span></td>'
        if cat == "leaves":
            leave.append(f'<tr>{_hop_head(n, title, cat)}'
                         f'<td data-l="{HOP_HEADS[1]}">{_cell(mesh)}</td><td data-l="{HOP_HEADS[2]}">{_cell(ident)}</td>'
                         f'<td data-l="{HOP_HEADS[3]}">{_cell(pq)}</td>{last}</tr>')
        else:
            iso, who, reach = HOST_ROWS[n]
            inside.append(f'<tr>{_hop_head(n, title, cat)}'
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
     "Built, a switch per service, off by default: each service reaches the database through its Unix socket, as its "
     "own database user with its own password, to its own database; only PostgreSQL's own operating-system user, and "
     "SPIRE's server with its switch on, sign in without a password (goatcore #3440). Designed: each service's network "
     "sign-in line removed, so that only replication reaches the database over a network.",
     "Replication between machines leaves the machine (hop 9).",
     "built", "a switch per service, off by default",
     "built: a local line per service and database in pg_hba.conf, above the socket-identity rule"),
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


# ---- the quick view: one machine at a site, and every kind of connection it has ---------------------
QUICK_ALT = ("One machine at a site, drawn open, with every kind of connection it has. Three connections come in, each "
             "inside an encrypted tunnel between the two machines: a person's browser to the front door, by TLS and then "
             "sign-in; an administrator to the machine, by SSH keys; a program on another machine to the data router, by "
             "mutual TLS. Inside the machine the front door connects to the web services and the web services to the "
             "database; these two connections stay on the machine and have no encryption of their own. The data router "
             "connects onward, each time by mutual TLS inside a tunnel, to another site's data router, to a federation "
             "boundary node and to a simple boundary node, the last built and not yet in use. The federation boundary node connects to a partner's goatnet "
             "by mutual TLS in a tunnel of its own: built, not yet in use. The simple boundary node connects to a system "
             "that is not goat in a tunnel of its own, the two ends identified by the tunnel's keys: built, "
             "not yet in use. The partner's goatnet and the system that is not goat are outside the goatnet.")
QUICK_KEY = [("tunnel", "An encrypted tunnel between two machines, each machine with its own key."),
             ("enc", "An encrypted connection in which both ends prove who they are."),
             ("plain", "A connection with no encryption of its own: it stays on one machine or inside a tunnel."),
             ("later", "Dashed: built or designed, not yet in use.")]
OUT_ROWS = (["mutual TLS", "built"], ["tunnel keys", "built"])


def quick_wide():
    f = Fig(1120, 726, QUICK_ALT, uid="mq")
    r1, r2, r3 = 84, 176, 262
    area(f, 330, 24, 774, 290, PAPER)                       # one machine at a site
    tag(f, 356, r2 + 5, "ONE MACHINE AT A SITE")
    area(f, 560, 590, 544, 122)                             # outside the goatnet
    tag(f, 576, 701, OUT_LABEL)
    for y in (r1, r2, r3):                                  # in: a person, an administrator, a program
        tunnel(f, 186, y, 330, y)
    link(f, 186, r1, 356, r1); link(f, 186, r2, 330, r2); link(f, 186, r3, 356, r3)
    link(f, 486, r1, 636, r1, enc=False); link(f, 776, r1, 926, r1, enc=False)
    for cx in (450, 680, 900):                              # onward from the data router
        tunnel(f, cx, 314, cx, 410, on=cx != 900); link(f, cx, 290, cx, 410, on=cx != 900)
    tunnel(f, 680, 474, 680, 614, on=False); link(f, 680, 474, 680, 614, on=False)
    tunnel(f, 900, 474, 900, 614, on=False); link(f, 900, 474, 900, 614, enc=False, on=False)
    node(f, 16, r1 - 30, 170, 60, "A person", ["in a browser"])
    node(f, 16, r2 - 30, 170, 60, "An administrator")
    node(f, 16, r3 - 30, 170, 60, "A program", ["on another machine"])
    node(f, 356, r1 - 30, 130, 60, "Front door")
    node(f, 636, r1 - 30, 140, 60, "Web services")
    node(f, 926, r1 - 30, 140, 60, "Database")
    node(f, 356, r3 - 28, 710, 56, "Data router")
    node(f, 355, 410, 190, 64, "Another site", ["its data router"])
    node(f, 585, 410, 190, 64, "Federation|boundary node")
    node(f, 805, 410, 190, 64, "Simple|boundary node")
    node(f, 585, 614, 190, 60, "A partner's goatnet")
    node(f, 805, 614, 190, 60, "A system", ["that is not goat"])
    for y, s in ((r1, "TLS, then sign-in"), (r2, "SSH keys"), (r3, "mutual TLS")):
        says(f, 258, y + 32, [s], "middle")
    for cx in (561, 851):
        f.t(cx, r1 + 23, STAYS, 14, 400, INK, "middle")
    says(f, 472, 368, ["mutual TLS"]); says(f, 702, 368, ["mutual TLS"]); says(f, 922, 359, ["mutual TLS", "built"])
    says(f, 702, 530, OUT_ROWS[0]); says(f, 922, 520, OUT_ROWS[1])
    key(f, 16, 408, QUICK_KEY, 34)
    return f.svg()


def quick_narrow():
    f = Fig(464, 1380, QUICK_ALT, narrow=True, uid="mqn")
    a, b, c = 78, 232, 386
    n = dict(size=15, subsize=14)
    area(f, 8, 196, 448, 480, PAPER)                        # one machine at a site
    tag(f, 150, 226, "ONE MACHINE AT A SITE")
    area(f, 150, 952, 306, 140)                             # outside the goatnet
    tag(f, 164, 1080, OUT_LABEL)
    for cx in (a, b, c):
        tunnel(f, cx, 76, cx, 196)
    link(f, a, 76, a, 250); link(f, b, 76, b, 196); link(f, c, 76, c, 590)
    link(f, a, 306, a, 370, enc=False); link(f, a, 426, a, 490, enc=False)
    for cx in (a, b, c):
        tunnel(f, cx, 676, cx, 790, on=cx != c); link(f, cx, 646, cx, 790, on=cx != c)
    tunnel(f, b, 854, b, 990, on=False); link(f, b, 854, b, 990, on=False)
    tunnel(f, c, 854, c, 990, on=False); link(f, c, 854, c, 990, enc=False, on=False)
    node(f, 8, 16, 140, 60, "A person", ["in a browser"], **n)
    node(f, 162, 16, 140, 60, "An administrator", **n)
    node(f, 316, 16, 140, 60, "A program", ["another machine"], **n)
    node(f, 22, 250, 112, 56, "Front door", **n)
    node(f, 22, 370, 112, 56, "Web services", **n)
    node(f, 22, 490, 112, 56, "Database", **n)
    node(f, 22, 590, 420, 56, "Data router", **n)
    node(f, 8, 790, 140, 64, "Another site", ["its data router"], **n)
    node(f, 162, 790, 140, 64, "Federation|boundary node", **n)
    node(f, 316, 790, 140, 64, "Simple|boundary node", **n)
    node(f, 162, 990, 140, 60, "A partner's|goatnet", **n)
    node(f, 316, 990, 140, 60, "A system that|is not goat", **n)
    f.t(a + 20, 120, "TLS, then", 14, 700); f.t(a + 20, 138, "sign-in", 14, 700)
    says(f, b + 20, 112, ["SSH keys"])
    says(f, c - 20, 160, ["mutual TLS"], "end")
    for y in (343, 463):
        f.t(a + 20, y, STAYS, 14, 400, INK)
    says(f, a + 20, 730, ["mutual TLS"]); says(f, b + 20, 730, ["mutual TLS"]); says(f, c - 20, 760, ["mutual TLS", "built"], "end")
    says(f, b - 20, 916, OUT_ROWS[0], "end"); says(f, b + 20, 892, OUT_ROWS[1])
    y = key(f, 8, 1128, QUICK_KEY, 46)
    f.h = round(y + 4)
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
        "Between a goatnet's machines a connection travels inside an encrypted tunnel, the site management links named "
        "below excepted, and inside the tunnel the two ends "
        "prove who they are: two programs by mutual TLS, a person by the server's certificate and then sign-in, an "
        "administrator by SSH keys. A connection between two programs on one machine stays on that machine. Data leaves "
        "the goatnet only through a boundary node, in a tunnel of its own: a partner is another sovereign, so neither "
        "goatnet joins the other's mesh.",
        None, [], "{F1}", mark())
    status = [("in use", "The tunnel between every two machines of a goatnet. Inside it: mutual TLS on every connection "
                         "to a data router and between data routers, with a post-quantum hybrid key when both ends offer "
                         "one; TLS and then sign-in for a person; SSH keys for an administrator."),
              ("in use", "On one machine, the front door's connections to the web services, and theirs to the database, "
                         "stay on the machine."),
              ("built", "The federation boundary node's connection to a partner's goatnet; it runs once a goatnet has a "
                        "partner. The simple boundary node's connection to a system that is not goat, outbound and "
                        "inbound, with synthetic data so far."),
              ("built", "On one machine, each service's connection to the database over its Unix socket, as its own "
                        "database user, a switch per service, off by default (decision record 1323, goatcore #3440)."),
              ("designed", "On one machine, the front door's connections kernel-isolated with the caller's identity "
                           "checked (decision record 1323)."),
              ("designed", "Every hop on a FIPS 140-3 validated module (decision records 1302 and 1305).")]
    rows = "\n".join(f'        <li>{status_tag(w)}<span>{esc(t)}</span></li>' for w, t in status)
    after = ('    <div class="say wide">\n      <ul class="ev">\n' + rows + '\n      </ul>\n'
             '      <p class="more">Site management links run on the site\'s own network instead of a tunnel: database '
             'replication between the two core hosts and collection by the monitoring hosts, in use; SSH from the '
             'break-glass node, designed. A goatlite on a LAN also serves its front door on that LAN.</p>\n'
             '      <p class="more">The connections page numbers every connection in this figure, and shows the handshake, '
             'who issues each certificate, and which encryption runs in a validated module. '
             '<a class="cta" href="connections/">Every connection, one by one</a></p>\n    </div>\n')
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
            "The security page's figure with every connection added and numbered: one site's core host drawn open, the "
            "machines around it and the two kinds of boundary node. The tables under the diagram give each connection's tunnel, how its two ends are identified, its "
            "key exchange and its status.", fig(0, "\n" + hop_table())),
        sec("handshake", "The handshake: a certificate from each end",
            "TLS 1.3 with a client certificate, as a program and a data router run it.", fig(1)),
        sec("authorities", "Who issues each certificate",
            "Four authorities issue goat's certificates, each trusted for one purpose.", fig(2)),
        sec("fips", "Which encryption runs in a FIPS 140-3 validated module",
            "Each component, the module it runs on and its status.",
            fig(3) + '    <p class="more">The notes give the configuration file behind each of hops 1 to 9, every certificate '
                     'with its lifetime, and the FIPS detail. <a class="cta" href="../notes/#mtls">Mutual TLS in the notes</a></p>\n'),
    ])


# ---- the notes page: the expert layer --------------------------------------------------------------
EVERY_HOP_ADR = "docs/adr/1302-every-hop-is-encrypted-and-authenticated-on-a-fips-140-3-validated-module.md"
EVERY_HOP_DESIGN = "docs/design/validated-encryption-every-hop.md"
PQ_ADR = "docs/adr/1305-every-mutual-tls-hop-negotiates-a-post-quantum-key-exchange-inside-its-validated-module.md"


def M(label, path):
    """A link to a file on goatcore main, for a decision newer than COMMIT."""
    return f'<a href="{REPO}/blob/main/{path}">{esc(label)}</a>'


# TLS on hops 2 and 3, and the validated builds: goatcore's decision, merged after COMMIT.
ADR1302 = M("decision record 1302", EVERY_HOP_ADR)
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
         "one machine; built, a switch per service, off by default: each service connects over the database's Unix socket (goatcore #3440); its network sign-in line stays, and removing it is designed",
         "the service's own database password, and either a place inside a container the socket is mounted into or a network path to the database's port 5432; the network path goes once removing each service's network sign-in line is built",
         "built, a switch per service: each service as its own database user with its own password; only PostgreSQL's own operating-system user, and SPIRE's server with its switch on, sign in without one (goatcore #3297, #3325)",
         f"Built, a switch per service: the hop is in the same-machine category ({ADR1323}): "
         f"each service reaches the database through its Unix socket, mounted into the service, as its own database user that "
         f"reaches only its own database, and <code>pg_hba.conf</code> gives each service a <code>local</code> line; the traffic of a "
         f"service on the socket never leaves the machine. Designed: each service's <code>host</code> line removed, so that "
         f"no service reaches the database over a network"),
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
         f"In use, set to permissive, on the development goatnet and a production goatnet: the host agents run v0.85.0 and every pair of servers carries the hybrid key from both ends. Not built: the same states on goat-clientd. People's computers and phones use X25519 until their client takes the key; strict, refusing a peer without the key, waits for older clients ({M('decision record 1303', 'docs/adr/1303-the-mesh-takes-netbirds-hybrid-ml-kem-key-after-an-upgrade-and-a-50-peer-load-test.md')}). "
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
        ("3", [f'''<b>3</b> Web services to database''', f'''same machine; a database user per service, built''', f'''none''', status_tag("in use") + "<br>" + status_tag("built", "a switch per service, off by default: Unix socket, a login per service (goatcore #3440)")],
         [("TLS opened by", f'''none'''), ("Client certificate", f'''none; built, a switch per service: each service its own database user and password'''), ("Issuer", f'''none'''), ("Crypto", f'''none needed on one machine'''),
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
        ("12", [f'''Web services to database (PostgreSQL)''', f'''built, a switch per service: the Unix socket, a database user per service''', f'''same machine: needs no encryption of its own; the Unix socket built, a switch per service'''], [("Validated module", f'''the hop needs no encryption of its own on one machine: it is in the same-machine category ({ADR1323}), each service reaching the database through its Unix socket as its own database user. Built, a switch per service, off by default: the account console, <code>id_admin_console_db_socket</code> (<a href="{REPO}/pull/3408">goatcore #3408</a>); admit-audit, <code>admit_audit_db_socket</code> (<a href="{REPO}/pull/3410">#3410</a>); the data-router portal, <code>portal_db_socket</code> (<a href="{REPO}/pull/3434">#3434</a>); and the Kratos revoker in the onboarding runner, <code>onboard_runner_db_socket</code> (<a href="{REPO}/pull/3407">#3407</a>) reach <code>postgres-a</code> over its Unix socket, each as its own database user with its own password (<a href="{REPO}/pull/3325">#3325</a>); the first three refuse their TLS switch while their socket switch is on. Built, off by default: four clients connect to <code>postgres-a</code> with <code>sslmode=verify-full</code>, present their SPIFFE certificate and verify the database against the SPIRE trust bundle, each behind its own switch: the account console (goat-id-console), <code>id_admin_console_db_tls</code> ({M("the switch", "ops/ansible/roles/id-admin-console-store/defaults/main.yml")}, {M("its render test", "ops/ansible/roles/id-admin-console-store/tests/render-test.yml")}); the data-router portal (goat-zenoh-portal), <code>portal_db_tls</code> (<a href="{REPO}/pull/3008">goatcore #3008</a>); admit-audit, <code>admit_audit_db_tls</code> (<a href="{REPO}/pull/3011">#3011</a>); and the database metrics exporter (postgres-exporter), <code>postgres_exporter_db_tls</code> (<a href="{REPO}/pull/3013">#3013</a>, {M("its test", "tests/test_monitoring_db_tls.py")}). Built, off by default: SPIRE's server reaches its datastore over <code>postgres-a</code>'s Unix socket and signs in by its operating-system user (peer authentication), so no network hop is involved, behind <code>spire_datastore_socket</code> ({M("the role's task", "ops/ansible/roles/spire/tasks/datastore-socket.yml")}, <a href="{REPO}/pull/3036">goatcore #3036</a>, <a href="{REPO}/pull/3321">#3321</a>); <code>postgres-a</code>'s own TLS is built and off by default: its SPIFFE server certificate, written by a helper when the host's <code>postgres_tls</code> is on or required ({M("the spire role's entry", "ops/ansible/roles/spire/tasks/postgres-entry.yml")})'''), ("Shown in", f'''the sign-in services' database settings''')]),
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
<p>Being built: every connection that leaves its machine encrypted, and both ends authenticated, on a FIPS 140-3 validated module. Validated builds of sign-in (Ory) and of SPIRE are the images the fleet pins select; validated builds of grant encryption, of the front door, Traefik, of the console sign-in proxy, oauth2-proxy, of NetBird management and of the boundary host are built, not yet deployed. WireGuard stays as the mesh and is not counted as validated encryption. The decision to encrypt and authenticate every hop on a validated module is goatcore's {M("decision record 1302", EVERY_HOP_ADR)}, and the build, one component at a time with a runtime check for each, is in {M("its design", EVERY_HOP_DESIGN)}. Until a component's check passes, the tables below give what is in use today.</p>
<p>A hop between two services on the same machine is its own category, kernel-isolated with the caller's identity checked ({ADR1323}). Designed: the front door reaches each web service over a network only the two join, and keeps mutual TLS to the services that take a person's identity from it (built, off by default). Built, a switch per service, off by default: each service reaches the database through its Unix socket as its own database user with its own password, and only PostgreSQL's own operating-system user, and SPIRE's server with its switch on, sign in without one (goatcore <a href="{REPO}/pull/3297">#3297</a>, <a href="{REPO}/pull/3440">#3440</a>); removing each service's network sign-in line is designed. The traffic of these hops never leaves the machine.</p>
<p>Post-quantum key exchange: every mutual-TLS hop that claims FIPS negotiates SecP256r1MLKEM768 inside its validated module; ML-KEM-1024 where CNSA 2.0 applies; X25519MLKEM768 only where no FIPS claim is made ({M("decision record 1305, accepted 8 Dec 2026", PQ_ADR)}). It is built for the data fabric, where the routers accept SecP256r1MLKEM768 and goat's clients offer it first, the Ory sign-in images built on Go's validated module accept and prefer it, and so does the SPIRE server on the same module, whose agent ends on it with that server; those Ory and SPIRE images are the ones the fleet pins select. Built, off by default: the data routers keeping it as their only group. Built, off by default: database replication's client offers it first, from OpenSSL 3.5, not a validated module ({M("decision record 1325", "docs/adr/1325-database-tls-negotiates-secp256r1mlkem768-from-openssl-3-5-starting-with-replication.md")}, <a href="{REPO}/pull/3310">goatcore #3310</a>). Designed: every other hop that leaves a machine, and turning that on. Each hop's key exchange today, and as designed, is in its record below. goat's own authority and SPIRE sign with ECDSA P-256, and a program's client certificate, issued by goat's authority, holds an Ed25519 key; browsers do not accept ML-DSA certificates yet.</p>
<p>Each hop opens to its whole record: where TLS is opened, the client certificate, its issuer and the crypto; then the network its traffic is confined to, what an attacker would already need to see or change it, the check that identifies the other end, the reason on record, and the configuration that sets it. The principle the security page gives each hop rests on this record.</p>
{glance(["Hop", "Who checks whom", "Authority", "Status"], hop_rows, "hop")}<h3>The certificates</h3>
{glance(["Certificate", "Key and lifetime", "Names", "Issued by"], cert_rows, "cert")}<h3>What the data router's rules read</h3>
<p>zenohd 1.9.0 matches a subject by <code>cert_common_names</code>, <code>link_protocols</code>, <code>interfaces</code>, <code>usernames</code> or <code>zids</code>; it has no matcher for a URI SAN ({L("MATCHER-SYNTAX", z, 614, 623)}). The default permission is deny. On the lite preset (goatlite) (<code>zenoh_identity_model: per-uuid-slot-pool</code>, {L("goatlite-render.py", "ops/scripts/goatlite-render.py", 778, 787)}), read and write go to named certificates only: each slot's subject names its current certificate, and the fabric-wide readers are listed by name in <code>zenoh_universal_read_cns</code>. A certificate that chains to the bundle and has no grant of its own reads nothing, and an earlier certificate of a reassigned slot is refused ({L("trial-peer-read, slot pool", z, 1606, 1634)}; test {L("rr3p-check.py", "ops/ansible/roles/goat-zenoh/tests/rr3p-check.py", 1, 15)}). Writes are granted to one certificate name at a time.</p>
<p>The rules cannot see who issued a certificate, so any root in a router's bundle can issue any name the rules allow ({L("F-424", "ops/ci/check-per-partner-trust-isolation.sh", 4, 8)}). A partner's root is therefore kept off the core routers and goes on the federation boundary node for that partner, and a check in CI fails when an edge trust file holds more than one partner's authority ({L("check-per-partner-trust-isolation.sh", "ops/ci/check-per-partner-trust-isolation.sh", 1, 14)}).</p>
<h3>Where no client certificate is checked</h3>
<ul>
<li>The front door, Traefik, by default: the browser checks the server's certificate and the person signs in. Sign-in with a US DoD smart card (CAC) and the public client-certificate gate are built and off by default; other national and alliance PKIs are designed.</li>
<li>The front door to the web services: in use, on one machine; next step, the same-machine category, kernel-isolated with the caller's identity checked ({ADR1323}), designed; mutual TLS from the front door to the services that take identity from it, built and off by default ({ADR1302}).</li>
<li>The web services to PostgreSQL: in use, on one machine; the same-machine category ({ADR1323}) built, a switch per service, off by default: each service on the database's Unix socket as its own database user with its own password (<a href="{REPO}/pull/3440">goatcore #3440</a>); each service's network sign-in line removed: designed.</li>
<li>Database replication between machines: in use, between sites inside the NetBird tunnel. Design: decision record 1326 (<a href="{REPO}/pull/3313">goatcore #3313</a>).</li>
<li>The mesh relay: TLS without client authentication; admission by token.</li>
<li>SSH: public keys.</li>
</ul>
</section>
<section id="fips"><h2>FIPS 140-3</h2>
<p>Three components run on a validated module in the images the fleet pins select: the data router on the FIPS image, sign-in (Ory Kratos and Hydra) and SPIRE. The data router's image is the fleet pin, and <code>generate-pins.py</code> writes it into every goatnet in the pin table that declares no deviation; a site outside the pin table gets the role's default image, which is not the FIPS image. Every other hop uses a library that is not a validated module, uses algorithms that are not FIPS-approved, or has no encryption at all.</p>
{glance(["Component", "Crypto", "Validated module"], fips_rows, "fips")}<p>What stands between goat and a validated module on every hop: the WireGuard mesh, whose algorithms are not on the approved list, so no change of library fixes it; the stock Go builds; the clients and the relay on ring or non-FIPS aws-lc-rs; and database replication, whose own TLS is built and off by default and whose key exchange comes from OpenSSL 3.5, not a validated module ({M("decision record 1325", "docs/adr/1325-database-tls-negotiates-secp256r1mlkem768-from-openssl-3-5-starting-with-replication.md")}). The front door to the web services and the web services to PostgreSQL stay on one machine and need no encryption of their own ({ADR1323}).</p>
</section>"""
