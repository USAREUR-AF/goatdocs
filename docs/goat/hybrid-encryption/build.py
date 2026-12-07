#!/usr/bin/env python3
"""Write docs/goat/hybrid-encryption/index.html: how one message is encrypted once for many recipients.

  python3 -I docs/goat/hybrid-encryption/build.py           # write index.html
  python3 -I docs/goat/hybrid-encryption/build.py --check   # fail if index.html is not current

The page is one self-contained file. Its text is in this script, its drawings are fixed-layout SVG
written by figures.py beside it, and every size it states for age is computed by figures.py from
the age format (age-encryption.org/v1). The sample header in AGE_SAMPLE was written by age 1.2.1
encrypting the five bytes "hello" to three throwaway X25519 keys. Standard library only.
"""
import html
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE / "index.html"
GC = "https://github.com/USAREUR-AF/goatcore/blob/main/"

# The header of a real age file: `age -r <k1> -r <k2> -r <k3>` over "hello". The keys were made
# for this sample and discarded; the 37-byte binary payload follows the last line.
AGE_SAMPLE = """age-encryption.org/v1
-> X25519 z8dqMGD95GTFxxdUdkrftAkFYudpW4g2+HLi/VAs5Uk
O24CyBfPqn1gAJ5Y5wtqxsMQ0WXKAgZTYF9FZRgnixA
-> X25519 vsiGILfOc7O4pcZs+UDR/TiDZ8wsU8FX8DHjkjA3nCM
uIi9yi4BRQ1R70FJCpGjUdpmI3p3H1AaARCOyWLvgHY
-> X25519 wzLy5AdJjVqGb2towfwmqVFOEPIiu8CmSy+/USV+pxc
Kat6rTNGKR1+1Zd+RzRyBcmVvK/PA4SFtk5oPghlbAo
--- YrDWkGXQI7ZgeAM+KgBQtx4bhqkRc1w6qV/V8SibKrQ"""
AGE_SAMPLE_TOTAL = 401   # bytes of the whole file, header and payload

# The page's glossary, one entry per term: (term, what it stands for or None, its meaning in one
# sentence, the id of the section or table row that covers it or None, the spellings that mark it).
# It writes the "Words used here" list, the term cards' data block, and the term marks: the first
# use of each term in the text, and in each figure, becomes a term that opens a card.
GLOSSARY = [
    ("AAD", "Additional authenticated data, or associated data",
     "Data an AEAD authenticates but does not encrypt, such as a header.", "aead", ["AAD", "associated data"]),
    ("AEAD", "Authenticated encryption with associated data",
     "A symmetric cipher whose 16-byte tag fails if any byte of the ciphertext or the associated data has changed.",
     "aead", ["AEAD"]),
    ("AES-256-GCM", "AES with a 256-bit key in Galois/Counter Mode",
     "NIST's AEAD (SP 800-38D), with a 32-byte key, 12-byte nonce and 16-byte tag; goat's payload and wrap cipher.",
     "aead", ["AES-256-GCM"]),
    ("age", "A file encryption tool; format age-encryption.org/v1",
     "A widely used open-source tool whose files are envelopes: one stanza per recipient, a header MAC, then the payload.",
     "age", ["age"]),
    ("ChaCha20-Poly1305", "The ChaCha20 cipher with the Poly1305 authenticator",
     "The AEAD of RFC 8439, fast in software on any processor; age uses it.", "aead",
     ["ChaCha20-Poly1305", "ChaCha20Poly1305"]),
    ("Ciphertext (ct)", None, "Encrypted data; on this page usually followed by its 16-byte tag.", None, ["ct"]),
    ("Content key", None,
     "The random key that encrypts one message or stream once; also called CEK, DEK, file key or session key.",
     "idea", ["content key"]),
    ("DEK", "Data-encryption key", "goat's name for the content key: one 32-byte key per release set and generation.",
     "goat", ["DEK"]),
    ("DEM", "Data encapsulation mechanism", "The symmetric half of a hybrid scheme, in practice an AEAD.", "kem-dem",
     ["DEM"]),
    ("Diffie-Hellman", "Key agreement, after Whitfield Diffie and Martin Hellman",
     "Each party combines its own private key with the other's public key, and both get the same secret.", "share",
     ["Diffie-Hellman"]),
    ("ECDH", "Elliptic-curve Diffie-Hellman", "Diffie-Hellman on an elliptic curve such as P-256 or X25519.", "share",
     ["ECDH"]),
    ("ECDSA", "Elliptic Curve Digital Signature Algorithm",
     "The signature on goat's key bundle, on P-256 over SHA-256.", "goat", ["ECDSA"]),
    ("Encap, Decap", "Encapsulate, decapsulate",
     "A KEM's two operations: Encap(pk) makes a secret and its encapsulation; Decap(sk, enc) recovers the secret.",
     "kem-dem", ["Encap", "Decap"]),
    ("Encapsulation (enc)", None,
     "The public output of a KEM, sent to the recipient, from which only the private key recovers the shared secret.",
     "kem-dem", ["enc"]),
    ("Envelope encryption", None,
     "Another name for hybrid encryption: the data under one key, that key wrapped per recipient.", "idea",
     ["envelope encryption"]),
    ("Ephemeral key (epk)", None, "A key pair made for one wrap or message and then erased.", "share",
     ["ephemeral", "epk"]),
    ("Generation (gen)", None, "In goat, one data key of a release set; a change of members starts a new generation.",
     "members", ["generation", "gen"]),
    ("Harvest now, decrypt later", None, "Recording ciphertext today to decrypt it once a quantum computer exists.",
     "pq", ["harvest now, decrypt later"]),
    ("HKDF", "HMAC-based key derivation function, RFC 5869",
     "Extracts a uniform key from a secret, then expands it into keys for named purposes.", "share",
     ["HKDF-SHA256", "HKDF-SHA-256", "HKDF"]),
    ("HMAC", "Hash-based message authentication code, RFC 2104",
     "A keyed hash; unlike an AEAD tag, it commits to its key.", "aead", ["HMAC-SHA-256", "HMAC"]),
    ("HPKE", "Hybrid Public Key Encryption, RFC 9180",
     "A KEM, a KDF and an AEAD combined into one standard per-recipient operation.", "hpke", ["HPKE"]),
    ("KDF", "Key derivation function",
     "Turns a shared secret into one or more keys for named purposes; on this page, HKDF.", "kem-dem", ["KDF"]),
    ("KEK", "Key-encryption key", "The key derived for one recipient that wraps the content key.", "share", ["KEK"]),
    ("KEM", "Key encapsulation mechanism",
     "Makes a random shared secret and an encapsulation that only the private key's holder can turn back into it.",
     "kem-dem", ["KEM"]),
    ("Key agreement", None,
     "Two parties compute the same secret from their own private key and the other's public key.", "share",
     ["key agreement"]),
    ("Key bundle", None, "In goat, the signed list of one generation's DEK wrapped to every member.", "goat",
     ["key bundle", "KeyBundle"]),
    ("Key transport", None, "Encrypting the content key itself under the recipient's public key, as RSA-OAEP does.",
     "row-rsa-oaep", ["key transport"]),
    ("MAC", "Message authentication code",
     "A value computed with a secret key that shows the data was not changed by anyone without that key.", "bind",
     ["MAC"]),
    ("ML-KEM", "Module-Lattice-Based Key-Encapsulation Mechanism, FIPS 203",
     "The standard post-quantum KEM, in three sizes: 512, 768 and 1024.", "pq", ["ML-KEM"]),
    ("ML-KEM-768", "Module-Lattice-Based Key-Encapsulation Mechanism (FIPS 203), the middle of its three sizes",
     "A 1,184-byte public key, a 1,088-byte ciphertext and a 32-byte shared secret; the size TLS and age use, and goat's suite v2, which is built and stays off until its draft revision is pinned.",
     "row-ml-kem-768", ["ML-KEM-768"]),
    ("Nk, Nn, Nt, Nh", "Length names in RFC 9180",
     "The AEAD's key, nonce and tag lengths and the KDF's hash-output length, in bytes.", "hpke",
     ["Nk", "Nn", "Nt", "Nh"]),
    ("Nonce", "Number used once", "A value that must never repeat under the same key; the AEADs here take 12 bytes.",
     "aead", ["nonce"]),
    ("OAEP", "Optimal asymmetric encryption padding, RFC 8017",
     "RSA's randomized encryption padding; with SHA-256 it leaves 190 of a 2048-bit key's 256 bytes for the message.",
     "row-rsa-oaep", ["OAEP"]),
    ("P-256", "The NIST elliptic curve P-256",
     "The curve of goat's certificate keys and of its v1 wrap; approved for FIPS use.", "goat", ["P-256"]),
    ("pkR, pkS, pkE, skE", "Key names in RFC 9180",
     "pk a public key, sk a private key; R the recipient, S the sender, E the ephemeral key pair.", "hpke",
     ["pkR", "pkS", "pkE", "skE"]),
    ("Private key, public key", None,
     "A key pair: the public key locks or verifies and can be shared; the private key unlocks or signs and never "
     "leaves its owner.", "why", ["public key", "private key"]),
    ("Release set (rs)", None, "In goat, the audience a data owner grants a stream to.", "goat", ["release set", "rs"]),
    ("RSA", "Rivest-Shamir-Adleman", "Public-key encryption and signatures whose security rests on factoring.",
     "row-rsa-oaep", ["RSA"]),
    ("RSA-OAEP", "RSA encryption with OAEP padding, RFC 8017",
     "Key transport: the content key itself is encrypted under the recipient's RSA public key.", "row-rsa-oaep",
     ["RSA-OAEP"]),
    ("SHA3-256", "Secure Hash Algorithm 3 with a 256-bit output, FIPS 202",
     "The hash the X-Wing combiner and goat's v2 combiner use.", "pq", ["SHA3-256"]),
    ("Shared secret (ss)", None, "The secret a KEM or a key agreement produces on both sides; it is never sent.",
     "share", ["shared secret", "ss"]),
    ("Stanza", None, "In age, one recipient's entry in the header.", "age", ["stanza"]),
    ("Suite", None, "The identifier naming the algorithms a structure uses; goat binds it into every AAD.", "goat",
     ["suite"]),
    ("Tag", "Authentication tag", "The 16-byte value an AEAD appends; a wrong key or any changed byte makes it fail.",
     "aead", ["tag"]),
    ("TLS", "Transport Layer Security", "The protocol that encrypts network connections, HTTPS among them.", None,
     ["TLS"]),
    ("Wrap", None, "To encrypt one key under another, with an AEAD or a key-wrap algorithm.", "kem-dem",
     ["wrap", "wrapped"]),
    ("wct", "Wrapped ciphertext", "goat's field for a wrapped DEK: the 32-byte key and its 16-byte tag.", "goat",
     ["wct"]),
    ("X25519", "Diffie-Hellman on Curve25519, RFC 7748",
     "Key agreement with 32-byte keys and a 32-byte shared value.", "share", ["X25519", "Curve25519"]),
    ("X-Wing", "A hybrid KEM of X25519 and ML-KEM-768, draft-connolly-cfrg-xwing-kem",
     "Combines the two secrets with SHA3-256, so the result holds while either one is unbroken.", "pq", ["X-Wing"]),
]

