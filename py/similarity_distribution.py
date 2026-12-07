"""Similarity of two random hypervectors: binomial, so almost Gaussian, and narrower as D grows.

For two random bipolar (or binary) hypervectors of dimension D, the number of matching
elements is Binomial(D, 1/2). Their cosine similarity is therefore centred on 0 with
standard deviation 1/sqrt(D); for large D the binomial is very close to a Gaussian.

Usage:  python py/similarity_distribution.py   ->  img/similarity_distribution.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Deck palette (projector-friendly, no grey text)
INK, PRI, SKY, PALE, NAVY = "#15243B", "#1E5AA8", "#5B9BD5", "#A9C7EA", "#0F2A4A"

DIMS = [(100, PALE), (1_000, SKY), (10_000, PRI)]
LABELS = {100: (0.30, 6), 1_000: (0.30, 15), 10_000: (0.30, 32)}  # label positions (x, y)
OUT = Path(__file__).resolve().parent.parent / "img" / "similarity_distribution.png"


def gaussian(x, sigma):
    return np.exp(-0.5 * (x / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def main():
    plt.rcParams.update({
        "font.family": "Inter", "font.size": 15,
        "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.edgecolor": INK,
    })
    fig, ax = plt.subplots(figsize=(9.0, 3.0), dpi=300)
    x = np.linspace(-1, 1, 4001)

    for d, color in DIMS:
        s = 1 / np.sqrt(d)
        y = gaussian(x, s)
        ax.fill_between(x, y, color=color, alpha=0.35, linewidth=0)
        ax.plot(x, y, color=color if d != 100 else SKY, linewidth=2.5)
        # label to the right of each curve, with a short leader line
        lx, ly = LABELS[d]
        px = 1.2 * s
        ax.annotate(f"D = {d:,}    ±{3 * s:.2f}", xy=(px, gaussian(px, s)), xytext=(lx, ly),
                    fontsize=15, fontweight="bold", color=INK, va="center",
                    arrowprops=dict(arrowstyle="-", color=INK, lw=1, shrinkA=3, shrinkB=2))

    ax.axvline(0, color=INK, lw=1, ls=(0, (3, 3)))
    ax.set_xlim(-1, 1)
    ax.set_ylim(0, 44)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1], ["−1", "−0.5", "0", "+0.5", "+1"])
    ax.set_yticks([])
    ax.set_xlabel("similarity of two random hypervectors (cosine)")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_linewidth(1.2)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT, dpi=300, transparent=True)
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
