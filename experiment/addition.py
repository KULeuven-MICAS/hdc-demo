"""Can HDC "learn" single-digit addition as a lookup memory?  (brainstorm experiment)

Scheme (Ryan's proposal), binary HVs, XOR binding, majority bundling:
  codebook: digits 0..9, symbols PLUS and EQ
  two-digit numbers 10..18:  num(1d) = rho(1) xor d        (rho = cyclic shift)
  one fact "a + b = c":      record = a xor PLUS xor b xor EQ xor num(c)
  database F = majority( all 100 records a, b in 0..9 )
  query "a + b =":           key = a xor PLUS xor b xor EQ
  answer:                    cleanup( key xor F ) against the number codebook 0..18

Variants tested:
  "xor"     exactly the scheme above
  "rho_b"   second operand permuted:  key = a xor PLUS xor rho(b) xor EQ   (fixes a xor a = 0)
  "slots"   every position gets its own permutation, so no two positions share a vector:
            key = rho^1(a) xor PLUS xor rho^2(b) xor EQ,  num(c) = c (units),  num(1d) = rho^3(1) xor d

Usage:  python experiment/addition.py
"""
import numpy as np

DIGITS = range(10)


def run(D, variant, seed, facts=None):
    rng = np.random.default_rng(seed)
    hv = lambda: rng.integers(0, 2, D, dtype=np.uint8)
    digit = [hv() for _ in DIGITS]
    PLUS, EQ, TIE = hv(), hv(), hv()
    rho = lambda v, k=1: np.roll(v, k)

    tens = 3 if variant == "slots" else 1         # permutation used for the tens digit

    def num(n):                                   # number codebook 0..18
        return digit[n] if n < 10 else rho(digit[n // 10], tens) ^ digit[n % 10]

    def key(a, b):
        if variant == "slots":
            return rho(digit[a], 1) ^ PLUS ^ rho(digit[b], 2) ^ EQ
        second = rho(digit[b]) if variant == "rho_b" else digit[b]
        return digit[a] ^ PLUS ^ second ^ EQ

    facts = facts or [(a, b) for a in DIGITS for b in DIGITS]
    records = np.array([key(a, b) ^ num(a + b) for a, b in facts])
    s = records.sum(0, dtype=np.int32) * 2
    F = np.where(s > len(facts), 1, np.where(s < len(facts), 0, TIE)).astype(np.uint8)

    answers = sorted({a + b for a, b in facts})
    book = np.array([num(n) for n in answers])
    correct, margins, fails = 0, [], []
    for a, b in facts:
        d = (book != (key(a, b) ^ F)).sum(1) / D          # normalized Hamming to every number
        order = np.argsort(d)
        got = answers[order[0]]
        correct += got == a + b
        if got != a + b:
            fails.append(f"{a}+{b}->{got}")
        true_d = d[answers.index(a + b)]
        rest = np.delete(d, answers.index(a + b))
        margins.append(rest.min() - true_d)                # > 0 means correct with a margin
    return correct / len(facts), float(np.mean(margins)), float(np.min(margins)), fails


def main():
    print("All 100 facts a + b, a, b in 0..9  (accuracy over 5 seeds, mean / worst margin)\n")
    print(f"{'variant':8} {'D':>6}   accuracy   mean margin   worst margin")
    for variant in ("xor", "rho_b", "slots"):
        for D in (512, 1024, 2048, 4096, 10000):
            res = [run(D, variant, s) for s in range(5)]
            acc = np.mean([r[0] for r in res])
            print(f"{variant:8} {D:6d}   {acc:8.1%}   {np.mean([r[1] for r in res]):+11.3f}   {min(r[2] for r in res):+12.3f}")
        print()

    small = [(a, b) for a in range(5) for b in range(5)]
    print("Only 25 facts, a, b in 0..4, variant slots")
    for D in (256, 512, 1024):
        res = [run(D, "slots", s, small) for s in range(5)]
        print(f"  D = {D:5d}: accuracy {np.mean([r[0] for r in res]):.1%}")

    print("\nPlain xor at D = 10,000, failing facts (seed 0):")
    print("  ", " ".join(run(10000, "xor", 0)[3]))

if __name__ == "__main__":
    main()
