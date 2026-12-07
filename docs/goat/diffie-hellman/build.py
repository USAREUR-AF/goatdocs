#!/usr/bin/env python3
"""Build diffie-hellman/index.html: text, figures and every number on the page come from this script.

Run: python3 -I docs/goat/diffie-hellman/build.py           (writes index.html beside this file, prints the computed facts)
     python3 -I docs/goat/diffie-hellman/build.py --check   (fails if index.html is not current)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crypto-kit"))
from kit import write_or_check, Svg, figure, page, sup, esc  # noqa: E402

HYBRID = "https://usareur-af.github.io/goatdocs/goat/hybrid-encryption/"
SECURITY = "https://usareur-af.github.io/goatdocs/goat/security/"
EC = "../elliptic-curves/"

# ---- the numbers ----------------------------------------------------------------------------------------
P, G, A_SEC, B_SEC = 23, 5, 6, 15
A_PUB = pow(G, A_SEC, P)
B_PUB = pow(G, B_SEC, P)
S_ALICE = pow(B_PUB, A_SEC, P)
S_BOB = pow(A_PUB, B_SEC, P)
assert S_ALICE == S_BOB
S = S_ALICE
POWERS = [pow(G, k, P) for k in range(1, P)]                 # 5^1 .. 5^22 mod 23
assert sorted(POWERS) == list(range(1, P)), "g must generate every nonzero value"
assert (P - 1) // 2 == 11 and all(11 % d for d in range(2, 11)), "23 = 2*11 + 1 is a safe prime"
FIVE6 = G ** A_SEC
assert FIVE6 == 15625 and FIVE6 // P == 679 and FIVE6 % P == A_PUB
EVE_SUM = A_PUB * B_PUB % P                                    # what Eve gets by combining A and B
assert EVE_SUM == pow(G, A_SEC + B_SEC, P)
EVE_TRIES = POWERS.index(A_PUB) + 1
YEARS_112 = round(2 ** 112 / (1e9 * 1e9) / (365.25 * 86400) / 1e6)   # million years at 1e18 operations per second
DIGITS_2048 = len(str(2 ** 2047))                              # any 2048-bit p has this many digits
assert DIGITS_2048 == len(str(2 ** 2048 - 1))

# Alice's steps: multiply by 5, six times; then by 19, six times
alice_pub_steps = [pow(G, k, P) for k in range(1, A_SEC + 1)]
alice_sec_steps = [pow(B_PUB, k, P) for k in range(1, A_SEC + 1)]
# Bob's steps: 5^15 by square-and-multiply (15 = 8 + 4 + 2 + 1)
sq5 = {e: pow(G, e, P) for e in (1, 2, 4, 8)}
sq8 = {e: pow(A_PUB, e, P) for e in (1, 2, 4, 8)}
prod5 = sq5[8] * sq5[4] * sq5[2] * sq5[1]
prod8 = sq8[8] * sq8[4] * sq8[2] * sq8[1]
assert prod5 % P == B_PUB and prod8 % P == S

FACTS = {
    "p, g": (P, G), "a, b": (A_SEC, B_SEC), "A = 5^6 mod 23": A_PUB, "B = 5^15 mod 23": B_PUB,
    "s (Alice) = 19^6 mod 23": S_ALICE, "s (Bob) = 8^15 mod 23": S_BOB, "5^6": FIVE6,
    "15625 = 679*23 + r, r": FIVE6 % P, "5^k mod 23, k=1..22": POWERS, "A*B mod 23 = 5^21": EVE_SUM,
    "Eve's tries to find a": EVE_TRIES, "Alice 5^1..5^6": alice_pub_steps, "Alice 19^1..19^6": alice_sec_steps,
    "5^(1,2,4,8) mod 23": sq5, "8^(1,2,4,8) mod 23": sq8, "4*2*18*8 = ": prod8,
    "decimal digits of a 2048-bit p": DIGITS_2048, "2^112 at 1e18 op/s, million years": YEARS_112,
}


# ---- figures --------------------------------------------------------------------------------------------
def fig_paint():
    s = Svg("fig-paint", 600, 388,
            "Alice and Bob each keep a secret color and share a common color in public. Each mixes the common "
            "color with a secret one and sends the mix across the open channel. Each then adds their own secret "
            "color to the mix they received, and both end up with the same three-color paint. Eve sees the "
            "common color and both mixes, and cannot separate a mix back into its colors.")
    AX, MX, BX = 92, 300, 508
    s.rect(196, 10, 208, 368, "bxd", rx=14)
    s.text(AX, 32, "Alice", 16, 700, "ta", "middle")
    s.text(BX, 32, "Bob", 16, 700, "tb", "middle")
    s.text(MX, 34, "open channel", 15, 700, "t", "middle")
    s.text(MX, 52, "anyone can see it", 13, 400, "tq", "middle")
    y1, y2, y3, r = 100, 212, 316, 20
    s.pot(AX, y1, r, ["pa"]); s.text(AX, y1 + 38, "her secret", 14, 400, "t", "middle")
    s.pot(MX, y1, r, ["pg"]); s.text(MX, y1 + 38, "common color", 14, 400, "t", "middle")
    s.pot(BX, y1, r, ["pb"]); s.text(BX, y1 + 38, "his secret", 14, 400, "t", "middle")
    s.pot(AX, y2, r, ["pg", "pa"]); s.text(AX, y2 + 38, "her mix", 14, 400, "t", "middle")
    s.pot(BX, y2, r, ["pg", "pb"]); s.text(BX, y2 + 38, "his mix", 14, 400, "t", "middle")
    L, R = MX - 46, MX + 46
    s.pot(L, y2, r, ["pg", "pa"]); s.pot(R, y2, r, ["pg", "pb"])
    s.text(MX, y2 - 34, "both mixes sent", 14, 400, "t", "middle")
    s.arrow([(AX + r + 6, y2), (L - r - 4, y2)], "ls", "fs")
    s.arrow([(BX - r - 6, y2), (R + r + 4, y2)], "la", "fa")
    # each mix crosses to the other side
    s.arrow([(L + 8, y2 + r + 8), (BX - r - 8, y3 - 10)], "ls", "fs")
    s.arrow([(R - 8, y2 + r + 8), (AX + r + 8, y3 - 10)], "la", "fa")
    s.pot(AX, y3, r, ["pg", "pa", "pb"]); s.pot(BX, y3, r, ["pg", "pa", "pb"])
    s.text(AX, y3 + 38, "his mix + her secret", 14, 400, "t", "middle")
    s.text(BX, y3 + 38, "her mix + his secret", 14, 400, "t", "middle")
    s.text(AX, y3 + 56, "= the shared color", 14, 700, "t", "middle")
    s.text(BX, y3 + 56, "= the shared color", 14, 700, "t", "middle")
    s.person(MX - 30, y3 + 22)
    s.text(MX - 14, y3 + 22, "Eve", 14, 700, "t")
    s.text(MX - 14, y3 + 40, "cannot unmix", 13, 400, "tq")
    return s


def fig_exchange():
    s = Svg("fig-exchange", 600, 374,
            f"Everyone knows p = {P} and g = {G}. Alice keeps a = {A_SEC} and Bob keeps b = {B_SEC}. Alice sends "
            f"A = {G} to the power {A_SEC} mod {P} = {A_PUB}; Bob sends B = {G} to the power {B_SEC} mod {P} = {B_PUB}. "
            f"Alice computes {B_PUB} to the power {A_SEC} mod {P} and Bob computes {A_PUB} to the power {B_SEC} mod {P}; "
            f"both get {S}. Only {P}, {G}, {A_PUB} and {B_PUB} crossed the wire.")
    LX, LW, RX = 16, 200, 384
    s.text(LX + LW / 2, 26, "Alice", 16, 700, "ta", "middle")
    s.text(300, 26, "public wire", 15, 700, "t", "middle")
    s.text(RX + LW / 2, 26, "Bob", 16, 700, "tb", "middle")
    s.rect(16, 40, 568, 40, "bx", rx=10)
    s.text(300, 66, f"everyone knows  p = {P},  g = {G}", 15, 400, "t", "middle", id="ex-pg")
    # row 2: secrets
    s.rect(LX, 96, LW, 52, "bs"); s.rect(RX, 96, LW, 52, "ba")
    s.text(LX + 14, 118, "secret", 13, 400, "tq"); s.text(LX + 14, 138, f"a = {A_SEC}", 15, 700, "t", id="ex-a")
    s.text(RX + 14, 118, "secret", 13, 400, "tq"); s.text(RX + 14, 138, f"b = {B_SEC}", 15, 700, "t", id="ex-b")
    s.text(300, 127, "never sent", 13, 400, "tq", "middle")
    # row 3: public values, crossing the wire as chips
    s.rect(LX, 164, LW, 72, "bx"); s.rect(RX, 164, LW, 72, "bx")
    s.text(LX + 14, 186, "public value", 13, 400, "tq")
    s.text(LX + 14, 219, f"A = 5{sup(A_SEC)} mod 23 = {A_PUB}", 14, 400, "t", id="ex-A")
    s.text(RX + 14, 186, "public value", 13, 400, "tq")
    s.text(RX + 14, 219, f"B = 5{sup(B_SEC)} mod 23 = {B_PUB}", 14, 400, "t", id="ex-B")
    s.rect(250, 166, 100, 32, "chip", rx=16); s.text(300, 187, f"A = {A_PUB}", 14, 700, "t", "middle", id="ex-cA")
    s.rect(250, 202, 100, 32, "chipa", rx=16); s.text(300, 223, f"B = {B_PUB}", 14, 700, "t", "middle", id="ex-cB")
    s.path(f"M{LX + LW} 182H250", "ls")
    s.arrow([(350, 182), (RX, 182)], "ls", "fs")
    s.path(f"M{RX} 218H350", "la")
    s.arrow([(250, 218), (LX + LW, 218)], "la", "fa")
    # row 4: the shared secret
    s.rect(LX, 252, LW, 62, "bs"); s.rect(RX, 252, LW, 62, "ba")
    s.text(LX + 14, 271, "Alice computes", 13, 400, "tq")
    s.text(LX + 14, 301, f"Bᵃ = {B_PUB}{sup(A_SEC)} mod 23 = {S}", 14, 700, "t", id="ex-sa")
    s.text(RX + 14, 271, "Bob computes", 13, 400, "tq")
    s.text(RX + 14, 301, f"Aᵇ = {A_PUB}{sup(B_SEC)} mod 23 = {S}", 14, 700, "t", id="ex-sb")
    s.text(300, 289, "never sent", 13, 400, "tq", "middle")
    s.rect(16, 328, 568, 34, "bx", rx=10)
    s.text(300, 350, f"both hold {S}; the wire carried only {P}, {G}, {A_PUB}, {B_PUB}", 14, 700, "t", "middle", id="ex-band")
    return s


def fig_search():
    s = Svg("fig-search", 600, 300,
            f"A dot chart of 5 to the power k, mod 23, for k from 1 to 22. The values jump around with no pattern: "
            f"5, 2, 10, 4, 20, 8, and so on. To find Alice's secret from A = {A_PUB}, Eve walks the sequence and finds "
            f"{A_PUB} at k = {EVE_TRIES}. Bob's {B_PUB} sits at k = {B_SEC}.")
    x0, x1, y0, y1 = 64, 584, 248, 40          # plot box: k 1..22 across, value 0..22 up
    X = lambda k: x0 + (k - 1) * (x1 - x0) / 21
    Y = lambda v: y0 - v * (y0 - y1) / 22
    for v in (0, 5, 10, 15, 20):
        s.path(f"M{x0} {Y(v):.1f}H{x1}", "grid")
        s.text(x0 - 10, Y(v) + 5, str(v), 13, 400, "tq", "end")
    for k in (1, 5, 10, 15, 20, 22):
        s.text(X(k), y0 + 22, str(k), 13, 400, "tq", "middle")
    s.text(x1, y0 + 44, "exponent k", 13, 700, "tq", "end")
    s.text(x0 - 40, 22, "5ᵏ mod 23", 13, 700, "tq")
    s.poly([(X(k), Y(v)) for k, v in enumerate(POWERS, 1)], "cvq")
    for k, v in enumerate(POWERS, 1):
        s.circle(X(k), Y(v), 6, "pta" if k <= EVE_TRIES else "ptk")
    ka, kb = EVE_TRIES, B_SEC
    s.circle(X(ka), Y(A_PUB), 11, "ringa")
    s.text(X(ka) + 16, Y(A_PUB) + 5, f"A = {A_PUB}: found on try {ka}", 14, 700, "t", halo=True)
    s.circle(X(kb), Y(B_PUB), 11, "ringb")
    s.text(X(kb) + 16, Y(B_PUB) + 5, f"B = {B_PUB} at k = {kb}", 14, 700, "t", halo=True)
    return s


def fig_mitm():
    s = Svg("fig-mitm", 600, 330,
            "Two panels. Without authentication, Mallory sits between Alice and Bob and runs one exchange with each, "
            "so she holds both keys and can read and re-send every message. With Bob's signature on his public value, "
            "Alice checks it with Bob's known public key, and a value Mallory swaps in fails the check.")
    s.text(16, 26, "Without authentication", 15, 700)
    yy = 78
    for x, name, pc in ((60, "Alice", "ta"), (300, "Mallory", "fq"), (540, "Bob", "tb")):
        s.person(x, yy, pc)
        s.text(x, yy + 34, name, 14, 700, "t", "middle")
    s.text(300, yy + 52, "reads, then re-sends", 13, 400, "tq", "middle")
    for xa, xb, lab in ((84, 276, "key 1"), (324, 516, "key 2")):
        m = (xa + xb) / 2
        s.path(f"M{xa} {yy}H{m - 46}M{m + 46} {yy}H{xb}", "lk")
        s.rect(m - 46, yy - 15, 92, 30, "chip", rx=15)
        s.key(m - 30, yy, 0.8, "ks")
        s.text(m + 2, yy + 5, lab, 14, 400, "t")
    s.path("M16 158H584", "rule")
    s.text(16, 190, "With Bob's signature", 15, 700)
    y2 = 236
    s.person(60, y2, "ta"); s.text(60, y2 + 34, "Alice", 14, 700, "t", "middle")
    s.text(60, y2 + 52, "checks with", 13, 400, "tq", "middle")
    s.text(60, y2 + 70, "Bob's public key", 13, 400, "tq", "middle")
    s.person(540, y2, "tb"); s.text(540, y2 + 34, "Bob", 14, 700, "t", "middle")
    s.text(540, y2 + 52, "signs his B", 13, 400, "tq", "middle")
    s.path(f"M516 {y2}H382", "la")
    s.arrow([(218, y2), (84, y2)], "la", "fa")
    s.rect(218, y2 - 16, 164, 32, "chipa", rx=16)
    s.text(300, y2 + 5, "B + signature", 14, 700, "t", "middle")
    s.person(300, y2 + 64)
    s.path(f"M300 {y2 + 46}V{y2 + 22}", "lnd")
    s.path(f"M291 {y2 + 27}l18 14M309 {y2 + 27}l-18 14", "xmark")
    s.text(318, y2 + 62, "Mallory's B′", 14, 700, "t")
    s.text(318, y2 + 80, "fails the check", 13, 400, "tq")
    return s


def fig_forward():
    s = Svg("fig-forward", 600, 236,
            "A timeline. Session 1 and session 2 each make a fresh key pair and erase it when they end. Later, "
            "Bob's long-term key is stolen. It opens no past session, because it only signed the exchanges and "
            "never entered a session key.")
    ax = 150
    for x0, lab in ((24, "session 1"), (234, "session 2")):
        s.rect(x0, 54, 180, 62, "bs", rx=10)
        s.text(x0 + 14, 78, lab, 15, 700)
        s.text(x0 + 14, 100, "fresh key pair", 13, 400, "tq")
        s.circle(x0 + 6, ax, 6, "pta")
        s.path(f"M{x0 + 174} {ax - 7}l14 14M{x0 + 188} {ax - 7}l-14 14", "xmark")
    s.arrow([(16, ax), (584, ax)], "axis", "fl")
    s.text(30, ax + 30, "keys made", 13, 400, "tq")
    s.text(210, ax + 30, "erased", 13, 400, "tq", "end")
    s.text(420, ax + 30, "erased", 13, 400, "tq", "end")
    s.path(f"M500 46V{ax - 10}", "lnd")
    s.key(486, 30, 0.9, "ka")
    s.text(500, 70, "long-term key", 14, 700, "t", "middle", halo=True)
    s.text(500, 88, "stolen later", 13, 400, "tq", "middle", halo=True)
    s.arrow([(486, ax + 44), (100, ax + 44)], "lnd", "fl")
    s.text(296, ax + 70, "opens no past session", 14, 700, "t", "middle")
    return s


def fig_hybrid():
    s = Svg("fig-hybrid", 600, 352,
            "The sender combines a one-time secret e with the recipient's public key R in a Diffie-Hellman step. "
            "HKDF turns the shared secret into a wrap key. An AEAD uses the wrap key to lock the random content key, "
            "and the content key locks the message. The wrapped key and the ciphertext are sent together with E.")

    def box(x, y, w, h, head, sub, cls="bx"):
        s.rect(x, y, w, h, cls)
        s.text(x + 12, y + 21, head, 15, 700)
        s.text(x + 12, y + 40, sub, 13, 400, "tq")

    box(16, 16, 136, 52, "secret e", "one-time, sender", "ba")
    box(16, 86, 136, 52, "public key R", "the recipient's", "ba")
    box(180, 51, 140, 52, "Diffie-Hellman", "shared secret")
    box(344, 51, 100, 52, "HKDF", "salt and label")
    box(474, 51, 110, 52, "wrap key", "32 bytes", "ba")
    box(180, 176, 140, 52, "content key", "random, per file", "bs")
    box(474, 176, 110, 52, "AEAD", "wraps the key")
    box(16, 258, 136, 52, "message", "any length")
    box(180, 258, 140, 52, "AEAD", "locks the message")
    s.rect(344, 262, 100, 44, "bs", rx=10); s.text(394, 289, "ciphertext", 14, 400, "t", "middle")
    s.rect(474, 262, 110, 44, "chipa", rx=10); s.text(529, 289, "wrapped key", 14, 400, "t", "middle")
    s.arrow([(152, 42), (166, 42), (166, 70), (180, 70)], "la", "fa")
    s.arrow([(152, 112), (166, 112), (166, 86), (180, 86)], "la", "fa")
    s.arrow([(320, 77), (344, 77)])
    s.arrow([(444, 77), (474, 77)])
    s.arrow([(529, 103), (529, 176)], "la", "fa")
    s.arrow([(320, 202), (474, 202)], "ls", "fs")
    s.arrow([(250, 228), (250, 258)], "ls", "fs")
    s.arrow([(152, 284), (180, 284)])
    s.arrow([(320, 284), (344, 284)])
    s.arrow([(529, 228), (529, 262)])
    s.path("M344 318v8H584v-8", "ln")
    s.text(464, 344, "sent together, with E = gᵉ", 14, 400, "tq", "middle")
    return s


# ---- the steps table ------------------------------------------------------------------------------------
def steps_table():
    def chain(base, steps):
        return ", ".join(str(v) for v in steps)
    rows = [
        ("Alice, public value", f"5¹ … 5⁶ mod 23", f"multiply by 5, keep the remainder: {chain(5, alice_pub_steps)}", f"A = {A_PUB}"),
        ("Bob, public value", f"5¹⁵ mod 23",
         f"square: 5¹ = {sq5[1]}, 5² = {sq5[2]}, 5⁴ = {sq5[4]}, 5⁸ = {sq5[8]}; then 5¹⁵ = 5⁸·5⁴·5²·5¹ = "
         f"{sq5[8]}·{sq5[4]}·{sq5[2]}·{sq5[1]} = {prod5} = {prod5 // P}·23 + {prod5 % P}", f"B = {B_PUB}"),
        ("Alice, secret", f"19¹ … 19⁶ mod 23", f"multiply by 19, keep the remainder: {chain(19, alice_sec_steps)}", f"s = {S_ALICE}"),
        ("Bob, secret", f"8¹⁵ mod 23",
         f"square: 8¹ = {sq8[1]}, 8² = {sq8[2]}, 8⁴ = {sq8[4]}, 8⁸ = {sq8[8]}; then 8¹⁵ = "
         f"{sq8[8]}·{sq8[4]}·{sq8[2]}·{sq8[1]} = {prod8} = {prod8 // P}·23 + {prod8 % P}", f"s = {S_BOB}"),
    ]
    body = "".join(f"<tr><td>{esc(a)}</td><td class=\"n mono\">{esc(b)}</td><td>{esc(c)}</td><td class=\"n mono\">{esc(d)}</td></tr>" for a, b, c, d in rows)
    return ('<div class="tw"><table><thead><tr><th>Who</th><th>Computes</th><th>Steps</th><th>Result</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


# ---- page -----------------------------------------------------------------------------------------------
def build():
    f_paint, f_ex, f_search, f_mitm, f_fwd, f_hyb = (fig_paint(), fig_exchange(), fig_search(), fig_mitm(),
                                                     fig_forward(), fig_hybrid())
    body = f"""
