"""
Demo perhitungan untuk materi Reinforcement Learning.
Semua angka di slide rl_reinforcement_learning.md berasal dari skrip ini.
Hanya memakai NumPy (tanpa gym / torch).

    python rl_demo.py
"""
import numpy as np

np.set_printoptions(precision=4, suppress=True)


# =====================================================================
# 1. MDP mesin cuci-cat-keluarkan (contoh MIT 6.390, Bab 11), gamma = 0,9
# =====================================================================
M_STATES = ["kotor", "bersih", "dicat", "keluar"]
M_ACTIONS = ["cuci", "cat", "keluarkan"]


def machine_mdp():
    nS, nA = 4, 3
    T = np.zeros((nS, nA, nS))
    R = np.zeros((nS, nA))
    D, C, P, E = range(4)
    for s in (D, C, P):
        T[s, 0, C], T[s, 0, D] = 0.9, 0.1          # cuci
        T[s, 2, E] = 1.0                            # keluarkan
        R[s, 0] = R[s, 1] = -3
    T[C, 1, P], T[C, 1, C], T[C, 1, D] = 0.8, 0.1, 0.1   # cat benda bersih
    T[P, 1, P] = 1.0                                      # cat benda yang sudah dicat
    T[D, 1, D] = 1.0                                      # cat benda kotor
    R[P, 2] = 10                                          # keluarkan benda dicat
    T[E, :, E] = 1.0                                      # keluar = terminal (absorbing), reward 0
    return T, R


def value_iteration(T, R, gamma, eps=1e-6, log_first=0):
    Q = np.zeros_like(R)
    hist = [Q.copy()]
    it = 0
    while True:
        Qn = R + gamma * T @ Q.max(1)
        it += 1
        hist.append(Qn.copy())
        if np.abs(Qn - Q).max() < eps:
            return Qn, it, hist
        Q = Qn


def policy_eval_linear(T, R, pi, gamma):
    nS = T.shape[0]
    Tp = T[np.arange(nS), pi]
    Rp = R[np.arange(nS), pi]
    return np.linalg.solve(np.eye(nS) - gamma * Tp, Rp)


def mdp_section():
    print("=" * 70, "\n1. MDP mesin, gamma = 0,9")
    T, R = machine_mdp()
    assert np.allclose(T.sum(2), 1)
    Q, it, hist = value_iteration(T, R, 0.9)
    for k in (1, 2, 3):
        print(f"  Q_{k} =\n{hist[k]}")
    print(f"  konvergen setelah {it} iterasi (eps 1e-6)")
    print("  Q* =\n", Q)
    print("  V* =", Q.max(1), " pi* =", [M_ACTIONS[a] for a in Q.argmax(1)])
    # evaluasi kebijakan 'selalu keluarkan' dan 'cat lalu keluarkan'
    for name, pi in [("selalu keluarkan", [2, 2, 2, 2]), ("cuci-cat-keluarkan", [0, 1, 2, 2])]:
        print(f"  V^pi ({name}) =", policy_eval_linear(T, R, np.array(pi), 0.9))
    print("  batas VI: 2*g*eps/(1-g)^2 dengan g=0,9, eps=0,01 =", 2 * 0.9 * 0.01 / 0.1 ** 2)


# =====================================================================
# 2. Gridworld 4x4 (Sutton & Barto, Contoh 4.1): evaluasi kebijakan acak
# =====================================================================
def grid44():
    nS, nA = 16, 4
    T = np.zeros((nS, nA, nS))
    R = -np.ones((nS, nA))
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # atas, bawah, kiri, kanan
    for s in range(nS):
        if s in (0, 15):
            T[s, :, s] = 1
            R[s] = 0
            continue
        r, c = divmod(s, 4)
        for a, (dr, dc) in enumerate(moves):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < 4 and 0 <= nc < 4):
                nr, nc = r, c
            T[s, a, nr * 4 + nc] = 1
    return T, R


def iterative_policy_eval(T, R, pi_prob, gamma, sweeps):
    V = np.zeros(T.shape[0])
    out = {0: V.copy()}
    for k in range(1, sweeps + 1):
        V = (pi_prob * (R + gamma * T @ V)).sum(1)
        out[k] = V.copy()
    return out


