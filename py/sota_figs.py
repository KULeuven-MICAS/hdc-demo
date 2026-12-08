"""Figures for the Part 5 state-of-the-art slides (img/sota_*.png).

Every figure is drawn at its size on the slide (inches), in the deck's colours and font.
Numbers come from the cited papers (see the slide footnotes).
Usage:  python py/sota_figs.py
"""
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch

from hw_figs import INK, PRI, PALE, NAVY, OFF, OFF_EDGE, OFF_LW, IMG, CW, RH, GAP, fig, save

AMBER, AMBER_D, TINT = "#E39B2D", "#A85C0C", "#E6EEF8"
R = random.Random(5)


def cells(ax, x, y, bits, on=PRI, mark=None, cw=CW, rh=RH):
    """One hypervector strip; `mark` = indices drawn in amber (e.g. bit errors)."""
    mark = set(mark or ())
    for i, b in enumerate(bits):
        if i in mark:
            fc, lw, ec = (AMBER if b else "#FBEBD3"), 1.2, AMBER_D
        else:
            fc, lw, ec = (on if b else OFF), (0 if b else OFF_LW), OFF_EDGE
        ax.add_patch(FancyBboxPatch((x + i * cw + GAP / 2, y), cw - GAP, rh, boxstyle="round,pad=0,rounding_size=0.02",
                                    linewidth=lw, edgecolor=ec, facecolor=fc))


def lab(ax, x, y, t, size=11, ha="right", color=INK, bold=True):
    ax.text(x, y + RH / 2, t, ha=ha, va="center", fontsize=size, fontweight="bold" if bold else "normal", color=color)


def rot(v, k):
    k %= len(v)
    return v[-k:] + v[:-k] if k else v[:]


