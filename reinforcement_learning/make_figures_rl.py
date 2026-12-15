"""
Gambar untuk slide Reinforcement Learning.

    python make_figures_rl.py     # -> images/rl_*.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import rl_demo as d

OUT = Path(__file__).parent / "images"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["Helvetica Neue", "DejaVu Sans"], "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False})
PRIMARY, ACCENT, WARN, OK, MUTED, ORANGE = "#1e3a8a", "#0ea5e9", "#dc2626", "#16a34a", "#94a3b8", "#ea580c"


def comma(x, fmt="{:.2f}"):
    return fmt.format(x).replace(".", ",")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)


# ---------------------------------------------------------------- 1. loop agen-lingkungan
def fig_loop():
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    for x, label, col in [(0.6, "Agen\n(kebijakan $\\pi$)", "#e0f2fe"), (6.4, "Lingkungan\n($T$, $R$)", "#fef3c7")]:
        ax.add_patch(FancyBboxPatch((x, 1.2), 3, 1.6, boxstyle="round,pad=0.1", fc=col, ec=PRIMARY, lw=2))
        ax.text(x + 1.5, 2.0, label, ha="center", va="center", fontsize=14, color=PRIMARY, weight="bold")
    arrows = [((3.7, 2.55), (6.3, 2.55), "aksi $a_t$", 2.85),
              ((6.3, 1.95), (3.7, 1.95), "state $s_{t+1}$", 2.2),
              ((6.3, 1.35), (3.7, 1.35), "reward $r_t$", 1.05)]
    for (x0, y0), (x1, y1), lab, ty in arrows:
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=18, lw=2, color=PRIMARY))
        ax.text((x0 + x1) / 2, ty, lab, ha="center", va="center", fontsize=12)
    ax.text(5, 0.25, "Tujuan: memilih aksi agar total reward terdiskon $\\sum_t \\gamma^t r_t$ maksimum",
            ha="center", fontsize=12, color="#334155")
    save(fig, "rl_loop.png")


# ---------------------------------------------------------------- 2. MDP mesin
def fig_machine():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(-0.6, 10.6)
    ax.set_ylim(-0.6, 4.4)
    ax.axis("off")
    pos = {"kotor": (0.8, 2), "bersih": (4.2, 2), "dicat": (7.6, 2), "keluar": (4.2, -0.05)}
    for n, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), 0.62, fc="#e0f2fe" if n != "keluar" else "#f1f5f9", ec=PRIMARY, lw=2))
        ax.text(x, y, n, ha="center", va="center", weight="bold", color=PRIMARY)

    def arr(a, b, lab, rad=0.0, col=PRIMARY, off=(0, 0)):
        (x0, y0), (x1, y1) = pos[a], pos[b]
        p = FancyArrowPatch((x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                            mutation_scale=15, lw=1.6, color=col, shrinkA=24, shrinkB=24)
        ax.add_patch(p)
        mx, my = (x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1]
        ax.text(mx, my, lab, ha="center", va="center", fontsize=10, color=col,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    arr("kotor", "bersih", "cuci 0,9", rad=-0.35, off=(0, 0.75))
    arr("bersih", "kotor", "cuci 0,1 | cat 0,1", rad=-0.35, off=(0, -0.75))
    arr("bersih", "dicat", "cat 0,8", rad=-0.35, off=(0, 0.75))
    arr("dicat", "bersih", "cuci 0,9", rad=-0.35, off=(0, -0.75))
    for n in ("kotor", "bersih", "dicat"):
        arr(n, "keluar", "", rad=0.0, col=MUTED)
    ax.text(5.9, 0.75, "keluarkan 1,0", fontsize=10, color="#475569")
    ax.text(0.8, 3.15, "cat: tetap 1,0\ncuci: tetap 0,1", ha="center", fontsize=9.5, color="#475569")
    ax.text(4.2, 3.55, "cat: tetap 0,1 | cuci: 0,9", ha="center", fontsize=9.5, color="#475569")
    ax.text(7.6, 3.15, "cat: tetap 1,0\ncuci: ke kotor 0,1", ha="center", fontsize=9.5, color="#475569")
    ax.text(9.0, -0.1, "Reward:\nkeluarkan benda dicat = +10\nkeluarkan benda lain = 0\naksi lain = −3\ndi 'keluar' = 0",
            fontsize=10, color="#334155", va="center")
    save(fig, "rl_machine_mdp.png")


# ---------------------------------------------------------------- 3. gridworld evaluasi
ARROW = {0: (0, 0.3), 1: (0, -0.3), 2: (-0.3, 0), 3: (0.3, 0)}


def fig_grid(vs):
    T, R = d.grid44()
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.7))
    for ax, k in zip(axes, (1, 2, 3, 1000)):
        V = vs[k].reshape(4, 4)
        ax.imshow(V, cmap="Blues_r", vmin=-22, vmax=0)
        for r in range(4):
            for c in range(4):
                v = V[r, c]
                txt = comma(v, "{:.1f}") if k < 1000 else f"{v:.0f}"
                ax.text(c, r, txt, ha="center", va="center", fontsize=11,
                        color="white" if v < -12 else "#0f172a")
        ax.set_title(f"$v_{{{k}}}$" if k < 1000 else "$v_\\pi$ (konvergen)", color=PRIMARY)
        ax.set_xticks([])
        ax.set_yticks([])
    save(fig, "rl_grid_eval.png")

    # kebijakan greedy (semua aksi optimal)
    Vinf = vs[1000]
    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    ax.imshow(np.zeros((4, 4)), cmap="Greys", vmin=0, vmax=1)
    q = R + T @ Vinf
    for s in range(16):
        r, c = divmod(s, 4)
        if s in (0, 15):
            ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fc="#cbd5e1"))
            continue
        best = np.flatnonzero(np.isclose(q[s], q[s].max()))
        for a in best:
            dx, dy = ARROW[a]
            ax.arrow(c, r, dx, -dy, head_width=0.12, color=PRIMARY, length_includes_head=True)
    for i in range(5):
        ax.axhline(i - 0.5, color=MUTED, lw=1)
        ax.axvline(i - 0.5, color=MUTED, lw=1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Greedy terhadap $v_\\pi$ acak", color=PRIMARY, fontsize=11)
    save(fig, "rl_grid_greedy.png")


# ---------------------------------------------------------------- 4. konvergensi VI mesin
def fig_vi():
    T, R = d.machine_mdp()
    Q, it, hist = d.value_iteration(T, R, 0.9)
    V = np.array([h.max(1) for h in hist])
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    for i, (n, col) in enumerate(zip(d.M_STATES[:3], [WARN, ACCENT, OK])):
        ax.plot(range(len(V)), V[:, i], marker="o", ms=4, lw=2, color=col, label=n)
        ax.text(len(V) - 0.5, V[-1, i], comma(V[-1, i], "{:.4f}"), va="center", fontsize=10, color=col)
    ax.set_xlabel("iterasi $k$")
    ax.set_ylabel("$V_k(s) = \\max_a Q_k(s,a)$")
    ax.set_xlim(0, len(V) + 2)
    ax.legend(frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.9))
    ax.set_xticks(range(0, len(V), 2))
    ax.set_ylim(-0.5, 12)
    ax.grid(alpha=0.3)
    ax.set_title("Value iteration pada MDP mesin ($\\gamma = 0{,}9$)", color=PRIMARY)
    save(fig, "rl_vi_machine.png")


# ---------------------------------------------------------------- 5. hallway
def fig_hallway(snaps):
    M = np.array([snaps[k] for k in range(1, 11)])
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.imshow(M, cmap="Blues", vmin=0, vmax=1000, aspect="auto")
    for k in range(10):
        for i in range(10):
            v = M[k, i]
            if v > 0:
                ax.text(i, k, comma(v, "{:.0f}") if v >= 999 or v in (900, 810, 729) else comma(v, "{:.1f}"),
                        ha="center", va="center", fontsize=8.5, color="white" if v > 500 else "#0f172a")
    ax.set_xticks(range(10))
    ax.set_yticks(range(10))
    ax.set_yticklabels([f"perjalanan {k}" for k in range(1, 11)], fontsize=9)
    ax.set_xlabel("posisi $i$ di lorong (aksi: kanan)")
    ax.set_title("$Q(i, \\mathrm{kanan})$ setelah tiap perjalanan ($\\alpha = 1$, $\\gamma = 0{,}9$)", color=PRIMARY)
    save(fig, "rl_hallway.png")


# ---------------------------------------------------------------- 6. cliff walking
def fig_cliff(res):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axes[0]
    for m, lab, col in (("sarsa", "SARSA", OK), ("q", "Q-learning", WARN)):
        curve = res[m][0]
        sm = np.convolve(curve, np.ones(10) / 10, mode="valid")
        ax.plot(np.arange(len(sm)) + 10, sm, color=col, lw=2, label=lab)
    ax.set_ylim(-110, 0)
    ax.set_xlabel("episode")
    ax.set_ylabel("jumlah reward per episode\n(rata-rata 50 run, perataan 10)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.3)
    ax.set_title("Reward selama belajar ($\\varepsilon = 0{,}1$)", color=PRIMARY)

    ax = axes[1]
    grid = np.zeros((d.CLIFF_H, d.CLIFF_W))
    grid[d.CLIFF_H - 1, 1:-1] = 1
    ax.imshow(grid, cmap="Reds", vmin=0, vmax=2.5)
    for m, col, off in (("sarsa", OK, -0.12), ("q", WARN, 0.12)):
        p = np.array(res[m][1])
        ax.plot(p[:, 1], p[:, 0] + off, color=col, lw=3,
                label=("SARSA" if m == "sarsa" else "Q-learning") + f" ({len(p) - 1} langkah)")
    ax.text(0, 3, "S", ha="center", va="center", weight="bold")
    ax.text(11, 3, "G", ha="center", va="center", weight="bold")
    ax.text(5.5, 3, "jurang (−100)", ha="center", va="center", color=WARN, fontsize=11)
    ax.set_xticks(np.arange(-0.5, 12, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2)
    ax.set_title("Jalur greedy setelah belajar", color=PRIMARY)
    save(fig, "rl_cliff.png")


# ---------------------------------------------------------------- 7. REINFORCE
def fig_pg(curves):
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.9), sharey=True)
    for ax, (name, col) in zip(axes, (("tanpa baseline", WARN), ("dengan baseline", OK))):
        mean, runs = curves[name]
        for r in runs:
            ax.plot(r, color=col, alpha=0.25, lw=1)
        ax.plot(mean, color=col, lw=2.5, label="rata-rata 200 run")
        ax.axhline(1 / 3, color=MUTED, ls="--", lw=1)
        ax.set_title(f"REINFORCE {name}", color=PRIMARY)
        ax.set_xlabel("langkah")
        ax.grid(alpha=0.3)
        ax.text(1000, mean[-1], " " + comma(mean[-1], "{:.3f}"), va="center", color=col, fontsize=10)
        ax.legend(frameon=False, loc="upper left")
    axes[0].set_ylabel("$\\pi_\\theta$(lengan terbaik)")
    axes[0].set_ylim(0, 1.02)
    save(fig, "rl_reinforce.png")


# ---------------------------------------------------------------- 8. Dyna-Q
def fig_dyna(curves):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.9), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    for (n, c), col in zip(curves.items(), (WARN, ACCENT, OK)):
        ax.plot(range(2, len(c) + 1), c[1:], lw=2, color=col, label=f"n = {n} langkah perencanaan")
    ax.set_yscale("log")
    ax.set_xlabel("episode")
    ax.set_ylabel("langkah per episode (log)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.3, which="both")
    ax.set_title("Dyna-Q pada labirin (rata-rata 30 run)", color=PRIMARY)
    ax = axes[1]
    g = np.zeros((d.MAZE_H, d.MAZE_W))
    for w in d.WALLS:
        g[w] = 1
    ax.imshow(g, cmap="Greys", vmin=0, vmax=1.4)
    ax.text(d.START[1], d.START[0], "S", ha="center", va="center", weight="bold", color=PRIMARY)
    ax.text(d.GOAL[1], d.GOAL[0], "G", ha="center", va="center", weight="bold", color=OK)
    ax.set_xticks(np.arange(-0.5, d.MAZE_W, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, d.MAZE_H, 1), minor=True)
    ax.grid(which="minor", color=MUTED, lw=1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Labirin 6×9 (reward 1 di G)", color=PRIMARY)
    save(fig, "rl_dyna.png")


# ---------------------------------------------------------------- 9. intuisi aproksimasi fungsi
def fig_fa_intuition():
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.9))
    ax = axes[0]
    w = d.corridor_generalization()
    s = np.arange(10)
    tab = np.zeros(10)
    tab[8] = 0.5
    ax.bar(s - 0.2, tab, width=0.38, color=MUTED, label="tabel: hanya $V(8)$ berubah")
    ax.bar(s + 0.2, w[0] + w[1] * s / 9, width=0.38, color=ACCENT, label="linear $[1, s/9]$: semua berubah")
    ax.axvline(8, color=WARN, ls="--", lw=1)
    ax.text(8, 1.02, "state yang diperbarui", ha="center", color=WARN, fontsize=10)
    ax.set_xticks(s)
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("state $s$")
    ax.set_ylabel("$\\hat V(s)$ setelah 1 update")
    ax.legend(frameon=False, loc="upper left", fontsize=10)
    ax.set_title("Generalisasi: satu update memengaruhi banyak state", color=PRIMARY)
    ax = axes[1]
    out = d.divergence_example()
    for g, col in ((0.9, WARN), (0.4, OK)):
        ax.plot(out[g], color=col, lw=2.2, label=f"$\\gamma = {str(g).replace('.', '{,}')}$")
    ax.set_xlabel("langkah update")
    ax.set_ylabel("$w$")
    ax.legend(frameon=False)
    ax.grid(alpha=0.3)
    ax.set_title("Contoh divergensi $w \\to 2w$ (Sutton & Barto 11.2)", color=PRIMARY)
    save(fig, "rl_fa_intuition.png")


def fig_fa_continuous():
    snaps = d.continuous_qlearning()
    xs = np.linspace(0, 0.999, 400)
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.9), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axes[0]
    ax.plot(xs, d.true_v(xs), color="#0f172a", lw=2, label="$V^*(x)$ sebenarnya")
    for (ep, W), col in zip(snaps.items(), (MUTED, ORANGE, ACCENT)):
        V = [(W @ d.rbf(x)).max() for x in xs]
        ax.plot(xs, V, color=col, lw=2, label=f"$\\max_a Q_w(x,a)$, episode {ep}")
    ax.set_xlabel("posisi $x$ (tujuan di $x \\geq 1$)")
    ax.set_ylabel("nilai")
    ax.legend(frameon=False, fontsize=10)
    ax.grid(alpha=0.3)
    ax.set_title("Q-learning linear + RBF pada lorong kontinu", color=PRIMARY)
    ax = axes[1]
    for c in d.CENTERS:
        ax.plot(xs, np.exp(-((xs - c) ** 2) / (2 * d.WIDTH ** 2)), color=ACCENT, lw=1.2)
    ax.set_xlabel("posisi $x$")
    ax.set_ylabel("$\\phi_i(x)$")
    ax.set_title("11 fitur RBF (lebar 0,08)", color=PRIMARY)
    save(fig, "rl_fa_continuous.png")


if __name__ == "__main__":
    fig_loop()
    fig_machine()
    fig_grid(d.iterative_policy_eval(*d.grid44(), np.full((16, 4), 0.25), 1.0, 1000))
    fig_vi()
    fig_hallway(d.hallway_section())
    fig_cliff(d.cliff_section())
    fig_pg(d.pg_section())
    fig_dyna(d.mb_section())
    fig_fa_intuition()
    fig_fa_continuous()
    print("ok")
