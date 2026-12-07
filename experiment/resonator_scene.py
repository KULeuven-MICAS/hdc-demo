"""Resonator network on a symbolic visual scene (after Frady et al. 2020, section 4.2), MAP / bipolar.

object  = color * digit * row * col          (element-wise product of +-1 vectors)
scene s = sum of 1..k objects (+ optional noise at a given cosine similarity to the clean s)
resonator (start from the raw superposition of every codebook; sequential updates): x_f <- sign( X_f^T X_f (s * prod of the other estimates) )
explain away: after convergence subtract the found object from s and restart.

Usage:  python experiment/resonator_scene.py
"""
import numpy as np


def make_codebooks(N, sizes, rng):
    return [rng.choice([-1, 1], size=(n, N)).astype(np.float32) for n in sizes]


def sgn(x):
    return np.where(x >= 0, 1.0, -1.0).astype(np.float32)


def resonate(s, books, max_iter=100, rng=None):
    if rng is None:
        est = [B.sum(0) for B in books]        # start from the raw superposition of each codebook
    else:                                      # restart: randomly weighted superposition
        est = [rng.random(len(B)).astype(np.float32) @ B for B in books]
    for it in range(1, max_iter + 1):
        changed = False
        for f, B in enumerate(books):
            other = np.prod([est[g] for g in range(len(books)) if g != f], axis=0)
            a = B @ (s * other)                 # similarity to every codevector
            new = sgn(a @ B)
            changed |= not np.array_equal(new, est[f])
            est[f] = new
        if not changed:
            break
    idx = [int(np.argmax(B @ e)) for B, e in zip(books, est)]
    return idx, it, not changed


def scene_trial(N, sizes, k, rng, noise_cos=1.0):
    books = make_codebooks(N, sizes, rng)
    objs = set()
    while len(objs) < k:
        objs.add(tuple(int(rng.integers(n)) for n in sizes))
    vec = lambda o: np.prod([books[f][o[f]] for f in range(len(sizes))], axis=0)
    s = np.sum([vec(o) for o in objs], axis=0)
    if noise_cos < 1:
        sh = s / np.linalg.norm(s)
        n = rng.standard_normal(N).astype(np.float32)
        n -= (n @ sh) * sh
        n /= np.linalg.norm(n)
        s = np.linalg.norm(s) * (noise_cos * sh + np.sqrt(1 - noise_cos ** 2) * n)
    found, iters = set(), []
    for _ in range(k):
        for attempt in range(4):               # check the answer against s; restart if it is a spurious mix
            idx, it, conv = resonate(s, books, rng=None if attempt == 0 else rng)
            iters.append(it)
            if vec(tuple(idx)) @ s / N > 0.5:
                break
        found.add(tuple(idx))
        s = s - vec(tuple(idx))
    return found == objs, np.mean(iters)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    base = [7, 10, 3, 3]
    for N in (250, 500, 1000):
        for k in (1, 2, 3):
            r = [scene_trial(N, base, k, rng) for _ in range(40)]
            print(f"3x3 grid  N={N:5d}  objects={k}: correct {np.mean([x[0] for x in r]):5.0%}  mean iterations {np.mean([x[1] for x in r]):4.1f}")
    print()
    for cos in (0.9, 0.7, 0.5, 0.3):
        r = [scene_trial(1000, base, 3, rng, cos) for _ in range(40)]
        print(f"noise: similarity {cos:.1f}, N=1000, 3 objects: correct {np.mean([x[0] for x in r]):5.0%}")
    print()
    for grid in (5, 7, 9):
        for N in (500, 1000):
            r = [scene_trial(N, [7, 10, grid, grid], 3, rng) for _ in range(30)]
            print(f"{grid}x{grid} grid N={N:5d} 3 objects: correct {np.mean([x[0] for x in r]):5.0%}  iterations {np.mean([x[1] for x in r]):4.1f}")
