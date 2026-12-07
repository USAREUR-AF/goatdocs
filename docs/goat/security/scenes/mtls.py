"""Scene: where TLS is opened on each hop of goat, who checks a client certificate, who issues it,
and which crypto runs in a FIPS 140-3 validated module. Read from the public tree, goatcore main at
commit b1746542 (7 December 2026); every claim in notes() links to the line it rests on.

  program -> data router        mutual TLS, required (goat-zenoh config.json5.j2: enable_mtls: true)
  router <-> router             mutual TLS, certificate name goat-zenoh-router
  partner -> edge router        mutual TLS, the partner's authority alone, exact name (goat-zenoh-edge)
  browser -> front door         TLS at Traefik, no client certificate by default
  front door -> web services    plain HTTP on the container network
  web services -> database      no TLS (sslmode=disable)
  machine <-> machine           WireGuard keys, not TLS; relay: TLS, token, no client certificate
  administrator -> machine      SSH public keys, no certificate
  FIPS                          the data router's FIPS image only (AWS-LC FIPS 3.1.0, CMVP #5298/#5314)"""
import textwrap
from _kit import Fig, INK, QUIET, PAPER, PANEL, ACC, SOFT, ONACC, RULE, LINE, MONO, mark as _mark, scene, esc

COMMIT = "b174654255451103cf4da8742589ef2b402a272a"
REPO = "https://github.com/USAREUR-AF/goatcore"

# ---- the encodings, used by the map, the list and the legend ------------------------------------
# mutual: both ends show a certificate (accent, heavy); server: only the server shows one (ink);
# plain: no TLS on the hop (dashed); wg: WireGuard keys, not TLS (soft band); ssh: SSH keys.
STYLE = {
    "mutual": dict(stroke=ACC, sw=4.2, dash=None),
    "server": dict(stroke=INK, sw=2.4, dash=None),
    "plain": dict(stroke=INK, sw=2, dash="6 6"),
    "ssh": dict(stroke=INK, sw=2, dash="2 5"),
}


def card(f, x, y, tone=ACC, s=1.0):
    """A small certificate with a tick: a client certificate is checked here."""
    f.raw(f'<g transform="translate({x:.1f} {y:.1f}) scale({s})">'
          f'<rect x="-15" y="-11" width="30" height="22" rx="3.5" fill="{PAPER}" stroke="{tone}" stroke-width="2.4"/>'
          f'<path d="M-8 0.5 L-2.5 6 L8.5 -5" fill="none" stroke="{tone}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></g>')


def hop(f, d, kind, arrow=False):
    st = STYLE[kind]
    f.path(d, stroke=st["stroke"], sw=st["sw"], dash=st["dash"], arrow=arrow)


def node(f, x, y, w, h, title, sub=(), size=16, dash=None, fill=PANEL, sw=2, subsize=13.5):
    f.rect(x, y, w, h, 9, fill, INK, sw, dash=dash)
    ty = y + h / 2 - (len(sub) * 17) / 2 + 5
    f.t(x + w / 2, ty, title, size, 700, INK, "middle")
    for k, s in enumerate(sub):
        f.t(x + w / 2, ty + 19 + k * 17, s, subsize, 400, QUIET, "middle")


# ---- the hops: (number, title, body, kind, statuses) ---------------------------------------------
HOPS = [
    ("1", "Browser to front door",
     "TLS is opened at the front door, Traefik. No client certificate is asked for; a person signs in once the connection is made. "
     "On a site reached from the internet, a cloud relay passes the connection through and holds no key.",
     "server", [("in use", ""), ("built", "smart-card sign-in and a client-certificate gate, both off by default")]),
    ("2", "Front door to web services",
     "Plain HTTP on the machine's own container network. No certificate on this hop.",
     "plain", [("in use", "")]),
    ("3", "Web services to database",
     "No TLS: the connection string sets sslmode=disable, and the database checks a password. Between two machines the mesh tunnel carries it.",
     "plain", [("in use", "")]),
    ("4", "Program to data router",
     "Mutual TLS, required. The router accepts only a certificate that chains to goat's own authority, and on a site built with goatlite, goatbuilder's standard setup also "
     "to SPIRE. Its access rules then read the certificate's name. On a goatlite site a name reads and writes only what it is granted, and a "
     "valid certificate with no grant gets nothing; under the role's default model any valid certificate may read.",
     "mutual", [("in use", "")]),
    ("5", "Router to router, between sites",
     "Mutual TLS, in a goatnet of two or more sites: join-node refuses a joining site whose router dials no other router. Each router "
     "presents its certificate, named goat-zenoh-router, and the other checks it. The link runs inside the mesh tunnel. A single site has no such link.",
     "mutual", [("in use", "where a goatnet has two or more sites")]),
    ("6", "Partner to edge router",
     "Mutual TLS at an edge router, one for each partner. It trusts only that partner's certificate authority and accepts one exact certificate name; "
     "an expired certificate closes the session. Inward, it presents our own certificate.",
     "mutual", [("built", "set up for each partner by goatbuilder federate")]),
    ("7", "Machine to machine: the mesh",
     "Not TLS. WireGuard: each machine holds its own key pair, and both ends prove their keys on every tunnel. A relay, used when two machines "
     "cannot reach each other, wraps the packets in its own TLS, admits by token, and cannot read them.",
     "wg", [("in use", "")]),
    ("8", "Administrator to machine",
     "SSH, not TLS. A machine accepts the public keys listed for it. No certificate is involved.",
     "ssh", [("in use", "")]),
]