<header class="hero">
  <div class="wrap">
    <p class="kicker">Diffie-Hellman</p>
    <h1>Agreeing on a secret in public</h1>
    <p class="lede">Two people who have never met can end up holding the same secret number, even though every message between them is overheard. Each keeps one number private, sends one number openly, and combines what arrives with what was kept.</p>
    <div class="btns"><a class="btn fill" href="#problem">Start reading</a><a class="btn" href="#assumptions">For readers who know cryptography</a><a class="btn" href="#hybrid">How hybrid encryption uses it</a></div>
    {figure(f_paint, "The paint picture. Mixing is easy and unmixing is hard, so the two mixes can travel in the open. An eavesdropper, Eve, could pour the two mixes together, but that holds the common color twice and is a different shade.")}
  </div>
</header>

<section id="problem">
  <div class="wrap">
    <p class="num">1 · The problem</p>
    <h2>Two strangers need a shared key, and someone hears everything they say</h2>
    <p>Fast encryption needs a <dfn>secret key</dfn>: a number that both the sender and the reader hold and nobody else does. Alice and Bob have never met, and every message they send each other can be read by an eavesdropper, called Eve in cryptography texts. If Alice sends a key, Eve reads it too.</p>
    <p>Whitfield Diffie and Martin Hellman published a way out in 1976. Alice and Bob each pick a private number and never send it. They exchange two numbers in the open, and each combines the number received with the private one. Both arrive at the same result, and Eve, who saw everything sent, cannot compute it in any practical amount of time.</p>
    <p>The picture above uses paint. Mixing two paints is easy; separating a mix back into its colors is hard. Alice and Bob agree on a common color in public, each mixes it with a secret color, and they swap the mixes. Each then adds their own secret color to the mix they received. Both pots now hold the common color plus both secret colors, so they match.</p>
  </div>
