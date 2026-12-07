# Why today's public-key math is under threat

*Quantum computers, AI models and the fifty-year-old trick behind every secure connection*

[ABOUT] Published by the goat project. goat is an open-source, self-hosted data fabric: it joins people, machines and services across sites into one network, encrypts every link, and decides access by who they are, not where they sit. [More about goat](../).

Your bank, your email and every website you open rest on one gap: a laptop does the forward math in a millionth of a second, and every computer on Earth could not work it backward in all the time the universe has existed.[[* For X25519, the key exchange nearly all browser connections use: about $2^{125.8}$ operations, some 2.3 trillion years at a billion billion ($10^{18}$) operations per second, against the universe's 13.8 billion years.]] Nobody ever proved that gap would last. It has held for fifty years because nobody found a way through. On 5 December, two AI labs said they had found weaknesses in the math behind some of the encryption in use today. They did not say which. Here is what is known, what is not, and why goat was built for this.

That math has a name: Diffie-Hellman key agreement, published in 1976. Each time you connect, your browser and a server that have never met use it to agree on a secret key while anyone can listen. Today it is almost always run on an elliptic curve, in a form called X25519.

[THREAD] Each connection starts here: both sides multiply a public point by a secret number.

```
[EQUATION] X25519: $G$ is a fixed point on Curve25519 and $a$, $b$ are random 32-byte numbers. A listener sees $A$ and $B$ and must recover $a$ from $A = aG$.
$$\begin{aligned} \text{you:}\quad & a \text{ random, send } A = aG \\ \text{server:}\quad & b \text{ random, send } B = bG \\ \text{both:}\quad & aB = a(bG) = b(aG) = bA \end{aligned}$$
```

[THREAD] That multiplication takes microseconds; undoing it to recover $a$ takes trillions of years.

```
[FIGURE 1] Using the key takes microseconds; cracking it takes trillions of years, unless the machine or the math changes
What is drawn: one horizontal logarithmic time axis from a microsecond to trillions of years, ticks in plain
  units (microsecond, millisecond, second, minute, hour, day, year, century, recorded history, age of the
  universe), the age of the universe as a reference line, and one row per item: using the key (one X25519 key
  agreement on a laptop, measured), three everyday times for scale (a full TLS 1.3 handshake, an eye blink, a
  web page appearing), cracking it today, cracking it if computers kept doubling in speed every two years,
  cracking it on a quantum computer, waiting for that quantum computer (a question mark, no date), and new
  mathematics (a question mark, never a value). Every value is computed or cited in build.py.
The one finding: using the key costs less than anything else a connection does; only a new machine or new
  mathematics brings cracking it into human time.
Caption: "Using a key: 44 µs. Cracking it with every computer on Earth: 2.3 trillion years. With a quantum computer: 18 minutes to a week, once one exists. With new math: unknown."
Sources for the caption: Measured on an Apple M3 with OpenSSL 4.1.0. Sources: [BioNumbers 100706](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100706), [DebugBear 2024](https://www.debugbear.com/blog/page-speed-2024), [Babbush et al. 2026](https://arxiv.org/abs/2603.28846), [Gidney 2025](https://arxiv.org/abs/2505.15917), [IEEE IRDS 2022](https://irds.ieee.org/images/files/pdf/2022/2022IRDS_MM.pdf).
```

> [DEEP CUT] "We stand today on the brink of a revolution in cryptography."
> — Whitfield Diffie and Martin Hellman, the first sentence of *New Directions in Cryptography*, November 1976. https://ee.stanford.edu/~hellman/publications/24.pdf

[KEY] The gap is a belief with a long track record. It was never a theorem. Two things could close it: a large quantum computer, which would run an algorithm known since 1994, or a new piece of mathematics. This month the second one stopped being hypothetical.

**What happened.** On 2 December three US agencies said AI companies had disclosed discoveries that "impact the security of some cryptography currently in use", and judged them no "immediate and widespread threat". The National Security Agency (NSA) told the operators of the government's most sensitive systems to speed up. On 5 December Anthropic and OpenAI said the discoveries were theirs, made separately while testing unreleased models, and that the weaknesses "are in the underlying mathematics and have always existed". Neither the labs nor the agencies named an algorithm. Within two days of the NSA's notice, Chrome, Mozilla and Microsoft all moved against one widely used elliptic curve, P-256, and nobody official has said why.

Nothing you use was broken in public this month. No one outside the labs and the government has seen the findings. The quantum computer that could break today's keys does not exist: the largest numbers ever factored by the real quantum algorithm on real hardware are still 15 and 21.

**Why it still matters today.** Encrypted traffic can be copied now and kept. If the math behind the key exchange gives way in five years, everything recorded in the meantime opens with it. That is called harvest now, decrypt later, and it is why the key exchange has to change before the threat arrives, with no grace period.

[KEY] The fix is already standardized and already carrying most web browsing: combine two key exchanges built on unrelated math, so an attacker has to break both. The second is ML-KEM, a standard from 2024 built on a different kind of problem, and the combination is written X25519 with ML-KEM. Cloudflare counts 73% of the human traffic it sees as protected this way; Mozilla counts 52% of Firefox connections.

**Where goat stands.** goat's data fabric already uses a hybrid key exchange (a classical and a post-quantum exchange combined, X25519 with ML-KEM) on its links: every link to a fabric router is TLS 1.3, the routers prefer the hybrid, and a client that supports it gets it. The rest is built and being switched on in the next few days: hybrid encryption, X25519 with ML-KEM-768, for the envelopes goat seals stored and shared data in, and a post-quantum key exchange for the mesh tunnels through NetBird's ML-KEM support. [Details at the end of this page](#goat).

**What nobody outside can say yet:** which algorithms are weaker, by how much, whether an attack needs a quantum computer, and what it would cost. Every party that has seen the findings gives the same instruction, and it is the one the quantum threat already required.

Below: the fundamentals most explainers skip, the week's events sorted into shown, claimed and guessed, and the current numbers, each with its source.

---

# How it works, and what changed this month

## 1. A secure connection does two jobs, and they fail in different ways

Explainers tend to say "encryption" and "RSA" and leave it there. A secure connection uses public-key math twice, for two unrelated purposes, and the difference decides what is urgent.

The first job is **key exchange**: two machines agree on a secret key while anyone can listen. Almost every connection does this with Diffie-Hellman, and today that nearly always means X25519, which is Diffie-Hellman on an elliptic curve called Curve25519. (RSA can do this job too, and once did. Modern TLS, the protocol behind every secure web connection, dropped that option in version 1.3.) The agreed key then drives an ordinary symmetric cipher such as AES for the rest of the conversation.

The second job is **signatures**: proving the server is who it says it is. The server presents a certificate, which is a signed statement from a certificate authority, and signs part of the handshake itself. Those signatures use RSA or an elliptic-curve scheme called ECDSA, most often on a curve called P-256.

Break the key exchange and you can read the conversation, including a copy you made years earlier. Break the signature and you can impersonate the server, but only from the day you can do it. A forged signature cannot reach back and unlock a recording, because the recording never depended on the signature staying secret.

Harvest now, decrypt later is a key-exchange problem. Signatures only have to hold on the day they are checked. So key exchange has a deadline in the past, and signatures have one in the future.

That asymmetry explains the week's news better than anything else. Key exchange has largely moved already, inside routine browser updates that nobody announced to their users. Certificates have not moved at all: of the 567 million web certificates issued in November 2026, none carries a post-quantum key (ctlogs.dev). Chrome's 15 March 2027 date is about that second job.

[THREAD] Every connection uses this math for two jobs, and a break hurts each differently.

```
[FIGURE 2] One handshake, two jobs, two different deadlines
What is drawn: a hand-drawn browser on the left and a server on the right, joined by two
  parallel lanes.
  Top lane, accent color, labeled "1 · key exchange (X25519): agree on a secret".
  Bottom lane, ink, labeled "2 · signature (certificate, ECDSA or RSA): prove who you are".
  Under the lanes, a time axis with three marks: "recorded" (a small tape-reel sketch),
  "today", "the day the math breaks".
  From "the day the math breaks", an arrow curves BACK along the top lane to the tape reel,
  labeled "opens old recordings". From the same mark a second arrow points only FORWARD
  along the bottom lane, labeled "forges new certificates from this day on".
The one finding: a break in key exchange is retroactive; a break in signatures is not.
Labels: key exchange · signature · recorded · today · the day the math breaks.
Caption: "The same break, two different kinds of damage. Only the top lane can be
  attacked in advance."
```

> [DEEP CUT] "Hoffman continued to show little interest so I dropped the course, but kept working on the idea."
> — Ralph Merkle, on the 1974 Berkeley course project in which he proposed public key distribution, *CS 244 Project Proposal*. https://www.ralphmerkle.com/1974/

## 2. Both jobs rest on two hard problems, and neither has a proof

A public-key system publishes one number and keeps a related number secret. The claim is that nobody can get from the public number to the secret one. In practice that claim rests on one of two problems.

**Factoring.** An RSA public key contains a large number $N$ made by multiplying two secret primes, $N = p \times q$. Multiplying is one step. Going back is a search. For $3233 = 61 \times 53$, trial division needs at most 16 tries. A real key uses an $N$ of 2,048 bits, 617 decimal digits.

**The discrete logarithm.** Diffie-Hellman publishes $g^a \bmod p$ and keeps the exponent $a$ secret;[[$\boldsymbol{\bmod p}$: the remainder after dividing by $p$. For example $64 \bmod 21 = 1$.]] finding $a$ from the result is the discrete logarithm ([the Diffie-Hellman page](../diffie-hellman/) works it through with $p = 23$). Elliptic-curve cryptography, including X25519 and P-256, is the same problem with points on a curve in place of numbers, written $A = aG$ ([the elliptic-curve page](../elliptic-curves/)).

[THREAD] Both jobs rest on undoing one of two easy operations.

```
[EQUATION] The two problems under every public key in use today: one step forward, a search backward.
$$\begin{aligned} \text{factoring:}\quad & p, q \;\mapsto\; N = p \times q \\ \text{discrete logarithm:}\quad & a \;\mapsto\; A = aG \end{aligned}$$
```

For factoring, the best known classical method is the general number field sieve. Its cost is roughly

[THREAD] Undoing $N = p \times q$: the best known sieve costs this much.

    $$L_N\left[\tfrac13, \sqrt[3]{64/9}\right] = \exp\!\left(\left(\tfrac{64}{9}\right)^{1/3} (\ln N)^{1/3} (\ln\ln N)^{2/3}\right)$$

which grows faster than any power of the key length but far slower than brute force. For a 2,048-bit modulus the formula gives about $2^{117}$ operations; the US National Institute of Standards and Technology (NIST) rates RSA-2048 at 112 bits of security. The largest RSA challenge numbers factored in public are RSA-250 (829 bits, February 2020) and RSA-896 (896 bits, 19 September 2026, about 30 GPU-years with the open-source CADO-NFS sieve).

For elliptic curves the textbook line, until this month, was that no sieve exists and the best attack is Pollard's rho,[[**Pollard's rho** (1978) takes pseudo-random walks through the group until two collide; it needs about the square root of the group size in steps.]] which takes about the square root of the group size: $2^{128}$ steps for P-256, $2^{126}$ for X25519. That is why a 256-bit curve key was considered as strong as a 3,072-bit RSA key. Section 8 explains why the first half of that sentence now needs a footnote.

[THREAD] Curves have no sieve; the best classical attack waits for two points to collide.

```
[PSEUDOCODE] Pollard's rho in its simplest form: a repeat among random combinations of $G$ and $A$ gives away $a$. The real algorithm walks deterministically and stores almost nothing.
input: G of prime order n, public key A = aG
repeat:
    pick c, d at random;  P = cG + dA
    if P was seen before, as c'G + d'A:
        # c + d·a ≡ c' + d'·a  (mod n)
        return a = (c − c') / (d' − d)  mod n
    remember P with (c, d)
```

[THREAD] How long until a repeat? The birthday bound gives a square root.

```
[EQUATION] A repeat is expected after about $\sqrt{\pi n / 4}$ points; the 4 counts $P$ and $-P$ as one. For Curve25519, $n \approx 2^{252}$.
$$\sqrt{\pi n / 4} \approx 2^{125.8} \text{ steps}$$
$$2^{125.8} / 10^{18} \text{ a second} \;\approx\; 2.3 \text{ trillion years}$$
```

> [DEEP CUT] "At the same time, theoretical developments in information theory and computer science show promise of providing provably secure cryptosystems, changing this ancient art into a science."
> — Diffie and Hellman, *New Directions in Cryptography*, 1976. https://ee.stanford.edu/~hellman/publications/24.pdf

Neither problem has ever been proved hard. A proof would require showing that $\mathsf{P} \neq \mathsf{NP}$ and more besides. The evidence is that clever people tried for decades and failed. This is why "a machine that is good at mathematics" is a different kind of threat from "a faster computer": more speed shortens the cracking times in Figure 1, while new mathematics attacks the reason they are long.

[THREAD] Against key length: the sieve keeps climbing, Shor's algorithm stays near the floor.

```
[KEEP FIGURE 3] Work against key length: trial division, the number field sieve, Shor
Keep the current page's chart, redrawn by hand: x axis "length of N in bits" (64 to 4096),
  y axis "work, as a power of two" (2⁰ to 2²⁰⁰). Three curves: trial division (straight
  up), number field sieve (bends, keeps climbing, 2¹¹⁷ at 2048), Shor (near the floor,
  2³¹ at 2048 by the Gidney-Ekerå 2019 formula). Mark the public records RSA-250 (2020)
  and RSA-896 (2026) on the sieve curve.
The one finding: the sieve bends but keeps climbing; Shor's curve stays near the floor.
```

### The patterns in the primes

Primes look ordered at a glance, and patterns appear everywhere they are drawn, yet none of these patterns gives a shortcut to factoring a large number; that is why factoring stays hard. The patterns are real. They come from which remainders a prime can leave (above 3, every prime leaves 1 or 5 when divided by 6, so it can only fall on certain lines) and from the steady average rate at which primes thin out. They say where primes can sit and roughly how many there are. They say nothing about which two primes multiply to a given $N$.

[THREAD] The primes look patterned, yet no pattern says which two multiply to $N$.

```
[GALLERY] primes
```

## 3. A quantum computer does not try every key; it listens for a rhythm

The popular picture, a machine that tries all the answers at once, is wrong, and it hides why only some cryptography is exposed. Peter Shor's 1994 algorithm works because factoring has a hidden repeating pattern, and a quantum computer is good at exactly one thing here: finding the period of a repeating pattern.

> [DEEP CUT] "This may not be true when quantum mechanics is taken into consideration."
> — Peter Shor, on the belief that an ordinary computer can simulate any physical device with at most a polynomial slowdown, *Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer*, 1994. https://arxiv.org/abs/quant-ph/9508027

Pick any number $a$ that shares no factor with $N$, and list $a^1, a^2, a^3, \dots \bmod N$. The list always comes back to 1 and then repeats. The number of steps before it repeats is the period, $r$. Once $r$ is known, factoring is school arithmetic.

[THREAD] Shor's way in: the powers of $a \bmod N$ repeat, and the period leads to the factors of $N$.

```
[KEEP FIGURE 4] The powers of 2 modulo 21 repeat every 6 steps
Keep the current page's plot, hand-drawn: x axis "exponent x" 0 to 20, y axis "2ˣ mod 21".
  Dots at 1, 2, 4, 8, 16, 11, then repeating. Two brackets under the axis, each labeled
  "period r = 6".
The one finding: the list repeats, and the length of the repeat is the whole secret.
```

The recipe: if $r$ is even, compute $h = a^{r/2} \bmod N$. Then $h^2 - 1 = (h - 1)(h + 1)$ is a multiple of $N$, so the greatest common divisor (gcd) of $h - 1$ with $N$, and of $h + 1$ with $N$, usually splits $N$. A gcd is quick even for numbers hundreds of digits long.

[THREAD] Knowing the period $r$, two gcds split $N$; here for 21 and 15.

| Step | $N = 21$ | $N = 15$ |
|---|---|---|
| 1. pick $a$ | $a = 2$ | $a = 7$ |
| 2. powers of $a \bmod N$ | $1, 2, 4, 8, 16, 11, 1, \dots$ | $1, 7, 4, 13, 1, \dots$ |
| 3. the period $r$ | $r = 6$: $2^6 = 64 = 3 \cdot 21 + 1$ | $r = 4$: $7^4 = 2401 = 160 \cdot 15 + 1$ |
| 4. half-way value | $2^3 = 8$ | $7^2 = 49 \equiv 4$ |
| 5. two gcds | gcd(7, 21) = 7, gcd(9, 21) = 3 | gcd(3, 15) = 3, gcd(5, 15) = 5 |
| result | $21 = 7 \times 3$ | $15 = 3 \times 5$ |

Not every $a$ works. With $N = 15$ and $a = 14$ the period is 2 and $h = 14$, which is $-1 \bmod 15$; the gcds come out as 1 and 15 and say nothing, so one picks another $a$. For $N = 21$, 6 of the 11 usable choices work, and in general at least half do.

The catch is step 3. For a 2,048-bit $N$ the period can be almost as large as $N$. Listing powers until they repeat would take longer than the sieve. The quantum computer's only job is that one step.

[THREAD] The whole algorithm, with the one step that needs a quantum computer.

```
[PSEUDOCODE] Shor's algorithm for factoring. Only period() runs on the quantum computer; the rest is school arithmetic.
input: N = p·q
repeat:
    pick a at random, 1 < a < N
    # a lucky guess already shares a factor
    if gcd(a, N) > 1: return gcd(a, N)
    r = period(a, N)
    if r is even and a^(r/2) ≢ −1 (mod N):
        h = a^(r/2) mod N
        return gcd(h − 1, N), gcd(h + 1, N)

period(a, N):
    Q = the power of 2 with N² ≤ Q < 2N²
    load every x from 0 to Q − 1 at once
    compute a^x mod N on all of them
    quantum Fourier transform; measure y
    # y/Q lies close to a fraction k/r
    return r from the continued fraction of y/Q
# N = 21, a = 2: Q = 512, y = 85,
#   85/512 ≈ 1/6, so r = 6
```

A register of $m$ qubits[[**Qubit**: the quantum computer's unit of memory. Measured, it gives 0 or 1; before that it carries an amplitude for each value.]] can hold a superposition of all $2^m$ values at once, each with an amplitude, a number that can be positive, negative or complex. Shor's algorithm loads every exponent $x$ from $0$ to $Q - 1$, computes $a^x \bmod N$ on all of them in one pass, and applies the quantum Fourier transform. The transform makes the amplitudes of wrong answers cancel and those that fit the rhythm add up, the way waves reinforce where crest meets crest. Measuring then gives one number $y$, almost always close to a multiple of $Q/r$.

[THREAD] The quantum step for $N = 21$: spikes at multiples of $Q/r$ give $r = 6$.

```
[KEEP FIGURE 5] Six spikes: what the measurement returns for $N = 21$, $a = 2$
Keep the current page's computed plot, hand-inked: x axis "measured value y (0 to 511)",
  y axis "probability". Six spikes at multiples of 512/6 (0, 85, 171, 256, 341, 427).
  Annotation on the second spike: "85/512 ≈ 1/6, so r = 6".
The one finding: 93% of the probability lies within one step of the six spikes.
Note for the builder: the values are exact, from the build script (Q = 2⁹ = 512; the
  algorithm needs Q ≥ N²). The spikes at 0 and 256 each hold 0.167; the others split
  between two neighbors because 512/6 is not a whole number.
```

An ordinary computer finishes the job. The fraction $85/512$ is closest to $1/6$ among fractions with a small denominator (the continued-fraction expansion finds it), so $r = 6$. A reading of 171 gives $1/3$, a divisor of the period; checking $2^3 \bmod 21 = 8 \neq 1$ and doubling recovers 6. A few runs settle it.

The discrete logarithm falls to the same idea in two dimensions. Take $g = 5$, $p = 23$ and the public value $h = 5^6 \bmod 23 = 8$. Look at $5^x \cdot 8^y \bmod 23$ for every pair $(x, y)$. Because $8 = 5^6$, the product is $5^{x + 6y}$, which equals 1 exactly when $x + 6y$ is a multiple of 22. The pairs where it equals 1 form a slanted, repeating pattern, and the slant is the secret.

[THREAD] A discrete logarithm is the same problem: a period in two dimensions.

```
[KEEP FIGURE 6] The secret exponent is the slant of a grid
Keep the current page's grid, hand-drawn: x from 0 to 21 across, rows y = 0 to 7. One
  marked dot per row where 5ˣ · 8ʸ mod 23 = 1; each row's dot sits 6 places left of the
  one above, wrapping at 22. A slanted pencil line through the dots, labeled "step = 6 =
  the secret".
The one finding: a discrete logarithm is a period in two dimensions, so the same
  machine reads it.
```

On an elliptic curve, multiplication is replaced by point addition and nothing else changes. Because curve keys are short, 256 bits where RSA uses 2,048 to 3,072, the circuit is far smaller: under 90 million Toffoli gates for a 256-bit curve against about 6.5 billion for RSA-2048 (section 10 has the table).

[THREAD] On a curve, the same machine reads the secret key from one measurement.

```
[PSEUDOCODE] Shor's algorithm for a curve key, with registers of size $n$ as in the textbook version. The point additions are the costly part.
input: G of prime order n, public key A = aG
load every pair (x, y), 0 ≤ x, y < n, at once
compute xG + yA = (x + a·y)G on all of them
quantum Fourier transform on both registers
measure (u, v)
# only pairs with v ≡ a·u (mod n) can come out
return a = v · u⁻¹ mod n
# Figure 6's group (5^x · 8^y mod 23): every
# possible (u, v) has v ≡ 6u (mod 22)
```

On a quantum computer, elliptic curves fall first. The short keys that made them the efficient choice against ordinary computers make them the cheap target for Shor.

## 4. AES and hashes mostly survive, because they have no rhythm to find

Symmetric ciphers such as AES, and hash functions such as SHA-256, have no period. The best known quantum attack on them is Grover's algorithm (1996), which finds one key among $2^k$ in about $2^{k/2}$ steps. That is a square root, and it is proven that no quantum algorithm does better on unstructured search.

[THREAD] AES has no period; Grover's search gains only a square root, even in parallel.

```
[EQUATION] Grover's search for one key among $2^k$, on one quantum computer and split across $M$ of them: finishing a million times sooner takes $M = 10^{12}$.
$$T_1 \approx \tfrac{\pi}{4}\sqrt{2^k} = \tfrac{\pi}{4}\,2^{k/2}$$
$$T_M \approx \tfrac{\pi}{4}\sqrt{2^k / M} = T_1 / \sqrt{M}$$
```

A square root sounds alarming for AES-128: $2^{64}$ steps. Two things blunt it. Each step is a full AES computation run on error-corrected qubits, which is enormously slower than a classical AES. And the steps must run one after another. Classical brute force splits perfectly: a million machines finish a million times sooner. Grover does not. Splitting the search across $M$ quantum computers gains only a factor of $\sqrt{M}$, so finishing a million times sooner takes a trillion machines.

AES-256 keeps $2^{128}$ work against Grover, the margin AES-128 has today against ordinary computers. Finding an input for a given SHA-256 output takes about $2^{128}$ Grover steps. This is why the migration is about public-key algorithms only. NIST's transition plan, IR 8547 (final, 27 October 2026), deprecates the quantum-vulnerable public-key algorithms at every approved strength after 2030 and disallows them after 2035.

[THREAD] Side by side: Grover halves the bits; Shor removes nearly all of them.

```
[KEEP FIGURE 7] Shor breaks today's public keys; the replacements resist it, and two candidates fell to ordinary computers
Keep the current page's paired bars, redrawn by hand. Five rows, each with a gray bar
  "best classical attack" and an accent bar "with a quantum computer":
  AES-128: 2¹²⁸ → 2⁶⁴ (Grover) · AES-256: 2²⁵⁶ → 2¹²⁸ (Grover) ·
  RSA-2048: 2¹¹² → 2³³ (Shor) · 256-bit curve: 2¹²⁸ → 2²⁶ (Shor) ·
  ML-KEM-768: 2¹⁸³ → 2¹⁶⁶ (no Shor; the Kyber round-3 specification's core-SVP estimates).
  Axis: "work in bits: each extra bit doubles the effort".
  Margin note beside the Grover rows: "and these steps cannot be shared out:
  a million times faster needs a trillion machines".
  Below a rule, "post-quantum candidates broken on ordinary computers": SIKE and Rainbow,
  each a dashed bar "designed to be as hard as AES-128" and a cross: SIKE in about ten
  minutes on one processor core (Castryck and Decru, 2022); Rainbow in 53 hours on a laptop
  (Beullens, 2022).
Caption: "The new algorithms resist Shor, but young algorithms can fall to ordinary computers, which is why connections combine a new exchange with an old one."
Footnote for the caption: the units differ (a Grover step is a full AES evaluation, a Shor count is Toffoli gates, ML-KEM's is a core-SVP estimate), so read the bars for the size of the drop.
```

## 5. Error correction is the wall between the algorithm and the machine

Shor's algorithm has been ready for 32 years. What is missing is a machine that can run billions of operations without one uncorrected mistake.

A **physical qubit** is the device: a superconducting loop, a trapped ion, a single atom held by a laser. The best of them get an operation wrong about once in a thousand tries. A **logical qubit** is a qubit the algorithm can trust, made by spreading its state across many physical qubits and checking them against each other continuously. All the resource estimates count logical qubits and Toffoli gates (a three-qubit operation that dominates the cost on an error-corrected machine).

[THREAD] Error correction makes one reliable qubit from many unreliable ones.

```
[EQUATION] A surface code of distance $d$: qubits per logical qubit, and its error rate when the physical rate $p$ is below the threshold $p_{\text{th}}$. Willow's $d = 7$ patch is 97 qubits by this count plus 4 that remove leakage, with $\Lambda = 2.14$.
$$n_{\text{phys}} = 2d^2 - 1$$
$$\varepsilon_L(d) \approx C \left(\frac{p}{p_{\text{th}}}\right)^{(d+1)/2}$$
$$\Lambda = \frac{\varepsilon_L(d)}{\varepsilon_L(d+2)} \approx \frac{p_{\text{th}}}{p}$$
```

Factoring RSA-2048, in Craig Gidney's 2025 estimate, takes 1,399 logical qubits and about 6.5 billion Toffoli gates. With gates that fail once in a thousand, a run of 6.5 billion gets nowhere. Error correction is the difference, and it is expensive: Gidney's design needs a little under a million physical qubits, about 700 for every logical one once the factories that prepare special states are counted, running for under a week.

The real progress in the last two years is that error correction now demonstrably works. In December 2024 Google's Willow chip showed a logical memory whose error rate fell by a factor of 2.14 each time the code grew a step, down to 0.143% per cycle on a 101-qubit patch. That is one logical qubit, holding still. On 30 July 2026 IBM and the University of Chicago ran a computation on 70 encoded logical qubits with 468 logical T gates, using a scheme that detects errors and discards bad runs. RSA-2048 needs 6.5 billion Toffolis, each worth several T gates, on twenty times as many logical qubits, with errors corrected, not discarded.

Count logical qubits and gates, never the qubit number in a press release. Today's largest machines have physical qubits in the thousands. The published attacks need error-corrected machines hundreds of times larger, and the gap is closing from both ends.

[THREAD] Counted for RSA-2048: 1,399 logical qubits at about 700 physical each.

```
[FIGURE 8] One qubit the algorithm can trust is built from hundreds it cannot
What is drawn: three panels left to right, hand-drawn.
  Panel A, "one physical qubit": a single small circle with a wobble mark; label
  "wrong about once in 1,000 operations".
  Panel B, "one logical qubit": a square patch of small circles (draw a 7 × 7 grid of
  data qubits with check qubits between, about 100 circles), a bold outline around it;
  label "Google Willow, 2024: 101 qubits hold one logical qubit; each step up in size
  cuts the error by 2.14".
  Panel C, "the machine for RSA-2048": a wide field of 1,399 tiny bold squares (suggest
  them as a dense grid, do not draw each), with a bracket "1,399 logical qubits ≈ just
  under 1,000,000 physical qubits (Gidney, 2025)". Beside it, to the same scale, a
  speck labeled "largest chips today: hundreds to thousands of physical qubits".
The one finding: the published attack needs about 700 physical qubits per logical
  qubit, and no machine is within a factor of a hundred of the total.
Caption: "The algorithm counts the bold squares. The lab has to build the dots."
```

## 6. Factoring 15 and 21 tells you nothing about RSA-2048

The largest numbers factored by running Shor's algorithm on real hardware are 15 (2001, seven qubits in a vial of molecules) and 21 (2012, photons). Twenty-five years, one step. It is tempting to draw a line through those two points and conclude the threat is centuries away, or to see a headline about 21 and think the countdown has started. Both readings are wrong, for the same reason.

Those experiments used circuits simplified with knowledge of the answer. If you already know the period, most of the circuit can be deleted. In 2013 Smolin, Smith and Vargo showed how far that goes: with the same trick, two qubits can "factor" any product of two primes, and they did it for RSA-768 and for a 20,000-bit number. Their abstract draws the conclusion: "the correct measure of difficulty when implementing Shor's algorithm is not the size of number factored, but the length of the period found." In 2025 Peter Gutmann and Stephan Neuhaus made the same point less politely, matching the quantum factoring records with a 1981 VIC-20 home computer, an abacus and a dog.

So small demonstrations are not rungs on a ladder to 2,048 bits. The honest progress indicators are different ones: logical error rates falling as codes grow, the number of logical qubits that can compute together, and the number of reliable gates in a row. By those measures the field went from zero logical qubits below threshold to dozens in two years. Factoring a number nobody could factor by hand will come late, and when it does, it will not climb slowly from 21: an error-corrected machine that can run a million reliable gates is most of the way to one that can run a billion.

[THREAD] Factoring 21 took a handful of gates; RSA-2048 takes billions in a row.

```
[FIGURE 9] From 21 to RSA-2048 is a change of kind, drawn to scale it would not fit
What is drawn: a hand-drawn logarithmic "gates that must all succeed" axis running left
  to right, 1 to 10 billion. Three marks:
  far left: "factoring 21 (2012): a handful of gates, circuit shortened using the answer"
  with a tiny doodle of an abacus and a dog beside it, labeled "also achieved by:
  abacus, dog (Gutmann and Neuhaus, 2025)";
  middle: "largest error-detected logical computation (IBM and U. Chicago, July 2026):
  468 T gates on 70 logical qubits";
  far right: "RSA-2048 (Gidney, 2025): 6.5 billion Toffoli gates on 1,399 logical
  qubits".
  A dashed bracket over the long empty stretch between the middle and right marks,
  labeled "what error correction has to cover".
The one finding: the demonstrations and the target differ by seven orders of magnitude
  in gates, and the size of the number factored measures none of it.
```

## 7. One week: what was shown, what was claimed, what was guessed

Two different things get called "breaking cryptography". A bug is a mistake in one program: a library frees memory twice, or leaks timing. Patch the program and the mathematics is untouched. A mathematical break is a faster way to solve the hard problem itself. Every correct program built on that problem is affected, and the fix is to replace the algorithm.

[THREAD] The labs say their findings are in the math itself, not one program.

```
[KEEP FIGURE 10] A bug breaks one program; a break in the math breaks all of them
Keep the current page's two-panel sketch. Left, "a bug in one program": three program
  boxes standing on one slab labeled "the hard problem"; program 2 cracked; note "fix:
  patch program 2; the others are unaffected". Right, "a break in the math": the same
  three boxes, the slab cracked beneath all of them; note "every correct program falls;
  fix: replace the algorithm".
The one finding: the labs said their findings are of the second kind.
```

AI models had been doing both kinds of work all year, on targets that matter less than RSA and elliptic curves. The record, by date, with its status:

[THREAD] The year's record, each event tagged by how far it was shown.

| Date (2026) | Headline | In short | Full statement | Status |
|---|---|---|---|---|
| 9 June | OpenSSL fixes a memory bug found with Claude | A bug in one program, CVE-2026-45447. The mathematics is untouched. | OpenSSL patched CVE-2026-45447, a use-after-free in `PKCS7_verify()`, credited to a researcher working with Claude and Anthropic Research. | Shown, patched; an implementation bug |
| 28 July | Claude finds cheaper attacks on HAWK and on weakened AES | HAWK, never deployed, was withdrawn the next day. Full AES is unaffected. | Anthropic: Claude Mythos Preview cut key recovery for HAWK-256, a candidate post-quantum signature, from about $2^{64}$ to about $2^{38}$, and found a 200 to 800 times faster attack on AES-128 reduced to 7 of its 10 rounds. The HAWK team withdrew the scheme the next day (postquantum.com). | Shown; HAWK was never deployed, full AES unaffected |
| 19 September | RSA-896 factored by the classical sieve, run by Claude on GPUs | Engineering: the sieve's running time was not meaningfully improved. | RSA-896 factored with the classical sieve; Claude ported CADO-NFS to GPUs and ran it on up to 2,048 of them. The announcement says the sieve's running time was not meaningfully improved. | Shown; engineering, no new mathematics |
| 16 October | Claude traces where the NIST curves' seeds came from | Timestamps from 1997 and 1998 fed a C library generator. No weakness follows. | Anthropic: Claude traced the published seeds of the NIST curves P-192 to P-521 to a C library random-number generator seeded with timestamps from 1997 and 1998. "This is not a cryptographic break, new attack, or weakness in the ECDSA curves." | Shown; no weakness |
| 17 October | OpenAI preprint claims to refute the Exponential Time Hypothesis | An outside analysis: it beats brute force only on inputs too large to write down. | OpenAI posted a preprint claiming to refute the Exponential Time Hypothesis, a standard conjecture about how hard certain search problems are. An outside analysis found its bounds beat brute force only for inputs too large ever to be written down. | Claimed, under review; no direct effect on any key |
| 6 November | DeepMind agents find two weaknesses in legacy 1,024-bit RSA | Reported by the press. 2,048-bit keys are unaffected. | Google DeepMind said supervised AI agents found two weaknesses in legacy 1,024-bit RSA (a faster forgery method and cheaper batch factoring); 2,048-bit keys unaffected (as reported by MIT Technology Review and others). | Reported; legacy key size |
| 6 to 27 November | Preprints cut the quantum circuit for RSA-2048 below a billion gates | One used AI-driven search. On paper, not peer reviewed. | Preprints from Singapore Management University and a Tsinghua University group cut the gate count of Shor's circuit for RSA-2048 to under one billion Toffolis at about 2,400 logical qubits, the Tsinghua one by "large language model (LLM)-driven search". | Published, not peer reviewed; on paper |
| 20 November | A machine-checked proof of the Riemann hypothesis is announced | Levent Alpöge, an Anthropic mathematician, working with Claude. | A proof of the Riemann hypothesis by Anthropic mathematician Levent Alpöge, working with Claude, was announced with a machine-checked formalization (MIT Technology Review). | The background to "previously unsolved problems" |
| 30 November | Claude proves a quantum attack on the lattices under ML-KEM | A real theorem at a galactic cost: above $2^{1000}$ operations at real sizes. | Anthropic published four lattice papers with results "discovered by an internal research Claude model". The headline is a quantum algorithm against the module lattices under ML-KEM and ML-DSA, NIST's post-quantum standards. | Proven; cost above $2^{1000}$ operations at real sizes |
| 2 December | US agencies: AI firms disclosed weaknesses in some cryptography in use | No immediate and widespread threat, they say. The findings are not public. | The Office of the National Cyber Director (ONCD), the NSA and the Cybersecurity and Infrastructure Security Agency (CISA): "American SI companies have disclosed discoveries that impact the security of some cryptography currently in use"; the advances "do not present an immediate and widespread threat". SI is the statement's own term, Super Intelligence. | Stated by the government; findings not public |
| 2 December | Bochum group posts a faster classical attack on curve logarithms | The first to beat Pollard's rho asymptotically. No effect at real sizes. | Akshima and seven co-authors at Ruhr University Bochum posted the first classical algorithm for elliptic-curve discrete logarithms that is asymptotically faster than Pollard's rho. | Published, not peer reviewed; no effect at real sizes |
| 3 December | Chrome will stop trusting P-256 certificate-authority keys | From 15 March 2027. Mozilla and Let's Encrypt the same day, Microsoft a day later. | Chrome will stop trusting certificate-authority keys on P-256 from 15 March 2027. Mozilla and Let's Encrypt published plans the same day; Microsoft followed on 4 December. | Policy; no attack described |
| 5 December | Anthropic and OpenAI: unreleased models found weaknesses in the math | Not in NIST's post-quantum standards. Which algorithms: withheld. | Anthropic and OpenAI, jointly: weaknesses "in some of the cryptography that protects the internet", found separately, reported to the US government, unrelated to the lattice papers, with no effect on NIST's post-quantum standards. Methods and affected algorithms withheld. | Claimed; not public |

### The lattice papers: a real theorem at an unreal scale

The 30 November result deserves a careful reading because it touches the replacement algorithms. Anthropic's first paper gives a quantum algorithm for module lattices whose running time is quasi-polynomial in one parameter, the degree $n$ of the polynomial ring. Before it, every known attack was exponential. The Cryptography Incident Review Group, 21 cryptographers briefed on 16 November, published its assessment the day the papers appeared.

[THREAD] The proven quantum attack on ML-KEM's lattices costs far beyond any real computer.

> [QUOTE] "Those earlier attacks are already far beyond practical reach, and the scale of the new attack is galactic."
> — Cryptography Incident Review Group, *Initial Assessment of Anthropic's Findings on Lattice Cryptography*, 30 November 2026. https://cirg.org/statements/1/

The group's footnotes carry the substance. Even $2^{1000}$ quantum operations "would be far below its cost" for the smallest parameter sets, ML-KEM-512 and ML-DSA-44. The speedup applies as $n$ grows, and ML-KEM does not grow that way: it keeps $n = 256$ fixed and reaches higher security by raising the module rank $k$, in which the attack is worse than exponential. The same papers found no improvement in classical attacks, and none against unstructured lattices. The group also wrote that "it is reasonable to expect that the attack will be improved in the near future", recommended the highest parameter set an application can afford, and encouraged "hybrids that combine schemes based on different mathematical foundations".

Yael Kalai of MIT, who was in the briefing, told *Nature* the algorithm lives "in theoryland".

> [PULL QUOTE] "Nothing in the world we live in has changed at all."
> — Yael Kalai, MIT, quoted in *Nature*, "Anthropic releases quantum code-breaking algorithm — but the Internet is safe for now". https://www.nature.com/articles/d41586-026-03913-3

Scott Aaronson took the less comfortable lesson from the same facts: he is "deeply uncomfortable with any cryptosystem whose security rests only on constant factors", because astronomical constants "can be and often are astronomically improved". Both readings are fair. The practical upshot is the review group's: keep migrating, and keep the second lock.

One detail from the run-up is worth keeping for its own sake. A cryptocurrency executive posted a hash of the unreleased paper's title, to prove later that he had known it. Someone recovered the title within days by having AI models guess plausible titles until one matched. A hash commitment protects a secret only if the secret is hard to guess.

> [QUOTE] "There was even a threat that we could be prosecuted under the International Traffic in Arms Regulations (ITAR), since technical literature on cryptography was considered an implement of war by the ITAR."
> — Martin Hellman, on publishing in 1976 and 1977, *Work on Cryptography*. https://ee.stanford.edu/~hellman/crypto.html

### The undisclosed findings: what the documents say

The NSA advisory is the most informative document, and what it says has to be read from its lists. It tells operators to inventory algorithms outside its approved suites, and its examples, as quoted by Filippo Valsorda, are "DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated Diffie-Hellman groups, pairing-based cryptography". RSA is not on the list. For certificate roots it accepts "RSA 3K or P-384". And for the first time it accepts a hybrid key exchange, the X25519 with ML-KEM pairing defined in RFC 10024, having argued against hybrids for years.

Valsorda, who maintains Go's cryptography libraries, published his reading within hours:

> [QUOTE] "256-bit elliptic curves (P-256 and Curve25519/X25519/Ed25519) are likely broken or significantly weaker than we thought"
> — Filippo Valsorda, *What to Make of the NSA Advisory*, 2 December 2026. https://words.filippo.io/nsa-advisory/

He also argued the attack must be classical, since the advisory mentions no progress on quantum hardware. Mozilla, which says it has not been briefed, wrote the next day:

> [QUOTE] "The nature of the discoveries has not been disclosed to Mozilla, but we understand there has been a substantial advance in classical cryptanalysis of at least one widely deployed public-key cryptosystem."
> — Mozilla, *Accelerating Mozilla's post-quantum cryptography transition*, 3 December 2026. https://blog.mozilla.org/en/mozilla/post-quantum-transition/

Mozilla assumes such a system "could now be within reach of well-resourced state actors", calls that an "immediate but narrow threat", and is moving Firefox to prefer the larger curve P-384 over X25519 and P-256 wherever the hybrid is unavailable. Chrome's P-256 rule arrived the same day. BleepingComputer checked which sites chain to a P-256 authority key today and found, among others, Google, Cloudflare, OpenAI, Anthropic's API and the FBI.

A sober counter-reading comes from people who know the NSA's habits. The agency has excluded P-256 from its own suite since 2015, so much of the list could have been written from old policy (postquantum.com). Blockstream's Jonas Nick called the evidence for a broken 256-bit curve "very thin", since the same advisory recommends a larger curve as the fallback (Gizmodo). And the former NSA cybersecurity director put it this way:

> [QUOTE] "This is a strategic call to arms. It is not a tactical emergency."
> — Rob Joyce, former NSA director of cybersecurity, on LinkedIn, quoted by Cybersecurity Dive, December 2026. https://www.cybersecuritydive.com/news/ai-encryption-quantum-nsa-cisa-oncd-cryptography-warnings/876273/

Sorted by how much weight each can bear:

[THREAD] Sorted by how much weight each piece of the week can bear.

- **Shown in public:** implementation bugs; attacks on a withdrawn candidate and on reduced-round AES; a galactic quantum algorithm against structured lattices; smaller quantum circuits on paper; a classical factoring record by engineering. None of it breaks RSA, Diffie-Hellman, elliptic curves, full AES, ML-KEM or ML-DSA as deployed.
- **Claimed, not shown:** two labs found weaknesses in the mathematics of some deployed cryptography that is not post-quantum; three US agencies and the UK's National Cyber Security Centre say the findings are real. No algorithm, method or cost is public.
- **Inferred:** that the target is 256-bit elliptic curves and the attack is classical. The NSA's list, the three browser makers' actions and Mozilla's wording all fit. None of them says so.
- **Reported by the press:** that RSA-2048 is not compromised (Financial Times, two sources); that the NSA asked the labs to pause cryptanalysis work (New York Times; Reuters adds Google).
- **Rumor:** specific figures such as an attack costing $2^{85}$ operations. Section 8 explains where that number comes from and why it deserves no more weight than that.

## 8. What "weaknesses in the math" can mean, and what it cannot

The phrase covers a wide range, and the labs' statement does not say where in the range they stand.

**It cannot mean a bug.** A weakness that has "always existed" in the "underlying mathematics" is not fixed by a patch, and it applies to every recording ever made under the affected algorithm.

**It need not mean a break.** Cryptographers measure strength in bits: 128 bits means the best attack costs about $2^{128}$ operations. An algorithm is weakened when someone finds an attack that costs fewer, and an algorithm can be badly weakened and still far out of reach. SHA-1 is the standard example. In 2005 Xiaoyun Wang's team showed collisions could be found in about $2^{69}$ steps where $2^{80}$ had been promised. NIST deprecated it in 2011. The first actual collision was produced in February 2017. Twelve years passed between "weaker than we thought" and "broken in front of you", and everyone who left on schedule never noticed the second date.

**The margin is the product.** A 256-bit curve was sold as 128 bits. The rumor that circulated last week, unconfirmed, is of an attack around $2^{85}$. That figure has a public ancestor: in 2012 Daniel Bernstein and Tanja Lange showed that a P-256 key can in principle be found in about $2^{85}$ steps after a one-time precomputation of about $2^{170}$, a precomputation nobody can perform, and wrote that such attacks "do not indicate any actual security problem". An attack that reached the same cost without the impossible precomputation would be new. It would put 256-bit curves near the strength of 1,024-bit RSA, which nobody has broken in public and nobody is allowed to deploy. Ledger's chief technology officer estimated the cost of one key at that level at 1.5 to 15 billion dollars in custom chips (Gizmodo): out of reach for criminals, conceivable for a state. That matches Mozilla's "immediate but narrow" and the agencies' "not immediate and widespread". It is still a rumor.

**What did become public is stranger than the rumor.** On the day of the NSA advisory, the Bochum group posted an algorithm that computes elliptic-curve discrete logarithms in subexponential time[[**Subexponential**: faster than any exponential in the key length, slower than any polynomial. The number field sieve is the familiar example.]] on an ordinary computer, using a tensor-contraction method from OpenAI's October preprint. For forty years the absence of any such algorithm was the reason to prefer curves. The authors state that the "estimated crossover with Pollard's rho lies far beyond the group sizes of deployed curves". A follow-up paper two days later computed how far for a deterministic variant: it is slower than exhaustive search for every prime below $2^{2^{2^{524279}}}$. Its abstract ends: "None of this affects any curve used in practice."

So the public record now holds two results of the same shape, one against lattices and one against curves: real theorems, with constants so large that they change nothing you can measure. Whether the labs' undisclosed findings are of that shape or a practical one is the question nobody outside can answer.

[THREAD] Weakened means fewer bits on this ruler; the rumored $2^{85}$ is unconfirmed.

```
[FIGURE 11] Weakened is a position on a ruler, and the ruler is what you paid for
What is drawn: a vertical hand-drawn ruler of "security in bits", 0 at the bottom, 130 at
  the top, with a note at the side: "each bit doubles the attacker's work".
  Solid marks (public, sourced):
    128 · "256-bit curves as sold; AES-128"
    112 · "RSA-2048"
    80  · "RSA-1024: never broken in public, no longer allowed"
    63  · "SHA-1 collision, computed in 2017; warned of in 2005"
  One dashed, gray, hollow mark:
    85 · "rumored cost of the undisclosed curve attack (unconfirmed)"
  A bracket from 128 down to the dashed mark labeled "margin that may be gone".
  A second bracket from the dashed mark down to 63 labeled "margin that would be left".
The one finding: an algorithm can lose a third of its bits and still be beyond anyone's
  reach today; it is retired because data must stay secret for decades and attacks
  only improve.
Rule for the builder: the dashed mark must look different in kind from the solid ones.
```

## 9. Two locks on unrelated math: what a hybrid buys, and what it does not

The response everyone has converged on is a hybrid key exchange. The two sides run X25519 and ML-KEM-768 side by side, in the same handshake, and feed both results into the function that derives the session key. An attacker has to recover both secrets to get the key.

ML-KEM (NIST's FIPS 203, August 2024) rests on a lattice problem with no known relation to factoring or discrete logarithms. A lattice is a regular grid of points made by adding whole-number multiples of a few basis vectors. Hide a lattice point by nudging it a small random distance, publish the nudged point, and ask for the original. In two dimensions the eye does it instantly. In hundreds of dimensions it depends entirely on which description of the grid you hold. With short, nearly perpendicular basis vectors, rounding finds the nearest point. With long, nearly parallel ones, which describe exactly the same grid, rounding lands far away, and no practical method, classical or quantum, is known to repair that. The private key is the good description. The public key is the bad one.

[THREAD] The second lock, ML-KEM, hides its secret in a lattice instead.

```
[FIGURE 12] The same dots, described two ways: one description finds the hidden point, the other cannot
What is drawn: two side-by-side panels with the SAME dots in the same places, and in both, in the
  same place, the hidden point circled and the published point (hidden point plus small noise)
  marked x right beside it.
  Left, "the secret key: short, square directions": two short, nearly square directions drawn from a
  nearby dot; the plane tiled by small square cells; the x sits inside one, and an arrow rounds it
  to that cell's nearest corner, which is the hidden point (check mark). Under it: "round to the
  nearest corner: the hidden point".
  Right, "the public key: long, slanted directions for the same dots": two long, nearly parallel
  directions; the plane tiled by long thin slanted cells, clipped to the panel; the x sits inside
  one whose nearest corner is a different dot, and the arrow rounds to it (cross). Under it:
  "round to the nearest corner: the wrong point".
The one finding: the trapdoor is a good description of a grid whose bad description is public.
Rule for the builder: the published point, the hidden point and the dots are identical in both
  panels; build.py checks that rounding finds the hidden point on the left and a different, farther
  dot on the right, and that each is the nearest corner of the cell the x sits in.
Caption: "Finding the nearest dot is easy with short, square directions and hopeless with long, slanted ones; ML-KEM does this in 768 dimensions."
```

In the form ML-KEM uses, Module Learning With Errors, the public key is a matrix $A$ and $b = As + e \bmod q$, where $s$ is the secret and $e$ is small noise. Without $e$, school linear algebra recovers $s$. The noise is the whole difficulty. A miniature with $q = 97$:

[THREAD] In numbers: the public key is $b = As + e \bmod q$, and the noise $e$ hides $s$.

    $$A = \begin{pmatrix} 23 & 61 & 8 \\ 45 & 12 & 77 \\ 5 & 90 & 34 \\ 71 & 39 & 58 \end{pmatrix}, \qquad s = \begin{pmatrix} 3 \\ -1 \\ 2 \end{pmatrix}, \qquad e = \begin{pmatrix} 1 \\ -2 \\ 0 \\ 1 \end{pmatrix}$$
    $$As \bmod 97 = (24, 83, 90, 96), \qquad b = As + e \bmod 97 = (25, 81, 90, 0)$$

In ML-KEM-768 the entries of $A$ are polynomials of degree 256 and the module has rank 3, giving a lattice of dimension 768, with $q = 3329$. Using polynomials keeps keys small: a public key is 1,184 bytes where an unstructured lattice would need many times that. It is also the structure Anthropic's algorithm exploits. That trade, compactness for structure, is the one Aaronson called dancing on the ledge.

[THREAD] Encapsulation hides a random message under that noise; only $s$ removes it.

```
[PSEUDOCODE] ML-KEM's core, with compression and the number-theoretic transform left out (FIPS 203, Algorithms 13 to 18). ML-KEM-768 uses $k = 3$, $n = 256$, $q = 3329$.
keygen():
    A = k×k matrix of random polynomials mod q
    s, e = vectors of small random polynomials
    t = A·s + e
    send (A, t); keep s
encaps(A, t):
    m = 32 random bytes
    (K, seed) = G(m, H(A, t))
    r, e₁, e₂ = small, drawn from seed
    u = Aᵀ·r + e₁
    # each bit of m becomes 0 or q/2
    v = tᵀ·r + e₂ + ⌈q/2⌉·m
    send (u, v); keep K
decaps(s, u, v):
    # v − sᵀ·u = ⌈q/2⌉·m + eᵀ·r + e₂ − sᵀ·e₁
    m' = round(v − sᵀ·u)
    re-encrypt m'; if it gives (u, v): return K
    else: return a key derived from a secret z
```

The hybrid makes a narrow promise.

**What it buys.** The session key is safe while either lock holds. If curves fall, to a quantum computer or to this month's undisclosed weakness, ML-KEM still protects the key. If someone turns the lattice result practical, X25519 still protects it against anyone without a quantum computer. The cost is about 1,100 extra bytes each way in the handshake, where X25519 alone sends 32.

[THREAD] The hybrid feeds both secrets into one key, so an attacker needs both.

```
[EQUATION] X25519 with ML-KEM-768 in TLS 1.3: the two 32-byte secrets are joined, ML-KEM's first, and the key schedule hashes them with the transcript. Missing either one, the output is unpredictable.
$$K = \mathrm{HKDF}\big(ss_{\text{ML-KEM}} \,\|\, ss_{\text{X25519}},\ \mathrm{Hash}(\text{transcript})\big)$$
$$K \text{ needs both secrets} \;\Longrightarrow\; \text{safe while either lock holds}$$
```

**What it does not buy.** It does nothing for traffic recorded before both ends supported it. It protects only the connections that negotiate it: a client that supports the hybrid still falls back to a classical exchange with a server that does not, usually without telling anyone. And it leaves signatures untouched. A hybrid key exchange under a P-256 certificate is a strong door with the old nameplate.

[THREAD] Either lock alone keeps the box shut; the certificate stays outside it.

```
[FIGURE 13] A hybrid holds while either lock holds, and it covers only the key exchange
What is drawn: a hand-drawn strongbox labeled "session key", closed by two different
  padlocks in series on one hasp. Lock 1 labeled "X25519: elliptic curve, 32 bytes,
  50 years of attacks survived". Lock 2 labeled "ML-KEM-768: lattice, 1,088 bytes,
  standardized 2024". Three small outcome sketches beneath, each a copy of the hasp:
    "curve broken": lock 1 open, lock 2 shut → box closed, tick
    "lattice broken": lock 2 open, lock 1 shut → box closed, tick
    "both broken": both open → box open
  To the right, outside the box and visibly not attached to either lock, a nameplate
  labeled "certificate: signature, still ECDSA or RSA", with the note "not covered".
The one finding: two unrelated locks turn "the math broke" into "both maths broke", for
  the key exchange and nothing else.
```

> [QUOTE] "AI doesn't change whether a cryptographic system is secure. It changes how quickly we understand its exact security level, against classical and quantum attacks."
> — Cloudflare, *Post-quantum cryptography is still safe*, 1 December 2026. https://blog.cloudflare.com/pq-is-still-safe/

### How fast the mesh networks moved

Mesh and VPN products that build on WireGuard inherit its handshake, which rests on Curve25519 alone. On 2 December, the day of the US agencies' statement, WireGuard's maintainer told its users to fill WireGuard's 256-bit preshared-key slot, either with a key shared offline or with the result of a post-quantum exchange run through the tunnel, and said work on a WireGuard v2 protocol had begun.

Tailscale turned on a hybrid key exchange the same day; NetBird put one in a stable release five days later. Both add ML-KEM beside the classical exchange, so a tunnel key holds while either one holds. Neither started from nothing: Tailscale says it began its transition earlier this year, and NetBird's code was a pull request opened in August. Only Tailscale has made it the default.

[THREAD] Tailscale and NetBird added the same kind of hybrid to their WireGuard tunnels within days.

| Provider | What changed | Status | Date | Days after 2 December | Source |
|---|---|---|---|---|---|
| Tailscale | ML-KEM-768 added to the WireGuard handshake between v1.106 peers; an older peer gets plain WireGuard | On by default | 2 December 2026 (v1.106.3) | 0 days | [changelog](https://tailscale.com/changelog), [blog](https://tailscale.com/blog/pqc-key-exchange) |
| NetBird | WireGuard's preshared key derived from X25519 with ML-KEM-1024, rotated at every rekey; replaces Rosenpass | Canary build, then stable v0.85.0: experimental, off by default | 3 and 7 December 2026 | 1 and 5 days | [v0.85.0](https://github.com/netbirdio/netbird/releases/tag/v0.85.0), [pull request 7098](https://github.com/netbirdio/netbird/pull/7098) |
| Nebula (Slack, Defined Networking) | A hybrid handshake on a new certificate curve, Ed25519 with ML-KEM-768 and ML-DSA-65 | Merged to the main branch; not in a release (latest v1.12.0, 29 October) | 4 December 2026 | 2 days | [pull request 2087](https://github.com/slackhq/nebula/pull/2087), [issue 1446](https://github.com/slackhq/nebula/issues/1446) |
| Headscale (open-source Tailscale control server) | Sends each peer its own capability version, so Tailscale v1.106 clients choose the hybrid handshake peer by peer | Released, v0.29.8 | 26 November 2026 | before | [release notes](https://github.com/juanfont/headscale/releases/tag/v0.29.8) |
| WireGuard | Advice: use the preshared key, or feed a post-quantum exchange into it; a v2 protocol is being investigated | No code change | 2 December 2026 | 0 days | [mailing list](https://lists.zx2c4.com/pipermail/wireguard/2026-December/009817.html) |
| Mullvad | Classic McEliece and ML-KEM exchange a WireGuard preshared key | On by default on desktop since app 2025.2 | 9 January 2025 | earlier | [blog](https://mullvad.net/blog/2025/1/9/quantum-resistant-tunnels-are-now-the-default-on-desktop) |
| Cloudflare WARP client | ML-KEM beside a classical elliptic-curve exchange, in the TLS 1.3 that carries its tunnels | Staged rollout, set by Cloudflare's servers | 24 September 2025 | earlier | [blog](https://blog.cloudflare.com/post-quantum-warp) |
| ZeroTier | ZeroTier Quantum, a platform separate from ZeroTier One: ML-KEM-1024 with optional P-384 | Release candidate 2; general availability "scheduled for later this year" | 25 June 2026 | earlier | [press release](https://zerotier.com/news/zerotier-unveils-next-release-of-zerotier-quantum-approaching-general-availability-for-the-worlds-only-end-to-end-) |

The fix is ready and cheap to deploy: Tailscale's is a client update that falls back to plain WireGuard for older peers, and NetBird's adds about 3.2 KB per exchange. The products that moved within days are open source or build on open-source pieces: NetBird, Nebula, Headscale and Tailscale's client are open source, and Tailscale and NetBird build on WireGuard. goat's mesh tunnels move to NetBird's exchange from its first stable release, v0.85.0, after the NetBird upgrade and load test that come first; goat's data-fabric links already use a hybrid key exchange, X25519 with ML-KEM-768, which the fabric's routers prefer.

## 10. The quantum estimates keep falling, and AI now does some of the cutting

Estimates count logical qubits, Toffoli gates and, where stated, physical qubits and run time under assumed hardware, usually a $10^{-3}$ physical error rate and a 1 µs error-correction cycle. Rows marked "formula" are computed here from the paper's published expression.

[THREAD] Published estimates of the quantum machine needed, from 2012 to this month.

| Source, date | Target | Logical qubits | Toffoli gates | Physical qubits, time |
|---|---|---|---|---|
| Fowler et al., 2012 (as cited by Google) | RSA-2048 | not given | not given | about 1 billion |
| Roetteler, Naehrig, Svore, Lauter (June 2017) | 256-bit curve | $\le 2,330$ (formula) | $\le 1.29 \times 10^{11}$ (formula) | not given |
| Gidney, Ekerå (May 2019) | RSA-2048 | 6,189 (formula) | $2.62 \times 10^9$ (formula, leading terms) | 20 million, 8 hours |
| Chevignard, Fouque, Schrottenloher (ePrint 2024/222) | RSA-2048 | 1,730 | $2^{36}$ per run, about 40 runs | not given |
| Gidney (21 May 2025) | RSA-2048 | 1,399 | $6.5 \times 10^9$ expected | under 1 million, under a week |
| Chevignard, Fouque, Schrottenloher (ePrint 2026/280) | P-256 | 1,193 | $2^{38.98}$ per run, 22 runs | not given |
| Babbush, Zalcman, Gidney et al. (30 March 2026) | secp256k1 | < 1,200 or < 1,450 | < 90 or < 70 million | under 500,000; 18 to 23 minutes |
| Cain et al. (March 2026) | P-256 | not given | not given | 26,000 neutral atoms, a few days; feasible from 10,000 |
| Häner et al., IonQ (ePrint 2026/1916) | secp256k1 | about 1,450 | 40 million | 19,397 trapped ions, 25.7 days |
| Alice & Bob (29 October 2026) | RSA-2048 | 1,433 | $7.6 \times 10^8$ per run, 9.6 runs | 22,593 cat qubits, 3.14 days |
| Sharma, Lau (6 Nov 2026, rev. 27 Nov) | RSA-2048 | 1,450 / 2,998 | $2.99 \times 10^9$ / $0.828 \times 10^9$ | under 1 million, 2.7 days (at 1,450) |
| Li, Wang, Chen, Tang, Chen, Zhang (23 Nov 2026) | RSA-2048 | 2,433 | $0.978 \times 10^9$ | not given |

Every row is a paper design. No machine can run any of these circuits, and several rows assume hardware nobody has built: the Alice & Bob figure assumes qubits that hold a bit for about 100 years where the best published figure is 22 seconds (postquantum.com). Read the table for its direction. The physical-qubit estimate for RSA-2048 fell from a billion to a million in thirteen years with Shor's algorithm unchanged, and the designs for novel hardware now quote tens of thousands.

Gidney credits three sources for the 2025 drop: approximate residue arithmetic (Chevignard, Fouque and Schrottenloher), storing idle logical qubits in yoked surface codes, and magic state cultivation in place of most distillation. For curves, the 2026 papers attack the point-addition circuit, where modular inversion dominates.

The newest source of savings is search by AI agents. The bottleneck subroutines of these circuits are reversible classical logic, so a candidate can be checked by simulating it on ordinary inputs; an agent can propose thousands and a classical computer can referee (Khattar, Rubin, Gidney et al., October 2026). The Tsinghua preprint applied exactly this to RSA-2048 and got below a billion Toffolis. Babbush et al. withheld their curve circuits behind a zero-knowledge proof[[**Zero-knowledge proof**: a proof that a statement is true which reveals nothing else; here, that a circuit with the stated cost exists.]] that they exist; an open construction with slightly fewer gates followed within months (ePrint 2026/1128). Withholding a circuit buys little once a machine can search for it.

> [DEEP CUT] "credit went to the first to publish, not the first to discover and keep the work secret."
> — Martin Hellman, on why he worked in the open in the early 1970s while the NSA worked in secret, *Work on Cryptography*. https://ee.stanford.edu/~hellman/crypto.html

[THREAD] Plotted: the machine needed shrank a thousandfold; the machines built grew slowly.

```
[FIGURE 14] The machine needed to break RSA-2048 shrank a thousandfold while the algorithm stood still
What is drawn: hand-drawn chart. x axis: year, 2012 to 2026. y axis, logarithmic:
  "physical qubits needed for RSA-2048", from 10 to 1 billion.
  A descending ink staircase through three solid points, each labeled beside it: 2012 · about
  1 billion (Fowler et al.); 2019 · 20 million (Gidney and Ekerå); 2025 · under 1 million (Gidney).
  At 2026 one hollow point in the accent color, labeled beside it "design, not built: 22,593 cat
  qubits for RSA-2048 (Alice & Bob, 2026)", and to its left "when a machine this size will exist:
  unknown".
  Below it a gray bar at 2026 labeled beside it "largest machines built: about 100 qubits in one
  error-corrected patch (Google, 2024); 6,100 atoms trapped (Caltech, 2025)".
The one finding: the target is falling toward the hardware faster than the hardware is
  rising toward the target.
Rule for the builder: do not extrapolate either line to a crossing date. Only RSA-2048 designs go on
  this chart; the elliptic-curve designs are in the table above.
```

## 11. Why key exchange cannot wait

Three lengths of time decide whether a secret sent today is safe.

- $\boldsymbol{y}$ is how long it takes you to finish moving to the new key exchange. Until then, your traffic is still going out under the old one.
- $\boldsymbol{x}$ is how long the last of that traffic must stay secret after it is sent. A session cookie: minutes. A medical record or an intelligence report: decades.
- $\boldsymbol{z}$ is how long until someone can break the old key exchange, by a quantum computer or by new mathematics.

Michele Mosca put the rule in one line: if $y + x$ is longer than $z$, some of your secrets are exposed. The data you send in the last days before migrating has to survive $x$ years, and the attack arrives before that.

[THREAD] Mosca's rule: if migrating plus secrecy outlasts the break, data is exposed.

```
[EQUATION] Mosca's inequality: $y$ is the time to finish migrating, $x$ how long the data must stay secret, $z$ the time until the old key exchange breaks. The traffic sent just before migrating is the part exposed.
$$y + x > z \;\Longrightarrow\; \text{exposed for up to } y + x - z \text{ years}$$
```

[THREAD] Drawn: nobody controls $x$ or $z$, so shortening $y$ is the only fix.

```
[FIGURE 15] Data recorded today can be read if it must stay secret past the day encryption breaks
What is drawn: a hand-drawn time axis starting at a bold tick "today" on the left.
  Top state, "Moving too slowly: the secret outlasts the break". Two bars end to end from
  "today": gray, "y: years to finish moving to post-quantum encryption"; accent, "x: years that
  data sent until then must stay secret". Below, one ink bar from "today": "z: years until a
  quantum computer or a new attack can break today's encryption", ending partway under x.
  A dashed line from the end of z up through the top row; the part of the top row to its right
  is shaded and labeled "exposed: data recorded before the move finishes can still be read
  while it matters".
  Bottom state, "Moving early enough: the secret ends before the break": the same x and z, a
  much shorter y, so x ends before z. No shading. Label: "secrecy ends before the break:
  nothing exposed".
Labels: each label is one sentence in one color; the letter is bold.
The one finding: you cannot change x or z; the only bar you control is y.
Caption: "Nobody knows z. Better hardware, cheaper circuits and new mathematics all
  shorten it, and this month added the third."
```

The 2 December advisory says adversaries are "already collecting encrypted information to decrypt once the capabilities become available". The labs' own answer to the question of $z$ is the most concrete signal in their statement: they are moving the migration of their own systems "from several years out to the first half of 2027". Cloudflare moved its target from 2029 to 2027. The UK's National Cyber Security Centre kept its 2031 date for the highest-priority systems. People who have seen the findings and people who have not are, for now, setting different clocks.

[THREAD] The labs say the weaknesses were in the math all along.

> [QUOTE] "The weaknesses are in the underlying mathematics and have always existed."
> — Anthropic and OpenAI, *Joint statement on recent advances in cryptography*, 5 December 2026. https://www.anthropic.com/news/joint-statement-cryptography

## 12. What goat does, and what is still to do

goat was designed on the assumption this page describes: any single hard problem may fail, so keys should not depend on one, and an algorithm should be replaceable without redesigning the system. Every goat envelope names its cipher suite inside the data it authenticates, so a new suite is a new identifier and an old one cannot be passed off as new.

[THREAD] So migrate key exchange to the hybrid now; goat's layers, one by one.

| Layer | Status | What it is |
|---|---|---|
| Data-fabric links | **Built, in use** | TLS 1.3 with X25519 and ML-KEM; the routers prefer it, and a client that supports it gets it |
| Envelope key wrap, suite `v2-x25519-mlkem768` | **Built, being switched on** | Each recipient's key wrapped with X25519 and ML-KEM-768 together; today's suite uses ECDH on P-256 alone |
| Mesh tunnels | **Being switched on** | WireGuard, whose exchange is Curve25519, plus NetBird's X25519 with ML-KEM-1024 feeding its preshared key |
| Signatures and certificates | **Designed, not built** as post-quantum | Certificate keys are P-256, as most of the web's are; they move after key exchange (section 1) |
| Symmetric encryption | **In use** | AES-256, not the weak point (section 4) |

The envelope suite is switched on readers first, then writers, one environment at a time, so every member can open it before anyone writes it. NetBird's exchange shipped in NetBird 0.85.0 on 7 December 2026, off by default; goat's tunnels move to it next.

The [hybrid-encryption page](../hybrid-encryption/) has the construction and both suites; the [security page](../security/) has the status of every layer.

## 13. Known and not known, as of 7 December 2026

[THREAD] What is known and what is not, as of 7 December 2026.

| Question | Answer |
|---|---|
| Does Shor's algorithm break RSA, Diffie-Hellman and elliptic curves? | Yes, given an error-corrected quantum computer of roughly 1,200 to 1,500 logical qubits and enough reliable gates. Proven since 1994. |
| Does such a computer exist? | No. The largest error-corrected demonstrations are tens of logical qubits and hundreds of gates. |
| Have AI models broken RSA, Diffie-Hellman or elliptic curves in public? | No. The public results against curves and lattices are theorems with no effect at real sizes. |
| Have AI labs found weaknesses in the mathematics of deployed cryptography? | They say so (5 December), and US and UK agencies say the findings are real. Nothing has been published. |
| Which algorithms? | Not disclosed. The NSA's list and the browser makers' moves point at 256-bit curves and a classical attack, by inference. |
| Is RSA affected? | Not on the NSA's list; press reports say RSA-2048 holds. The NSA accepts 3,072-bit RSA for roots, for now. |
| Are NIST's post-quantum standards affected? | The labs say no. The 30 November lattice algorithm costs more than $2^{1000}$ operations at ML-KEM's sizes. |
| Are AES-256 and SHA-256 affected? | Grover halves their bits; $2^{128}$ remains. |
| What should change first? | Key exchange, to the X25519 with ML-KEM hybrid, everywhere it is not already on. |

Shafi Goldwasser, who shared the Turing Award for putting cryptography on a rigorous footing, wrote the week's most durable sentence:

> [PULL QUOTE] "Confidence in cryptography must rest not on the absence of attacks, but on the ability of cryptographic systems to withstand rigorous scrutiny and evolve in response to new discoveries."
> — Shafi Goldwasser, *Fortune*, 4 December 2026. https://fortune.com/2026/12/04/ai-quantum-computing-cryptography-goldwasser-anthropic-lattice/

---

## Sources

Primary sources were read in full on 7 December 2026 unless marked "reported by".

[THREAD] Every number above, with its source and date.

| Date | Source |
|---|---|
| 1974 | Merkle, [CS 244 project proposal and its history](https://www.ralphmerkle.com/1974/) |
| 1976-11 | Diffie, Hellman, [New Directions in Cryptography](https://ee.stanford.edu/~hellman/publications/24.pdf) (IEEE Transactions on Information Theory IT-22(6)) |
| 1994-11 | Shor, [Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer](https://arxiv.org/abs/quant-ph/9508027) (FOCS 1994; expanded 1995 version) |
| 1996-05 | Grover, [A fast quantum mechanical algorithm for database search](https://arxiv.org/abs/quant-ph/9605043) |
| 2001-12-20 | Vandersypen et al., [Experimental realization of Shor's quantum factoring algorithm using nuclear magnetic resonance](https://doi.org/10.1038/414883a) (15 factored) |
| 2012-06 | Bernstein, Lange, [Non-uniform cracks in the concrete: the power of free precomputation](https://eprint.iacr.org/2012/318) |
| 2012-10 | Martín-López et al., [Experimental realization of Shor's quantum factoring algorithm using qubit recycling](https://doi.org/10.1038/nphoton.2012.259) (21 factored) |
| 2013-01 | Smolin, Smith, Vargo, [Pretending to factor large numbers on a quantum computer](https://arxiv.org/abs/1301.7007) (Nature 499, 163) |
| 2013-10-28 | Courtland, [The Status of Moore's Law: It's Complicated](https://spectrum.ieee.org/the-status-of-moores-law-its-complicated) (IEEE Spectrum) |
| 2017-06-21 | Roetteler, Naehrig, Svore, Lauter, [Quantum resource estimates for computing elliptic curve discrete logarithms](https://arxiv.org/abs/1706.06752) |
| 2018 | Mosca, [Cybersecurity in an era with quantum computers: will we be ready?](https://doi.org/10.1109/MSP.2018.3761723) |
| 2019-05-23 | Gidney, Ekerå, [How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits](https://arxiv.org/abs/1905.09749) |
| 2020-02-28 | Boudot et al., RSA-250 factored with the number field sieve (announcement) |
| 2021-08-04 | Avanzi et al., [CRYSTALS-Kyber algorithm specifications, round 3](https://pq-crystals.org/kyber/data/kyber-specification-round3-20210804.pdf) (Table 4: core-SVP 183 bits classical, 166 quantum, for Kyber768) |
| 2022 | IEEE, [International Roadmap for Devices and Systems 2022: More Moore](https://irds.ieee.org/images/files/pdf/2022/2022IRDS_MM.pdf) (gate length to saturate around 12 nm) |
| 2022-02-25 | Beullens, [Breaking Rainbow Takes a Weekend on a Laptop](https://eprint.iacr.org/2022/214) |
| 2022-07-30 | Castryck, Decru, [An efficient key recovery attack on SIDH](https://eprint.iacr.org/2022/975) (SIKEp434 in about ten minutes on one core) |
| 2024-02-13 | Chevignard, Fouque, Schrottenloher, [Reducing the Number of Qubits in Quantum Factoring](https://eprint.iacr.org/2024/222) |
| 2024-04-04 | Zeunert (DebugBear), [How Fast Do Websites Load In 2024?](https://www.debugbear.com/blog/page-speed-2024) (median Largest Contentful Paint from the Chrome UX Report) |
| 2024-08-13 | NIST, [FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final) |
| 2024-12-09 | Google Quantum AI, [Quantum error correction below the surface code threshold](https://www.nature.com/articles/s41586-024-08449-y) (Nature) |
| 2025-01-09 | Mullvad, [Quantum-resistant tunnels are now the default on desktop](https://mullvad.net/blog/2025/1/9/quantum-resistant-tunnels-are-now-the-default-on-desktop) |
| 2025-03 | Gutmann, Neuhaus, [Replication of Quantum Factorisation Records with an 8-bit Home Computer, an Abacus, and a Dog](https://eprint.iacr.org/2025/1237) |
| 2025-05-21 | Gidney, [How to factor 2048 bit RSA integers with less than a million noisy qubits](https://arxiv.org/abs/2505.15917) |
| 2025-05-21 | Google, [Tracking the cost of quantum factoring](https://security.googleblog.com/2025/05/tracking-cost-of-quantum-factori.html) (the 2012 and 2019 figures) |
| 2025-09-24 | Cloudflare, [post-quantum cryptography in the WARP client](https://blog.cloudflare.com/post-quantum-warp) |
| 2025-09-24 | Manetsch et al. (Caltech), [A tweezer array with 6,100 highly coherent atomic qubits](https://doi.org/10.1038/s41586-025-09641-4) (Nature) |
| 2026-02-17 | Chevignard, Fouque, Schrottenloher, [Reducing the Number of Qubits in Quantum Discrete Logarithms on Elliptic Curves](https://eprint.iacr.org/2026/280) |
| 2026-03-30 | Babbush, Zalcman, Gidney et al., [Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities](https://arxiv.org/abs/2603.28846); open reconstruction: [ePrint 2026/1128](https://eprint.iacr.org/2026/1128) |
| 2026-03 | Cain et al., [Shor's algorithm is possible with as few as 10,000 reconfigurable atomic qubits](https://arxiv.org/abs/2603.28627) |
| 2026-06-09 | SecurityWeek, [OpenSSL patches high-severity vulnerability found with AI](https://www.securityweek.com/openssl-patches-high-severity-vulnerability-found-with-ai/) |
| 2026-06-25 | ZeroTier, [ZeroTier Quantum release candidate 2](https://zerotier.com/news/zerotier-unveils-next-release-of-zerotier-quantum-approaching-general-availability-for-the-worlds-only-end-to-end-) (press release) |
| 2026-07-28 | Anthropic, [Discovering cryptographic weaknesses with Claude](https://www.anthropic.com/research/discovering-cryptographic-weaknesses) |
| 2026-07-30 | IBM, [IBM and the University of Chicago demonstrate quantum advantage](https://newsroom.ibm.com/2026-07-30-ibm-and-the-university-of-chicago-demonstrate-quantum-advantage,-establishing-trusted-quantum-computation-on-logical-circuits) |
| 2026-08 | IETF, [RFC 10024, Post-Quantum Traditional Hybrid Key Agreement Mechanisms for TLS 1.3](https://www.rfc-editor.org/info/rfc10024) |
| 2026-09 | IonQ, [Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits](https://eprint.iacr.org/2026/1916) |
| 2026-09-19 | Weis, [RSA-896](https://saweis.net/posts/rsa-896.html) |
| 2026-10-16 | Anthropic, [Claude reveals ECDSA curve origins](https://www.anthropic.com/research/ecdsa-curve-origins) |
| 2026-10-16 | Khattar, Rubin, Gidney, Broughton, Low, Babbush, [Leveraging verifiable structure in quantum circuits to find more efficient compilations with agentic AI](https://arxiv.org/abs/2610.23832) |
| 2026-10-27 | NIST, [IR 8547, Transition to Post-Quantum Cryptography Standards](https://csrc.nist.gov/pubs/ir/8547/final) (final); changes from the draft reported by [postquantum.com](https://postquantum.com/security-pqc/nist-ir-8547-final/) |
| 2026-10-29 | Alice & Bob cat-qubit estimate, reported by [postquantum.com](https://postquantum.com/security-pqc/alice-bob-rsa-2048-cat-qubits/) |
| 2026-11 | Dias, Lima, [Limits and Constants of OpenAI's Claimed ETH Refutation](https://arxiv.org/abs/2611.00517) |
| 2026-11-06, rev. 11-27 | Sharma, Lau, [Shared Lookups and Lazy Residues: Fewer Toffoli Gates for Factoring RSA-2048](https://arxiv.org/abs/2611.08907) |
| 2026-11-23 | Li et al., [Reducing RSA-2048 Factoring Resources Below One Billion Toffolis via LLM-Driven Verifiable Quantum Compilation](https://arxiv.org/abs/2611.31158) |
| 2026-11-23 | [postquantum.com](https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/), summary of the Sharma and Lau and the Li et al. preprints |
| 2026-11-26 | Headscale, [v0.29.8 release notes](https://github.com/juanfont/headscale/releases/tag/v0.29.8) |
| 2026-11-30 | MIT Technology Review, [Here's what you need to know about AI's potential threat to encryption](https://www.technologyreview.com/2026/11/30/1150115/explain-ai-potential-threat-encryption/) |
| 2026-11-30 | Anthropic, [lattice papers and Lean formalization](https://github.com/anthropics/formal-math/tree/main/lattices); Cryptography Incident Review Group, [Initial Assessment](https://cirg.org/statements/1/); Aaronson, [Now It Can Be Told](https://scottaaronson.blog/?p=10405) |
| 2026-12-01 | Cloudflare, [Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/) (updated 3 December); The Register, [After feverish speculation…](https://www.theregister.com/security/2026/12/01/phew-ai-hasnt-broken-encryption-and-thrown-the-world-into-chaos/5313561) |
| 2026-12 | Nature, [Anthropic releases quantum code-breaking algorithm — but the Internet is safe for now](https://www.nature.com/articles/d41586-026-03913-3) |
| 2026-12-02 | ONCD, NSA, CISA, [Joint statement on recent advances in cryptographic and cybersecurity capabilities](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) |
| 2026-12-02 | NSA, [NSA advises immediate transition to post-quantum cryptography](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/), and advisory PP-26-4956 |
| 2026-12-02 | The advisory's wording as quoted by Valsorda and by [postquantum.com](https://postquantum.com/security-pqc/nsa-post-quantum-advisory/); [The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance) |
| 2026-12-02 | Valsorda, [What to Make of the NSA Advisory](https://words.filippo.io/nsa-advisory/) |
| 2026-12-02 | Akshima, Bacho, Huang, Kiltz, Nishaburi, Nooripoor, Tittelbach, Wiedijk, [A Subexponential Time Algorithm for Elliptic Curve Discrete Logarithm](https://raw.githubusercontent.com/bochum-crypto/subexponential-ecdl/refs/heads/main/subexponential-ecdl.pdf) (version 1.0) |
| 2026-12-02 | Cybersecurity Dive, [Cybersecurity experts urge calm as government encryption warnings spark confusion](https://www.cybersecuritydive.com/news/ai-encryption-quantum-nsa-cisa-oncd-cryptography-warnings/876273/) |
| 2026-12-02 | Tailscale, [changelog, client v1.106.3](https://tailscale.com/changelog); Donenfeld, [Post Quantum WireGuard, WireGuard v2, ongoing AI discoveries, and so forth](https://lists.zx2c4.com/pipermail/wireguard/2026-December/009817.html) (WireGuard mailing list) |
| 2026-12-03 | Chrome Security Team, [Keeping HTTPS connections safe in Chrome](https://blog.google/security/keeping-https-connections-safe-in-chrome/); [BleepingComputer](https://www.bleepingcomputer.com/news/security/google-chrome-to-block-ecdsa-p-256-ca-certs-amid-cryptography-warnings/) |
| 2026-12-03 | Mozilla, [Accelerating Mozilla's post-quantum cryptography transition](https://blog.mozilla.org/en/mozilla/post-quantum-transition/) |
| 2026-12-03 | Tailscale, [post-quantum key exchange in v1.106](https://tailscale.com/blog/pqc-key-exchange); NetBird, [Post-quantum key exchange with ML-KEM](https://netbird.io/knowledge-hub/post-quantum-key-exchange-ml-kem) and [pull request 7098](https://github.com/netbirdio/netbird/pull/7098); NetBird, [canary build v0.85.0-canary.pr-7098.1](https://github.com/netbirdio/netbird/releases/tag/v0.85.0-canary.pr-7098.1) |
| 2026-12-04 | Goldwasser, [In the age of AI and quantum computing, we need more cryptography, not less](https://fortune.com/2026/12/04/ai-quantum-computing-cryptography-goldwasser-anthropic-lattice/) (Fortune) |
| 2026-12-04 | Liu, Zhang, Ren, [ePrint 2026/3020](https://eprint.iacr.org/2026/3020) |
| 2026-12-04 | [ePrint 2026/3145](https://eprint.iacr.org/2026/3145): slower than exhaustive search below $2^{2^{2^{524279}}}$ |
| 2026-12-04 | Nebula, [pull request 2087, post-quantum handshakes](https://github.com/slackhq/nebula/pull/2087) and the maintainers' note on [issue 1446](https://github.com/slackhq/nebula/issues/1446) |
| 2026-12-05 | Anthropic and OpenAI, [Joint statement on recent advances in cryptography](https://www.anthropic.com/news/joint-statement-cryptography) (also on [openai.com](https://openai.com/index/joint-statement-recent-advances-cryptography/)) |
| 2026-12-05 | [CyberScoop](https://cyberscoop.com/anthropic-openai-cryptography-weaknesses-post-quantum-migration/); [postquantum.com](https://postquantum.com/security-pqc/anthropic-openai-cryptography-weaknesses/) (reports the Financial Times, New York Times and NCSC statements) |
| 2026-12-05 | ctlogs.dev, [Chrome will stop trusting P-256 CAs](https://ctlogs.dev/blog/post-quantum-tls-certificates) (certificate counts; Microsoft's and Let's Encrypt's announcements) |
| 2026-12-06 | Gizmodo, [Here are the best guesses about the undisclosed encryption flaws](https://gizmodo.com/here-are-the-best-guesses-about-the-undisclosed-encryption-flaws-found-by-anthropic-and-openai-2000849470) (Nick, Guillemet, Kobeissi, Huang) |
| 2026-12-07 | Help Net Security, [AI models found flaws in internet cryptography, OpenAI and Anthropic confirmed](https://www.helpnetsecurity.com/2026/12/07/openai-anthropic-ai-models-cryptography-flaws/) |
| 2026-12-07 | NetBird, [v0.85.0 release notes](https://github.com/netbirdio/netbird/releases/tag/v0.85.0) |
| undated | Hellman, [Work on Cryptography](https://ee.stanford.edu/~hellman/crypto.html) (his account of the 1970s) |

## Read next

- [Hybrid encryption](../hybrid-encryption/): one message, encrypted once, readable by many people, and how X25519 and ML-KEM-768 are combined.
- [Diffie-Hellman](../diffie-hellman/) and [Elliptic-curve cryptography](../elliptic-curves/): the discrete-logarithm systems this page is about.
- [goat security](../security/): the status of every layer.
