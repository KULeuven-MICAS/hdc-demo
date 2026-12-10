"""Figures for the Part 6 future-work slides (img/fut_*.png).

fut_nvsa_arch, fut_lvrf_arch, fut_mimo_concept, fut_mimo_conv are crops of the papers' own figures.
The charts below re-plot numbers from the papers' tables in the deck style.
Usage:  python py/future_figs.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hw_figs import INK, PRI, PALE, IMG

AMBER, AMBER_L = "#E39B2D", "#F2C98A"
plt.rcParams.update({"font.family": "Inter"})


def style(ax):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK)
    ax.tick_params(colors=INK, labelsize=9)


def nvsa_time():
    """Hersche et al., Nat. Mach. Intell. 2023, Table I: 2000 RAVEN 3x3-grid tests on CPU."""
    names = ["Symbolic search\n(PrAE)", "Symbolic search\n(unrestricted)", "NVSA\n(VSA algebra)"]
    mins = [648.1, 15408.5, 63.2]
    acc = [94.21, 97.50, 96.89]
    lab = ["10.8 h", "10.7 days", "63 min"]
    cols = [AMBER, AMBER, PRI]
    w, h = 4.3, 2.4
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    f.subplots_adjust(0.3, 0.2, 0.97, 0.97)
    y = [2, 1, 0]
    ax.barh(y, mins, 0.6, color=cols)
    ax.set_xscale("log"); ax.set_xlim(20, 1.5e6)
    for yi, m, l, a in zip(y, mins, lab, acc):
        ax.text(m * 1.25, yi, f"{l}  ·  {a:.1f}%", va="center", fontsize=9.5, color=INK,
                fontweight="bold" if yi == 0 else "normal")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=9.5, color=INK)
    ax.set_xlabel("CPU time for 2000 tests (min, log)  ·  accuracy", fontsize=9, color=INK)
    style(ax)
    f.savefig(IMG / "fut_nvsa_time.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def lvrf_acc():
    """Hersche et al., NeurIPS'23 MATH-AI, Tables 2 and 3 (I-RAVEN)."""
    ood = {"GPT-3": [88.5, 86.0, 88.6, 93.6, 93.2, 92.6, 71.6, 94.2, 94.7, 94.3, 65.8],
           "MLP": [14.8, 14.9, 30.2, 22.8, 75.0, 47.0, 46.6, 56.3, 60.5, 44.4, 48.9],
           "Learn-VRF": [100, 100, 99.7, 100, 100, 99.8, 99.8, 100, 98.8, 100, 100]}
    idd = {"GPT-3": 86.5, "MLP": 87.1, "Learn-VRF": 84.1}
    par = {"GPT-3": "175 B", "MLP": "300 k", "Learn-VRF": "5 k"}
    names = list(idd)
    w, h = 4.3, 2.5
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    f.subplots_adjust(0.13, 0.24, 0.99, 0.86)
    x = range(3)
    o = [sum(ood[n]) / len(ood[n]) for n in names]
    b1 = ax.bar([i - 0.19 for i in x], [idd[n] for n in names], 0.36, color=PALE, label="seen rules")
    b2 = ax.bar([i + 0.19 for i in x], o, 0.36, color=[AMBER, AMBER, PRI], label="unseen rule-attribute pairs")
    for i, v in zip(x, o):
        ax.text(i + 0.19, v + 2, f"{v:.0f}", ha="center", fontsize=9, color=INK, fontweight="bold" if i == 2 else "normal")
    for i, n in zip(x, names):
        ax.text(i - 0.19, idd[n] + 2, f"{idd[n]:.0f}", ha="center", fontsize=9, color=INK)
    ax.set_xticks(list(x)); ax.set_xticklabels([f"{n}\n{par[n]} params" for n in names], fontsize=9, color=INK)
    ax.set_ylim(0, 110); ax.set_ylabel("accuracy (%)", fontsize=9, color=INK)
    style(ax)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=PALE, label="seen rules (avg.)"), Patch(color=PRI, label="unseen rules (avg.)")],
              fontsize=8.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, labelcolor=INK)
    f.savefig(IMG / "fut_lvrf_acc.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def mimo_acc():
    """Menet et al., NeurIPS 2023, Table 1: static MIMOConv (WideResNet-28-10 based)."""
    n = [1, 2, 4]
    c10, c100 = [97.49, 96.93, 95.58], [83.19, 82.30, 78.44]
    b10, b100 = 96.82, 81.62
    w, h = 4.3, 2.4
    f, axs = plt.subplots(1, 2, figsize=(w, h), dpi=300)
    f.subplots_adjust(0.13, 0.2, 0.99, 0.78, wspace=0.42)
    for ax, v, b, t, lo in [(axs[0], c10, b10, "CIFAR-10", 90), (axs[1], c100, b100, "CIFAR-100", 70)]:
        ax.bar(range(3), v, 0.6, color=PRI)
        ax.axhline(b, color=AMBER, lw=1.6, ls="--")
        for i, x in enumerate(v):
            ax.text(i, x + (100 - lo) * 0.02, f"{x:.1f}", ha="center", fontsize=8.5, color=INK)
        ax.set_ylim(lo, 100 if lo == 90 else 87)
        ax.set_xticks(range(3)); ax.set_xticklabels([f"{k}×" for k in n], fontsize=9, color=INK)
        ax.set_title(t, fontsize=9.5, color=INK, pad=3)
        style(ax)
    axs[0].set_ylabel("accuracy (%)", fontsize=9, color=INK)
    f.text(0.56, 0.03, "inputs per pass  =  speed-up", ha="center", fontsize=9, color=INK)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    f.legend(handles=[Patch(color=PRI, label="MIMOConv"), Line2D([], [], color=AMBER, ls="--", lw=1.6, label="WideResNet, 1 input")],
             fontsize=8.5, frameon=False, loc="upper center", bbox_to_anchor=(0.56, 1.0), ncol=2, labelcolor=INK)
    f.savefig(IMG / "fut_mimo_acc.png", dpi=300, transparent=True); plt.close(f)
    return w, h


if __name__ == "__main__":
    for fn in (nvsa_time, lvrf_acc, mimo_acc):
        print(fn.__name__, fn())
