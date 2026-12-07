"""Two random HVs side by side: binary (Hamming distance) and bipolar (cosine similarity).

Writes img/scoring_binary.png and img/scoring_bipolar.png, drawn at slide size
(6.0 x 1.15 in) so font sizes match the deck.

Usage:  python py/similarity_scoring.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, PRI, PALE, TINT, NAVY, WHITE = "#15243B", "#1E5AA8", "#A9C7EA", "#E6EEF8", "#0F2A4A", "#FFFFFF"
IMG = Path(__file__).resolve().parent.parent / "img"

A = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1]
DIFF = {1, 2, 4, 7, 9, 10}                      # 6 of 12 positions differ: Hamming = D/2
B = [a ^ (i in DIFF) for i, a in enumerate(A)]

W, H = 6.0, 1.15        # figure size in inches (= size on the slide)
LAB_W = 1.15            # label column
CW, RH, GAP = 0.40, 0.33, 0.05


def draw(rows, path):
    """rows: list of (label, values, dark_flags, is_result_row)."""
    plt.rcParams.update({"font.family": "Inter"})
    fig = plt.figure(figsize=(W, H), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    for r, (label, vals, dark, result) in enumerate(rows):
        y = 0.02 + r * (RH + 0.04)
        ax.text(LAB_W - 0.12, y + RH / 2, label, ha="right", va="center", fontsize=14, fontweight="bold", color=INK)
        for c, (v, d) in enumerate(zip(vals, dark)):
            x = LAB_W + c * CW
            fill = (NAVY if d else TINT) if result else (PRI if d else PALE)
            ax.add_patch(FancyBboxPatch((x + GAP / 2, y), CW - GAP, RH, boxstyle="round,pad=0,rounding_size=0.04",
                                        linewidth=0, facecolor=fill))
            ax.text(x + CW / 2, y + RH / 2, v, ha="center", va="center", fontsize=12.5, fontweight="bold",
                    color=WHITE if d else INK)
    fig.savefig(path, dpi=300, transparent=True)
    plt.close(fig)
    print(f"saved {path}")


def main():
    IMG.mkdir(exist_ok=True)
    xor = [a ^ b for a, b in zip(A, B)]
    draw([("A", [str(v) for v in A], [v == 1 for v in A], False),
          ("B", [str(v) for v in B], [v == 1 for v in B], False),
          ("A xor B", [str(v) for v in xor], [v == 1 for v in xor], True)],
         IMG / "scoring_binary.png")

    bp = lambda v: -1 if v else 1               # 0 -> +1, 1 -> -1
    pa, pb = [bp(v) for v in A], [bp(v) for v in B]
    prod = [a * b for a, b in zip(pa, pb)]
    f = lambda v: "+1" if v > 0 else "−1"
    draw([("A", [f(v) for v in pa], [v > 0 for v in pa], False),
          ("B", [f(v) for v in pb], [v > 0 for v in pb], False),
          ("A × B", [f(v) for v in prod], [v < 0 for v in prod], True)],
         IMG / "scoring_bipolar.png")
    print("Hamming:", sum(xor), "of", len(A), "| cosine:", sum(prod) / len(A))


if __name__ == "__main__":
    main()
