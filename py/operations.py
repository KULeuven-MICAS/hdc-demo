"""Figures for the bundling, binding, permutation and item-memory slides (binary HVs, Hamming distance).

Writes into img/:
  bundling.png, binding.png, permutation_shift.png, permutation_order.png, item_memory.png

Small D = 12 so the bits stay readable; the example vectors are picked (by a seeded search) so the
Hamming distances match the large-D behaviour: unrelated ≈ D/2, bundle members ≈ D/4.

Usage:  python py/operations.py
"""
import random
from pathlib import Path

from hvplot import (INK, PRI, NAVY, LAB_W, CW, RH, PITCH, hamming, new_fig, row, pill, save)

D = 12
IMG = Path(__file__).resolve().parent.parent / "img"
rng = random.Random(2026)


def rand_hv():
    return [rng.randint(0, 1) for _ in range(D)]


def maj(*vs):
    return [1 if sum(c) * 2 > len(vs) else 0 for c in zip(*vs)]


def xor(x, y):
    return [a ^ b for a, b in zip(x, y)]


def rho(x):                      # cyclic shift one place to the right
    return x[-1:] + x[:-1]


def sep(ax, y, x0=LAB_W):
    ax.plot([x0, x0 + D * CW], [y, y], color=INK, lw=1.2)


# ---------------- bundling ----------------
def bundling():
    while True:
        a, b, c, d = rand_hv(), rand_hv(), rand_hv(), rand_hv()
        s = maj(a, b, c)
        if [hamming(s, v) for v in (a, b, c)] == [3, 3, 3] and hamming(s, d) == 6:
            break
    fig, ax = new_fig(6.0, 2.25)
    y = 0.02
    for lab, v in (("a", a), ("b", b), ("c", c)):
        row(ax, y, lab, v); y += PITCH
    sep(ax, y + 0.02); y += 0.1
    row(ax, y, "s", s, result=True, label_color=PRI); y += PITCH + 0.15
    row(ax, y, "d", d)
    save(fig, IMG / "bundling.png")
    return {k: hamming(s, v) for k, v in zip("abcd", (a, b, c, d))}


# ---------------- binding ----------------
def binding():
    while True:
        a, b = rand_hv(), rand_hv()
        if sum(a) == 6 and sum(b) == 6:
            break
    ab = xor(a, b)
    back = xor(ab, a)
    fig, ax = new_fig(6.3, 1.62)
    x0 = 1.45
    y = 0.02
    row(ax, y, "a", a, x0=x0); y += PITCH
    row(ax, y, "b", b, x0=x0); y += PITCH
    sep(ax, y + 0.02, x0); y += 0.1
    row(ax, y, "a × b", ab, result=True, x0=x0, label_color=PRI); y += PITCH
    row(ax, y, "(a × b) × a", back, result=True, x0=x0)
    save(fig, IMG / "binding.png")
    return hamming(ab, a), hamming(ab, b), hamming(back, b)


# ---------------- permutation ----------------
def permutation():
    while True:
        a, b = rand_hv(), rand_hv()
        p, q = xor(rho(a), b), xor(rho(b), a)
        if hamming(a, rho(a)) == 6 and hamming(p, q) == 6:
            break
    fig, ax = new_fig(6.0, 0.76)
    row(ax, 0.02, "a", a)
    row(ax, 0.02 + PITCH, "ρ(a)", rho(a), label_color=PRI)
    save(fig, IMG / "permutation_shift.png")

    fig, ax = new_fig(6.0, 0.76)
    row(ax, 0.02, "ρ(a) × b", p, result=True)
    row(ax, 0.02 + PITCH, "ρ(b) × a", q, result=True)
    save(fig, IMG / "permutation_order.png")
    return hamming(a, rho(a)), hamming(p, q)


# ---------------- item memory ----------------
def item_memory():
    names = ["apple", "banana", "cherry", "grape", "lemon"]
    while True:
        items = {n: rand_hv() for n in names}
        flips = rng.sample(range(D), 3)
        query = [v ^ (i in flips) for i, v in enumerate(items["cherry"])]
        dist = {n: hamming(query, v) for n, v in items.items()}
        others = [dist[n] for n in names if n != "cherry"]
        if dist["cherry"] == 3 and all(5 <= o <= 7 for o in others) and len(set(others)) > 1:
            break
    W, x0 = 9.0, 1.15
    fig, ax = new_fig(W, 3.05)
    sx = x0 + D * CW + 0.3                     # score column
    y = 0.0
    ax.text(x0, y + 0.13, "Query HV: the noisy result", fontsize=14, fontweight="bold", color=INK, va="center")
    y += 0.3
    row(ax, y, "query", query, result=True, x0=x0)
    y += PITCH + 0.22
    ax.text(x0, y + 0.13, "Item memory: a codebook of stored HVs", fontsize=14, fontweight="bold", color=INK, va="center")
    ax.text(sx + 0.5, y + 0.13, "Hamming", fontsize=14, fontweight="bold", color=INK, va="center", ha="center")
    y += 0.3
    for n in names:
        best = n == "cherry"
        row(ax, y, n, items[n], x0=x0, label_color=PRI if best else INK)
        pill(ax, sx, y, 1.0, f"{dist[n]} / {D}", best)
        if best:
            ax.text(sx + 1.12, y + RH / 2, "← best match", fontsize=14, fontweight="bold", color=PRI, va="center")
        y += PITCH
    save(fig, IMG / "item_memory.png")
    return dist


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    print("bundling, Hamming to s:", bundling())
    print("binding (a×b vs a, a×b vs b, recovered vs b):", binding())
    print("permutation (a vs ρa, the two orders):", permutation())
    print("item memory, Hamming to query:", item_memory())