# Terms with a page of their own: its card and its "Words used here" entry link to it.
TERM_PAGES = {
    "Diffie-Hellman": ("../diffie-hellman/", "The Diffie-Hellman page"),
    "ECDH": ("../elliptic-curves/", "The elliptic-curve page"),
    "X25519": ("../elliptic-curves/", "The elliptic-curve page"),
    "Harvest now, decrypt later": ("../quantum-and-llms/", "The quantum and AI threat page"),
}


def term_tables():
    """The alias pattern, alias -> term, and term -> native tooltip, from GLOSSARY."""
    key, tip = {}, {}
    for term, x, m, _, aliases in GLOSSARY:
        tip[term] = f"{term}: {x}" if x else f"{term}: {m}"
        for a in aliases:
            if a in key:
                raise SystemExit(f"glossary: {a!r} marks both {key[a]!r} and {term!r}")
            key[a] = term

    def pat(a):
        a = re.escape(a)
        return f"[{a[0]}{a[0].upper()}]{a[1:]}" if a[0].islower() else a
    rx = re.compile(r"(?<![\w-])(" + "|".join(pat(a) for a in sorted(key, key=len, reverse=True)) + r")(?![\w-])")
    return rx, key, tip


TAG = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][\w-]*)([^>]*)>", re.S)
NO_MARK = {"head", "script", "style", "svg", "h1", "h2", "h3", "a", "code", "pre", "th", "title", "nav", "button"}
NO_MARK_CLASS = re.compile(r'class="[^"]*\b(num|kicker|layer)\b')
VOID = {"meta", "link", "br", "img", "input", "hr", "source", "wbr"}


def mark_terms(page, rx, key, tip):
    """Wrap the first use of each glossary term in the text in a term element (never in a heading, link or code)."""
    out, pos, stack, seen = [], 0, [], set()

    def wrap(text):
        res, at = [], 0
        for m in rx.finditer(text):
            k = key.get(m.group(0)) or key.get(m.group(0)[:1].lower() + m.group(0)[1:])
            if k in seen:
                continue
            seen.add(k)
            res.append(text[at:m.start()])
            res.append(f'<span class="term" data-term="{html.escape(k)}" title="{html.escape(tip[k])}">{m.group(0)}</span>')
            at = m.end()
        res.append(text[at:])
        return "".join(res)

    for m in TAG.finditer(page):
        text = page[pos:m.start()]
        out.append(text if any(skip for _, skip in stack) else wrap(text))
        out.append(m.group(0))
        pos = m.end()
        if m.group(2) is None:
            continue
        close, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if close:
            while stack and stack.pop()[0] != name:
                pass
        elif name not in VOID and not attrs.rstrip().endswith("/"):
            stack.append((name, name in NO_MARK or bool(NO_MARK_CLASS.search(attrs))))
    out.append(page[pos:] if any(skip for _, skip in stack) else wrap(page[pos:]))
    return "".join(out)


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CSS = """
/* Layout: the goat pages' field-map sheet, set as a reading page. Two colors carry meaning everywhere:
   green is the symmetric tool (the content key and what it locks), blue is the public-key tool
   (recipient keys and the locked copies of the content key). System fonts only; light and dark. */
:root {
  --paper: #f1f2e8; --panel: #fafbf3; --ink: #1b2118; --quiet: #525a4a; --rule: #d3d6c4; --line: #7f8770;
  --accent: #1c6a3d; --on-accent: #ffffff; --code-bg: #e8eadb;
  --sym: #1c6a3d; --sym-soft: #d9e8d3; --asym: #2b5c95; --asym-soft: #dde6f2;
  --mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
  color-scheme: light dark;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #12160f; --panel: #1a2016; --ink: #e6e9da; --quiet: #a7ae98; --rule: #2f3728; --line: #7d866e;
    --accent: #74cf93; --on-accent: #0e140c; --code-bg: #0d110b;
    --sym: #4fae73; --sym-soft: #1a3223; --asym: #5a92dd; --asym-soft: #172538;
  }
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
body { margin: 0; background: var(--paper); color: var(--ink); font: 18px/1.62 var(--sans); }
a { color: var(--accent); text-underline-offset: 3px; }
.wrap { max-width: 760px; margin: 0 auto; padding: 0 20px; }
.hero { padding: 36px 0 24px; }
.kicker { font-size: 14px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); font-weight: 700; margin: 0 0 10px; }
h1 { font: 700 34px/1.18 var(--sans); margin: 0 0 16px; letter-spacing: -.01em; }
.lede { font-size: 20px; line-height: 1.5; color: var(--quiet); margin: 0 0 20px; }
.btns { display: flex; flex-wrap: wrap; gap: 10px; margin: 0 0 8px; }
.btn { display: inline-block; padding: 10px 16px; border-radius: 999px; border: 1.5px solid var(--accent); text-decoration: none; font-weight: 600; font-size: 16px; }
.btn.fill { background: var(--accent); color: var(--on-accent); }
figure { margin: 22px 0 18px; }
figure .sheet { background: var(--panel); border: 1px solid var(--rule); border-radius: 16px; padding: 10px; }
figcaption { font-size: 15px; color: var(--quiet); margin-top: 8px; }
section { padding: 34px 0 10px; border-top: 1px solid var(--rule); }
.num { font: 700 14px/1 var(--sans); letter-spacing: .08em; text-transform: uppercase; color: var(--accent); margin: 0 0 8px; }
h2 { font: 700 27px/1.22 var(--sans); margin: 0 0 12px; letter-spacing: -.005em; }
h3 { font: 700 19px/1.3 var(--sans); margin: 26px 0 8px; }
p, ol, ul { margin: 0 0 16px; }
p, li, td, th, dd, figcaption, h1, h2, h3 { text-wrap: pretty; }
li { margin: 0 0 6px; }
code, .mono { font-family: var(--mono); font-size: .86em; }
code { background: var(--code-bg); padding: 1px 5px; border-radius: 4px; overflow-wrap: anywhere; }
dfn { font-style: normal; font-weight: 700; }
.layer { display: inline-block; font-size: 13px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--quiet); border: 1px solid var(--rule); border-radius: 999px; padding: 1px 10px; margin: 0 0 10px; }
.short { background: var(--panel); border: 1px solid var(--rule); border-radius: 14px; padding: 14px 18px; margin: 6px 0 20px; }
.short b { display: block; font-size: 13px; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); margin-bottom: 2px; }
.short p { margin: 0; }
.tw { overflow-x: auto; margin: 0 0 20px; border: 1px solid var(--rule); border-radius: 12px; background: var(--panel); }
table { border-collapse: collapse; width: 100%; font-size: 16px; line-height: 1.45; }
th, td { text-align: left; vertical-align: top; padding: 9px 12px; border-bottom: 1px solid var(--rule); }
tr:last-child td { border-bottom: none; }
th { font-size: 14px; letter-spacing: .03em; color: var(--quiet); font-weight: 700; }
td.n { white-space: nowrap; font-variant-numeric: tabular-nums; }
pre { margin: 0 0 6px; background: var(--code-bg); border: 1px solid var(--rule); border-radius: 12px; padding: 14px 16px; overflow-x: auto; font: 14px/1.5 var(--mono); }
.status { list-style: none; padding: 0; margin: 0 0 20px; }
.status li { display: grid; grid-template-columns: 7.2em 1fr; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--rule); margin: 0; }
.status li:last-child { border-bottom: none; }
.status b { font-size: 14px; letter-spacing: .04em; text-transform: uppercase; padding-top: 2px; }
.status .on b { color: var(--sym); }
.status .off b { color: var(--quiet); }
dl.words dt { font-weight: 700; margin-top: 14px; }
dl.words dd { margin: 2px 0 0; color: var(--quiet); }
footer { border-top: 1px solid var(--rule); margin-top: 30px; padding: 22px 0 40px; font-size: 15px; color: var(--quiet); }
footer a { margin-right: 16px; }
@media (min-width: 760px) {
  body { font-size: 19px; }
  h1 { font-size: 44px; }
  h2 { font-size: 31px; }
  .hero { padding-top: 52px; }
}
@media (max-width: 420px) { .status li { grid-template-columns: 1fr; gap: 2px; } }
/* figures: fixed-layout SVG from figures.py, colored by these classes only */
svg.viz { display: block; width: 100%; height: auto; font-family: var(--sans); }
svg .t { fill: var(--ink); } svg .tq { fill: var(--quiet); } svg .ton { fill: var(--on-accent); }
svg .mono { font-family: var(--mono); }
svg .halo { paint-order: stroke fill; stroke: var(--panel); stroke-width: 5px; stroke-linejoin: round; }
svg .bx { fill: var(--panel); stroke: var(--line); stroke-width: 1.25; }
svg .bs { fill: var(--sym-soft); stroke: var(--sym); stroke-width: 1.5; }
svg .ba { fill: var(--asym-soft); stroke: var(--asym); stroke-width: 1.5; }
svg .bxa { fill: var(--sym-soft); stroke: var(--sym); stroke-width: 1.5; }
svg .bxd { fill: none; stroke: var(--line); stroke-width: 1.5; stroke-dasharray: 6 5; }
svg .chip { fill: var(--paper); stroke: var(--line); stroke-width: 1.25; }
svg .chipa { fill: var(--asym-soft); stroke: var(--asym); stroke-width: 1.25; }
svg .bar { fill: var(--asym); }
svg .ln { fill: none; stroke: var(--line); stroke-width: 1.5; }
svg .lnd { fill: none; stroke: var(--line); stroke-width: 1.5; stroke-dasharray: 5 5; }
svg .ls { fill: none; stroke: var(--sym); stroke-width: 2; }
svg .lsd { fill: none; stroke: var(--sym); stroke-width: 2; stroke-dasharray: 2 6; stroke-linecap: round; }
svg .la { fill: none; stroke: var(--asym); stroke-width: 2; }
svg .rule { fill: none; stroke: var(--rule); stroke-width: 1.25; }
svg .grid { fill: none; stroke: var(--rule); stroke-width: 1; }
svg .axis { fill: none; stroke: var(--line); stroke-width: 1.25; }
svg .seriesa { fill: none; stroke: var(--sym); stroke-width: 2.5; stroke-linejoin: round; }
svg .seriesb { fill: none; stroke: var(--asym); stroke-width: 2.5; stroke-linejoin: round; }
svg .pta { fill: var(--sym); stroke: var(--panel); stroke-width: 2; }
svg .ptb { fill: var(--asym); stroke: var(--panel); stroke-width: 2; }
svg .pta:hover, svg .ptb:hover { stroke: var(--ink); }
svg .fl { fill: var(--line); } svg .fs { fill: var(--sym); } svg .fa { fill: var(--asym); } svg .fi { fill: var(--ink); }
svg .ks { fill: none; stroke: var(--sym); stroke-width: 2.4; stroke-linecap: round; }
svg .ka { fill: none; stroke: var(--asym); stroke-width: 2.2; }
svg .dotg { fill: var(--sym); }
svg .doto { fill: var(--panel); stroke: var(--ink); stroke-width: 2; }
svg .stopbar { fill: none; stroke: var(--ink); stroke-width: 3; stroke-linecap: round; }
/* term cards: a dotted underline marks a term; hover, focus or tap opens its card. Nothing moves the layout. */
.term { text-decoration: underline dotted; text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: help; border-radius: 3px; }
.term:hover, .term[aria-expanded="true"] { text-decoration-style: solid; }
.term:focus { outline: none; }
.term:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
svg .term { text-decoration: underline dotted; }
/* in a figure the hue stays: green and blue keep their meaning, so a term is marked by a grey band behind it */
svg .term:hover, svg .term:focus-visible, svg .term[aria-expanded="true"] { text-decoration: underline; paint-order: stroke fill; stroke: var(--rule); stroke-width: 7px; stroke-linejoin: round; }
svg .term:focus-visible { outline-color: var(--ink); }
#term-card { position: absolute; z-index: 20; left: 0; top: 0; width: max-content; max-width: min(340px, calc(100vw - 16px)); background: var(--panel); color: var(--ink); border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px 12px; box-shadow: 0 6px 24px rgb(0 0 0 / .2); font: 15px/1.45 var(--sans); }
#term-card[hidden], #term-back[hidden] { display: none; }
#term-card:focus { outline: none; }
#term-card p { margin: 0; }
#term-card .tc-x { display: block; color: var(--quiet); font-size: 14px; }
#term-card .tc-m { margin: 4px 0 0; }
#term-card a { display: inline-block; margin-top: 6px; font-size: 14px; font-weight: 600; }
#term-card a + a { margin-left: 14px; }
#term-back { position: fixed; z-index: 21; right: 16px; bottom: max(16px, env(safe-area-inset-bottom, 0px)); padding: 10px 16px; border-radius: 999px; border: 1.5px solid var(--accent); background: var(--accent); color: var(--on-accent); font: 600 15px/1.2 var(--sans); cursor: pointer; box-shadow: 0 4px 16px rgb(0 0 0 / .2); }
#term-back:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.term-flash { outline: 3px solid var(--accent); outline-offset: 4px; border-radius: 4px; animation: term-flash 3s ease-out forwards; }
tr.term-flash > td { background: color-mix(in srgb, var(--accent) 16%, transparent); animation: term-flash-bg 3s ease-out forwards; }
@keyframes term-flash { 0%, 70% { outline-color: var(--accent); } 100% { outline-color: transparent; } }
@keyframes term-flash-bg { 0%, 70% { background: color-mix(in srgb, var(--accent) 16%, transparent); } 100% { background: transparent; } }
[data-term-target]:focus { outline: none; }
@media (prefers-reduced-motion: reduce) { .term-flash, tr.term-flash > td { animation: none; } }
@media print { .term { text-decoration: none; } svg .term { text-decoration: none; } #term-card, #term-back { display: none !important; } }
"""