def policy_iteration(T, R, gamma):
    nS, nA = R.shape
    pi = np.zeros(nS, dtype=int)
    rounds = 0
    while True:
        V = policy_eval_linear(T, R, pi, gamma) if gamma < 1 else None
        if V is None:   # gamma = 1: pakai iterasi (kebijakan awal harus proper)
            V = iterative_policy_eval(T, R, np.eye(nA)[pi], 1.0, 2000)[2000]
        newpi = (R + gamma * T @ V).argmax(1)
        rounds += 1
        if np.array_equal(newpi, pi):
            return pi, V, rounds
        pi = newpi


def dp_section():
    print("=" * 70, "\n2. Gridworld 4x4, kebijakan acak, gamma = 1")
    T, R = grid44()
    pi = np.full((16, 4), 0.25)
    vs = iterative_policy_eval(T, R, pi, 1.0, 1000)
    for k in (1, 2, 3, 10, 1000):
        print(f"  v_{k} =\n{vs[k].reshape(4, 4)}")
    Vinf = vs[1000]
    greedy = (R + T @ Vinf).argmax(1)
    print("  greedy terhadap v_pi acak (0=atas,1=bawah,2=kiri,3=kanan):\n", greedy.reshape(4, 4))
    # hitung manual v_2 untuk sel (0,1)
    s = 1
    print("  rincian v_2(s=1): q per aksi =", R[s] + T[s] @ vs[1])
    # policy iteration pada MDP mesin
    Tm, Rm = machine_mdp()
    pi, V, rounds = policy_iteration(Tm, Rm, 0.9)
    print("  policy iteration mesin: pi =", [M_ACTIONS[a] for a in pi], "V =", V, "putaran =", rounds)
    return vs


# =====================================================================
# 3. Monte Carlo & TD: contoh episode kecil
# =====================================================================
def mc_td_section():
    print("=" * 70, "\n3. Monte Carlo dan TD(0) pada satu episode")
    ep = [("A", 1), ("B", 0), ("A", 2)]   # (S_t, R_{t+1}), lalu terminal; gamma = 1
    G, rets = 0, []
    for s, r in reversed(ep):
        G = r + G
        rets.append((s, G))
    rets.reverse()
    print("  return G_t:", rets)
    first, every = {}, {}
    for s, g in rets:
        first.setdefault(s, g)
        every.setdefault(s, []).append(g)
    print("  first-visit:", first, " every-visit:", {s: np.mean(v) for s, v in every.items()})
    # TD(0), alpha 0,5
    V = {"A": 0.0, "B": 0.0, "T": 0.0}
    seq = ["A", "B", "A", "T"]
    for t, (s, r) in enumerate(ep):
        s2 = seq[t + 1]
        target = r + V[s2]
        delta = target - V[s]
        V[s] += 0.5 * delta
        print(f"  TD t={t}: V({s}) <- target {target:.4f}, delta {delta:.4f}, V({s}) = {V[s]:.4f}")
    # MC (alpha 0,5, every-visit constant-alpha) pada episode sama
    Vm = {"A": 0.0, "B": 0.0}
    for s, g in rets:
        Vm[s] += 0.5 * (g - Vm[s])
    print("  constant-alpha MC (alpha 0,5):", Vm)

    # Contoh Sutton & Barto 6.4: batch MC vs batch TD
    print("  -- batch: episode A,0,B,0 ; 6x B,1 ; 1x B,0")
    episodes = [[("A", 0), ("B", 0)]] + [[("B", 1)]] * 6 + [[("B", 0)]]
    # batch MC: rata-rata return
    rA = [sum(r for _, r in e) for e in episodes if e[0][0] == "A"]
    rB = []
    for e in episodes:
        for i, (s, _) in enumerate(e):
            if s == "B":
                rB.append(sum(r for _, r in e[i:]))
    print("   batch MC: V(A) =", np.mean(rA), " V(B) =", np.mean(rB))
    # batch TD: ulangi TD(0) dengan alpha kecil sampai konvergen
    V = {"A": 0.0, "B": 0.0, "T": 0.0}
    for _ in range(20000):
        inc = {"A": 0.0, "B": 0.0}
        for e in episodes:
            for i, (s, r) in enumerate(e):
                s2 = e[i + 1][0] if i + 1 < len(e) else "T"
                inc[s] += r + V[s2] - V[s]
        for s in inc:
            V[s] += 0.001 * inc[s]
    print("   batch TD: V(A) = %.4f, V(B) = %.4f" % (V["A"], V["B"]))


