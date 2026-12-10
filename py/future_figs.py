"""Figures for the Part 6 future-work slides (img/fut_*.png).

fut_nvsa_arch, fut_lvrf_arch, fut_mimo_concept, fut_mimo_conv are crops of the papers' own figures.
The charts below re-plot numbers from the papers' tables in the deck style.
Usage:  python py/future_figs.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hw_figs import INK, PRI, PALE, NAVY, IMG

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


# ---------- Raven's progressive matrix exercise ----------
from matplotlib.patches import Rectangle, Circle, RegularPolygon, FancyBboxPatch

RV_FILL = {"W": "#FFFFFF", "P": PALE, "N": "#0F2A4A"}
# rows: shape constant; columns: count 1-2-3; colour: distribute three
RV_GRID = [[("circle", 1, "W"), ("circle", 2, "P"), ("circle", 3, "N")],
           [("triangle", 1, "P"), ("triangle", 2, "N"), ("triangle", 3, "W")],
           [("square", 1, "N"), ("square", 2, "W"), ("square", 3, "P")]]
RV_CANDS = [("square", 3, "N"), ("square", 2, "P"), ("square", 3, "P"),
            ("triangle", 3, "P"), ("square", 3, "W"), ("circle", 3, "P")]   # C is correct


def rv_panel(ax, x, y, s, item, edge=INK, lw=1.2, frame_fill="white"):
    ax.add_patch(Rectangle((x, y), s, s, facecolor=frame_fill, edgecolor=edge, linewidth=lw, zorder=1))
    if item is None:
        ax.text(x + s / 2, y + s / 2, "?", ha="center", va="center", fontsize=28, color=PRI, fontweight="bold")
        return
    shape, n, c = item
    r = s * 0.095
    xs = [x + s * (i + 1) / (n + 1) for i in range(n)]
    for cx in xs:
        cy = y + s / 2
        kw = dict(facecolor=RV_FILL[c], edgecolor=INK, linewidth=1.1, zorder=2)
        if shape == "circle":
            ax.add_patch(Circle((cx, cy), r, **kw))
        elif shape == "triangle":
            ax.add_patch(RegularPolygon((cx, cy - r * 0.15), 3, radius=r * 1.25, **kw))
        else:
            ax.add_patch(Rectangle((cx - r * 0.9, cy - r * 0.9), r * 1.8, r * 1.8, **kw))


def rv_grid(ax, x0, y0, s, g, answer=None, hl=False):
    for i in range(3):
        for j in range(3):
            item = RV_GRID[i][j] if (i, j) != (2, 2) else answer
            x, y = x0 + j * (s + g), y0 + (2 - i) * (s + g)
            last = (i, j) == (2, 2)
            rv_panel(ax, x, y, s, item, edge=PRI if (last and hl) else INK, lw=2.6 if (last and hl) else 1.2,
                     frame_fill="#E6EEF8" if (last and not hl) else "white")


def rv_axes(w, h):
    f = plt.figure(figsize=(w, h), dpi=300)
    ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return f, ax


def raven_q():
    """Question: 3x3 matrix with the last panel missing, plus six answer options."""
    w, h, s, g = 9.0, 3.3, 0.98, 0.08
    f, ax = rv_axes(w, h)
    rv_grid(ax, 0.05, 0.05, s, g)
    cs, cg, x0 = 0.98, 0.32, 4.1
    for k, item in enumerate(RV_CANDS):
        r, c = divmod(k, 3)
        x, y = x0 + c * (cs + cg), 0.05 + (1 - r) * (cs + 0.42)
        rv_panel(ax, x, y, cs, item)
        ax.text(x + cs / 2, y + cs + 0.06, "ABCDEF"[k], ha="center", va="bottom", fontsize=13, color=INK, fontweight="bold")
    ax.plot([3.55, 3.55], [0.15, h - 0.15], color=PALE, lw=1.5)
    f.savefig(IMG / "fut_raven_q.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def raven_a():
    """Answer: completed matrix, last panel highlighted."""
    w, h, s, g = 3.3, 3.3, 0.98, 0.08
    f, ax = rv_axes(w, h)
    rv_grid(ax, 0.05, 0.05, s, g, answer=RV_CANDS[2], hl=True)
    f.savefig(IMG / "fut_raven_a.png", dpi=300, transparent=True); plt.close(f)
    return w, h


if __name__ == "__main__":
    print(raven_q(), raven_a())


# ---------- Resonator network (Frady et al. 2020) ----------
import numpy as np
from matplotlib.patches import FancyArrowPatch
SKY = "#5B9BD5"


def res_concept():
    """Scene -> one HV -> factor it back into colour, digit, row, column."""
    w, h = 9.2, 2.7
    f, ax = rv_axes(w, h)
    # scene grid
    s, x0, y0 = 0.62, 0.1, 0.32
    objs = {(0, 2): ("7", NAVY), (1, 0): ("3", PRI), (2, 1): ("5", SKY)}
    for i in range(3):
        for j in range(3):
            x, y = x0 + j * s, y0 + (2 - i) * s
            ax.add_patch(Rectangle((x, y), s, s, facecolor="white", edgecolor=INK, lw=1.0))
            if (i, j) in objs:
                t, c = objs[(i, j)]
                ax.text(x + s / 2, y + s / 2, t, ha="center", va="center", fontsize=22, fontweight="bold", color=c)
    ax.text(x0 + 1.5 * s, 0.12, "a scene of 3 objects", ha="center", fontsize=10.5, color=INK)
    # encode arrow
    def arrow(xa, xb, y, label, sub):
        ax.add_patch(FancyArrowPatch((xa, y), (xb, y), arrowstyle="-|>", mutation_scale=16, lw=1.6, color=PRI))
        ax.text((xa + xb) / 2, y + 0.2, label, ha="center", fontsize=11, fontweight="bold", color=PRI)
        ax.text((xa + xb) / 2, y - 0.3, sub, ha="center", fontsize=9.5, color=INK)
    arrow(2.1, 3.35, 1.25, "encode", "bind, then bundle")
    # HV strip
    rng = np.random.default_rng(3)
    bits = rng.integers(0, 2, 22)
    cw = 0.09
    for k, b in enumerate(bits):
        ax.add_patch(Rectangle((3.5 + k * cw, 1.1), cw, 0.3, facecolor=PRI if b else "white", edgecolor=PALE, lw=0.5))
    ax.text(3.5 + 11 * cw, 1.55, "one hypervector s", ha="center", fontsize=10.5, color=INK)
    ax.text(3.5 + 11 * cw, 0.8, r"$s=\sum\, c \odot d \odot r \odot k$", ha="center", fontsize=12, color=INK)
    arrow(5.6, 6.6, 1.25, "factor", "find c, d, r, k")
    # codebooks
    books = [("colour", 7), ("digit", 10), ("row", 3), ("column", 3)]
    for m, (name, n) in enumerate(books):
        x = 6.8 + m * 0.6
        hgt = 0.13
        top = 2.25
        for q in range(n):
            ax.add_patch(Rectangle((x, top - (q + 1) * hgt), 0.42, hgt * 0.8, facecolor=PALE, edgecolor="none"))
        ax.text(x + 0.21, top + 0.08, f"{n}", ha="center", fontsize=10, color=INK, fontweight="bold")
        ax.text(x + 0.21, 0.55, name, ha="center", fontsize=9.5, color=INK, rotation=0)
    ax.text(6.8 + 1.15, 0.15, "7 × 10 × 3 × 3 = 630 combinations", ha="center", fontsize=10.5, color=INK)
    f.savefig(IMG / "fut_res_concept.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def res_eq():
    """The resonator update for one factor."""
    w, h = 5.4, 1.0
    f, ax = rv_axes(w, h)
    ax.text(w / 2, h / 2, r"$\hat{c}\;\leftarrow\;\mathrm{sign}\left(\,C\,C^{\top}\,(\,s\odot\hat{d}\odot\hat{r}\odot\hat{k}\,)\right)$",
            ha="center", va="center", fontsize=22, color=INK)
    f.savefig(IMG / "fut_res_eq.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def res_trace():
    """Similarity of each factor's guess to every codevector over the iterations (one 3-object scene, N = 1000)."""
    import sys
    sys.path.insert(0, str(IMG.parent / "experiment"))
    from resonator_scene import make_codebooks, sgn
    N, sizes, names = 1000, (7, 10, 3, 3), ["colour", "digit", "row", "column"]
    rng = np.random.default_rng(2)
    books = make_codebooks(N, sizes, rng)
    objs = set()
    while len(objs) < 3:
        objs.add(tuple(int(rng.integers(n)) for n in sizes))
    vec = lambda o: np.prod([books[q][o[q]] for q in range(4)], axis=0)
    s = np.sum([vec(o) for o in objs], axis=0)
    est = [B.sum(0) for B in books]
    hist = [[B @ e / np.linalg.norm(e) / np.sqrt(N) for B, e in zip(books, est)]]
    for it in range(4):
        for q, B in enumerate(books):
            other = np.prod([est[g] for g in range(4) if g != q], axis=0)
            est[q] = sgn((B @ (s * other)) @ B)
        hist.append([B @ e / N for B, e in zip(books, est)])
    w, h = 4.3, 2.6
    f, axs = plt.subplots(1, 4, figsize=(w, h), dpi=300, gridspec_kw={"height_ratios": [1], "width_ratios": [1] * 4})
    f.subplots_adjust(0.04, 0.2, 0.99, 0.86, wspace=0.35)
    from matplotlib.colors import LinearSegmentedColormap
    cm = LinearSegmentedColormap.from_list("b", ["#FFFFFF", PALE, PRI, NAVY])
    for q, ax in enumerate(axs):
        M = np.array([hh[q] for hh in hist]).T
        ax.imshow(np.clip(M, 0, 1), cmap=cm, vmin=0, vmax=1, aspect="auto")
        ax.set_title(names[q], fontsize=9.5, color=INK, pad=3)
        ax.set_xticks(range(len(hist))); ax.set_xticklabels([str(i) for i in range(len(hist))], fontsize=7.5, color=INK)
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(PALE)
    f.text(0.52, 0.04, "iteration  (0 = all codevectors superposed)", ha="center", fontsize=8.5, color=INK)
    f.savefig(IMG / "fut_res_trace.png", dpi=300, transparent=True); plt.close(f)
    return w, h


