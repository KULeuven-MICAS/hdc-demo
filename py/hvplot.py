"""Shared drawing helpers: hypervectors as rows of 0/1 cells, in the seminar deck style."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, PRI, PALE, TINT, NAVY, WHITE = "#15243B", "#1E5AA8", "#A9C7EA", "#E6EEF8", "#0F2A4A", "#FFFFFF"

LAB_W = 1.15            # label column width (in)
CW, RH, GAP, PITCH = 0.40, 0.33, 0.05, 0.37   # cell width, row height, gap between cells, row pitch


def hamming(x, y):
    return sum(a != b for a, b in zip(x, y))


def new_fig(w, h):
    plt.rcParams.update({"font.family": "Inter"})
    fig = plt.figure(figsize=(w, h), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis("off")
    return fig, ax


def row(ax, y, label, bits, result=False, x0=LAB_W, label_color=INK, digits=True):
    """Draw one HV row at height y. result=True uses the navy/tint 'output' colours."""
    ax.text(x0 - 0.12, y + RH / 2, label, ha="right", va="center", fontsize=14, fontweight="bold", color=label_color)
    for c, v in enumerate(bits):
        x = x0 + c * CW
        dark = v == 1
        fill = (NAVY if dark else TINT) if result else (PRI if dark else PALE)
        ax.add_patch(FancyBboxPatch((x + GAP / 2, y), CW - GAP, RH, boxstyle="round,pad=0,rounding_size=0.04",
                                    linewidth=0, facecolor=fill))
        if digits:
            ax.text(x + CW / 2, y + RH / 2, str(v), ha="center", va="center", fontsize=12.5, fontweight="bold",
                    color=WHITE if dark else INK)
    return x0 + len(bits) * CW


def pill(ax, x, y, w, text, filled):
    """Score pill: filled = highlighted (blue, white text)."""
    ax.add_patch(FancyBboxPatch((x, y), w, RH, boxstyle="round,pad=0,rounding_size=0.12",
                                linewidth=0, facecolor=PRI if filled else TINT))
    ax.text(x + w / 2, y + RH / 2, text, ha="center", va="center", fontsize=13, fontweight="bold",
            color=WHITE if filled else INK)


def save(fig, path):
    fig.savefig(path, dpi=300, transparent=True)
    plt.close(fig)
    print(f"saved {path}")