# =====================================================================
# 4. Q-learning: hallway MIT (alpha 1, gamma 0,9)
# =====================================================================
def hallway_section():
    print("=" * 70, "\n4. Hallway Q-learning (alpha = 1, gamma = 0,9), selalu ke kanan")
    Q = np.zeros(10)                       # Q(i, kanan)
    snaps = {}
    for trip in range(1, 11):
        for i in range(10):
            r = 1000 if i == 9 else 0
            nxt = 0 if i == 9 else Q[i + 1]   # dari posisi 9 kembali ke awal; Q(kiri) = 0
            Q[i] = r + 0.9 * (0 if i == 9 else nxt)
        snaps[trip] = Q.copy()
    for k in (1, 2, 3, 4, 10):
        print(f"  Q^({k}) =", np.round(snaps[k], 1))
    print("  0,9^8 * 1000 =", 0.9 ** 8 * 1000)
    return snaps


def qlearning_manual():
    print("  -- satu update Q-learning vs SARSA")
    Qs2 = {"atas": 2.0, "kanan": 5.0, "bawah": -1.0}
    q_sa, r, g, a = 3.0, -1.0, 0.9, 0.5
    tq = r + g * max(Qs2.values())
    ts = r + g * Qs2["atas"]                 # SARSA: aksi berikutnya yang benar-benar dipilih = atas
    eps = 0.1
    pi = {k: eps / 3 for k in Qs2}
    pi["kanan"] += 1 - eps
    te = r + g * sum(pi[k] * v for k, v in Qs2.items())
    for name, t in [("Q-learning", tq), ("SARSA", ts), ("Expected SARSA", te)]:
        print(f"   {name}: target {t:.4f}, Q baru {q_sa + a * (t - q_sa):.4f}")
    print("   eps-greedy |A|=4, eps=0,1: P(greedy) =", 1 - 0.1 + 0.1 / 4, " P(lain) =", 0.1 / 4)


# =====================================================================
# 5. Cliff walking: SARSA vs Q-learning (Sutton & Barto, Contoh 6.6)
# =====================================================================
CLIFF_H, CLIFF_W = 4, 12
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def cliff_step(s, a):
    r, c = s
    dr, dc = MOVES[a]
    nr, nc = min(max(r + dr, 0), CLIFF_H - 1), min(max(c + dc, 0), CLIFF_W - 1)
    if nr == CLIFF_H - 1 and 0 < nc < CLIFF_W - 1:
        return (CLIFF_H - 1, 0), -100, False
    if (nr, nc) == (CLIFF_H - 1, CLIFF_W - 1):
        return (nr, nc), -1, True
    return (nr, nc), -1, False


def eps_greedy(Q, s, eps, rng):
    if rng.random() < eps:
        return int(rng.integers(4))
    q = Q[s]
    return int(rng.choice(np.flatnonzero(q == q.max())))


def run_cliff(method, episodes, rng, alpha=0.5, eps=0.1):
    Q = np.zeros((CLIFF_H, CLIFF_W, 4))
    sums = np.zeros(episodes)
    for ep in range(episodes):
        s = (CLIFF_H - 1, 0)
        a = eps_greedy(Q, s, eps, rng)
        total, done = 0, False
        while not done:
            s2, r, done = cliff_step(s, a)
            total += r
            a2 = eps_greedy(Q, s2, eps, rng)
            if method == "sarsa":
                target = r + (0 if done else Q[s2][a2])
            else:
                target = r + (0 if done else Q[s2].max())
            Q[s][a] += alpha * (target - Q[s][a])
            s, a = s2, a2
        sums[ep] = total
    return Q, sums


def greedy_path(Q, max_len=60):
    s, path = (CLIFF_H - 1, 0), [(CLIFF_H - 1, 0)]
    for _ in range(max_len):
        s, r, done = cliff_step(s, int(Q[s].argmax()))
        path.append(s)
        if done:
            break
    return path


def cliff_section(runs=50, episodes=500):
    print("=" * 70, f"\n5. Cliff walking, {runs} run x {episodes} episode, alpha 0,5, eps 0,1")
    res = {}
    for m in ("sarsa", "q"):
        all_s, Qlast = [], None
        for k in range(runs):
            Q, s = run_cliff(m, episodes, np.random.default_rng(100 + k))
            all_s.append(s)
            Qlast = Q
        all_s = np.array(all_s)
        p = greedy_path(Qlast)
        res[m] = (all_s.mean(0), p)
        print(f"  {m}: rata-rata reward per episode (100 episode terakhir) = {all_s[:, -100:].mean():.2f};"
              f" panjang jalur greedy = {len(p) - 1}, return greedy = {-(len(p) - 1)}")
    return res