MAP_ALT = ("A map of one goat site and its eight kinds of connection. 1: a browser reaches the front door, Traefik, which opens "
           "TLS and asks for no client certificate. 2: the front door passes plain HTTP to the web services. 3: the web services "
           "reach the database without TLS. 4: a program reaches the data router with mutual TLS; the router checks the "
           "program's certificate. 5: the data router and the router of another site check each other's certificates, inside "
           "a WireGuard tunnel. 6: a partner's router reaches an edge router, one per partner, with mutual TLS, and the edge "
           "router reaches our data router with our own certificate. 7: every link between two machines runs inside a WireGuard "
           "tunnel, whose two ends prove their keys. 8: an administrator reaches each machine over SSH with a public key.")


def _legend(f, x, y, narrow=False):
    """Seven keys: four line kinds, then the three marks. Wide: two rows of four columns; narrow: one column."""
    items = [("mutual", "mutual TLS: both ends show one"),
             ("server", "TLS: only the server shows one"),
             ("plain", "no TLS on this hop"),
             ("wg", "WireGuard: both prove keys"),
             ("lock", "the encryption is opened here"),
             ("card", "client certificate checked here"),
             ("gate", "built, off by default")]
    for k, (kind, label) in enumerate(items):
        if narrow:
            lx, ly = x, y + k * 30
        else:
            lx, ly = x + (k % 4) * 272, y + (k // 4) * 34
        if kind == "wg":
            f.path(f"M{lx} {ly} H{lx + 44}", stroke=SOFT, sw=16, cap="butt")
            f.path(f"M{lx} {ly} H{lx + 44}", stroke=ACC, sw=1.6, dash="2 4")
        elif kind == "lock":
            f.openlock(lx + 22, ly, 0.8)
        elif kind == "card":
            card(f, lx + 22, ly, s=0.85)
        elif kind == "gate":
            f.rect(lx + 7, ly - 11, 30, 22, 4, "none", INK, 1.6, dash="4 3")
        else:
            hop(f, f"M{lx} {ly} H{lx + 44}", kind)
        f.t(lx + 54, ly + 5, label, 14, 400, QUIET)
    return y + (6 * 30 if narrow else 34) + 20


def _status_line(f, x, y, stat, chars):
    for word, txt in stat:
        w = f.badge(x, y, word)
        if txt:
            tl = textwrap.wrap(txt, chars)
            f.lines(x + w + 10, y + 1.5, tl, 13.5, fill=QUIET)
            y += (len(tl) - 1) * 18
        y += 26
    return y


def _hop_item(f, x, y, h, chars, glyph=False):
    num, title, body, kind, stat = h
    f.num(x + 14, y + 8, num, 14)
    tx = x + 38
    f.t(tx, y + 14, title, 17, 700)
    yy = y + 22
    if glyph:
        gx = x + 38
        if kind == "wg":
            f.path(f"M{gx} {yy + 14} H{gx + 60}", stroke=SOFT, sw=16, cap="butt")
            f.path(f"M{gx} {yy + 14} H{gx + 60}", stroke=ACC, sw=1.6, dash="2 4")
        else:
            hop(f, f"M{gx} {yy + 14} H{gx + 60}", kind)
        if kind in ("server", "mutual"):
            f.openlock(gx + 74, yy + 14, 0.7)
        if kind == "mutual":
            card(f, gx + 104, yy + 14, s=0.8)
        yy += 30
    yy = f.lines(tx, yy + 18, textwrap.wrap(body, chars), 15)
    return _status_line(f, tx, yy + 6, stat, chars - 14)


def map_wide():
    f = Fig(1120, 1200, MAP_ALT, uid="mtm")
    f.t(24, 34, "Where each connection's encryption is opened, and where a certificate is checked", 20, 700)
    # the site
    f.rect(230, 62, 620, 428, 14, PAPER, INK, 2.4)
    f.t(248, 86, "ONE SITE · MACHINES ITS OWNER HOLDS", 13, 700, QUIET, mono=True, ls="0.8")
    # WireGuard band under the inter-site link (drawn first, so it lies under the hop)
    f.path("M640 316 H760 V228 H900", stroke=SOFT, sw=22, cap="butt")
    f.lines(742, 240, ["inside a", "WireGuard", "tunnel"], 13.5, 1.26, fill=QUIET, anchor="end")
    # nodes
    node(f, 20, 120, 140, 56, "a browser", ["a person"])
    node(f, 20, 400, 140, 56, "administrator", ["a laptop"])
    node(f, 262, 120, 150, 56, "front door", ["Traefik"])
    node(f, 470, 104, 170, 88, "web services", ["portal · sign-in (Ory)", "mesh control (NetBird)"])
    node(f, 700, 120, 130, 56, "database", ["PostgreSQL"])
    node(f, 262, 300, 150, 56, "a program", ["publishes, reads"])
    node(f, 470, 300, 170, 56, "data router", ["zenohd"], fill=SOFT)
    node(f, 690, 380, 140, 64, "edge router", ["one per partner"], fill=SOFT)
    node(f, 900, 200, 200, 56, "data router", ["another site"], fill=SOFT)
    node(f, 900, 380, 200, 64, "partner's router", ["another owner"])
    # the off-by-default gate at the front door
    f.rect(262, 190, 150, 44, 7, "none", INK, 1.6, dash="4 3")
    f.t(337, 208, "card check,", 13.5, 400, QUIET, "middle")
    f.t(337, 225, "client-cert gate", 13.5, 400, QUIET, "middle")
    # 1 browser -> front door: TLS, server only
    hop(f, "M160 148 H248", "server")
    f.openlock(262, 148, 0.85)
    f.num(206, 130, "1", 11)
    # 2 front door -> web services: plain
    hop(f, "M412 148 H470", "plain")
    f.num(441, 130, "2", 11)
    # 3 web services -> database: plain
    hop(f, "M640 148 H700", "plain")
    f.num(670, 130, "3", 11)
    # 4 program -> router: mutual
    hop(f, "M412 328 H456", "mutual")
    f.openlock(470, 328, 0.85)
    card(f, 470, 362)
    f.num(436, 310, "4", 11)
    # 5 router <-> other site: mutual, both check
    hop(f, "M640 316 H760 V228 H886", "mutual")
    f.openlock(900, 228, 0.85)
    card(f, 900, 262)
    f.num(810, 210, "5", 11)
    # 6 partner -> edge -> router
    hop(f, "M900 412 H844", "mutual")
    f.openlock(830, 412, 0.85)
    card(f, 830, 446)
    f.num(866, 394, "6", 11)
    hop(f, "M690 412 H555 V370", "mutual")
    card(f, 555, 370)
    # 7 the mesh, as a label on the band; 8 SSH
    f.num(652, 252, "7", 11)
    hop(f, "M160 428 H222", "ssh", arrow=True)
    f.key(193, 446, 0.8, INK)
    f.num(193, 410, "8", 11)
    f.t(244, 428, "to every machine", 13.5, 400, QUIET)
    # legend
    y = _legend(f, 24, 528)
    # the numbered list, in two columns
    y += 28
    f.path(f"M24 {y} H1096", stroke=RULE, sw=1.2)
    y += 26
    cols, ys = [24, 580], [y, y]
    for k, h in enumerate(HOPS):
        c = k % 2
        if k % 2 == 0 and k:
            ys = [max(ys)] * 2
        ys[c] = _hop_item(f, cols[c], ys[c], h, 60) + 18
    f.h = round(max(ys) + 4)
    return f.svg()


def _site_narrow(f, top):
    """The same map, folded to one column for a phone. Returns the bottom."""
    n = dict(size=15, subsize=14)
    o = top          # every y below is relative to the top of this drawing
    node(f, 14, o, 190, 52, "a browser", ["a person"], **n)
    node(f, 260, o, 190, 52, "administrator", ["a laptop"], **n)
    f.rect(52, o + 70, 360, 470, 14, PAPER, INK, 2.4)
    f.t(196, o + 96, "ONE SITE", 13, 700, QUIET, mono=True, ls="0.8")
    # WireGuard band under the inter-site link
    f.path(f"M262 {o + 346} V{o + 372} H112 V{o + 576}", stroke=SOFT, sw=22, cap="butt")
    node(f, 66, o + 110, 150, 56, "front door", ["Traefik"], **n)
    node(f, 252, o + 110, 146, 56, "web services", ["portal, sign-in"], **n)
    f.rect(66, o + 180, 150, 44, 7, "none", INK, 1.6, dash="4 3")
    f.t(141, o + 198, "card check,", 14, 400, QUIET, "middle")
    f.t(141, o + 216, "client-cert gate", 14, 400, QUIET, "middle")
    node(f, 252, o + 200, 146, 56, "database", ["PostgreSQL"], **n)
    node(f, 66, o + 290, 150, 56, "a program", ["publishes, reads"], **n)
    node(f, 252, o + 290, 146, 56, "data router", ["zenohd"], fill=SOFT, **n)
    node(f, 252, o + 420, 146, 60, "edge router", ["one per partner"], fill=SOFT, **n)
    node(f, 14, o + 576, 196, 56, "data router", ["another site"], fill=SOFT, **n)
    node(f, 254, o + 576, 196, 56, "partner's router", ["another owner"], **n)
    # 1 browser -> front door
    hop(f, f"M141 {o + 52} V{o + 96}", "server")
    f.openlock(141, o + 110, 0.8)
    f.num(164, o + 74, "1", 11)
    # 8 administrator -> every machine
    hop(f, f"M355 {o + 52} V{o + 66}", "ssh", arrow=True)
    f.num(378, o + 92, "8", 11)
    # 2 front door -> web services; 3 web services -> database
    hop(f, f"M216 {o + 138} H252", "plain")
    f.num(234, o + 120, "2", 10)
    hop(f, f"M325 {o + 166} V{o + 200}", "plain")
    f.num(345, o + 183, "3", 10)
    # 4 program -> router
    hop(f, f"M216 {o + 318} H240", "mutual")
    f.openlock(252, o + 318, 0.75)
    card(f, 252, o + 352, s=0.85)
    f.num(232, o + 298, "4", 10)
    # 5 router -> another site, inside the tunnel
    hop(f, f"M262 {o + 346} V{o + 372} H112 V{o + 562}", "mutual")
    f.openlock(112, o + 576, 0.75)
    f.num(90, o + 470, "5", 10)
    f.lines(124, o + 408, ["inside a", "WireGuard", "tunnel"], 14, 1.25, fill=QUIET)
    f.num(90, o + 420, "7", 10)
    # 6 partner -> edge -> router
    hop(f, f"M352 {o + 576} V{o + 494}", "mutual")
    f.openlock(352, o + 480, 0.75)
    card(f, 384, o + 480, s=0.85)
    f.num(374, o + 540, "6", 10)
    hop(f, f"M300 {o + 420} V{o + 360}", "mutual")
    card(f, 300, o + 360, s=0.85)
    return o + 632


def map_narrow():
    f = Fig(464, 1800, MAP_ALT, narrow=True, uid="mtmn")
    f.lines(14, 30, ["Where each connection's encryption", "is opened, and where a certificate", "is checked"], 19, 1.3, weight=700)
    y = _site_narrow(f, 104)
    y = _legend(f, 14, y + 36, narrow=True) + 22
    f.path(f"M14 {y} H450", stroke=RULE, sw=1.2)
    y += 24
    for h in HOPS:
        y = _hop_item(f, 8, y, h, 50, glyph=True) + 16
    f.h = round(y)
    return f.svg()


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
          "the program's certificate chains to a root in its bundle, goat's own authority and on a goatlite site also SPIRE, and its access rules read "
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
        "The program's certificate chains to a root in the router's bundle: goat's own authority, and on a goatlite site also SPIRE.",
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
        "The program's certificate chains to a root in the router's bundle: goat's own authority, and on a goatlite site also SPIRE.",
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
     "data routers of goatlite sites, refreshed every 15 minutes"),
    ("A partner's authority",
     ["the partner's own CA", "on our edge router only,", "never on a core router"],
     [("<agreed name>", ["server and client · 90 days", "goatbuilder federate rotate"])],
     "that partner's edge router alone"),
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
             "is added to the bundle of a goatlite site's data router every 15 minutes. A partner's own authority signs its 90-day peering "
             "certificate and is trusted by that partner's edge router alone, never by a core router. A public authority, "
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
    f.lines(24, y, ["A data router trusts goat's own authority; on a goatlite site, SPIRE as well. Its access rules match the certificate's name,",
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
    y = f.lines(14, y - 20, textwrap.wrap("A data router trusts goat's own authority; on a goatlite site, SPIRE as well. Its access rules match the "
                                          "certificate's name, not its issuer, so a partner's root is kept off it: added there, that "
                                          "root could issue any name the rules allow.", 54), 15, fill=QUIET)
    f.h = round(y + 10)
    return f.svg()


# ---- the FIPS boundary ----------------------------------------------------------------------------
# (zone title, [(component, lines, status word or None)])
FIPS = [
    ("In a validated module", [
        ("Data router, FIPS image", ["AWS-LC FIPS 3.1.0,", "CMVP certificates 5298, 5314", "X25519MLKEM768 inside the boundary",
                                     "on every site built with goatlite,", "goatbuilder's standard setup;", "the deploy fails outside FIPS mode"], "in use"),
    ]),
    ("Module present, no claim made", [
        ("Partner IPsec edge", ["strongSwan on Ubuntu Pro", "fips-updates; a claim only once", "an operator records a certificate"], "built"),
        ("Small-computer image", ["OpenSSL 3.5.9 FIPS provider,", "loaded beside the default,", "not enforced; no certificate", "number recorded"], "built"),
    ]),
    ("Not a validated module", [
        ("Mesh tunnels: WireGuard", ["ChaCha20-Poly1305 and Curve25519", "are not FIPS-approved; a written", "waiver, decision record 0607"], "in use"),
        ("Front door, sign-in, mesh control", ["Traefik, oauth2-proxy, Ory, NetBird,", "SPIRE: stock Go builds, FIPS", "mode not turned on"], "in use"),
        ("Programs, tools and the relay", ["aws-lc-rs without FIPS, or ring;", "a session's validated end", "is the router's end only"], "in use"),
    ]),
]
FIPS_DESIGNED = ["the sign-in service, Ory, built with a validated Go toolchain (decision record 0411)",
                 "encryption of granted data streams (grant-crypto) on the validated AWS-LC module, through its fips feature",
                 "validated OpenSSL (Ubuntu Pro FIPS) on the simple boundary node's host (decision record 1263)"]

FIPS_ALT = ("Which of goat's cryptography runs in a FIPS 140-3 validated module. In a validated module: the data router's FIPS "
            "image, built on AWS-LC FIPS 3.1.0 (CMVP certificates 5298 and 5314), with the X25519MLKEM768 key exchange inside "
            "the boundary; in use on every site built with goatlite, goatbuilder's standard setup, and the deploy fails if the module did not start in FIPS "
            "mode; the role's own default image is not the FIPS image. Module present, no claim made: the partner IPsec edge, strongSwan on Ubuntu Pro fips-updates; and the "
            "small-computer image, whose OpenSSL 3.5.9 FIPS provider is loaded but not enforced. Not a validated module: the "
            "WireGuard mesh tunnels, whose algorithms are not FIPS-approved and are covered by a written waiver; Traefik, "
            "oauth2-proxy, Ory, NetBird and SPIRE, stock Go builds; and the programs, tools and relay, on aws-lc-rs without FIPS "
            "or ring. Designed: the sign-in service (Ory) built with a validated Go toolchain, grant-crypto's encryption on the "
            "validated AWS-LC module, and validated OpenSSL on the simple boundary node's host.")


def _fips_item(f, x, y, w, comp, size=14.5, chars=None):
    name, lines, word = comp
    h = 40 + len(lines) * 19 + 30
    f.rect(x, y, w, h, 8, PANEL, INK, 2)
    f.t(x + 14, y + 26, name, 15.5, 700)
    f.lines(x + 14, y + 48, lines, size, 1.31, fill=QUIET)
    f.badge(x + 14, y + h - 14, word)
    return y + h


def fips_wide():
    f = Fig(1120, 900, FIPS_ALT, uid="mtf")
    f.t(24, 34, "Which crypto runs in a FIPS 140-3 validated module", 20, 700)
    xs, w = [24, 386, 748], 348
    bottoms = []
    for k, (zone, items) in enumerate(FIPS):
        x = xs[k]
        f.rect(x - 8, 58, w + 16, 10, 3, ACC if k == 0 else (SOFT if k == 1 else RULE), "none", 0)
        f.t(x, 98, zone, 18, 700)
        y = 116
        if k == 0:     # one session, drawn: only the router's end is in the module
            for it in items:
                y = _fips_item(f, x, y, w, it) + 22
            f.t(x, y + 6, "One session, two ends:", 15, 700)
            f.circle(x + 52, y + 52, 15, PAPER, INK, 2.4)
            f.circle(x + w - 52, y + 52, 15, ACC, INK, 2.4)
            f.path(f"M{x + 68} {y + 52} H{x + w - 68}", stroke=ACC, sw=4.2)
            f.t(x + 52, y + 90, "program", 14.5, 400, QUIET, "middle")
            f.t(x + 52, y + 108, "not validated", 14.5, 700, INK, "middle")
            f.t(x + w - 52, y + 90, "router", 14.5, 400, QUIET, "middle")
            f.t(x + w - 52, y + 108, "validated", 14.5, 700, INK, "middle")
            y += 118
        else:
            for it in items:
                y = _fips_item(f, x, y, w, it) + 16
        bottoms.append(y)
    y = max(bottoms) + 18
    f.t(24, y, "Designed, not built", 16, 700)
    y += 14
    for k, s in enumerate(FIPS_DESIGNED):
        x = xs[k]
        f.rect(x, y, w, 56, 8, "none", INK, 1.6, dash="6 5")
        for j, ln in enumerate(textwrap.wrap(s, 38)):
            f.t(x + 14, y + 23 + j * 19, ln, 14.5, 400, INK)
    f.h = round(y + 72)
    return f.svg()


def fips_narrow():
    f = Fig(464, 2200, FIPS_ALT, narrow=True, uid="mtfn")
    f.lines(14, 30, ["Which crypto runs in a FIPS 140-3", "validated module"], 19, 1.3, weight=700)
    y = 92
    for k, (zone, items) in enumerate(FIPS):
        f.rect(8, y - 22, 448, 8, 3, ACC if k == 0 else (SOFT if k == 1 else RULE), "none", 0)
        f.t(14, y + 6, zone, 17, 700)
        y += 22
        for it in items:
            y = _fips_item(f, 8, y, 448, it) + 14
        if k == 0:
            f.circle(44, y + 26, 14, PAPER, INK, 2.4)
            f.circle(420, y + 26, 14, ACC, INK, 2.4)
            f.path(f"M60 {y + 26} H404", stroke=ACC, sw=4.2)
            f.t(44, y + 62, "program: not validated", 14.5, 400, INK)
            f.t(420, y + 62, "router: validated", 14.5, 400, INK, "end")
            y += 80
        y += 34
    f.t(14, y, "Designed, not built", 16, 700)
    y += 14
    for s in FIPS_DESIGNED:
        ls = textwrap.wrap(s, 50)
        h = 22 + len(ls) * 19
        f.rect(8, y, 448, h, 8, "none", INK, 1.6, dash="6 5")
        f.lines(22, y + 24, ls, 14.5)
        y += h + 10
    f.h = round(y + 6)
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
    s = scene(
        "mtls", "Mutual TLS", "The data fabric checks both ends; the front door checks one",
        "mutual TLS (mTLS), TLS termination, client certificates, SPIFFE, FIPS 140-3",
        "With ordinary TLS only the server shows a certificate. The site learns who you are later, from a password.",
        "With mutual TLS both ends show one, like two guards checking each other's pass. goat's data routers and partner links "
        "require it. The web front door does not; the mesh tunnel under every link proves both machines' keys.",
        "You can see where each connection is opened, and which ones prove who is on the other end.",
        [("in use", "Data router: a client certificate on every link, access by the certificate's name"),
         ("in use", "Front door: the web proxy (Traefik) opens TLS and asks for no client certificate; the person signs in after"),
         ("built", "Partner links: mutual TLS at an edge router that trusts only that partner's certificate authority"),
         ("built", "Sign-in with a national ID or military smart card, and a client-certificate gate at the front door, both off by default"),
         ("in use", "A data router on a FIPS 140-3 validated module, on every site built with goatbuilder's standard setup (goatlite)"),
         ("designed", "FIPS 140-3 validated cryptography for the sign-in service (Ory), for encrypting a data stream so only the machines granted it can read it (grant-crypto), and for the simple boundary node's host. Today only the data router uses a validated module")],
        "{F1}", mark())
    w, n = figure_wide(), figure_narrow()
    more = ('    <figure class="full"><div class="frame">' + w[1] + "\n" + n[1] + '</div></figure>\n'
            '    <figure class="full"><div class="frame">' + w[2] + "\n" + n[2] + '</div></figure>\n'
            '    <figure class="full"><div class="frame">' + w[3] + "\n" + n[3] + '</div></figure>\n'
            '    <p class="more"><a href="notes/#mtls">Every hop with its configuration file, every certificate with its lifetime, and the FIPS detail.</a></p>\n')
    s = s.replace("{F1}", w[0] + "\n" + n[0])
    return s.replace("  </div>\n</section>", more + "  </div>\n</section>")


# ---- the notes page: the expert layer --------------------------------------------------------------
def L(label, path, a, b=None):
    b = b or a
    return f'<a href="{REPO}/blob/{COMMIT}/{path}#L{a}' + (f"-L{b}" if b != a else "") + f'"><code>{esc(label)}</code></a>'


def notes():
    z = "ops/ansible/roles/goat-zenoh/templates/config.json5.j2"
    edge = "ops/ansible/roles/goat-zenoh-edge/templates/config.json5.j2"
    acme = "ops/ansible/templates/traefik-acme/mgmt-dynamic.yml.j2"
    return f"""<section id="mtls"><h2>Mutual TLS, hop by hop</h2>
<p>Read from goatcore at commit <a href="{REPO}/commit/{COMMIT}"><code>{COMMIT[:8]}</code></a> of 7 December 2026. A client certificate is required on every link to the data router (zenohd), and on the router-to-router link where a goatnet has two or more sites. A partner link requires one at its edge router. No other hop checks a client certificate by default. Where the role's default and what goatlite renders for a site differ, both are given.</p>
<div class="tw"><table>
<tr><th>Hop</th><th>TLS opened by</th><th>Client certificate</th><th>Issuer</th><th>Crypto</th><th>Configuration</th></tr>
<tr><td>1 Browser to front door</td><td>Traefik on the management host; on a site reached from the internet a cloud relay forwards TCP to it and holds no key</td><td>none by default; the person signs in through oauth2-proxy and Ory</td><td>Let's Encrypt, DNS-01, on internet sites; goat's own authority on LAN sites</td><td>Go <code>crypto/tls</code>, upstream Traefik v3.7.16; minimum TLS 1.2 on internet sites</td><td>{L("tls.options.default", acme, 133, 139)}<br>{L("dnschallenge=true", "ops/ansible/templates/traefik-acme/docker-compose.acme.yml.j2", 86)}<br>{L("relay: TLS passthrough", "ops/ansible/templates/haproxy-ingress.cfg.j2", 1, 7)}</td></tr>
<tr><td>1a Smart-card sign-in (off by default)</td><td>nginx</td><td>required on the sign-in paths; 403 unless verified against an enabled PKI profile</td><td>the PKIs listed in <code>ops/identity/sovereign-pkis.yaml</code></td><td>OpenSSL in the nginx image</td><td>{L("ssl_verify_client", "ops/ansible/roles/icam-mtls-proxy/templates/nginx.conf.j2", 21, 30)}<br>{L("icam_mtls_proxy_enabled: false", "ops/ansible/roles/icam-mtls-proxy/defaults/main.yml", 10)}</td></tr>
<tr><td>1b Public client-certificate gate (off by default)</td><td>Traefik on its own machines</td><td><code>RequireAndVerifyClientCert</code>; TLS 1.3</td><td>goat's own authority</td><td>Go <code>crypto/tls</code></td><td>{L("clientAuthType", "ops/ansible/roles/goat-public-mtls-crutch/templates/traefik-dynamic.yml.j2", 14, 22)}<br>{L("crutch_tier_enabled: false", "ops/ansible/roles/goat-public-mtls-crutch/defaults/main.yml", 13)}</td></tr>
<tr><td>2 Front door to web services</td><td>none: plain HTTP or h2c on the container network</td><td>none</td><td>none</td><td>none</td><td>{L('url: "http://kratos:4433"', acme, 1112, 1153)}</td></tr>
<tr><td>3 Web services to database</td><td>none</td><td>none; a password (scram-sha-256)</td><td>none</td><td>none; between machines, the WireGuard tunnel</td><td>{L("sslmode=disable", "ops/ansible/roles/ory/templates/ory/hydra.yaml.j2", 31)}</td></tr>
<tr><td>4 Program to data router</td><td>zenohd, TLS on port 7447; QUIC off</td><td>required: <code>enable_mtls: true</code>, chain to <code>ca-root-cert.pem</code></td><td>goat's own authority; on a goatlite site SPIRE as well, appended to the same bundle. The role's default bundle holds goat's own authority alone</td><td>rustls on aws-lc-rs; on the FIPS image, aws-lc-fips-sys (AWS-LC FIPS 3.1.0)</td><td>{L("listen_certificate … enable_mtls", z, 223, 254)}<br>{L("goat_zenoh_extra_ca_paths: []", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 11, 15)}<br>{L("goatlite: the SPIRE root", "ops/scripts/goatlite-render.py", 1047, 1058)}<br>{L("goat_zenoh_quic_enabled: false", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 209)}</td></tr>
<tr><td>5 Router to router, between sites</td><td>the listening router; the dialing router presents <code>connect_certificate</code></td><td>required where a goatnet has two or more sites: rendered only when <code>goat_zenoh_connect_endpoints</code> is set (empty by default), and join-node refuses a joining site that sets none (GB-602) or a dialed site that sets none (GB-508); subject <code>router-peer</code> matches CN <code>goat-zenoh-router</code></td><td>goat's own authority</td><td>as hop 4</td><td>{L("connect_certificate", z, 231, 240)}<br>{L("router-peer", z, 1715, 1718)}<br>{L("goat_zenoh_connect_endpoints: []", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 190, 196)}<br>{L("GB-602", "ops/scripts/join-readiness.py", 278)}</td></tr>
<tr><td>6 Partner to edge router</td><td>a zenohd edge router, one per partner, deployed by <code>goatbuilder federate</code></td><td>required; the partner's authority is the only root on the listener; exact CN; <code>close_link_on_expiration: true</code></td><td>each side's own authority; 90-day leaves, <code>serverAuth,clientAuth</code></td><td>as hop 4</td><td>{L("root_ca_certificate … close_link_on_expiration", edge, 81, 96)}<br>{L("partner-peer", edge, 340, 342)}<br>{L("DAYS=90", "ops/federation/standup/mint-peering-leaves.sh", 113)}</td></tr>
<tr><td>7 Machine to machine</td><td>not TLS: WireGuard, set up by NetBird</td><td>none; both ends prove their WireGuard keys</td><td>each machine makes its own key pair</td><td>ChaCha20-Poly1305, Curve25519, BLAKE2s</td><td>{L("intra-mesh data plane: intentional non-FIPS", "docs/adr/0103-crypto-boundary-discipline.md", 62)}</td></tr>
<tr><td>7a Mesh relay</td><td>goat-relay, its own TLS</td><td>none: <code>with_no_client_auth()</code>; admission by HMAC token</td><td>self-signed by default; Let's Encrypt when set</td><td>rustls on ring</td><td>{L("with_no_client_auth", "goat-relay/src/listener/quic.rs", 763)}<br>{L("rustls, ring", "goat-relay/Cargo.toml", 22, 23)}</td></tr>
<tr><td>8 Administrator to machine</td><td>not TLS: sshd</td><td>none; listed public keys, no SSH certificate authority</td><td>none</td><td>OpenSSH</td><td>{L("admin_authorized_keys", "ops/ansible/group_vars/all.yml", 406)}</td></tr>
</table></div>
<h3>The certificates</h3>
<div class="tw"><table>
<tr><th>Certificate</th><th>Key and lifetime</th><th>Names</th><th>Issued by</th></tr>
<tr><td>goat's own authority</td><td>ECDSA P-256, 10 years, path length 0: it signs leaves directly</td><td><code>&lt;site&gt; goatlite CA</code></td><td><code>ca-init</code>; the key is an age-encrypted file, or on a YubiKey PIV slot ({L("ca-init", "ops/scripts/mint-site-certs.sh", 231, 234)}, {L("MaxPathLen: 0", "ops/enrollment/x509ca/root.go", 84, 90)}). Where the portal mints vendor certificates, the encrypted key and its age identity are on the portal host ({L("portal_ca_key_src", "ops/ansible/roles/goat-zenoh-portal/defaults/main.yml", 241, 245)}). A joining site's machines are given the founder site's root ({L("join_founder_site", "crates/goatbuilder/src/joinnode.rs", 3315)})</td></tr>
<tr><td>Data router</td><td>ECDSA P-256, 1 year; <code>serverAuth,clientAuth</code></td><td>CN <code>goat-zenoh-router</code>; DNS names, the mesh address, 127.0.0.1</td><td><code>cert-sign</code> from the manifest ({L("--validity 1 year", "ops/enrollment/cmd/cert-sign/main.go", 68)}, {L("router leaf", "ops/enrollment/manifests/TEMPLATE-certs.yaml", 61, 68)})</td></tr>
<tr><td>A program</td><td>Ed25519, 1 year; <code>clientAuth</code> ({L("--key-type auto", "ops/enrollment/cmd/cert-sign/main.go", 73)})</td><td>CN such as <code>fabric-health-trial-peer</code> ({L("fabric-health", "ops/enrollment/manifests/TEMPLATE-certs.yaml", 87, 90)}); a URI SAN <code>urn:goat:&lt;site&gt;:infra:…</code> is minted and not read by the rules</td><td><code>cert-sign</code>; a vendor's leaf is minted by the portal</td></tr>
<tr><td>SPIRE authority and identities</td><td>authority rotated within 90 days; identities 1 hour; agents 15 days</td><td><code>spiffe://&lt;site&gt;.&lt;zone&gt;/…</code></td><td>the site's SPIRE server, join-token attestation ({L("spire_default_svid_ttl", "ops/ansible/roles/spire/defaults/main.yml", 39, 42)}, {L('NodeAttestor "join_token"', "ops/ansible/roles/spire/templates/server.conf.j2", 59)}); on a goatlite site its authority is appended to the router's bundle and refreshed every 15 minutes ({L("goatlite: spire.yml", "ops/scripts/goatlite-render.py", 1047, 1058)}, {L("extra trust roots", "ops/ansible/roles/goat-zenoh/tasks/main.yml", 495, 514)}, {L("spire_trust_sync_interval", "ops/ansible/roles/spire/defaults/main.yml", 52)}); join-node refuses a joining site that leaves this out (GB-465, {L("site_spire_undeclared", "crates/goatbuilder/src/joinnode.rs", 940, 944)})</td></tr>
<tr><td>Peering leaf</td><td>90 days; <code>serverAuth,clientAuth</code></td><td>the CN agreed with the partner</td><td>each side's own authority; replaced by <code>goatbuilder federate rotate … leaves</code></td></tr>
<tr><td>Front door, internet sites</td><td>Let's Encrypt lifetime</td><td>the site's public name</td><td>Let's Encrypt, DNS-01; never used to grant access (decision record 1140)</td></tr>
</table></div>
<h3>What the data router's rules read</h3>
<p>zenohd 1.9.0 matches a subject by <code>cert_common_names</code>, <code>link_protocols</code>, <code>interfaces</code>, <code>usernames</code> or <code>zids</code>; it has no matcher for a URI SAN ({L("MATCHER-SYNTAX", z, 614, 623)}). The default permission is deny. Who may read depends on the identity model:</p>
<ul>
<li><b>On a goatlite site</b> (<code>zenoh_identity_model: per-uuid-slot-pool</code>, {L("goatlite-render.py", "ops/scripts/goatlite-render.py", 778, 787)}): read and write go to named certificates only. Each slot's subject names its current certificate, and the fabric-wide readers are listed by name in <code>zenoh_universal_read_cns</code>. A certificate that chains to the bundle and has no grant of its own reads nothing, and an earlier certificate of a reassigned slot is refused ({L("trial-peer-read, slot pool", z, 1606, 1634)}; test {L("rr3p-check.py", "ops/ansible/roles/goat-zenoh/tests/rr3p-check.py", 1, 15)}).</li>
<li><b>The role's default</b> (<code>zenoh_identity_model: "per-vendor"</code>, {L("defaults", "ops/ansible/roles/goat-zenoh/defaults/main.yml", 331)}): the subject <code>trial-peer-read</code> is any peer on a TLS link, so every certificate that chains to the bundle may read the whole fabric ({L("trial-peer-read, per-vendor", z, 1653, 1657)}); writes are granted to one CN at a time.</li>
</ul>
<p>The rules cannot see who issued a certificate, so any root in a router's bundle can issue any name the rules allow ({L("F-424", "ops/ci/check-per-partner-trust-isolation.sh", 4, 8)}). A partner's root is therefore kept off the core routers and goes on the edge router for that partner, and a check in CI fails when an edge trust file holds more than one partner's authority ({L("check-per-partner-trust-isolation.sh", "ops/ci/check-per-partner-trust-isolation.sh", 1, 14)}).</p>
<h3>Where no client certificate is checked</h3>
<ul>
<li>The front door, Traefik, by default. Smart-card sign-in (national ID and military cards) and the public client-certificate gate are built and off by default.</li>
<li>The front door to the web services, and the web services to PostgreSQL: no TLS at all on these hops.</li>
<li>The mesh relay: TLS without client authentication; admission by token.</li>
<li>SSH: public keys.</li>
</ul>
</section>
<section id="fips"><h2>FIPS 140-3</h2>
<p>One transport runs in a validated module: the data router on the FIPS image, which every site built with goatlite, goatbuilder's standard setup runs. Every other hop uses a library that is not a validated module, or algorithms that are not FIPS-approved.</p>
<div class="tw"><table>
<tr><th>Component</th><th>Crypto</th><th>Validated module</th><th>Where</th></tr>
<tr><td>Data router, FIPS image <code>zenoh-pqc-fips</code></td><td>rustls <code>fips</code> → aws-lc-rs <code>fips</code> → aws-lc-fips-sys 0.13.11, which is AWS-LC FIPS 3.1.0</td><td>yes: CMVP 5298 (dynamic), 5314 (static), with ML-KEM in the boundary. It is the fleet pin, and goatlite sets <code>goat_zenoh_fips_variant: true</code> for every site it renders; the role's own default image is the non-FIPS <code>zenoh-pqc</code>. The deploy fails unless the router logs that the module is active. X25519MLKEM768 is offered first under SP 800-56C rev2; a classical client falls back to P-256</td><td>{L("Dockerfile.fips", "ops/zenoh/pqc-image/Dockerfile.fips", 1, 9)}<br>{L("fleet pin", "ops/pins/fleet-pins.yaml", 109, 118)}<br>{L("goatlite: goat_zenoh_fips_variant", "ops/scripts/goatlite-render.py", 790, 791)}<br>{L("FIPS boot marker", "ops/ansible/roles/goat-zenoh/tasks/main.yml", 1150, 1160)}<br>{L("negotiation", "docs/design/zenoh-pqc-tls.md", 207, 214)}</td></tr>
<tr><td>Programs and tools on the data fabric</td><td>aws-lc-rs without FIPS, or ring</td><td>no: the validated end of a session is the router's end only</td><td>{L("decision record 1086", "docs/adr/1086-pqc-adoption-pattern.md", 40, 42)}</td></tr>
<tr><td>Front door, Traefik</td><td>Go <code>crypto/tls</code>, upstream image</td><td>no; no Go FIPS mode set. The role's TLS 1.3 list names ChaCha20-Poly1305, which is not FIPS-approved, and Go does not apply a TLS 1.3 suite list</td><td>{L("cipherSuites", "ops/ansible/roles/traefik/templates/dynamic.yml.j2", 14, 23)}</td></tr>
<tr><td>oauth2-proxy, Ory, NetBird, SPIRE</td><td>Go, upstream images</td><td>no. Ory on a validated Go module is designed</td><td>{L("decision record 0411", "docs/adr/0411-ory-idp-mvp.md", 135, 137)}</td></tr>
<tr><td>Mesh tunnels</td><td>WireGuard: ChaCha20-Poly1305, Curve25519, BLAKE2s</td><td>no: the algorithms are not FIPS-approved; a written waiver</td><td>{L("decision record 0607", "docs/adr/0607-wireguard-fips-waiver.md", 30, 50)}</td></tr>
<tr><td>Mesh relay</td><td>rustls on ring</td><td>no</td><td>{L("Cargo.toml", "goat-relay/Cargo.toml", 22, 23)}</td></tr>
<tr><td>Small-computer image</td><td>OpenSSL 3.5.9 FIPS provider, built from the release (commit <code>b2f18a5c2</code>, #2543)</td><td>loaded and activated beside the default provider, with no <code>default_properties</code>, so a program that asks for no provider can still use a non-approved algorithm; no certificate number is recorded. sshd is limited to approved algorithms</td><td>{L("OSSL_FIPS_VERSION", "ops/rpi-base-image/05-enable-fips.sh", 114, 117)}<br>{L("activate = 1", "ops/rpi-base-image/05-enable-fips.sh", 194, 200)}</td></tr>
<tr><td>Partner IPsec edge</td><td>strongSwan <code>openssl</code> plugin on Ubuntu Pro <code>fips-updates</code></td><td>no claim until an operator records a CMVP certificate</td><td>{L("peering_edge_cmvp_certificate", "ops/ansible/roles/goat-peering-edge/defaults/main.yml", 246, 254)}<br>{L("aesni, aes disabled", "ops/ansible/roles/goat-peering-edge/defaults/main.yml", 236, 240)}</td></tr>
<tr><td>Grant encryption</td><td>RustCrypto</td><td>no; a <code>fips</code> feature on aws-lc-fips is designed</td><td>{L("grant-crypto-sdk.md", "docs/design/grant-crypto-sdk.md", 67)}</td></tr>
<tr><td>Simple boundary node</td><td>strongSwan on stock Ubuntu 24.04</td><td>no; a validated OpenSSL on the boundary host is designed</td><td>{L("decision record 1263", "docs/adr/1263-simple-boundary-node-partner-ipsec-gateway-fails-closed-and-real-data-needs-a-validated-module.md", 156, 157)}</td></tr>
</table></div>
<p>What stands between goat and a validated module on every hop: the WireGuard mesh, whose algorithms are not on the approved list, so no change of library fixes it; the stock Go builds; the clients and the relay on ring or non-FIPS aws-lc-rs; plain HTTP and plain PostgreSQL inside a site, which have no TLS to validate.</p>
</section>"""
