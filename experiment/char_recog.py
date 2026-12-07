"""Character recognition as in hypercorex hdc_exp/char_recog.py ("bind" encoding), re-implemented
with plain numpy to check accuracy, speed and the closest letter pairs before building the web demo.

Data: interactive/data/characters.txt (26 letters A-Z, 7 x 5 pixels, one line of 35 bits each),
copied from KULeuven-MICAS/hypercorex, branch hypercorex_v1, hdc_exp/data_set/char_recog.

Encoding of one image (as in hypercorex):
    pixel i -> bind( VALUE[pixel value], POS[i] )      VALUE[0], VALUE[1], POS[0..34]: random HVs
    image   -> threshold( sum over 35 pixels ) with threshold floor(35 / 2) = 17
Training: the class HV of each letter is the encoding of its one clean image (26 x 35 binds).
Inference: encode the query image, pick the class HV with the smallest Hamming distance.

Usage:  python experiment/char_recog.py
"""
import time
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "interactive" / "data" / "characters.txt"
LETTERS = [chr(ord("A") + i) for i in range(26)]
imgs = np.array([[int(c) for c in line.strip()] for line in DATA.read_text().split()], dtype=np.uint8)


def model(D, seed):
    rng = np.random.default_rng(seed)
    value = rng.integers(0, 2, (2, D), dtype=np.uint8)
    pos = rng.integers(0, 2, (35, D), dtype=np.uint8)

    def encode(img):
        s = (value[img] ^ pos).sum(0)            # bind each pixel value to its position, then add
        return (s >= 17).astype(np.uint8)

    am = np.array([encode(im) for im in imgs])
    return encode, am


def accuracy(D, flips, seeds=10, reps=20):
    ok = tot = 0
    rng = np.random.default_rng(123)
    for seed in range(seeds):
        encode, am = model(D, seed)
        for _ in range(reps):
            for c, im in enumerate(imgs):
                q = im.copy()
                idx = rng.choice(35, flips, replace=False)
                q[idx] ^= 1
                pred = np.argmin((am != encode(q)).sum(1))
                ok += pred == c
                tot += 1
    return ok / tot


if __name__ == "__main__":
    t = time.perf_counter()
    encode, am = model(1024, 2026)
    print(f"training 26 letters at D = 1024: {1000 * (time.perf_counter() - t):.1f} ms (numpy)")
    clean = sum(np.argmin((am != encode(im)).sum(1)) == c for c, im in enumerate(imgs))
    print(f"clean letters recognised: {clean}/26")

    d = (am[:, None, :] != am[None, :, :]).sum(2) / 1024
    np.fill_diagonal(d, 1)
    pairs = sorted({(d[i, j], LETTERS[i] + LETTERS[j]) for i in range(26) for j in range(i + 1, 26)})[:6]
    print("closest class pairs (Hamming / D):", [(p, round(float(v), 3)) for v, p in pairs])
    px = (imgs[:, None, :] != imgs[None, :, :]).sum(2)
    np.fill_diagonal(px, 99)
    print("closest letter pairs in pixels   :", sorted({(int(px[i, j]), LETTERS[i] + LETTERS[j]) for i in range(26) for j in range(i + 1, 26)})[:6])

    print("\naccuracy vs number of flipped pixels (10 seeds x 20 repeats x 26 letters)")
    for D in (256, 1024):
        print(f"  D = {D:4d}: " + "  ".join(f"{k}:{accuracy(D, k):.0%}" for k in (0, 1, 2, 3, 4, 6, 8)))