# =====================================================================
# 6. Aproksimasi fungsi: satu langkah semi-gradient Q-learning linear
# =====================================================================
def fa_section():
    print("=" * 70, "\n6. Q-learning linear: Q_w(s,a) = w . phi(s,a)")
    w = np.array([0.5, -0.2, 1.0])
    phi_sa = np.array([1.0, 2.0, 0.0])
    phi_next = {"a1": np.array([0.0, 1.0, 1.0]), "a2": np.array([1.0, 0.0, 2.0])}
    r, g, alpha = 1.0, 0.9, 0.1
    q = w @ phi_sa
    qn = {k: w @ v for k, v in phi_next.items()}
    y = r + g * max(qn.values())
    delta = y - q
    w_new = w + alpha * delta * phi_sa
    print("  Q(s,a) =", q, " Q(s',.) =", qn, " y =", y, " delta =", delta)
    print("  w baru =", w_new, " Q(s,a) baru =", w_new @ phi_sa, " loss sebelum =", delta ** 2)
    # ukuran jaringan DQN kecil sebagai contoh hitung parameter
    p = (4 * 64 + 64) + (64 * 64 + 64) + (64 * 2 + 2)
    print("  parameter MLP 4-64-64-2 =", p)


# =====================================================================
# 7. Policy gradient: REINFORCE pada bandit
# =====================================================================
def softmax(x):
    e = np.exp(x - x.max())
    return e / e.sum()


def pg_section(runs=200, steps=1000):
    print("=" * 70, "\n7. REINFORCE softmax")
    th = np.zeros(2)
    p = softmax(th)
    a, G, alpha = 0, 1.0, 0.1
    grad = -p
    grad[a] += 1
    th2 = th + alpha * G * grad
    print("  manual: pi awal", p, " grad log pi(a1) =", grad, " theta baru =", th2, " pi baru =", softmax(th2))
    # jika a2 dipilih dengan G = 0 -> tidak berubah; G = -1 -> menurunkan a2
    grad2 = -p
    grad2[1] += 1
    print("  bila a2, G=-1: theta =", th + alpha * -1 * grad2, " pi =", softmax(th + alpha * -1 * grad2))
    # dengan baseline b = 0,5
    print("  dengan baseline b=0,5 (a1, G=1): theta =", th + alpha * (1 - 0.5) * grad)

    # eksperimen bandit 3 lengan, reward ~ N(mu, 1); semua reward positif besar
    # sehingga tanpa baseline setiap aksi yang terpilih selalu 'diperkuat'
    mus = np.array([5.2, 5.5, 5.8])
    curves = {}
    for name, use_b in (("tanpa baseline", False), ("dengan baseline", True)):
        P = np.zeros((runs, steps))
        for k in range(runs):
            rng = np.random.default_rng(500 + k)
            th = np.zeros(3)
            b = 0.0
            for t in range(steps):
                pr = softmax(th)
                P[k, t] = pr[2]
                a = rng.choice(3, p=pr)
                G = mus[a] + rng.normal()
                g = -pr
                g[a] += 1
                adv = G - b if use_b else G
                th += 0.02 * adv * g
                b += 0.05 * (G - b)
        curves[name] = (P.mean(0), P[:8])
        print(f"  {name}: P(lengan terbaik) setelah {steps} langkah = {P[:, -1].mean():.3f};"
              f" setelah 200 langkah = {P[:, 199].mean():.3f};"
              f" run berakhir P < 0,5 = {(P[:, -1] < 0.5).mean():.3f};"
              f" std akhir antar-run = {P[:, -1].std():.3f}")
    return curves


# =====================================================================
# 8. Model-based: estimasi model + Dyna-Q
# =====================================================================
MAZE_H, MAZE_W = 6, 9
WALLS = {(1, 2), (2, 2), (3, 2), (4, 5), (0, 7), (1, 7), (2, 7)}
START, GOAL = (2, 0), (0, 8)


