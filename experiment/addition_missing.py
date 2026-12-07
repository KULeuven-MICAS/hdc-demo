"""Fill in ANY missing digit of a stored addition fact, e.g. "7 + 8 = ?5", "? + 8 = 15", "7 + ? = 15".

Encoding ("slots" variant from addition.py): every position has its own permutation
    record(a + b = c) = rho^1(a) xor PLUS xor rho^2(b) xor EQ xor rho^3(tens) xor units
    (single-digit answers have no tens slot)
    F = majority of all 100 records

Because a record is one big XOR product, the facts in any slot can be recovered from the others:
    unknown slot  =  rho^-k( F xor all known slots )   ->  cleanup against the digits 0..9

Also tests two unknowns at once ("? + ? = 15"): what comes out is a product of two slots, so it is
cleaned up against all 100 operand pairs.

Usage:  python experiment/addition_missing.py
"""
import numpy as np

PERM = {"a": 1, "b": 2, "tens": 3, "units": 0}


def setup(D, seed):
    rng = np.random.default_rng(seed)
    hv = lambda: rng.integers(0, 2, D, dtype=np.uint8)
    digit = [hv() for _ in range(10)]
    PLUS, EQ, TIE = hv(), hv(), hv()
    rho = lambda v, k: np.roll(v, k)

    def slots(a, b):
        c = a + b
        s = {"a": rho(digit[a], 1), "b": rho(digit[b], 2), "units": digit[c % 10]}
        if c >= 10:
            s["tens"] = rho(digit[c // 10], 3)
        return s

    def record(a, b):
        r = PLUS ^ EQ
        for v in slots(a, b).values():
            r = r ^ v
        return r

    facts = [(a, b) for a in range(10) for b in range(10)]
    s = np.array([record(a, b) for a, b in facts]).sum(0, dtype=np.int32) * 2
    F = np.where(s > len(facts), 1, np.where(s < len(facts), 0, TIE)).astype(np.uint8)
    return digit, PLUS, EQ, F, slots, rho


def fill_one(D, seed):
    digit, PLUS, EQ, F, slots, rho = setup(D, seed)
    book = np.array(digit)
    stats = {k: [0, 0] for k in PERM}
    margins = []
    for a in range(10):
        for b in range(10):
            s = slots(a, b)
            for miss in s:                                   # hide one slot at a time
                known = PLUS ^ EQ
                for k, v in s.items():
                    if k != miss:
                        known = known ^ v
                guess = rho(F ^ known, -PERM[miss])           # undo that slot's permutation
                d = (book != guess).sum(1) / D
                truth = {"a": a, "b": b, "tens": (a + b) // 10, "units": (a + b) % 10}[miss]
                stats[miss][0] += int(np.argmin(d) == truth)
                stats[miss][1] += 1
                margins.append(np.delete(d, truth).min() - d[truth])
    return stats, float(np.mean(margins))


def two_missing(D, seed, c=15):
    """? + ? = c : unbind tens+units+PLUS+EQ, compare with all 100 (a, b) products."""
    digit, PLUS, EQ, F, slots, rho = setup(D, seed)
    known = PLUS ^ EQ ^ digit[c % 10] ^ (rho(digit[c // 10], 3) if c >= 10 else 0)
    v = F ^ known
    pairs = [(a, b) for a in range(10) for b in range(10)]
    d = np.array([(v != (rho(digit[a], 1) ^ rho(digit[b], 2))).sum() / D for a, b in pairs])
    order = np.argsort(d)
    return [(f"{pairs[i][0]}+{pairs[i][1]}", round(float(d[i]), 3)) for i in order[:7]]


if __name__ == "__main__":
    print("One missing digit, all 100 facts x every slot (5 seeds)")
    for D in (1024, 2048, 4096, 10000):
        tot = {k: [0, 0] for k in PERM}
        ms = []
        for seed in range(5):
            st, m = fill_one(D, seed)
            ms.append(m)
            for k in PERM:
                tot[k][0] += st[k][0]; tot[k][1] += st[k][1]
        row = "  ".join(f"{k}: {tot[k][0] / tot[k][1]:6.1%}" for k in ("a", "b", "tens", "units"))
        print(f"  D = {D:6d}   {row}   mean margin {np.mean(ms):+.3f}")
    print("\nTwo missing digits: '? + ? = 15' at D = 10,000, closest pairs (distance):")
    print("  ", two_missing(10000, 0))
    print("Two missing digits: '? + ? = 3' at D = 10,000:")
    print("  ", two_missing(10000, 0, 3))