if __name__ == "__main__":
    print(res_concept(), res_eq(), res_trace())


# ---------- Resonator worked example ----------
def _pm_row(ax, x, y, v, cw, rh, hl=False):
    for k, b in enumerate(v):
        pos = b > 0
        ax.add_patch(Rectangle((x + k * cw, y), cw, rh, facecolor=PRI if pos else "white", edgecolor=PALE, lw=0.6))
        ax.text(x + k * cw + cw / 2, y + rh / 2, "+" if pos else "−", ha="center", va="center", fontsize=10,
                color="white" if pos else INK, fontweight="bold")
    if hl:
        ax.add_patch(Rectangle((x - 0.03, y - 0.03), len(v) * cw + 0.06, rh + 0.06, fill=False, edgecolor=NAVY, lw=2.2))


TOY = np.random.default_rng(7).choice([-1, 1], size=(4, 16))
TOY_NAMES = [r"colour: blue  $c$", r"digit: 7  $d$", r"row: 1  $r$", r"column: 3  $k$"]


def res_bind():
    """Toy D = 16: one object = c * d * r * k, element by element."""
    w, h = 8.0, 2.75
    f, ax = rv_axes(w, h)
    cw, rh, x0, pitch = 0.32, 0.3, 2.3, 0.42
    s = TOY.prod(0)
    for i, (v, n) in enumerate(zip(TOY, TOY_NAMES)):
        y = h - 0.4 - i * pitch
        ax.text(x0 - 0.15, y + rh / 2, n, ha="right", va="center", fontsize=11, color=INK)
        _pm_row(ax, x0, y, v, cw, rh)
        if i:
            ax.text(x0 + 16 * cw + 0.22, y + rh / 2 + pitch / 2, r"$\odot$", ha="center", va="center", fontsize=13, color=INK)
    y = h - 0.4 - 4 * pitch - 0.12
    ax.plot([x0, x0 + 16 * cw], [y + rh + 0.07, y + rh + 0.07], color=INK, lw=1.2)
    ax.text(x0 - 0.15, y + rh / 2, r"object  $s$", ha="right", va="center", fontsize=11, color=INK, fontweight="bold")
    _pm_row(ax, x0, y, s, cw, rh, hl=True)
    f.savefig(IMG / "fut_res_bind.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def res_unbind():
    """Toy D = 16: multiply s by the right digit, row and column; the colour is left over."""
    w, h = 8.0, 2.75
    f, ax = rv_axes(w, h)
    cw, rh, x0, pitch = 0.32, 0.3, 2.3, 0.42
    s = TOY.prod(0)
    rows = [(r"object  $s$", s), (r"guess  $\hat d$ = 7", TOY[1]), (r"guess  $\hat r$ = 1", TOY[2]), (r"guess  $\hat k$ = 3", TOY[3])]
    for i, (n, v) in enumerate(rows):
        y = h - 0.4 - i * pitch
        ax.text(x0 - 0.15, y + rh / 2, n, ha="right", va="center", fontsize=11, color=INK)
        _pm_row(ax, x0, y, v, cw, rh)
        if i:
            ax.text(x0 + 16 * cw + 0.22, y + rh / 2 + pitch / 2, r"$\odot$", ha="center", va="center", fontsize=13, color=INK)
    y = h - 0.4 - 4 * pitch - 0.12
    ax.plot([x0, x0 + 16 * cw], [y + rh + 0.07, y + rh + 0.07], color=INK, lw=1.2)
    ax.text(x0 - 0.15, y + rh / 2, r"$=$ colour blue  $c$", ha="right", va="center", fontsize=11, color=INK, fontweight="bold")
    _pm_row(ax, x0, y, (s * TOY[1] * TOY[2] * TOY[3]), cw, rh, hl=True)
    f.savefig(IMG / "fut_res_unbind.png", dpi=300, transparent=True); plt.close(f)
    return w, h


def _res_run(seed=2, iters=3):
    import sys
    sys.path.insert(0, str(IMG.parent / "experiment"))
    from resonator_scene import make_codebooks, sgn
    N, sizes = 1000, (7, 10, 3, 3)
    rng = np.random.default_rng(seed)
    books = make_codebooks(N, sizes, rng)
    objs = set()
    while len(objs) < 3:
        objs.add(tuple(int(rng.integers(n)) for n in sizes))
    vec = lambda o: np.prod([books[q][o[q]] for q in range(4)], axis=0)
    s = np.sum([vec(o) for o in objs], axis=0)
    est = [B.sum(0) for B in books]
    hist = [B @ (s * np.prod(est[1:], axis=0)) for B in books[:1]]
    sims = []
    for it in range(iters + 1):
        other = np.prod([est[g] for g in (1, 2, 3)], axis=0)
        a = books[0] @ (s * other)          # similarity of the unbound colour estimate to each colour
        sims.append(a / np.abs(a).max())
        for q, B in enumerate(books):
            o = np.prod([est[g] for g in range(4) if g != q], axis=0)
            est[q] = sgn((B @ (s * o)) @ B)
    final = int(np.argmax(books[0] @ est[0]))
    return books, objs, s, sims, final


def res_known():
    """N = 1000, 3-object scene: unbinding with the right digit, row, column -> clean-up scores per colour."""
    books, objs, s, _, _ = _res_run()
    o = sorted(objs)[0]
    other = np.prod([books[q][o[q]] for q in (1, 2, 3)], axis=0)
    a = books[0] @ (s * other) / 1000
    w, h = 2.9, 2.6
    fg, ax = plt.subplots(figsize=(w, h), dpi=300)
    fg.subplots_adjust(0.22, 0.12, 0.97, 0.88)
    cols = [PRI if i == o[0] else PALE for i in range(7)]
    ax.bar(range(7), a, color=cols)
    ax.set_xticks(range(7)); ax.set_xticklabels([f"c{i + 1}" for i in range(7)], fontsize=8.5, color=INK)
    ax.set_ylim(-0.2, 1.1); ax.axhline(0, color=INK, lw=0.6)
    ax.set_ylabel("similarity", fontsize=9, color=INK)
    ax.set_title("compare with every colour", fontsize=9, color=INK, pad=4)
    style(ax)
    fg.savefig(IMG / "fut_res_known.png", dpi=300, transparent=True); plt.close(fg)
    return w, h


def res_iter():
    """N = 1000, 3-object scene: colour scores after unbinding with the current guesses, per iteration."""
    books, objs, s, sims, final = _res_run()
    w, h = 8.6, 2.0
    fg, axs = plt.subplots(1, 4, figsize=(w, h), dpi=300, sharey=True)
    fg.subplots_adjust(0.06, 0.2, 0.995, 0.84, wspace=0.12)
    for it, ax in enumerate(axs):
        a = sims[it]
        ax.bar(range(7), a, color=[PRI if i == final else PALE for i in range(7)])
        ax.axhline(0, color=INK, lw=0.6)
        ax.set_xticks(range(7)); ax.set_xticklabels([f"c{i + 1}" for i in range(7)], fontsize=7.5, color=INK)
        ax.set_title("start: all guesses superposed" if it == 0 else f"iteration {it}", fontsize=9, color=INK, pad=3)
        style(ax)
    axs[0].set_ylabel("colour score", fontsize=8.5, color=INK)
    axs[0].set_ylim(-1.05, 1.1)
    fg.savefig(IMG / "fut_res_iter.png", dpi=300, transparent=True); plt.close(fg)
    return w, h, final, sorted(objs)


if __name__ == "__main__":
    print(res_bind(), res_unbind(), res_known(), res_iter())


def _eq_img(name, lines, w, h, fs=17):
    """Equation lines rendered with mathtext, centred, on a transparent canvas."""
    f, ax = rv_axes(w, h)
    n = len(lines)
    for i, ln in enumerate(lines):
        ax.text(w / 2, h * (1 - (i + 0.5) / n), ln, ha="center", va="center", fontsize=fs, color=INK)
    f.savefig(IMG / name, dpi=300, transparent=True); plt.close(f)
    return w, h


def res_eq_bind():
    return _eq_img("fut_res_eq_bind.png", [
        r"$s \;=\; c \odot d \odot r \odot k \qquad\qquad \frac{1}{D}\,s^{\top}c \;\approx\; \frac{1}{D}\,s^{\top}d \;\approx\; \dots \;\approx\; 0$"],
        8.0, 0.55)


def res_eq_unbind():
    return _eq_img("fut_res_eq_unbind.png", [
        r"$s \odot \hat{d} \odot \hat{r} \odot \hat{k} \;=\; c \odot (d \odot \hat{d}) \odot (r \odot \hat{r}) \odot (k \odot \hat{k}) \;=\; c \odot \mathbf{1} \odot \mathbf{1} \odot \mathbf{1} \;=\; c$",
        r"$\mathrm{colour} \;=\; \mathrm{argmax}_{i}\; \frac{1}{D}\, c_i^{\top}\,(s \odot \hat{d} \odot \hat{r} \odot \hat{k})$"],
        8.0, 1.05, fs=15)


if __name__ == "__main__":
    print(res_eq_bind(), res_eq_unbind())


def nvsa_acc():
    """Hersche et al., Nat. Mach. Intell. 2023, Extended Tables II and III: average accuracy, RAVEN vs I-RAVEN.
    NVSA = end-to-end trained; PrAE, MRNet, SCL are the paper's reproduced baselines."""
    names = ["ResNet", "LEN", "CoPINet", "DCNet", "MRNet", "SCL", "PrAE", "NVSA"]
    rav = [53.4, 78.3, 91.4, 93.6, 74.7, 87.2, 60.3, 87.7]
    irv = [40.3, 41.4, 46.1, 49.4, 75.0, 84.3, 71.1, 88.1]
    w, h = 4.8, 2.4
    f, ax = plt.subplots(figsize=(w, h), dpi=300)
    f.subplots_adjust(0.1, 0.2, 0.99, 0.88)
    x = np.arange(len(names)); bw = 0.38
    for i in x:
        light, dark = (PALE, PRI) if names[i] == "NVSA" else (AMBER_L, AMBER)
        ax.bar(i - bw / 2, rav[i], bw, color=light)
        ax.bar(i + bw / 2, irv[i], bw, color=dark)
    ax.axhline(84.4, color=INK, lw=0.8, ls=(0, (3, 2)))
    ax.text(-0.45, 86.5, "human (RAVEN) 84.4", fontsize=7.5, color=INK, va="bottom")
    i = len(names) - 1
    ax.text(i, max(rav[i], irv[i]) + 2.5, "88.1", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PRI)
    for j in range(4):
        ax.text(j + bw / 2, irv[j] + 1.5, f"{irv[j]:.0f}", ha="center", va="bottom", fontsize=7, color=INK)
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8, color=INK)
    ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_ylabel("accuracy (%)", fontsize=8.5, color=INK)
    ax.set_xlim(-0.6, len(names) - 0.4)
    for a, b, t in [(0, 5, "deep neural networks"), (6, 7, "neuro-symbolic")]:
        ax.annotate("", xy=(a - 0.4, -0.165), xytext=(b + 0.4, -0.165), xycoords=("data", "axes fraction"),
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
        ax.text((a + b) / 2, -0.185, t, ha="center", va="top", fontsize=8, color=INK, transform=ax.get_xaxis_transform())
    ax.set_title("light: RAVEN    dark: I-RAVEN (no answer shortcut)", fontsize=8.5, color=INK, loc="left", pad=6)
    style(ax); ax.tick_params(labelsize=8)
    f.savefig(IMG / "fut_nvsa_acc.png", dpi=300, transparent=True); plt.close(f)
    return w, h


if __name__ == "__main__":
    print(nvsa_acc())
