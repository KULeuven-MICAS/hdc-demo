"""Small bit-strip figures for the Part 4 hardware slides (img/hw_*.png).

Each figure is drawn at its size on the slide (inches), so fonts match the deck.
Usage:  python py/hw_figs.py
"""
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

INK, PRI, PALE, NAVY, RES_OFF = "#15243B", "#1E5AA8", "#A9C7EA", "#0F2A4A", "#CFDDF0"
# "0" bits: white cells with a mid-blue outline, so they stand out on the light-blue (#E6EEF8) slide cards
OFF, OFF_EDGE, OFF_LW = "#FFFFFF", "#6F98CC", 0.9
IMG = Path(__file__).resolve().parent.parent / "img"
ROOT = Path(__file__).resolve().parent.parent
R = random.Random(11)
rb = lambda n: [R.randint(0, 1) for _ in range(n)]

CW, RH, GAP, PITCH = 0.115, 0.2, 0.02, 0.27


def fig(w, h):
    plt.rcParams.update({"font.family": "Inter"})
    f = plt.figure(figsize=(w, h), dpi=300)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    return f, ax


def strip(ax, x, y, bits, result=False):
    for i, b in enumerate(bits):
        on = NAVY if result else PRI
        ax.add_patch(FancyBboxPatch((x + i * CW + GAP / 2, y), CW - GAP, RH,
                                    boxstyle="round,pad=0,rounding_size=0.02",
                                    linewidth=0 if b else OFF_LW, edgecolor=OFF_EDGE, facecolor=on if b else OFF))


def label(ax, x, y, t, size=12):
    ax.text(x, y + RH / 2, t, ha="right", va="center", fontsize=size, fontweight="bold", color=INK)


def save(f, name):
    f.savefig(IMG / name, dpi=300, transparent=True)
    plt.close(f)
    print("saved", name)


def rows_fig(name, rows, lab_w=0.0, result_rows=(), highlight=None, dots_after=None, size=12):
    n = len(rows[0][1])
    h = len(rows) * PITCH + (PITCH if dots_after is not None else 0) + 0.02
    w = lab_w + n * CW + 0.06
    f, ax = fig(w, h)
    y = 0.03
    for i, (lab, bits) in enumerate(rows):
        if lab:
            label(ax, lab_w - 0.1, y, lab, size)
        strip(ax, lab_w, y, bits, i in result_rows)
        if highlight == i:
            ax.add_patch(Rectangle((lab_w - 0.03, y - 0.035), n * CW + 0.06, RH + 0.07, fill=False, edgecolor=PRI, linewidth=2.2))
        y += PITCH
        if dots_after == i:
            ax.text(lab_w - 0.16, y + RH / 2 - 0.02, "…", ha="center", va="center", rotation=90, fontsize=size, fontweight="bold", color=INK)
            y += PITCH
    save(f, name)
    return w, h


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    sizes = {}
    # slide 1: the three blocks
    sizes["hw_block_im.png"] = rows_fig("hw_block_im.png", [("", rb(16)) for _ in range(5)])
    sizes["hw_block_enc.png"] = rows_fig("hw_block_enc.png", [("", rb(16))], result_rows=(0,))
    sizes["hw_block_am.png"] = rows_fig("hw_block_am.png", [("", rb(16)) for _ in range(3)])
    # slide 2: item memory as a ROM, row "e" selected
    sizes["hw_rom.png"] = rows_fig("hw_rom.png", [(c, rb(26)) for c in "abcde"], lab_w=0.45, highlight=4, dots_after=4, size=13)
    # slide 3: bind / permute / bundle
    a, b, c = rb(12), rb(12), rb(12)
    sizes["hw_bind.png"] = rows_fig("hw_bind.png", [("a", a), ("b", b), ("a × b", [p ^ q for p, q in zip(a, b)])], lab_w=0.75, result_rows=(2,))
    sizes["hw_perm.png"] = rows_fig("hw_perm.png", [("a", a), ("ρ(a)", a[-1:] + a[:-1])], lab_w=0.75, result_rows=(1,))
    sizes["hw_bundle.png"] = rows_fig("hw_bundle.png", [("a", a), ("b", b), ("c", c),
                                      ("sum", [1 if p + q + r >= 2 else 0 for p, q, r in zip(a, b, c)])], lab_w=0.75, result_rows=(3,))
    # slide 4: query against class HVs
    q = rb(24)
    cls = []
    for flips in (11, 3, 13):
        v = q[:]
        for i in R.sample(range(24), flips):
            v[i] ^= 1
        cls.append(v)
    sizes["hw_am.png"] = rows_fig("hw_am.png", [("query", q), ("class A", cls[0]), ("class B", cls[1]), ("class C", cls[2])],
                                  lab_w=1.0, result_rows=(0,), dots_after=3, size=13)
    print("hamming:", [sum(x != y for x, y in zip(q, v)) for v in cls])
    # slide 5: the letter A from the character data
    A = [int(ch) for ch in (ROOT / "interactive" / "data" / "characters.txt").read_text().split()[0]]
    px = 0.14
    f, ax = fig(5 * px + 0.04, 7 * px + 0.04)
    for i, bit in enumerate(A):
        ax.add_patch(FancyBboxPatch((0.02 + (i % 5) * px + 0.01, 0.02 + (i // 5) * px + 0.01), px - 0.02, px - 0.02,
                                    boxstyle="round,pad=0,rounding_size=0.015", linewidth=0 if bit else OFF_LW, edgecolor=OFF_EDGE,
                                    facecolor=NAVY if bit else OFF))
    save(f, "hw_letter_A.png")
    sizes["hw_letter_A.png"] = (5 * px + 0.04, 7 * px + 0.04)
    for k, (w, h) in sizes.items():
        print(f"{k}: {w:.3f} x {h:.3f} in")