# ---------- 1. qualitative map: programmable vs encoding-specific ----------
def gap_map():
    w, h = 4.4, 3.0
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    plt.rcParams.update({"font.family": "Inter"})
    f.subplots_adjust(0.08, 0.1, 0.99, 0.99)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK); ax.spines[s].set_linewidth(1.5)
    ax.set_xticks([]); ax.set_yticks([])
    ax.annotate("", xy=(10, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5))
    ax.annotate("", xy=(0, 10), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.5))
    ax.set_xlabel("Area", fontsize=11, fontweight="bold", color=INK, labelpad=2)
    ax.set_ylabel("Energy / prediction", fontsize=11, fontweight="bold", color=INK, labelpad=2)
    ax.add_patch(Ellipse((7.2, 7.6), 4.6, 3.0, facecolor="#CFDDF0", edgecolor="none"))
    ax.add_patch(Ellipse((2.5, 2.3), 4.0, 2.8, facecolor="#CFDDF0", edgecolor="none"))
    ax.text(7.2, 9.35, "Programmable", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(2.2, 3.95, "Encoding-specific", ha="center", fontsize=11, fontweight="bold", color=NAVY)
    for (x, y, t) in [(6.0, 7.6, "Datta '19"), (8.3, 8.2, "Eggimann '21"), (7.4, 6.6, "HDBinaryCore '24")]:
        ax.plot(x, y, "o", ms=6, color=PRI)
        ax.text(x, y - 0.55, t, ha="center", fontsize=8.5, color=INK)
    for (x, y, t) in [(1.6, 2.4, "Menon '22"), (3.3, 1.6, "Sparse '26")]:
        ax.plot(x, y, "o", ms=6, color=PRI)
        ax.text(x, y - 0.55, t, ha="center", fontsize=8.5, color=INK)
    ax.add_patch(FancyArrowPatch((5.5, 6.2), (4.4, 3.4), arrowstyle="<|-|>", mutation_scale=14, color=INK, lw=1.6))
    ax.text(4.55, 5.0, "gap", ha="center", fontsize=9, color=INK, rotation=0)
    ax.plot(6.3, 4.3, "*", ms=17, color=NAVY)
    ax.text(6.65, 4.3, "HDStream '26", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    f.savefig(IMG / "sota_gap.png", dpi=300, transparent=True)
    plt.close(f)
    print("saved sota_gap.png", w, h)
    return w, h


# ---------- 2. HDBinaryCore: half the bits wrong ----------
def noise():
    n = 28
    v = [R.randint(0, 1) for _ in range(n)]
    err = R.sample(range(n), 13)  # 13/28 = 46 %, close to the measured 47 %
    vb = [b ^ (i in err) for i, b in enumerate(v)]
    lw_ = 1.35
    w, h = lw_ + n * CW + 0.05, 0.62
    f, ax = fig(w, h)
    lab(ax, lw_ - 0.1, 0.03, "error-free", 10)
    cells(ax, lw_, 0.03, v)
    lab(ax, lw_ - 0.1, 0.36, "47% bits wrong", 10, color=AMBER_D)
    cells(ax, lw_, 0.36, vb, mark=err)
    save(f, "sota_noise.png")
    return w, h


# ---------- 3. Eggimann: item vectors materialised from one seed ----------
def materialize():
    n = 20
    S = [R.randint(0, 1) for _ in range(n)]
    p0 = list(range(n)); R.shuffle(p0)
    p1 = list(range(n)); R.shuffle(p1)
    P = lambda perm, v: [v[perm[i]] for i in range(n)]
    rows = [("seed S", S)]
    v = S
    for k, bit in enumerate([1, 0, 1]):
        v = P(p1 if bit else p0, v)
        rows.append((f"bit {k} = {bit} → π{'₁' if bit else '₀'}", v))
    lw_ = 1.15
    w, h = lw_ + n * CW + 0.05, len(rows) * 0.29 + 0.02
    f, ax = fig(w, h)
    for i, (t, bits) in enumerate(rows):
        y = 0.03 + i * 0.29
        lab(ax, lw_ - 0.1, y, t, 10)
        cells(ax, lw_, y, bits, on=NAVY if i == len(rows) - 1 else PRI)
    save(f, "sota_mat.png")
    return w, h


def simmanip():
    n = 20
    X = [R.randint(0, 1) for _ in range(n)]
    order = R.sample(range(n), n)
    rows, flipped = [], set()
    for lvl, k in enumerate([0, 3, 6]):
        flipped = set(order[:k])
        rows.append((f"level {lvl}", [b ^ (i in flipped) for i, b in enumerate(X)], flipped))
    lw_ = 0.7
    w, h = lw_ + n * CW + 0.05, len(rows) * 0.29 + 0.02
    f, ax = fig(w, h)
    for i, (t, bits, fl) in enumerate(rows):
        y = 0.03 + i * 0.29
        lab(ax, lw_ - 0.1, y, t, 10)
        cells(ax, lw_, y, bits)
        for j in fl:  # navy frame around each flipped bit
            ax.add_patch(FancyBboxPatch((lw_ + j * CW + GAP / 2 - 0.012, y - 0.012), CW - GAP + 0.024, RH + 0.024,
                                        boxstyle="round,pad=0,rounding_size=0.025", fill=False, edgecolor=NAVY, linewidth=1.6))
    save(f, "sota_simman.png")
    return w, h


# ---------- 4. Menon: cellular automaton rule 90 ----------
def ca90():
    n = 22
    v = [R.randint(0, 1) for _ in range(n)]
    rows = [("seed", v)]
    for k in range(1, 4):
        v = [v[(i - 1) % n] ^ v[(i + 1) % n] for i in range(n)]
        rows.append((f"HV{k}", v))
    lw_ = 0.55
    w, h = lw_ + n * CW + 0.05, len(rows) * 0.29 + 0.02
    f, ax = fig(w, h)
    for i, (t, bits) in enumerate(rows):
        y = 0.03 + i * 0.29
        lab(ax, lw_ - 0.1, y, t, 10)
        cells(ax, lw_, y, bits, on=NAVY if i == 0 else PRI)
    save(f, "sota_ca90.png")
    return w, h


def ca90_area():
    ch = ["1", "4", "8", "16", "32", "all"]
    ca = [0.0022, 0.0023, 0.0024, 0.0026, 0.0029, 0.0038]   # Menon et al. 2022, Fig. 9 (mm²)
    rom = [0.0191, 0.0202, 0.0213, 0.0246, 0.0308, 0.0505]
    w, h = 3.6, 2.3
    plt.rcParams.update({"font.family": "Inter"})
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    f.subplots_adjust(0.17, 0.2, 0.99, 0.86)
    x = range(len(ch))
    ax.bar([i - 0.19 for i in x], rom, 0.36, color=AMBER, label="ROM item memory")
    ax.bar([i + 0.19 for i in x], ca, 0.36, color=PRI, label="Rule 90 generator")
    ax.set_xticks(list(x)); ax.set_xticklabels(ch, fontsize=9, color=INK)
    ax.set_xlabel("channels per modality", fontsize=9.5, color=INK, labelpad=1)
    ax.set_ylabel("item-memory area (mm²)", fontsize=9.5, color=INK)
    ax.tick_params(axis="y", labelsize=8.5, colors=INK)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK)
    ax.legend(fontsize=8.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, labelcolor=INK,
              handlelength=1.0, columnspacing=1.0)
    f.savefig(IMG / "sota_ca90_area.png", dpi=300, transparent=True)
    plt.close(f)
    print("saved sota_ca90_area.png")
    return w, h


def ca90_eq():
    """Rule 90 as one step: shift right, shift left, XOR (Menon et al. 2022, Fig. 1)."""
    from matplotlib.patches import Rectangle
    n, cw, rh, pitch = 16, 0.2, 0.3, 0.5
    rr = random.Random(11)
    v = [rr.randint(0, 1) for _ in range(n)]
    right, left = rot(v, 1), rot(v, -1)
    nxt = [a ^ b for a, b in zip(right, left)]
    lw_, top = 1.45, 0.62
    w, h = lw_ + n * cw + 0.1, top + 3 * pitch + rh + 0.3
    f, ax = fig(w, h)
    ax.text(lw_ + n * cw / 2, 0.24, r"$v_{t+1} \;=\; \rho(v_t) \;\oplus\; \rho^{-1}(v_t)$",
            ha="center", va="center", fontsize=17, color=INK)
    rows = [(r"$v_t$", v, NAVY, ""), (r"$\rho(v_t)$", right, PRI, "shift →"),
            (r"$\rho^{-1}(v_t)$", left, PRI, "shift ←"), (r"$v_{t+1}$", nxt, PRI, "")]
    i0 = 6
    for k, (t, bits, col, note) in enumerate(rows):
        y = top + k * pitch + (0.18 if k == 3 else 0)
        ax.text(lw_ - 0.12, y + rh / 2 - (0.06 if note else 0), t, ha="right", va="center", fontsize=14, color=INK)
        if note:
            ax.text(lw_ - 0.12, y + rh / 2 + 0.17, note, ha="right", va="center", fontsize=9, color=INK)
        cells(ax, lw_, y, bits, on=col, cw=cw, rh=rh)
        marks = [i0 - 1, i0 + 1] if k == 0 else [i0]
        for m in marks:
            ax.add_patch(Rectangle((lw_ + m * cw - 0.005, y - 0.035), cw + 0.01, rh + 0.07, fill=False,
                                   edgecolor=NAVY, linewidth=2.0, linestyle="--" if k == 0 else "-"))
    yl = top + 3 * pitch + 0.04
    ax.plot([lw_, lw_ + n * cw], [yl, yl], color=INK, lw=1.2)
    ax.text(lw_ - 0.12, yl, r"$\oplus$", ha="right", va="center", fontsize=14, color=INK)
    save(f, "sota_ca90_eq.png")
    return w, h


# ---------- 5. HDStream: compute utilisation ----------
def utilization():
    wl = ["DNA", "EMG", "UCIHAR", "LANG", "DIGIT", "ISOLET"]          # Antonio et al. 2026, Fig. 8
    base = [17, 49, 17, 50, 17, 33]
    hlc = [25, 64, 25, 66, 25, 43]
    fused = [98, 95, 99, 80, 99, 99]
    w, h = 4.6, 2.6
    plt.rcParams.update({"font.family": "Inter"})
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    f.subplots_adjust(0.13, 0.13, 0.99, 0.84)
    x = range(len(wl))
    bw = 0.26
    ax.bar([i - bw for i in x], base, bw, color=AMBER, label="one op / instruction")
    ax.bar(list(x), hlc, bw, color=PALE, label="+ HW loops")
    ax.bar([i + bw for i in x], fused, bw, color=PRI, label="+ fused ops")
    for i, v in enumerate(fused):
        ax.text(i + bw, v + 2, f"{v}", ha="center", fontsize=7.5, fontweight="bold", color=NAVY)
    ax.set_xticks(list(x)); ax.set_xticklabels(wl, fontsize=8.5, color=INK)
    ax.set_ylim(0, 110); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("compute utilization (%)", fontsize=9.5, color=INK)
    ax.tick_params(axis="y", labelsize=8.5, colors=INK)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(INK)
    ax.legend(fontsize=8.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, labelcolor=INK,
              handlelength=1.0, columnspacing=0.9)
    f.savefig(IMG / "sota_util.png", dpi=300, transparent=True)
    plt.close(f)
    print("saved sota_util.png")
    return w, h


# ---------- 6. in-memory similarity search on a crossbar ----------
def crossbar():
    rows, cols = 8, 4
    q = [R.randint(0, 1) for _ in range(rows)]
    G = [[R.randint(0, 1) for _ in range(cols)] for _ in range(rows)]
    G = [[g if c != 1 else (q[r] if R.random() < 0.9 else 1 - q[r]) for c, g in enumerate(gr)] for r, gr in enumerate(G)]
    match = [sum(1 for r in range(rows) if G[r][c] == q[r]) for c in range(cols)]
    w, h = 3.9, 2.75
    f, ax = fig(w, h)
    x0, y0, dx, dy = 1.35, 0.35, 0.5, 0.235
    for r in range(rows):
        y = y0 + r * dy
        ax.plot([x0 - 0.35, x0 + (cols - 1) * dx + 0.25], [y, y], color=INK, lw=1.0)
        cells(ax, 0.75, y - 0.09, [q[r]], cw=0.18, rh=0.18)
    ax.text(0.84, y0 + rows * dy + 0.02, "query", ha="center", va="top", fontsize=9, fontweight="bold", color=INK)
    for c in range(cols):
        x = x0 + c * dx
        ax.plot([x, x], [y0 - 0.12, y0 + (rows - 1) * dy + 0.12], color=INK, lw=1.0)
        for r in range(rows):
            ax.add_patch(FancyBboxPatch((x - 0.07, y0 + r * dy - 0.07), 0.14, 0.14, boxstyle="round,pad=0,rounding_size=0.03",
                                        facecolor=PRI if G[r][c] else OFF, edgecolor=OFF_EDGE, linewidth=0 if G[r][c] else OFF_LW))
        yb = y0 + (rows - 1) * dy + 0.22
        bh = 0.045 * match[c]
        ax.add_patch(FancyBboxPatch((x - 0.11, yb), 0.22, bh, boxstyle="round,pad=0,rounding_size=0.02",
                                    facecolor=NAVY if match[c] == max(match) else PALE, linewidth=0))
        ax.text(x, 0.13, f"C{c + 1}", ha="center", va="center", fontsize=9, fontweight="bold", color=INK)
    ax.text(x0 + (cols - 1) * dx + 0.35, y0 + (rows - 1) * dy + 0.42, "column\ncurrent\n= similarity", ha="left", va="center",
            fontsize=8.5, color=INK)
    save(f, "sota_xbar.png")
    return w, h


# ---------- 7. sparse vs dense ----------
def sparse():
    n = 32
    dense = [R.randint(0, 1) for _ in range(n)]
    sp = [0] * n
    sp[R.randrange(n)] = 1
    lw_ = 0.75
    w, h = lw_ + n * CW + 0.05, 0.62
    f, ax = fig(w, h)
    lab(ax, lw_ - 0.1, 0.03, "dense", 10)
    cells(ax, lw_, 0.03, dense)
    lab(ax, lw_ - 0.1, 0.36, "sparse", 10)
    cells(ax, lw_, 0.36, sp, on=NAVY)
    save(f, "sota_sparse.png")
    return w, h


def sparse_wide():
    """Dense vs. sparse HV strip with density / switching labels (slide-width version)."""
    rr = random.Random(5)
    n, cw, rh, pitch = 40, 0.16, 0.26, 0.38
    dense = [1] * (n // 2) + [0] * (n // 2)
    rr.shuffle(dense)
    sp = [0] * n
    sp[23] = 1
    lw_, rw = 0.85, 2.7
    w, h = lw_ + n * cw + rw, 0.06 + pitch + rh + 0.06
    f, ax = fig(w, h)
    for k, (name, bits, col, note) in enumerate([("dense", dense, PRI, "≈50% ones · 50% switching"),
                                                  ("sparse", sp, NAVY, "≈1% ones · ≈2% switching")]):
        y = 0.06 + k * pitch
        lab(ax, lw_ - 0.12, y, name, 12)
        cells(ax, lw_, y, bits, on=col, cw=cw, rh=rh)
        ax.text(lw_ + n * cw + 0.15, y + rh / 2, note, ha="left", va="center", fontsize=12,
                color=INK, fontweight="bold" if k else "normal")
    save(f, "sota_sparse_wide.png")
    return w, h


if __name__ == "__main__":
    sizes = {}
    for fn, name in [(gap_map, "sota_gap.png"), (noise, "sota_noise.png"), (materialize, "sota_mat.png"),
                     (simmanip, "sota_simman.png"), (ca90, "sota_ca90.png"), (ca90_area, "sota_ca90_area.png"), (ca90_eq, "sota_ca90_eq.png"),
                     (utilization, "sota_util.png"), (crossbar, "sota_xbar.png"), (sparse, "sota_sparse.png"), (sparse_wide, "sota_sparse_wide.png")]:
        sizes[name] = fn()
    for k, (w, h) in sizes.items():
        print(f'"{k}": ({w:.3f}, {h:.3f}),')