# Term cards: one script, no library. The terms carry a native tooltip (title) for a reader without
# script; with script the card replaces it. The card is a tooltip on hover or focus and a dialog
# once pinned by a click, a tap, Enter or Space. "Go to section" pushes a history entry, so the
# browser's Back returns; the floating button restores the same scroll position.
CARD_JS = r"""
(() => {
  const data = JSON.parse(document.getElementById('glossary-data').textContent);
  const card = document.getElementById('term-card'), back = document.getElementById('term-back');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let cur = null, pinned = false, hideT = 0, backT = 0, backY = null, backTerm = null, arriving = false, quiet = null;
  const terms = document.querySelectorAll('.term');
  terms.forEach(t => {
    t.removeAttribute('title');
    const tip = t.querySelector(':scope > title');
    if (tip) tip.remove();
    t.setAttribute('tabindex', '0');
    t.setAttribute('role', 'button');
    t.setAttribute('aria-expanded', 'false');
  });
  const termOf = n => n && n.closest ? n.closest('.term') : null;
  function where(id) {
    const el = document.getElementById(id);
    if (!el) return null;
    const sec = el.closest('section'), num = sec && sec.querySelector('.num');
    return num ? num.textContent : null;
  }
  function fill(t) {
    const k = t.dataset.term, d = data[k];
    card.replaceChildren();
    const h = document.createElement('p'), b = document.createElement('b');
    h.id = 'term-card-h'; b.textContent = k; h.append(b);
    if (d.x) { const x = document.createElement('span'); x.className = 'tc-x'; x.textContent = d.x; h.append(x); }
    const m = document.createElement('p');
    m.className = 'tc-m'; m.textContent = d.m;
    card.append(h, m);
    const label = d.a && where(d.a);
    if (label) {
      const a = document.createElement('a');
      a.href = '#' + encodeURIComponent(d.a); a.textContent = 'Go to section ' + label;
      a.addEventListener('click', e => { e.preventDefault(); go(d.a, t); });
      card.append(a);
    }
    if (d.p) {
      const p = document.createElement('a');
      p.href = d.p[0]; p.textContent = d.p[1];
      card.append(p);
    }
  }
  function place(t) {
    const r = t.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = innerHeight;
    const cw = card.offsetWidth, ch = card.offsetHeight;
    const x = Math.max(8, Math.min(r.left + r.width / 2 - cw / 2, vw - cw - 8));
    let y = r.bottom + 8;
    if (y + ch > vh - 8 && r.top - ch - 8 > 8) y = r.top - ch - 8;
    card.style.left = (x + scrollX) + 'px';
    card.style.top = (y + scrollY) + 'px';
  }
  function show(t, pin) {
    clearTimeout(hideT);
    if (cur && cur !== t) close(false);
    cur = t; pinned = pin;
    fill(t);
    card.setAttribute('role', pin ? 'dialog' : 'tooltip');
    if (pin) card.setAttribute('aria-labelledby', 'term-card-h'); else card.removeAttribute('aria-labelledby');
    t.setAttribute('aria-describedby', 'term-card');
    t.setAttribute('aria-expanded', String(pin));
    card.hidden = false;
    place(t);
  }
  function close(refocus) {
    clearTimeout(hideT);
    if (!cur) return;
    const t = cur;
    cur = null; pinned = false; card.hidden = true;
    t.removeAttribute('aria-describedby');
    t.setAttribute('aria-expanded', 'false');
    if (refocus) { quiet = t; t.focus({ preventScroll: true }); }
  }
  const later = () => { clearTimeout(hideT); hideT = setTimeout(() => { if (!pinned) close(false); }, 200); };
  function pin(t, byKey) {
    if (cur === t && pinned && !byKey) { close(false); return; }
    show(t, true);
    if (byKey) (card.querySelector('a') || card).focus({ preventScroll: true });
  }
  document.addEventListener('pointerover', e => {
    if (e.pointerType !== 'mouse') return;
    const t = termOf(e.target);
    if (t && !pinned) show(t, false);
    else if (t || card.contains(e.target)) clearTimeout(hideT);
  });
  document.addEventListener('pointerout', e => {
    if (e.pointerType !== 'mouse' || !cur) return;
    const to = e.relatedTarget;
    if (to && (to === cur || cur.contains(to) || card.contains(to))) return;
    if (termOf(e.target) || card.contains(e.target)) later();
  });
  document.addEventListener('pointerdown', e => {
    if (cur && !card.contains(e.target) && !termOf(e.target)) close(false);
  });
  document.addEventListener('click', e => {
    const t = termOf(e.target);
    if (t) { e.preventDefault(); pin(t, false); }
  });
  document.addEventListener('focusin', e => {
    const t = termOf(e.target);
    if (t && t === quiet) { quiet = null; return; }
    if (t && t.matches(':focus-visible') && !(pinned && cur === t)) show(t, false);
  });
  document.addEventListener('focusout', () => {
    setTimeout(() => {
      const a = document.activeElement;
      if (cur && a !== cur && !card.contains(a)) close(false);
    }, 0);
  });
  document.addEventListener('keydown', e => {
    const t = termOf(e.target);
    if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pin(t, true); return; }
    if (e.key === 'Escape' && cur) {
      const a = document.activeElement;
      close(a === cur || card.contains(a));
      return;
    }
    if (e.key === 'Tab' && cur && card.contains(e.target)) {
      const t0 = cur;
      if (e.shiftKey) e.preventDefault();
      close(false);
      t0.focus({ preventScroll: true });
    }
  });
  addEventListener('resize', () => { if (cur) place(cur); });
  function hideBack() { back.hidden = true; clearTimeout(backT); backT = 0; }
  function go(id, t) {
    const target = document.getElementById(id);
    if (!target) return;
    const y = scrollY;
    history.replaceState(Object.assign({}, history.state, { termY: y }), '');
    history.pushState({ termAt: id }, '', '#' + id);
    close(false);
    backY = y; backTerm = t;
    const sec = target.matches('section');
    const flash = sec ? target.querySelector('h2') : target;
    arriving = true;
    target.scrollIntoView({ block: sec ? 'start' : 'center', behavior: reduce.matches ? 'auto' : 'smooth' });
    const done = () => { arriving = false; };
    addEventListener('scrollend', done, { once: true });
    setTimeout(done, 1500);
    flash.classList.remove('term-flash');
    void flash.offsetWidth;
    flash.classList.add('term-flash');
    setTimeout(() => flash.classList.remove('term-flash'), 3200);
    if (!target.hasAttribute('tabindex')) { target.setAttribute('tabindex', '-1'); target.setAttribute('data-term-target', ''); }
    target.focus({ preventScroll: true });
    clearTimeout(backT); backT = 0;
    back.hidden = false;
  }
  addEventListener('scroll', () => {
    if (!back.hidden && !arriving && !backT) backT = setTimeout(hideBack, 20000);
  }, { passive: true });
  back.addEventListener('click', () => {
    if (history.state && history.state.termAt) { history.back(); return; }
    if (backY !== null) scrollTo({ top: backY, behavior: 'instant' });
    if (backTerm) backTerm.focus({ preventScroll: true });
    hideBack();
  });
  addEventListener('popstate', e => {
    const y = e.state && typeof e.state.termY === 'number' ? e.state.termY : null;
    if (y !== null) {
      scrollTo({ top: y, behavior: 'instant' });
      if (backTerm && document.contains(backTerm)) backTerm.focus({ preventScroll: true });
    }
    hideBack();
  });
})();
"""