def maze_step(s, a):
    dr, dc = MOVES[a]
    nr, nc = s[0] + dr, s[1] + dc
    if not (0 <= nr < MAZE_H and 0 <= nc < MAZE_W) or (nr, nc) in WALLS:
        nr, nc = s
    if (nr, nc) == GOAL:
        return (nr, nc), 1.0, True
    return (nr, nc), 0.0, False


def dyna_q(n_plan, episodes, rng, alpha=0.1, gamma=0.95, eps=0.1):
    Q = np.zeros((MAZE_H, MAZE_W, 4))
    model = {}
    steps = []
    for _ in range(episodes):
        s, done, n = START, False, 0
        while not done:
            a = eps_greedy(Q, s, eps, rng)
            s2, r, done = maze_step(s, a)
            Q[s][a] += alpha * (r + (0 if done else gamma * Q[s2].max()) - Q[s][a])
            model[(s, a)] = (r, s2, done)
            keys = list(model)
            for _ in range(n_plan):
                ps, pa = keys[rng.integers(len(keys))]
                pr, ps2, pd = model[(ps, pa)]
                Q[ps][pa] += alpha * (pr + (0 if pd else gamma * Q[ps2].max()) - Q[ps][pa])
            s, n = s2, n + 1
        steps.append(n)
    return np.array(steps)


def mb_section(runs=30, episodes=50):
    print("=" * 70, "\n8. Model-based")
    counts = np.array([6, 3, 1, 0])
    print("  T_hat =", counts / counts.sum(), " Laplace =", (counts + 1) / (counts.sum() + 4))
    curves = {}
    for n in (0, 5, 50):
        S = np.array([dyna_q(n, episodes, np.random.default_rng(900 + k)) for k in range(runs)])
        curves[n] = S.mean(0)
        print(f"  Dyna-Q n={n}: langkah episode 2 = {S[:, 1].mean():.1f}, rata-rata episode 10-50 = "
              f"{S[:, 9:].mean():.1f}, episode terakhir = {S[:, -1].mean():.1f}")
    return curves


# =====================================================================
# Latihan
# =====================================================================
def exercises():
    print("=" * 70, "\nLatihan")
    # 1. return
    rs = [2, 0, -1, 3]
    G = sum(0.5 ** t * r for t, r in enumerate(rs))
    print("  L1 return gamma 0,5 dari [2,0,-1,3] =", G)
    # 2. MDP 2 state
    T = np.zeros((2, 2, 2))
    R = np.array([[1.0, 0.0], [0.0, 2.0]])
    T[0, 0, 0] = 1                      # s0, tetap -> s0
    T[0, 1, 1] = 1                      # s0, pindah -> s1
    T[1, 0, 1] = 1                      # s1, tetap -> s1
    T[1, 1, 0] = 1                      # s1, pindah -> s0
    Q, it, hist = value_iteration(T, R, 0.5)
    print("  L2 Q1 =", hist[1].ravel(), " Q2 =", hist[2].ravel(), " Q* =", Q.ravel(), " V* =", Q.max(1))
    print("     V^pi(selalu tetap) =", policy_eval_linear(T, R, np.array([0, 0]), 0.5))
    # 3. TD dan MC
    V = {"X": 2.0, "Y": 4.0}
    print("  L3 TD(0): V(X) =", V["X"] + 0.1 * (1 + 0.9 * V["Y"] - V["X"]), "; MC (G=5):", V["X"] + 0.1 * (5 - V["X"]))
    # 4. Q-learning vs SARSA
    q, r, g, a = 1.0, 2.0, 0.8, 0.5
    Qn = [0.5, 3.0]
    print("  L4 Q-learning:", q + a * (r + g * max(Qn) - q), " SARSA (a'=0):", q + a * (r + g * Qn[0] - q))
    # 5. REINFORCE 3 aksi
    th = np.array([0.0, 0.0, 0.0])
    p = softmax(th)
    grad = -p
    grad[1] += 1
    th2 = th + 0.3 * 2 * grad
    print("  L5 theta baru =", th2, " pi baru =", softmax(th2))
    # 6. model-based
    c = np.array([3, 1, 0])
    print("  L6 T_hat =", c / c.sum(), " Laplace =", (c + 1) / (c.sum() + 3))


if __name__ == "__main__":
    mdp_section()
    dp_section()
    mc_td_section()
    hallway_section()
    qlearning_manual()
    cliff_section()
    fa_section()
    pg_section()
    mb_section()
    exercises()