</section>

<section id="clock">
  <div class="wrap">
    <p class="num">2 · The one-way step</p>
    <h2>Raising a number to a power is easy; working backward from the remainder is hard</h2>
    <p>The real method replaces paint with arithmetic on remainders. <span class="math">x mod p</span> means the remainder when <span class="math">x</span> is divided by <span class="math">p</span>, the way a clock shows 2 o'clock after 14 hours. Alice and Bob agree in public on a prime number <span class="math">p</span>, the <dfn>modulus</dfn>, and a starting number <span class="math">g</span>, the <dfn>generator</dfn>. Here <span class="math">p = {P}</span> and <span class="math">g = {G}</span>.</p>
    <p>Raising <span class="math">g</span> to a power and keeping the remainder plays the part of mixing paint. For example <span class="math">5⁶ = {FIVE6:,}</span>, and <span class="math">{FIVE6:,} = {FIVE6 // P}·23 + {FIVE6 % P}</span>, so <span class="math">5⁶ mod 23 = {A_PUB}</span>. Going forward takes a few multiplications. Going backward, from <span class="math">{A_PUB}</span> to the exponent 6, has no shortcut known for well-chosen numbers: the remainders jump around too much to follow.</p>
  </div>
</section>

<section id="exchange">
  <div class="wrap">
    <p class="num">3 · The exchange</p>
    <h2>With p = {P}, both sides arrive at {S}</h2>
    <p>Alice picks the secret <span class="math">a = {A_SEC}</span> and Bob picks <span class="math">b = {B_SEC}</span>. Each computes a <dfn>public value</dfn> and sends it: Alice sends <span class="math">A = gᵃ mod p</span> and Bob sends <span class="math">B = gᵇ mod p</span>. Each then raises the value received to their own secret.</p>
    {figure(f_ex, "Only the public values cross the wire. Alice computes (gᵇ)ᵃ and Bob computes (gᵃ)ᵇ; both equal gᵃᵇ mod p, so they are the same number.")}
    <div class="try" id="try" hidden>
      <label for="ra">Alice's secret a <input id="ra" type="range" min="2" max="21" value="{A_SEC}"><output id="oa" for="ra">{A_SEC}</output></label>
      <label for="rb">Bob's secret b <input id="rb" type="range" min="2" max="21" value="{B_SEC}"><output id="ob" for="rb">{B_SEC}</output></label>
      <p id="tryout" aria-live="polite">Alice sends {A_PUB}, Bob sends {B_PUB}, and both compute {S}.</p>
    </div>
    <p>The two results match because of a rule of exponents: <span class="math">(gᵇ)ᵃ = gᵇᵃ = gᵃᵇ = (gᵃ)ᵇ</span>, and taking remainders along the way does not change the final remainder. The table below works every step by hand. Alice multiplies one step at a time; Bob uses repeated squaring, which is how computers do it with exponents hundreds of digits long.</p>
    {steps_table()}
  </div>
</section>

<section id="eve">
  <div class="wrap">
    <p class="num">4 · What Eve can do</p>
    <h2>Eve sees {P}, {G}, {A_PUB} and {B_PUB}, and still has to search for a secret exponent</h2>
    <p>Eve can combine the public values, but that does not give the secret. Multiplying them gives <span class="math">{A_PUB}·{B_PUB} mod 23 = {EVE_SUM}</span>, which is <span class="math">5²¹</span>: the exponents add, <span class="math">6 + 15</span>, where the shared secret needs them multiplied. This is the paint picture's extra pour of common color. To get <span class="math">{S}</span>, she needs <span class="math">a</span> or <span class="math">b</span>, and the only general way to find one is to try exponents until one matches.</p>
    {figure(f_search, "The powers of 5 mod 23 in order. Every nonzero remainder appears exactly once before the sequence repeats, in an order with no visible pattern.")}
    <p>With <span class="math">p = {P}</span> there are only 22 exponents to try. A real modulus has at least 2048 bits, about {DIGITS_2048} decimal digits, and NIST rates it at 112 bits of security: the best known attack takes on the order of 2¹¹² operations. A billion computers each doing a billion operations per second would need about {YEARS_112} million years. Elliptic curves, the subject of <a href="{EC}">the companion page</a>, give the same protection with much shorter numbers.</p>
  </div>
</section>

<section id="assumptions" class="expert-start">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">5 · Hardness</p>
    <h2>Three problems, from hardest to easiest to break</h2>
    <p>Let <span class="math">G = ⟨g⟩</span> be a cyclic group of order <span class="math">q</span>. Three problems carry the security argument:</p>
    <div class="tw"><table><thead><tr><th>Problem</th><th>Given</th><th>Find</th></tr></thead><tbody>
      <tr><td>Discrete logarithm (DLP)</td><td class="mono">g, gᵃ</td><td class="mono">a</td></tr>
      <tr><td>Computational Diffie-Hellman (CDH)</td><td class="mono">g, gᵃ, gᵇ</td><td class="mono">gᵃᵇ</td></tr>
      <tr><td>Decisional Diffie-Hellman (DDH)</td><td class="mono">g, gᵃ, gᵇ, z</td><td>whether <span class="math">z = gᵃᵇ</span> or a random element</td></tr>
    </tbody></table></div>
    <p>A DLP solver solves CDH, and a CDH solver solves DDH, so DDH is the strongest assumption of the three: it claims the most, so it is the easiest of the three to break. Eve needs to break CDH to recover the key; whether CDH is as hard as DLP in every group is not proven. Protocols are proved secure from CDH or DDH, usually with a hash or key-derivation function applied to <span class="math">gᵃᵇ</span>: even under DDH, <span class="math">gᵃᵇ</span> looks like a random group element, which is not the same as a uniformly random bit string.</p>
    <p>The group has to be chosen with care. By the Pohlig-Hellman reduction, a discrete log in a group of order <span class="math">n</span> is no harder than the discrete logs in its subgroups of prime-power order, so <span class="math">n</span> needs a large prime factor. In the full group of nonzero remainders mod <span class="math">p</span>, DDH fails outright: the Legendre symbol of <span class="math">gᵃ</span>, which says whether it is a square mod <span class="math">p</span> and takes one exponentiation to compute, reveals whether <span class="math">a</span> is even, and that predicts the symbol of <span class="math">gᵃᵇ</span>. Deployments therefore use a <dfn>safe prime</dfn> <span class="math">p = 2q + 1</span> with <span class="math">q</span> prime and work in the subgroup of order <span class="math">q</span>. The toy modulus is a safe prime, <span class="math">23 = 2·11 + 1</span>, but its generator 5 has order 22, the whole group, so the toy keeps that leak. A receiver also checks each public value: <span class="math">1 &lt; B &lt; p − 1</span>, and <span class="math">B<sup>q</sup> mod p = 1</span>, which confirms <span class="math">B</span> is in the order-<span class="math">q</span> subgroup.</p>
    <p>The best known attack on DLP mod <span class="math">p</span> is the number field sieve, which runs in subexponential time. NIST SP 800-57 Part 1 Rev. 5 rates a 2048-bit modulus at 112 bits of security and a 3072-bit modulus at 128. RFC 7919 defines the named groups <code>ffdhe2048</code> through <code>ffdhe8192</code> for TLS. Elliptic-curve groups have no known subexponential attack, which is why 256-bit curves reach 128-bit security (<a href="{EC}">the elliptic-curve page</a>).</p>
  </div>
</section>

<section id="forward">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">6 · Forward secrecy</p>
    <h2>Ephemeral keys keep past sessions safe after a long-term key is stolen</h2>
    <p>In <dfn>ephemeral Diffie-Hellman</dfn> (DHE, or ECDHE on a curve), both sides generate a fresh key pair for each session and erase the private halves when the session keys have been derived. The long-term keys, the ones in certificates, only sign the exchange. Someone who records the traffic and later steals a long-term key holds nothing that enters any session key, so the recording stays sealed. This property is <dfn>forward secrecy</dfn>.</p>
    {figure(f_fwd, "Each session's key pair exists only while the session is set up. The long-term key authenticated the exchanges and never entered a session key.")}
    <p>Every TLS 1.3 handshake (RFC 8446) uses (EC)DHE, except a handshake in the <code>psk_ke</code> mode (resumption, or a key provisioned out of band), which uses only the pre-shared key and has no forward secrecy. TLS 1.2 also allowed static RSA key transport, where the server's long-term key decrypted the premaster secret, so its theft opened every recorded session.</p>
  </div>
</section>

<section id="mitm">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">7 · Authentication</p>
    <h2>An unauthenticated exchange is open to a man in the middle</h2>
    <p>The exchange proves that each side shares a key with whoever sent the other public value, and nothing about who that was. An active attacker, called Mallory, who can change messages in transit replaces <span class="math">A</span> with her own <span class="math">gᵐ</span> toward Bob and <span class="math">B</span> with <span class="math">gᵐ′</span> toward Alice. She then shares one key with Alice and another with Bob, decrypts each message, and re-encrypts it for the other side. Neither side sees anything wrong.</p>
    {figure(f_mitm, "Top: two separate exchanges, both completed with Mallory. Bottom: a signature over Bob's public value ties it to a key Alice already trusts.")}
    <p>The fix is to bind the public values to an identity the other side can verify, with a signature or with a public key known in advance.</p>
    <p>The first is a signature. Bob signs his public value with a long-term signing key, and Alice checks the signature against Bob's certificate. A replaced value fails the check. In TLS 1.3 the signed data is a hash of the handshake so far, which includes both key shares, and the message that carries the signature is CertificateVerify. The exchange stays ephemeral, so forward secrecy is kept.</p>
    <p>The second is a known public key. If Alice already holds Bob's genuine Diffie-Hellman public key, from a certificate, a pinned value, or a key list distributed in advance, she combines her ephemeral secret with that static key. Only the holder of Bob's private key can compute the result, so Mallory gets nothing. SSH host keys, the Noise protocol patterns that use static keys, and HPKE's base mode work this way. The cost is that Bob's static private key decrypts every message ever sent to it: forward secrecy holds against the sender's key being stolen and fails against the recipient's.</p>
  </div>
</section>

<section id="hybrid">
  <div class="wrap">
    <p class="layer">For readers who know cryptography</p>
    <p class="num">8 · In hybrid encryption</p>
    <h2>The agreed secret, through HKDF, becomes the key that locks the content key</h2>
    <p><a href="{HYBRID}">Hybrid encryption</a> encrypts a message once with a random <dfn>content key</dfn>, then locks a copy of that key for each reader. Diffie-Hellman with a known public key does the locking. For each reader, the sender makes a one-time secret <span class="math">e</span>, computes <span class="math">E = gᵉ</span>, and combines <span class="math">e</span> with the reader's public key <span class="math">R = gʳ</span> to get <span class="math">Rᵉ = gʳᵉ</span>. The reader gets <span class="math">E</span> with the message and computes <span class="math">Eʳ</span>, the same value. In the figure, AEAD is authenticated encryption with associated data: a symmetric cipher that encrypts and also detects any change to the ciphertext.</p>
    {figure(f_hyb, "One reader's share of an envelope, colored as on the hybrid-encryption page: green is the content key and what it locks, blue is the public-key step. The one-time secret e is erased after use; the reader rebuilds the wrap key from E and the private key r.")}
    <p>The raw Diffie-Hellman output is never used as a key directly. <dfn>HKDF</dfn>, the HMAC-based key derivation function of RFC 5869, derives one: it extracts a pseudorandom key, <span class="math">PRK = HMAC(salt, IKM)</span>, from the input keying material <span class="math">IKM</span> (here the Diffie-Hellman output), then expands it, <span class="math">T(i) = HMAC(PRK, T(i−1) ‖ info ‖ i)</span>, where HMAC is the keyed hash of RFC 2104. The salt and the <code>info</code> label bind the key to its context.</p>
    <p>Two real formats show the pattern. In age, a widely used file-encryption tool, an X25519 recipient's wrap key is HKDF-SHA-256 with the shared secret as input, <span class="math">E ‖ R</span> as salt and <code>age-encryption.org/v1/X25519</code> as the label; the AEAD ChaCha20-Poly1305 then encrypts the 16-byte file key under that wrap key, with an all-zero nonce, which is safe because each wrap key is used once. HPKE (Hybrid Public Key Encryption, RFC 9180) does the same through DHKEM, its key encapsulation mechanism (KEM) built on Diffie-Hellman, which feeds <span class="math">E ‖ R</span> into the derivation as the KEM context.</p>
    <p>Because the reader's key is static, a stolen reader key opens every envelope sent to it. Post-quantum hybrids add ML-KEM beside X25519 so that a future quantum computer, which would break the discrete logarithm, does not open recorded envelopes; the <a href="{HYBRID}#pq">hybrid-encryption page</a> covers that.</p>
  </div>
</section>

<section id="next">
  <div class="wrap">
    <p class="num">Read next</p>
    <h2>Where this goes</h2>
    <p><a href="{EC}">Elliptic-curve cryptography, and why it is called that</a>: the same exchange done with points on a curve. X25519 and P-256, the two curves in wide use, work this way.</p>
    <p><a href="{HYBRID}">Hybrid encryption: one message, encrypted once, readable by many people</a>: the envelope that uses this exchange once per reader.</p>
    <p><a href="{SECURITY}">goat security: hard to get into, easy to rebuild</a>: where goat runs this exchange, in the handshake of every mesh tunnel and every TLS connection.</p>
  </div>
</section>
"""
    script = INTERACTIVE % {"p": P, "g": G}
    out = page("Diffie-Hellman: agreeing on a secret in public",
               "How two parties agree on a secret key when every message between them is overheard: the paint picture, "
               "a worked example with p = 23, the hardness assumptions, forward secrecy, man-in-the-middle attacks, and "
               "how hybrid encryption uses the agreed secret.", body, script,
               search="An illustrated explainer of the Diffie-Hellman key exchange. The reader follows a paint-mixing picture, then a worked example with p = 23 and sliders to pick the two secret numbers, then an expert section on hardness assumptions, forward secrecy, man-in-the-middle attacks and HKDF in hybrid encryption. Green and blue line figures on a pale sheet, light and dark.")
    write_or_check(os.path.join(HERE, "index.html"), out)


INTERACTIVE = r"""
(function () {
  var P = %(p)d, G = %(g)d, SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹';
  function sup(n) { return String(n).split('').map(function (d) { return SUP[+d]; }).join(''); }
  function pw(b, e) { var r = 1; b %%= P; while (e > 0) { if (e & 1) r = r * b %% P; b = b * b %% P; e >>= 1; } return r; }
  var box = document.getElementById('try'); box.hidden = false;
  var ra = document.getElementById('ra'), rb = document.getElementById('rb');
  function set(id, t) { document.getElementById(id).textContent = t; }
  function upd() {
    var a = +ra.value, b = +rb.value, A = pw(G, a), B = pw(G, b), sa = pw(B, a), sb = pw(A, b);
    set('oa', a); set('ob', b);
    set('ex-a', 'a = ' + a); set('ex-b', 'b = ' + b);
    set('ex-A', 'A = 5' + sup(a) + ' mod 23 = ' + A); set('ex-B', 'B = 5' + sup(b) + ' mod 23 = ' + B);
    set('ex-cA', 'A = ' + A); set('ex-cB', 'B = ' + B);
    set('ex-sa', 'Bᵃ = ' + B + sup(a) + ' mod 23 = ' + sa); set('ex-sb', 'Aᵇ = ' + A + sup(b) + ' mod 23 = ' + sb);
    set('ex-band', 'both hold ' + sa + '; the wire carried only 23, 5, ' + A + ', ' + B);
    set('tryout', 'Alice sends ' + A + ', Bob sends ' + B + ', and both compute ' + sa + '.');
  }
  ra.addEventListener('input', upd); rb.addEventListener('input', upd);
})();
"""

if __name__ == "__main__":
    build()
    for k, v in FACTS.items():
        print(f"{k}: {v}")