GOAT_TREE = """<style>/* goat-tree: the same strip on every goat landing page, back to the catalogue of them all */
.goat-tree{font:600 13px/1.3 ui-monospace,"SF Mono",Menlo,Consolas,monospace;letter-spacing:.02em;padding:7px max(20px,env(safe-area-inset-left,0px));border-bottom:1px solid color-mix(in srgb,currentColor 18%,transparent);background:color-mix(in srgb,currentColor 5%,transparent)}
.goat-tree a{color:inherit;text-decoration:none}.goat-tree a:hover,.goat-tree a:focus-visible{text-decoration:underline;text-underline-offset:3px}
@media print{.goat-tree{display:none}}</style>"""


def fig(svg, caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'    <figure><div class="sheet">{svg}</div>{cap}</figure>'


def P(*xs):
    return "\n".join(f"    <p>{x}</p>" for x in xs)


def section(sid, num, title, *body, layer=None):
    lay = f'    <p class="layer">{layer}</p>\n' if layer else ""
    inner = "\n".join(body)
    return f"""
<section id="{sid}">
  <div class="wrap">
    <p class="num">{num}</p>
{lay}    <h2>{title}</h2>
{inner}
  </div>
</section>"""


def short(label, x):
    return f'    <div class="short"><b>{label}</b><p>{x}</p></div>'


def table(head, rows, num_cols=(), ids=None):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = []
    for n, r in enumerate(rows):
        tds = "".join(f'<td class="n">{c}</td>' if i in num_cols else f"<td>{c}</td>" for i, c in enumerate(r))
        rid = f' id="{ids[n]}"' if ids and n in ids else ""
        body.append(f"<tr{rid}>{tds}</tr>")
    return f'    <div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def ol(*xs):
    return "    <ol>\n" + "\n".join(f"      <li>{x}</li>" for x in xs) + "\n    </ol>"


def ul(*xs):
    return "    <ul>\n" + "\n".join(f"      <li>{x}</li>" for x in xs) + "\n    </ul>"


def render():
    F = load("figures")
    rx, key, tip = term_tables()
    F.TERM_RX, F.TERM_KEY, F.TERM_TIP = rx, key, tip
    copies, env = F.scale_points()
    one, ten = env[0][1], env[-1][1]
    stanza, hdr0 = F.AGE_X25519_STANZA, F.AGE_VERSION_LINE + F.AGE_MAC_LINE
    sample_header = F.AGE_VERSION_LINE + 3 * stanza + F.AGE_MAC_LINE
    sample_total = sample_header + F.AGE_NONCE + len("hello") + F.AGE_TAG
    if sample_total != AGE_SAMPLE_TOTAL or len(AGE_SAMPLE) + 1 != sample_header:
        raise SystemExit(f"age sample: computed {sample_total} B, header {sample_header} B; sample says "
                         f"{AGE_SAMPLE_TOTAL} B, header {len(AGE_SAMPLE) + 1} B")
    parts = []

    parts.append(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hybrid encryption: one message, encrypted once, for many readers</title>
<meta name="description" content="How envelope encryption works: a random content key encrypts the message once, and a small copy of that key is locked for each reader with public-key cryptography. Algorithms, byte layouts, and goat's grant-keyed encryption as the running example.">
{GOAT_TREE}
<style>{CSS}</style>
<link rel="preload" href="../../design-system/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../../design-system/sitenav.css">
<script src="../../design-system/sitenav.js" defer></script>
</head>
<body>
<!-- Written by docs/goat/hybrid-encryption/build.py from its own text and figures.py; edit those, then run the script. -->
<nav class="goat-tree" aria-label="goat pages"><a href="https://usareur-af.github.io/goatdocs/goat/pages/"><span aria-hidden="true">&larr;</span> All goat pages</a></nav>
<header class="sitenav" style="--sitenav-max: 760px; --sitenav-pad: 20px">
  <div class="sitenav__bar">
    <a class="sitenav__brand" href="../" aria-label="goat"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="square" aria-hidden="true"><path d="M24 22L12 18L6 28L10 40L18 44"/><path d="M40 22L52 18L58 28L54 40L46 44"/><path d="M24 22L26 38L32 48L38 38L40 22"/><path d="M28 30h2M34 30h2"/></svg><span>goat</span></a>
    <div class="sitenav__links">
      <nav class="sitenav__site" aria-label="Other pages"><a class="sitenav__link" href="../security/">goat security</a></nav>
    </div>
    <a class="sitenav__gh" href="https://github.com/USAREUR-AF/goatcore"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0c4.42 0 8 3.58 8 8a8.01 8.01 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82a7.6 7.6 0 0 0-4 0C3.49 1.13 2.82 1.35 2.82 1.35c-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A8 8 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/></svg><span>GitHub</span></a>
  </div>
</header>
<header class="hero">
  <div class="wrap">
    <p class="kicker">Hybrid encryption</p>
    <h1>One message, encrypted once, readable by many people.</h1>
    <p class="lede">The message is locked with a fresh random key. That key, a few dozen bytes, is then locked separately for each reader with that reader's public key. Every reader gets the same ciphertext and opens only their own small lock.</p>
    <div class="btns"><a class="btn fill" href="#why">Start reading</a><a class="btn" href="#kem-dem">For readers who know cryptography</a><a class="btn" href="#goat">How goat uses it</a></div>
{fig(F.idea_svg())}
  </div>
</header>""")

    parts.append(section("why", "1 · The problem", "Why not lock the whole message with each reader's public key?",
        P("There are two kinds of encryption, and each one alone fails at this job.",
          "<dfn>Symmetric encryption</dfn> uses one secret key to lock and to unlock. It is fast and handles a message of any length. Its weakness is the key itself: the sender and every reader must already share it, and getting it to them safely is the whole problem.",
          "<dfn>Public-key encryption</dfn> gives each person two keys. The <dfn>public key</dfn> can be handed to anyone and only locks. The <dfn>private key</dfn> never leaves its owner and is the only thing that unlocks. No secret needs to be shared beforehand. Its weaknesses are cost and size. One RSA operation with a 2048-bit key and the standard OAEP padding with SHA-256 can carry at most 190 bytes, and it costs far more computation per byte than symmetric encryption. The elliptic-curve method most systems use today, X25519, carries no message at all: two parties use it to agree on a 32-byte secret, and nothing more.",
          "Encrypting a message separately for each reader also means sending one full copy per reader. Ten readers of a one-megabyte file means ten megabytes."),
        fig(F.tools_svg(), "Each tool fails one row. Hybrid encryption uses each tool only where it is strong."),
        fig(F.scale_svg(), f"Computed from the file format of age, a widely used open-source file encryption tool (section 10 takes one of its files apart), for a 1 MiB message. Ten full copies: {copies[-1][1]:,} bytes. "
            f"One envelope for ten readers: {ten:,} bytes, {ten - one:,} bytes more than for one reader. "
            f"Hover a point for its value; the table below has the same numbers."),
        table(["Readers", "A full copy each", "One envelope", "Envelope overhead"],
              [(str(n), f"{c:,} B", f"{e:,} B", f"{e - F.MIB:,} B") for (n, c), (_, e) in zip(copies, env) if n in (1, 2, 5, 10)],
              num_cols=(1, 2, 3))))

    parts.append(section("idea", "2 · The idea", "Lock the message once with a random key, then lock that key for each reader",
        P("Hybrid encryption, also called <dfn>envelope encryption</dfn>, uses each tool for the one thing it does well.",
          "The sender makes a new random key for this one message: the <dfn>content key</dfn>. It is 16 or 32 bytes long and nobody has seen it before. The message is encrypted once, symmetrically, with that key.",
          "Then the sender takes each reader's public key and uses it to lock a copy of the content key. A locked copy of a 32-byte key is tens of bytes, so public-key cryptography is only ever asked to carry something small. The locked copies go in a list at the front of the message: the <dfn>header</dfn>.",
          "A reader looks through the header for the copy locked for them, unlocks it with their private key, and uses the content key to decrypt the message. The content key is then thrown away.",
          "Picture a strongbox holding the document, and one key to the strongbox. Copies of that key are put into small personal lockboxes, one for each person, and each lockbox opens only with that person's own key. The strongbox is sent once, with all the small lockboxes taped to its lid.")))

    dek_go = f'<a href="{GC}ops/grant-crypto/envelope/dek.go"><code>envelope/dek.go</code></a>'
    pqc_rs = f'<a href="{GC}ops/grant-crypto/sdk/core/src/pqc.rs"><code>sdk/core/src/pqc.rs</code></a>'
    parts.append(section("share", "3 · Sharing the key", "How the sender and a reader end up with the same secret without sending it",
        '    <p class="layer">In plain words</p>',
        P("Section 2 says each reader's copy of the content key is locked with that reader's public key. With the elliptic-curve methods most systems use today, the public key is not itself the lock. The sender and the reader first arrive at a secret number that only the two of them know, without ever sending it, and that number becomes the key to the small lock. This step is called <dfn>key agreement</dfn>.",
          "Each reader has a key pair: a private key that never leaves them, and a public key made from it that anyone may have. For every copy it locks, the sender makes a key pair of its own, used once and then erased. Combining one side's private key with the other side's public key gives a number, and the mathematics makes both combinations equal: the sender's private key with the reader's public key, and the reader's private key with the sender's public key. Only the two public keys cross the wire.",
          "Someone who records every public key still cannot compute that number. Making a public key from a private key takes a computer a fraction of a millisecond. Going back from a public key to its private key is out of reach for any existing computer, and no way is known to combine the two public keys into the shared number without one of the private keys.",
          "The sender then uses the shared number for one job only. A key derivation step turns it into a <dfn>key-encryption key</dfn>, and that key locks the 32-byte content key, adding a 16-byte check value that fails if anything was changed. The locked copy, 48 bytes, travels beside the sender's one-time public key. The reader repeats the combination on their side, derives the same key-encryption key and unlocks the content key. The sender erases its one-time private key, so nobody can recompute the number from the sender's side afterwards.",
          "A large quantum computer could do the going-back step. goat's post-quantum suite therefore adds a second way to arrive at a shared secret, ML-KEM, built on a different hard problem, and mixes both secrets into the key-encryption key, so an attacker has to break both. That suite is built and not yet switched on (section 11)."),
        fig(F.agree_svg(), "Both sides compute the same secret S; only the public keys E and R and the 48-byte locked content key travel. The letters are the ones the next paragraphs use."),
        '    <p class="layer">For cryptographers</p>',
        P("<b>One equation.</b> On an elliptic curve with base point <code>G</code>, a private key is a scalar and its public key the point that scalar multiplies <code>G</code> into: the sender's ephemeral pair is <code>e</code>, <code>E = e·G</code>, and the reader's static pair is <code>r</code>, <code>R = r·G</code>. Both sides reach <code>e·R = e·r·G = r·E</code>. With X25519 (RFC 7748) that is <code>X25519(esk, rpk) = X25519(rsk, epk)</code>. goat's v1 suite does the same on P-256, with the member's certificate key as <code>R</code>: the sender computes <code>eph.ECDH(recipient)</code> and the member <code>recipient.ECDH(ephPub)</code> (" + dek_go + ").",
          "<b>Why an observer cannot compute it.</b> Finding <code>e</code> from <code>E</code> is the elliptic-curve discrete-logarithm problem. Computing <code>e·r·G</code> from <code>E</code> and <code>R</code> alone is the computational Diffie-Hellman problem, which is no harder than the discrete logarithm and, for these curves, has no known attack better than solving it. The best known classical attack, Pollard's rho, takes about 2<sup>126</sup> group operations for X25519 and 2<sup>128</sup> for P-256. Shor's algorithm solves the discrete logarithm on a large quantum computer, which is the reason for the ML-KEM leg below.",
          "<b>From the shared value to the KEK.</b> The Diffie-Hellman output is a curve coordinate, not a uniform key, and nothing in it says which exchange it came from. It goes through HKDF (RFC 5869), which extracts a uniform key and expands it under a purpose label, and each format binds both public keys to the result, so a wrap cannot be presented as made for another recipient. They bind them in different places:"),
        table(["Format", "KEK derivation", "Where E and R are bound"],
              [("age, X25519", "<code>HKDF-SHA-256(X25519(e, R), salt = E ‖ R, \"age-encryption.org/v1/X25519\")</code>", "the HKDF salt"),
               ("HPKE, DHKEM", "<code>LabeledExpand(eae_prk, \"shared_secret\", kem_context)</code>", "<code>kem_context = enc ‖ pkR</code>"),
               ("goat <code>v1-ecdh-p256</code>", "<code>HKDF-SHA256(ECDH(e, R), salt empty, \"grant-crypto/dek-wrap/v1\", 32)</code>", "the wrap's associated data (AAD): <code>len8(suite) ‖ suite ‖ E ‖ R</code>"),
               ("goat <code>v2-x25519-mlkem768</code>", "<code>HKDF-SHA256(xwing_ss, salt empty, \"grant-crypto/dek-wrap/v2\", 32)</code>", "the combiner hash: <code>ct_X</code> is <code>E</code>, <code>pk_X</code> is <code>R</code>")]),
        P("The KEK is used once, to lock the 32-byte content key. In goat v1 that is AES-256-GCM, an AEAD (authenticated encryption with associated data, section 4), with a random 12-byte nonce, a value never repeated under one key, and the AAD above. It gives the 48-byte <code>wct</code>: the key and a 16-byte tag that fails if the key or any byte is wrong. A wrap moved to another member, given another ephemeral key or relabeled to another suite fails that tag (<a href=\"" + GC + "ops/grant-crypto/WIRE-FORMAT.md\"><code>WIRE-FORMAT.md</code></a>).",
          "<b>ML-KEM: encapsulation, not agreement.</b> ML-KEM (FIPS 203) is a KEM. <code>Encap(ek)</code> returns a fresh 32-byte secret and, for ML-KEM-768, a 1,088-byte ciphertext; <code>Decap(dk, ct)</code> returns the same secret. Only the ciphertext travels. Its security rests on the module learning-with-errors problem, for which no efficient quantum algorithm is known. A changed ciphertext raises no error: decapsulation returns an unrelated pseudorandom value (implicit rejection), so the wrap's tag fails instead. goat's v2 code wraps with <code>ek.encapsulate</code> and unwraps with <code>mlkem_dk.decapsulate</code> (" + pqc_rs + ").",
          "<b>The hybrid combiner.</b> v2 runs both legs for each member, X25519 from a fresh ephemeral key to the member's X25519 key and ML-KEM-768 to the member's ML-KEM key, and hashes the two secrets with the X25519 public values: <code>xwing_ss = SHA3-256(label ‖ ss_M ‖ ss_X ‖ ct_X ‖ pk_X)</code>, where the label is the six bytes <code>&#92;.//^&#92;</code>. The KEK then stays secret while either <code>ss_M</code> or <code>ss_X</code> does. The inputs are X-Wing's, but goat hashes the label first where the X-Wing draft hashes it last, so the outputs differ; v2 stays inert until the draft revision is pinned and the specification's test vectors gate it. With the public values inside the combiner, v2's wrap AAD is the suite identifier alone. v1 is the FIPS-capable suite; v2 is defense in depth beyond FIPS, never a FIPS-mode tier.",
          "<b>The contrast: RSA-OAEP key transport.</b> RSA-OAEP (RFC 8017) agrees on nothing. The sender picks <code>K</code> and encrypts it directly under the recipient's RSA public key, and only the private key's holder can decrypt it. Its security rests on the RSA problem, inverting <code>x ↦ x<sup>e</sup> mod n</code> without the factors of <code>n</code>, and OAEP's random padding makes two encryptions of the same <code>K</code> differ. The block is the size of the modulus, 256 bytes at 2048 bits, of which at most 190 can be <code>K</code> with SHA-256, and Shor's algorithm breaks it too. goat does not use RSA: a member's key comes from its certificate, and <code>RecipientFromCert</code> rejects a certificate whose key is not elliptic-curve (" + dek_go + ").")))

    parts.append(section("kem-dem", "4 · Two tools, one construction", "Public-key cryptography carries a key; symmetric cryptography carries the data",
        short("Sections 1 to 3 in brief", "A random key encrypts the message once. That key, a few dozen bytes, is then locked separately for each reader, under a key that only the sender and that reader can compute."),
        P("This construction is called <dfn>KEM/DEM</dfn>. Three terms first. <dfn>Diffie-Hellman</dfn> (<dfn>ECDH</dfn> when done on an elliptic curve such as X25519 or P-256) lets two parties who each hold a key pair compute the same secret from their own private key and the other's public key; <a href=\"#share\">section 3</a> shows why nobody else can. An <dfn>ephemeral</dfn> key pair is one made for a single message or wrap and then discarded. A <dfn>KDF</dfn> (key derivation function, here HKDF) turns a shared secret into one or more keys for named purposes.",
          "A <dfn>key encapsulation mechanism</dfn> (KEM) has three functions. <code>KeyGen()</code> makes a key pair. <code>Encap(pk)</code> makes a fresh random shared secret <code>ss</code> and an encapsulation <code>enc</code>; only <code>enc</code> is sent. <code>Decap(sk, enc)</code> gives back the same <code>ss</code>. The sender does not choose <code>ss</code>; the KEM does. ECDH with an ephemeral key is a KEM: <code>enc</code> is the ephemeral public key and <code>ss</code> is derived from the Diffie-Hellman value. ML-KEM is a KEM by design.",
          "A <dfn>data encapsulation mechanism</dfn> (DEM) is an <dfn>AEAD</dfn>, authenticated encryption with associated data: AES-256-GCM or ChaCha20-Poly1305. It encrypts any length under a key and a <dfn>nonce</dfn> (a value that must never repeat under that key), and appends a 16-byte <dfn>tag</dfn> that fails if any byte of the ciphertext, or of some unencrypted <dfn>associated data</dfn> (AAD) such as a header, has changed.",
          "For one recipient, <code>ss</code> could key the DEM directly. With many recipients each <code>Encap</code> gives a different <code>ss</code>, so one more layer is needed: the payload is encrypted under one content key <code>K</code>, and for each recipient <code>K</code> is <dfn>wrapped</dfn>, encrypted with an AEAD under a key-encryption key (KEK) derived from that recipient's <code>ss</code>. RSA-OAEP does it differently, by <dfn>key transport</dfn>: it encrypts <code>K</code> itself under the recipient's public key."),
        fig(F.kem_svg(), "Key transport puts the sender's key inside the public-key ciphertext. A KEM makes its own secret, and the content key is wrapped under a key derived from it."),
        P("The names differ between systems and mean the same thing: content-encryption key (CEK) in CMS and JOSE, data-encryption key (DEK) in key-management services and in goat, file key in age, session key in OpenPGP."),
        fig(F.wraps_svg(), "Bytes of key material one recipient adds, before text or JSON encoding: the KEM's encapsulation plus the wrapped key and its tag, or the RSA block. The payload is not repeated for anyone."),
        table(["Scheme", "Public key", "Sent per recipient", "What the recipient computes"],
              [("X25519 (RFC 7748) + HKDF", "32 B", "32 B ephemeral key + wrapped K", "X25519(sk, epk), then HKDF to a KEK"),
               ("ECDH P-256 + HKDF", "65 B uncompressed", "65 B ephemeral point + wrapped K", "ECDH(sk, epk), then HKDF to a KEK"),
               ("RSA-OAEP-2048 (RFC 8017)", "256 B modulus", "256 B, carries at most 190 B", "RSA decryption and OAEP decoding give K"),
               ("RSA-OAEP-3072", "384 B modulus", "384 B, carries at most 318 B", "the same"),
               ("ML-KEM-768 (FIPS 203)", "1,184 B", "1,088 B ciphertext + wrapped K", "Decap gives a 32 B secret, then a KEK"),
               ("X25519 + ML-KEM-768", "1,216 B", "1,120 B + wrapped K", "both, combined into one 32 B secret")],
              ids={2: "row-rsa-oaep"})))

    parts.append(section("encrypt", "5 · Encrypting", "Encrypting for three recipients, step by step",
        fig(F.encrypt_svg()),
        ol("<b>Generate the content key.</b> <code>K</code> is 32 bytes from the operating system's cryptographic random generator (16 in age). It exists only in memory.",
           "<b>Wrap <code>K</code> once per recipient.</b> For each public key <code>pk_i</code>: run <code>Encap(pk_i)</code> to get <code>enc_i</code> and <code>ss_i</code>; derive <code>KEK_i = HKDF(ss_i, context)</code>; compute <code>wrap_i = AEAD(KEK_i, K)</code>, which is 32 bytes of key and a 16-byte tag. The entry is <code>enc_i</code> and <code>wrap_i</code>, plus a key identifier if the format has one. Each wrap uses a fresh ephemeral key, so no two entries share a KEK.",
           "<b>Write the header.</b> A version or suite identifier, then the entries. Everything the reader will act on before decrypting belongs here.",
           "<b>Encrypt the payload once.</b> <code>ciphertext, tag = AEAD(K, nonce, AAD = header, message)</code>. Putting the header in the AAD, or computing a MAC over it with a key derived from <code>K</code>, ties this header to this payload. Long payloads are cut into chunks, each with its own tag, so a reader can check as it goes.",
           "<b>Erase <code>K</code></b> and send the header, the nonce, the ciphertext and the tag."),
        P("The cost: one pass of symmetric encryption over the payload, and one public-key operation per recipient. For a file of a megabyte and ten recipients the public-key work is ten small operations; the payload work is done once.")))

    parts.append(section("decrypt", "6 · Decrypting", "Decrypting as one of the recipients, with every check that can stop it",
        fig(F.decrypt_svg()),
        ol("<b>Find the entry.</b> Some formats label each entry with a key identifier (CMS, OpenPGP, goat's member id). Others do not (age's X25519 stanzas), and the reader tries to unwrap each entry in turn: a wrong entry fails its tag check, cheaply.",
           "<b>Decapsulate.</b> <code>ss = Decap(sk, enc)</code>, then the same KDF the sender used gives <code>KEK</code>.",
           "<b>Unwrap.</b> <code>K = AEAD-open(KEK, wrap)</code>. A wrong key or a forged entry fails the tag here, before <code>K</code> is ever used.",
           "<b>Check the header.</b> Verify the header MAC, or let the payload's AAD check do it in the next step. A changed header stops everything.",
           "<b>Decrypt and verify.</b> Open the payload chunk by chunk. Plaintext from a chunk whose tag fails is never released; a missing final chunk is detected because the last chunk is marked."),
        P("A failed tag is reported as one opaque error, without saying whether the key, a label or the bytes were wrong; a more specific error would tell an attacker which guess was closer.")))

    parts.append(section("aead", "7 · The symmetric half", "The AEAD: key, nonce, tag, and associated data",
        table(["", "AES-256-GCM", "ChaCha20-Poly1305"],
              [("Defined in", "NIST SP 800-38D", "RFC 8439"),
               ("Key", "32 B", "32 B"),
               ("Nonce", "12 B", "12 B"),
               ("Tag", "16 B", "16 B"),
               ("Fast on", "processors with AES instructions", "any processor, in software"),
               ("Random nonces per key", "at most 2<sup>32</sup> messages (SP 800-38D)", "the same bound applies: any 12-byte random nonce collides at that rate")]),
        P("The <dfn>nonce</dfn> must never repeat under the same key. Both ciphers turn the key and nonce into a keystream that is XORed with the message, so two messages under one key and nonce leak the XOR of the two plaintexts. Worse, the authentication breaks: from two GCM tags under a repeated nonce an attacker can solve for the hash key <code>H</code> and forge messages; with ChaCha20-Poly1305 the one-time Poly1305 key repeats, with the same result.",
          "Hybrid formats avoid the danger by design. age makes a fresh random 16-byte nonce per file and derives the payload key from it, <code>HKDF-SHA-256(file key, salt = nonce, \"payload\")</code>, so every file has its own key, and inside a file the chunk nonces are a counter. Its X25519 wraps use an all-zero nonce, which is safe because each wrapping key is derived from a fresh ephemeral key and used once. goat keeps one data key for many messages and uses random 12-byte nonces, so its SDK refuses to seal more than 2<sup>24</sup> messages under one key and requires a rotation first, far below the 2<sup>32</sup> bound.",
          "Neither AEAD <dfn>commits</dfn> to its key: a sender who chooses two keys can build one ciphertext that decrypts validly under both, to different plaintexts. With many recipients that would let a dishonest sender show different readers different messages. age closes this with its header MAC: HMAC-SHA-256 does commit to its key, so a header that verifies under one file key will not verify under another, and every reader who accepts a file used the same file key.")))

    parts.append(section("hpke", "8 · The public-key half", "HPKE: one standard for the per-recipient step",
        P("<dfn>HPKE</dfn>, Hybrid Public Key Encryption (RFC 9180), standardizes the step from a recipient's public key to an AEAD key. One call, <code>SealBase(pkR, info, aad, pt)</code>, returns <code>enc</code> and a ciphertext. In a multi-recipient envelope, <code>pt</code> is the content key <code>K</code> and HPKE is called once per recipient. TLS Encrypted Client Hello, Messaging Layer Security, and age's post-quantum recipients use it."),
        fig(F.hpke_svg()),
        P("Every derivation goes through <code>LabeledExtract</code> and <code>LabeledExpand</code>, which prefix the input with <code>\"HPKE-v1\"</code>, the suite identifier, and a label such as <code>\"eae_prk\"</code> or <code>\"base_nonce\"</code>. A secret derived for one purpose, in one suite, can therefore never equal a secret derived for another. The KEM context includes the recipient's public key, so an entry cannot be presented as if it were made for someone else."),
        table(["Mode", "Value", "The recipient learns"],
              [("<code>mode_base</code>", "0x00", "only that the sender knew <code>pkR</code>"),
               ("<code>mode_psk</code>", "0x01", "the sender also held a shared pre-shared key"),
               ("<code>mode_auth</code>", "0x02", "the sender held the private key for <code>pkS</code>"),
               ("<code>mode_auth_psk</code>", "0x03", "both")]),
        table(["Algorithm", "Identifier", "Sizes"],
              [("DHKEM(P-256, HKDF-SHA256)", "KEM 0x0010", "enc 65 B, secret 32 B"),
               ("DHKEM(X25519, HKDF-SHA256)", "KEM 0x0020", "enc 32 B, secret 32 B"),
               ("MLKEM768-X25519 (draft-ietf-hpke-pq)", "KEM 0x647a", "enc 1,120 B, secret 32 B"),
               ("HKDF-SHA256", "KDF 0x0001", "Nh 32 B"),
               ("AES-128-GCM, AES-256-GCM", "AEAD 0x0001, 0x0002", "Nk 16 or 32 B, Nn 12 B, Nt 16 B"),
               ("ChaCha20Poly1305", "AEAD 0x0003", "Nk 32 B, Nn 12 B, Nt 16 B")]),
        '    <p style="font-size:15px;color:var(--quiet)"><code>pkR</code> and <code>pkS</code> are the recipient\'s and sender\'s public keys. Nk, Nn, Nt and Nh are the key, nonce, tag and hash-output lengths in bytes, as RFC 9180 names them.</p>',
        P("The suite identifier that goes into every label is <code>\"HPKE\"</code> followed by the three two-byte identifiers: for X25519, HKDF-SHA256 and AES-256-GCM it is <code>HPKE 0x0020 0x0001 0x0002</code>.",
          "Authenticated mode does not give a multi-recipient message a proven author. It proves to reader B that the wrap for B came from the holder of <code>skS</code>. But the payload is encrypted under <code>K</code>, and every reader knows <code>K</code>: reader A can replace the payload, keep B's genuine wrap, and B cannot tell. A proven author takes a signature over the whole envelope.")))

    parts.append(section("pq", "9 · Post-quantum", "Two KEMs, one secret: protection against a future quantum computer",
        P("A large quantum computer would break X25519, P-256 and RSA. Nobody has one, but ciphertext recorded today can be stored and decrypted when one exists: <dfn>harvest now, decrypt later</dfn>. In an envelope only the per-recipient wraps use public-key cryptography, so only the wraps need replacing; AES-256 and ChaCha20 with 256-bit keys are not the weak point.",
          "<dfn>ML-KEM</dfn> (FIPS 203, from the CRYSTALS-Kyber design) is the standard post-quantum KEM. Its keys and ciphertexts are much larger than X25519's. Because it is newer, deployments run it together with X25519 and combine the two secrets, so the result holds while either one is unbroken."),
        table(["Parameter set", "Encapsulation key", "Decapsulation key", "Ciphertext", "Shared secret"],
              [("ML-KEM-512", "800 B", "1,632 B", "768 B", "32 B"),
               ("ML-KEM-768", "1,184 B", "2,400 B", "1,088 B", "32 B"),
               ("ML-KEM-1024", "1,568 B", "3,168 B", "1,568 B", "32 B")], num_cols=(1, 2, 3, 4), ids={1: "row-ml-kem-768"}),
        fig(F.hybrid_svg()),
        P("The combiner hashes more than the two secrets. ML-KEM's secret already depends on its own ciphertext, but an X25519 secret does not depend on who it was meant for, so X-Wing, a hybrid KEM specified in an Internet-Draft for exactly this pairing (<code>draft-connolly-cfrg-xwing-kem</code>), also hashes the X25519 ciphertext and public key. That binds the combined secret to this exchange, for this recipient.",
          "age 1.3 adds a post-quantum recipient type, <code>mlkem768x25519</code>, with public keys that start <code>age1pq1</code>. It wraps the file key with HPKE using the MLKEM768-X25519 KEM, HKDF-SHA256 and ChaCha20Poly1305, so each stanza carries a 1,120-byte encapsulation. age refuses to mix these recipients with classical ones in one file: one classical wrap would leave the file open to a quantum attacker however many post-quantum wraps sit beside it.")))

    hdr_lines = AGE_SAMPLE.split("\n")
    pre = "\n".join(hdr_lines)
    parts.append(section("age", "10 · A real envelope", "Anatomy of an age file",
        P("<dfn>age</dfn> (format <code>age-encryption.org/v1</code>) is a file encryption tool whose format is a plain example of an envelope: a text header with one <dfn>stanza</dfn> per recipient and a MAC, then a binary payload. goat's tools use it to protect a development certificate authority's private key, below."),
        fig(F.age_svg(), f"Sizes computed from the format. With X25519 recipients the header is {hdr0} bytes plus {stanza} bytes per recipient: the 64 bytes of key material in the bar chart in section 4, written as base64 text with the stanza's labels and line breaks. The payload adds 16 bytes of nonce and 16 bytes per 64 KiB chunk."),
        f'    <pre data-box="output">{pre}\n<span class="mono">[37 bytes of binary payload]</span></pre>',
        f'    <p style="font-size:15px;color:var(--quiet)">A real file: age 1.2.1 encrypting the five bytes <code>hello</code> to three keys made for this example. {AGE_SAMPLE_TOTAL} bytes: a {sample_header}-byte header, a 16-byte nonce, 5 bytes of ciphertext and a 16-byte tag. On a narrow screen the box scrolls sideways.</p>',
        P("Each X25519 stanza holds the base64 of a fresh 32-byte ephemeral public key, and on the next line the 32-byte wrapped file key: the 16-byte file key encrypted with ChaCha20-Poly1305 under <code>HKDF-SHA-256(ikm = X25519(e, R), salt = E ‖ R, info = \"age-encryption.org/v1/X25519\")</code>, where <code>E</code> and <code>R</code> are the ephemeral and recipient public keys. The stanza does not name its recipient; a reader tries each one. A reader skips stanza types it does not recognize, which lets new recipient types be added without a new version. age's <code>ssh-ed25519</code> and <code>ssh-rsa</code> stanzas do carry a 4-byte tag of the recipient's SSH key, so they reveal which known key a file is for.",
          "The last header line, <code>---</code> and a MAC, is HMAC-SHA-256 over the header up to and including <code>---</code>, keyed with <code>HKDF-SHA-256(file key, salt empty, \"header\")</code>. The payload then starts with a 16-byte random nonce and is cut into 64 KiB chunks (STREAM), each encrypted with ChaCha20-Poly1305 under the payload key; each chunk's nonce is an 11-byte counter and a final byte that is 1 only on the last chunk, so truncating the file or reordering chunks fails a tag.")))

    parts.append(section("goat", "11 · goat's envelope", "goat seals data to a list of machines the data's owner names",
        P(f"In goat, a data owner names who may read a stream of data, a <dfn>release set</dfn>, and the machines on the mesh carry the data without being able to read it. This is <dfn>grant-keyed encryption</dfn>, specified in <a href=\"{GC}ops/grant-crypto/WIRE-FORMAT.md\"><code>ops/grant-crypto/WIRE-FORMAT.md</code></a> and decided in <a href=\"{GC}docs/adr/1094-grant-keyed-payload-encryption.md\">ADR 1094</a>. It is envelope encryption with one difference from age: the header and the payload are sent separately. Where it sits among goat's other protections is on the <a href=\"../security/#readers\">security page</a>.",
          "A per-site key service, <code>grant-keyd</code>, watches the grant rows, makes a 32-byte data key (DEK) for each release set and <dfn>generation</dfn>, wraps it to each member's certificate key, publishes the wrapped list as a signed <dfn>key bundle</dfn> on the topic <code>keys/&lt;release-set&gt;/&lt;generation&gt;</code>, and then drops the DEK. It keeps only its signing key and a generation counter, so it cannot decrypt anything itself. The publisher seals every message on the data topic with the DEK; each message names its release set and generation, and a member uses the matching key from its bundle."),
        fig(F.goat_svg(), "The two structures of suite v1-ecdh-p256. The bundle travels once per generation; the envelope, once per message."),
        table(["Part", "v1-ecdh-p256, in use"],
              [("Payload", "AES-256-GCM under the DEK, random 12-byte nonce, AAD = suite, release set and generation (an 8-byte counter), then the data topic"),
               ("Wrap", "ephemeral-static ECDH on P-256 with the member's certificate key; <code>KEK = HKDF-SHA256(secret, salt empty, info \"grant-crypto/dek-wrap/v1\", 32)</code>; AES-256-GCM over the DEK with AAD = suite, ephemeral key, member's public key"),
               ("Bundle", "one entry per member id; ECDSA P-256 over SHA-256 of a canonical transcript of every field except the signer's identity and the signature itself; built whole or not at all"),
               ("Reader order", "verify the signature, find the member's entry, unwrap, open; each step rejects on failure")]),
        P(f"The post-quantum suite, <code>v2-x25519-mlkem768</code>, wraps the DEK with X25519 and ML-KEM-768 together: each entry carries a 32-byte ephemeral key, the 1,088-byte ML-KEM ciphertext, a nonce and the 48-byte wrap, and the combined secret goes through HKDF-SHA256 with info <code>\"grant-crypto/dek-wrap/v2\"</code> (<a href=\"{GC}ops/grant-crypto/sdk/core/src/pqc.rs\"><code>sdk/core/src/pqc.rs</code></a>). The suite identifier is inside every AAD and transcript, so a v2 envelope cannot be relabeled as v1, and a reader that does not implement a suite refuses it before touching a key."),
        '    <ul class="status">',
        f'      <li class="on"><b>In use</b><span>Turned on per release set, for the data an owner seals: sealing and opening with <code>v1-ecdh-p256</code>, the key service, grant, rotate and revoke, on the environments that deploy <code>grant-keyd</code> (<a href="{GC}docs/adr/1094-grant-keyed-payload-encryption.md">ADR 1094</a>). The SDK with Rust, Go, Python and TypeScript bindings is released as <code>grant-crypto-sdk-v0.1.0</code> (<a href="{GC}docs/adr/1106-grant-crypto-sdk-and-endpoint-forward-secrecy.md">ADR 1106</a>).</span></li>',
        f'      <li class="on"><b>Built</b><span>The development CA key encrypted with age to at least two recipients, all classical or all post-quantum: <a href="{GC}ops/enrollment/cmd/ca-init/main.go"><code>ops/enrollment/cmd/ca-init</code></a> refuses one recipient unless told <code>--allow-single-recipient</code>, because a key encrypted to a single identity is lost with it.</span></li>',
        f'      <li class="off"><b>Built</b><span>Not switched on: the <code>v2-x25519-mlkem768</code> wrap, implemented and round-trip tested. It stays inert until the exact X-Wing draft revision is pinned in the wire format and tested against the specification\'s vectors (<a href="{GC}docs/design/grant-crypto-sdk.md">grant-crypto SDK design</a>), and it needs members to hold X25519 and ML-KEM keys, which today\'s certificates do not carry.</span></li>',
        f'      <li class="off"><b>Not built</b><span>A partner\'s recipient key crossing a federation boundary, so a member in another environment can be wrapped to. Proposed in <a href="{GC}docs/adr/1223-federated-recipient-key-crosses-the-boundary-signed-and-long-lived.md">ADR 1223</a>.</span></li>',
        "    </ul>"))

    parts.append(section("bind", "12 · Binding", "The header must be tied to the payload",
        P("The header travels in the clear: suite, labels, the list of entries. If nothing ties it to the payload, someone on the path can change it without touching the ciphertext. Binding means the payload's tag, or a MAC keyed from the content key, covers every header byte; any change then fails a check before any plaintext is released."),
        fig(F.bind_svg()),
        P("Binding stops outsiders, who do not know the content key. It does not stop a recipient, who does: reader A can add an entry for someone else, or replace the payload, and recompute the MAC. goat signs the key bundle, so a member cannot change who the DEK was given to without breaking the key service's signature; the envelope's AAD binds the release set, generation and data topic, so a message cannot be moved to another stream or generation. Neither proves which member sealed a message, below.")))

    parts.append(section("learn", "13 · What leaks", "What each party can and cannot learn",
        table(["", "A recipient", "Anyone who sees the envelope"],
              [("The message", "reads it", "nothing; only its length, to within the tag and chunk overhead"),
               ("How many recipients", "yes", "yes, from the number of entries (age, goat, CMS, OpenPGP)"),
               ("Who the recipients are", "age X25519: no. goat: the member ids. CMS: issuer and serial or key id. OpenPGP: key ids unless hidden", "the same"),
               ("Other recipients' private keys", "no; each entry is a separate KEM to a separate key", "no"),
               ("The content key", "yes, and can pass it on", "no"),
               ("Who sent it", "nothing, unless the envelope is signed. In goat, the data router lets each certificate publish only under its own topic prefix", "nothing, unless signed"),
               ("Earlier or later messages", "only those wrapped to it", "nothing")]),
        P("A recipient can always re-encrypt what it read to anyone else; encryption controls who receives the first copy, not what happens after. A goat member holding a DEK could also seal messages that other members open, which is why who may publish on a data topic is enforced separately, by the router's per-certificate write rules, and not by the envelope.",
          "Nothing in an envelope protects a recipient's private key itself. A stolen private key opens every past envelope that was wrapped to it and is still stored somewhere. goat's SDK therefore rotates a member's certificate key and erases the old private key by default; the member gives up re-reading old data, and that loss is the protection.")))

    parts.append(section("members", "14 · Changing the list", "Adding a reader is a re-wrap; removing one needs a new key",
        fig(F.members_svg()),
        P("To add a reader, someone who holds the content key wraps it once more and adds the entry. Nothing else changes, and the new reader can then read everything under that key, including what was sent before they were added. SOPS works this way: <code>sops updatekeys</code> re-wraps a file's data key for a changed recipient list without re-encrypting the values.",
          "To remove a reader, deleting their entry is not enough: they may have unwrapped and kept the content key. The only way to keep them out of new data is a new content key, wrapped to everyone who remains, and every later message encrypted under it. <code>sops rotate</code> does this for a file. What the removed reader already decrypted, or could still decrypt from stored copies, stays theirs.",
          "goat does both through generations. Because <code>grant-keyd</code> keeps no DEK, it cannot re-wrap an old key for a new member: adding and removing both start a new generation, a new member reads only from the generation it joins, and nobody, the platform included, can open data for someone it was not sealed to when it was published. Messages carry their generation, so readers move to the new key as messages arrive, without a coordinated switch.",
          "The cost scales with the list. Each change is one new key and one wrap per remaining member; the payload is never re-wrapped, only new data uses the new key. ADR 1094 keeps this flat list for audiences of tens to low thousands, and names a key tree (MLS, TreeKEM), where a change costs a number of wraps that grows with the logarithm of the group size, as the step beyond that.")))

    def slug(t):
        return "w-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    def more(t):
        return f' <a href="{TERM_PAGES[t][0]}">{TERM_PAGES[t][1]}</a>.' if t in TERM_PAGES else ""
    dl = "\n".join(f'      <dt id="{slug(t)}">{t}</dt><dd>{x + ". " if x else ""}{m}{more(t)}</dd>'
                   for t, x, m, _, _ in sorted(GLOSSARY, key=lambda g: g[0].lower()))
    srcs = [
        ("RFC 9180, Hybrid Public Key Encryption", "https://www.rfc-editor.org/rfc/rfc9180"),
        ("FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard", "https://csrc.nist.gov/pubs/fips/203/final"),
        ("RFC 7748, Elliptic Curves for Security (X25519)", "https://www.rfc-editor.org/rfc/rfc7748"),
        ("RFC 5869, HKDF", "https://www.rfc-editor.org/rfc/rfc5869"),
        ("RFC 8017, PKCS #1 v2.2 (RSA-OAEP)", "https://www.rfc-editor.org/rfc/rfc8017"),
        ("NIST SP 800-38D, GCM", "https://csrc.nist.gov/pubs/sp/800/38/d/final"),
        ("RFC 8439, ChaCha20 and Poly1305", "https://www.rfc-editor.org/rfc/rfc8439"),
        ("draft-ietf-hpke-pq, post-quantum and hybrid KEMs for HPKE", "https://datatracker.ietf.org/doc/draft-ietf-hpke-pq/"),
        ("draft-ietf-tls-ecdhe-mlkem, X25519MLKEM768 for TLS", "https://datatracker.ietf.org/doc/draft-ietf-tls-ecdhe-mlkem/"),
        ("The age file format, age-encryption.org/v1", "https://age-encryption.org/v1"),
        ("RFC 5652, Cryptographic Message Syntax (EnvelopedData)", "https://www.rfc-editor.org/rfc/rfc5652"),
        ("goat grant-crypto wire format", f"{GC}ops/grant-crypto/WIRE-FORMAT.md"),
    ]
    sl = "\n".join(f'      <li><a href="{u}">{t}</a></li>' for t, u in srcs)
    page = mark_terms("".join(parts), rx, key, tip)
    cards = json.dumps({t: {k: v for k, v in (("x", x), ("m", m), ("a", anchor), ("p", TERM_PAGES.get(t))) if v}
                        for t, x, m, anchor, _ in GLOSSARY}, ensure_ascii=False, separators=(",", ":"))
    parts = [page]
    parts.append(f"""
<section id="words">
  <div class="wrap">
    <p class="num">Words used here</p>
    <h2>Every special word on this page</h2>
    <dl class="words">
{dl}
    </dl>
    <h3>Specifications</h3>
    <ul>
{sl}
    </ul>
  </div>
</section>
<footer>
  <div class="wrap">
    <p><a href="../">goat</a><a href="../security/">Security</a><a href="https://github.com/USAREUR-AF/goatcore">Repository</a><a href="https://github.com/USAREUR-AF/goatcore/blob/main/LICENSE">Apache License 2.0</a><a href="https://github.com/USAREUR-AF/goatcore/blob/main/SECURITY.md">Security policy</a></p>
    <p>Portions written by U.S. Federal government employees within the scope of their employment are in the public domain in the United States. Part of <a href="https://github.com/USAREUR-AF/goatcore">goat</a>.</p>
  </div>
</footer>
<div id="term-card" role="tooltip" tabindex="-1" hidden></div>
<button id="term-back" type="button" hidden><span aria-hidden="true">&#8617;</span> Back to where you were</button>
<script type="application/json" id="glossary-data">{cards.replace("</", "<\\/")}</script>
<script>{CARD_JS}</script>
</body>
</html>
""")
    return "".join(parts)


def main():
    html = render()
    if "--check" in sys.argv[1:]:
        if not PAGE.exists() or PAGE.read_text() != html:
            print("docs/goat/hybrid-encryption: index.html is not current; run build.py")
            return 1
        print("docs/goat/hybrid-encryption: current")
        return 0
    PAGE.write_text(html)
    print(f"docs/goat/hybrid-encryption: wrote index.html ({len(html)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