# =====================================================================
# 9. Tambahan: Bellman (contoh) dan aproksimasi fungsi (intuisi)
# =====================================================================
def bellman_examples():
    print("=" * 70, "\n9. Contoh persamaan Bellman")
    print("  rantai A -> B -> C: V(B) = 10, V(A) = -1 + 0,9*10 =", -1 + 0.9 * 10)
    # sistem linear MDP mesin untuk kebijakan cuci-cat-keluarkan
    A = np.array([[1 - 0.09, -0.81], [-0.09, 1 - 0.09]])
    b = np.array([-3.0, 4.2])
    Vk, Vb = np.linalg.solve(A, b)
    print(f"  sistem 2x2: V(kotor) = {Vk:.4f}, V(bersih) = {Vb:.4f}")
    T, R = machine_mdp()
    V = np.array([Vk, Vb, 10, 0])
    print("  cek optimalitas, Q = R + g T V:\n", R + 0.9 * T @ V)
    print("  gridworld cek Bellman sel (0,1):", (-1 - 14 - 1 - 18 - 1 + 0 - 1 - 20) / 4)


def corridor_generalization():
    print("  -- generalisasi: fitur [1, s/9], update di s=8 (r=1, terminal), alpha 0,5")
    w = np.zeros(2)
    phi = lambda s: np.array([1.0, s / 9])
    delta = 1 - w @ phi(8)
    w = w + 0.5 * delta * phi(8)
    print("   w =", w, " V(s) =", np.round([w @ phi(s) for s in range(10)], 4))
    return w


def divergence_example(gammas=(0.9, 0.4), alpha=0.1, steps=30):
    """Sutton & Barto 11.2: dua state dengan nilai w dan 2w, transisi pertama -> kedua, reward 0."""
    out = {}
    for g in gammas:
        w, ws = 1.0, [1.0]
        for _ in range(steps):
            w += alpha * (0 + g * 2 * w - w)
            ws.append(w)
        out[g] = np.array(ws)
        print(f"   w->2w gamma {g}: faktor {1 + alpha * (2 * g - 1):.2f}; w_10 = {ws[10]:.4f}, w_30 = {ws[30]:.4f}")
    return out


# lorong kontinu: x in [0,1), aksi kiri/kanan langkah 0,05; x >= 1 -> reward 1, selesai
CENTERS = np.linspace(0, 1, 11)
WIDTH = 0.08


def rbf(x):
    return np.exp(-((x - CENTERS) ** 2) / (2 * WIDTH ** 2))


def true_v(x, g=0.9, step=0.05):
    n = np.ceil((1 - x) / step - 1e-9)
    return g ** (n - 1)


def continuous_qlearning(episodes=300, alpha=0.1, g=0.9, eps=0.1, seed=0):
    rng = np.random.default_rng(seed)
    W = np.zeros((2, len(CENTERS)))          # baris 0 = kiri, 1 = kanan
    snaps = {}
    for ep in range(1, episodes + 1):
        x = rng.uniform(0, 1)
        for _ in range(200):
            q = W @ rbf(x)
            a = int(rng.integers(2)) if rng.random() < eps else int(q.argmax())
            x2 = max(0.0, x + (0.05 if a == 1 else -0.05))
            done = x2 >= 1
            r = 1.0 if done else 0.0
            y = r if done else r + g * (W @ rbf(x2)).max()
            W[a] += alpha * (y - q[a]) * rbf(x)
            x = x2
            if done:
                break
        if ep in (10, 50, 300):
            snaps[ep] = W.copy()
    return snaps


def fa_intuition_section():
    print("=" * 70, "\n10. Intuisi aproksimasi fungsi")
    corridor_generalization()
    divergence_example()
    snaps = continuous_qlearning()
    xs = np.linspace(0, 0.999, 400)
    for ep, W in snaps.items():
        V = np.array([(W @ rbf(x)).max() for x in xs])
        pol = np.array([(W @ rbf(x)).argmax() for x in xs])
        print(f"   lorong kontinu ep {ep}: MAE V = {np.abs(V - true_v(xs)).mean():.4f},"
              f" porsi aksi kanan = {pol.mean():.3f}")
    print("   jumlah parameter: 2 aksi x 11 RBF =", 2 * len(CENTERS))
    import math
    print("   log10 jumlah state Atari 84x84x4 (256 level):", round(84 * 84 * 4 * math.log10(256)))
    return snaps
