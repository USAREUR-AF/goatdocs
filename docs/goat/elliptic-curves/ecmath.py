"""Every number on the elliptic-curves page, computed and checked. Run it to print the facts."""
import math
import random

# ---- the teaching curve: y^2 = x^3 - 3x + 6, over the reals and over F_97 ---------------------------------
A, B = -3, 6
assert 4 * A ** 3 + 27 * B ** 2 == 864 != 0                    # nonsingular over the reals
F = 97
assert (4 * A ** 3 + 27 * B ** 2) % F == 88 != 0                 # nonsingular mod 97


def fx(x):
    return x ** 3 + A * x + B


def real_root():
    lo, hi = -3.0, -2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if fx(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


ROOT = real_root()


def x_at_height(h):
    """Largest x with f(x) = h^2 (the curve leaves the plot box there)."""
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if fx(mid) < h * h:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def add_real(P, Q):
    (x1, y1), (x2, y2) = P, Q
    if abs(x1 - x2) < 1e-12:
        if abs(y1 + y2) < 1e-12:
            return None
        lam = (3 * x1 * x1 + A) / (2 * y1)
    else:
        lam = (y2 - y1) / (x2 - x1)
    x3 = lam * lam - x1 - x2
    return (x3, lam * (x1 - x3) - y1), lam


# hero: P = (-2, 2) and Q = (1, -2), both exact
P_HERO = (-2.0, math.sqrt(fx(-2.0)))
Q_HERO = (1.0, -math.sqrt(fx(1.0)))
assert P_HERO == (-2.0, 2.0) and Q_HERO == (1.0, -2.0)
S_HERO, LAM_HERO = add_real(P_HERO, Q_HERO)
R_HERO = (S_HERO[0], -S_HERO[1])                                 # the third point on the line
assert abs(R_HERO[1] - (LAM_HERO * (R_HERO[0] - P_HERO[0]) + P_HERO[1])) < 1e-9
assert abs(R_HERO[1] ** 2 - fx(R_HERO[0])) < 1e-9

# doubling: tangent at x = 0.5
P_DBL = (0.5, math.sqrt(fx(0.5)))
S_DBL, LAM_DBL = add_real(P_DBL, P_DBL)
R_DBL = (S_DBL[0], -S_DBL[1])
assert abs(S_DBL[1] ** 2 - fx(S_DBL[0])) < 1e-9

# ---- the curve over F_97 --------------------------------------------------------------------------------
POINTS = sorted((x, y) for x in range(F) for y in range(F) if (y * y - fx(x)) % F == 0)
ORDER = len(POINTS) + 1                                          # plus the point at infinity
assert ORDER == 107 and all(ORDER % d for d in range(2, 11))     # 107 is prime
assert abs(ORDER - (F + 1)) <= 2 * math.sqrt(F)                  # Hasse bound
assert ORDER != F                                                 # not an anomalous curve


def add_f(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % F == 0:
        return None
    if P == Q:
        lam = (3 * x1 * x1 + A) * pow(2 * y1, -1, F) % F
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, F) % F
    x3 = (lam * lam - x1 - x2) % F
    return (x3, (lam * (x1 - x3) - y1) % F)


def mul_f(k, P):
    R = None
    for bit in bin(k)[2:]:
        R = add_f(R, R)
        if bit == "1":
            R = add_f(R, P)
    return R


GEN = (3, 11)
assert (GEN[1] ** 2 - fx(GEN[0])) % F == 0
assert mul_f(ORDER, GEN) is None and mul_f(1, GEN) == GEN
MULTS = [mul_f(k, GEN) for k in range(1, 9)]
TWO_G = MULTS[1]
# 2G worked by hand: lambda = (3*3^2 - 3) / (2*11) = 24 / 22 mod 97
NUM_2G, DEN_2G = 3 * GEN[0] ** 2 + A, 2 * GEN[1]
INV_DEN = pow(DEN_2G, -1, F)
LAM_2G = NUM_2G * INV_DEN % F
X_2G = (LAM_2G ** 2 - 2 * GEN[0]) % F
Y_2G = (LAM_2G * (GEN[0] - X_2G) - GEN[1]) % F
assert DEN_2G * INV_DEN % F == 1 and TWO_G == (X_2G, Y_2G)

# toy ECDH on it
EA, EB = 9, 23
PA, PB = mul_f(EA, GEN), mul_f(EB, GEN)
SA, SB = mul_f(EA, PB), mul_f(EB, PA)
assert SA == SB == mul_f(EA * EB % ORDER, GEN)
EVE_TRIES = next(k for k in range(1, ORDER) if mul_f(k, GEN) == PA)
assert EVE_TRIES == EA

# ---- the real named curves ------------------------------------------------------------------------------
P25519 = 2 ** 255 - 19
A25519 = 486662
L25519 = 2 ** 252 + 27742317777372353535851937790883648493


def is_probable_prime(n, rounds=40):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    rng = random.Random(1)
    for _ in range(rounds):
        a = rng.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def x25519_ladder(k, u, p=P25519):
    a24 = (A25519 - 2) // 4
    x1, x2, z2, x3, z3, swap = u, 1, 0, u, 1, 0
    for t in reversed(range(255)):
        kt = (k >> t) & 1
        swap ^= kt
        if swap:
            x2, x3, z2, z3 = x3, x2, z3, z2
        swap = kt
        a_ = (x2 + z2) % p; aa = a_ * a_ % p; b_ = (x2 - z2) % p; bb = b_ * b_ % p; e = (aa - bb) % p
        c = (x3 + z3) % p; d = (x3 - z3) % p; da = d * a_ % p; cb = c * b_ % p
        x3 = (da + cb) ** 2 % p; z3 = x1 * (da - cb) ** 2 % p; x2 = aa * bb % p; z2 = e * (aa + a24 * e) % p
    if swap:
        x2, z2 = x3, z3
    return x2 * pow(z2, p - 2, p) % p if z2 else 0


def clamp(h):
    k = bytearray(bytes.fromhex(h)); k[0] &= 248; k[31] &= 127; k[31] |= 64
    return int.from_bytes(k, "little")


def enc(u):
    return u.to_bytes(32, "little").hex()


assert (A25519 - 2) // 4 == 121665
assert is_probable_prime(P25519) and is_probable_prime(L25519)
# RFC 7748 section 6.1 test vectors
RFC_A = enc(x25519_ladder(clamp("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a"), 9))
RFC_B = enc(x25519_ladder(clamp("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb"), 9))
assert RFC_A == "8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a"
assert RFC_B == "de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f"
# the base point u = 9 lies in the subgroup of prime order L: L * 9 is the point at infinity (z = 0)
assert x25519_ladder(L25519, 9) == 0
# u = 9 gives a point on the curve itself (not its twist): 9^3 + A*9^2 + 9 is a square mod p
RHS9 = (9 ** 3 + A25519 * 81 + 9) % P25519
assert pow(RHS9, (P25519 - 1) // 2, P25519) == 1

P256 = 2 ** 256 - 2 ** 224 + 2 ** 192 + 2 ** 96 - 1
B256 = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
N256 = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
GX256 = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
GY256 = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
assert is_probable_prime(P256) and is_probable_prime(N256)
assert (GY256 ** 2 - (GX256 ** 3 - 3 * GX256 + B256)) % P256 == 0


def p256_mul(k, P):
    def add(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2 and (y1 + y2) % P256 == 0:
            return None
        lam = ((3 * x1 * x1 - 3) * pow(2 * y1, -1, P256) if P == Q else (y2 - y1) * pow(x2 - x1, -1, P256)) % P256
        x3 = (lam * lam - x1 - x2) % P256
        return (x3, (lam * (x1 - x3) - y1) % P256)
    R = None
    for bit in bin(k)[2:]:
        R = add(R, R)
        if bit == "1":
            R = add(R, P)
    return R


assert p256_mul(N256, (GX256, GY256)) is None                    # n * G = point at infinity

# ---- sizes and work factors -----------------------------------------------------------------------------
# NIST SP 800-57 Part 1 Rev. 5, Table 2: security strength -> RSA modulus (IFC k) and EC key (ECC f)
SIZES = [(112, 2048, "224-255"), (128, 3072, "256-383"), (192, 7680, "384-511"), (256, 15360, "512+")]
RHO_25519 = math.log2(math.sqrt(math.pi * L25519 / 4))
RHO_P256 = math.log2(math.sqrt(math.pi * N256 / 4))
RATIO_128 = 3072 / 256
X25519_PUB, P256_COMP, P256_UNCOMP, RSA3072_MOD = 32, 1 + 32, 1 + 64, 3072 // 8

# ---- the ellipse: arc length of an ellipse with semi-axes 2 and 1 ---------------------------------------
def ellipse_perimeter(a, b, n=200000):
    e2 = 1 - (b * b) / (a * a)
    h = (math.pi / 2) / n
    s = sum(math.sqrt(1 - e2 * math.sin((i + 0.5) * h) ** 2) for i in range(n)) * h
    return 4 * a * s


PERIM_2_1 = ellipse_perimeter(2, 1)
assert abs(PERIM_2_1 - 9.688448) < 1e-5

FACTS = {
    "teaching curve": "y^2 = x^3 - 3x + 6", "4a^3+27b^2": 864, "mod 97": 88, "real root": round(ROOT, 4),
    "hero P": P_HERO, "hero Q": tuple(round(v, 4) for v in Q_HERO), "hero lambda": round(LAM_HERO, 4),
    "hero third point R": tuple(round(v, 4) for v in R_HERO), "hero P+Q": tuple(round(v, 4) for v in S_HERO),
    "doubling P": tuple(round(v, 4) for v in P_DBL), "tangent slope": round(LAM_DBL, 4),
    "2P": tuple(round(v, 4) for v in S_DBL), "points over F97 incl. infinity": ORDER, "affine points": len(POINTS),
    "G": GEN, "G..8G": MULTS, "2G: num, den, inv(den), lambda": (NUM_2G, DEN_2G, INV_DEN, LAM_2G), "lambda for 2G": LAM_2G, "ECDH a, b": (EA, EB),
    "aG": PA, "bG": PB, "abG": SA, "ab mod 107": EA * EB % ORDER,
    "Curve25519 p": "2^255 - 19", "L prime": True, "X25519 RFC 7748 6.1 public keys match": True,
    "Pollard rho log2 work, Curve25519": round(RHO_25519, 2), "Pollard rho log2 work, P-256": round(RHO_P256, 2),
    "P-256 G on curve, n*G = O": True, "RSA/EC ratio at 128-bit": RATIO_128, "ellipse 2x1 perimeter": round(PERIM_2_1, 4),
}

if __name__ == "__main__":
    for k, v in FACTS.items():
        print(f"{k}: {v}")
