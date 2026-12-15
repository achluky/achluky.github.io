---
marp: true
theme: default
paginate: true
size: 16:9
math: mathjax
header: 'Reinforcement Learning'
footer: 'Sains Data ITERA · Ahmad Luky Ramdani'
style: |
  :root { --primary: #1e3a8a; --accent: #0ea5e9; --warn: #dc2626; --ok: #16a34a; --muted: #64748b; }
  section { font-family: 'Inter', 'Segoe UI', 'Helvetica Neue', sans-serif; font-size: 24px; padding: 56px 66px; color: #0f172a; background: #fff; }
  h1 { color: var(--primary); font-size: 1.45em; border-bottom: 3px solid var(--accent); padding-bottom: 6px; }
  h2 { color: var(--primary); font-size: 1.15em; }
  h3 { color: var(--accent); font-size: 1.0em; margin-bottom: 4px; }
  strong { color: var(--primary); }
  table { font-size: 0.72em; margin: 0 auto; }
  th { background: var(--primary); color: #fff; font-weight: normal; }
  pre { font-size: 0.62em; line-height: 1.35; border-radius: 8px; }
  blockquote { border-left: 5px solid var(--accent); background: #f0f9ff; padding: 8px 18px; font-style: normal; color: #0f172a; }
  header, footer { color: var(--muted); font-size: 0.55em; }
  img { display: block; margin: 0 auto; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
  section.small { font-size: 20px; }
  section.small pre { font-size: 0.7em; }
  section.tiny { font-size: 17px; }
  section.lead { background: linear-gradient(135deg, #1e3a8a 0%, #0ea5e9 100%); color: #fff; justify-content: center; }
  section.lead h1 { color: #fff; border: none; font-size: 2.0em; }
  section.lead h2, section.lead h3, section.lead p, section.lead strong { color: #e0f2fe; }
  section.divider { background: #0f172a; color: #fff; justify-content: center; }
  section.divider h1 { color: #fff; border-color: var(--accent); }
  section.divider p { color: #cbd5e1; }
---

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _header: '' -->

# Reinforcement Learning
## Dari MDP sampai Policy Gradient dan Model-based RL

**Sains Data ITERA**

---

# Capaian Pembelajaran & Agenda

> Mahasiswa mampu menjelaskan kerangka reinforcement learning, memodelkan masalah sebagai MDP, serta menghitung dan membandingkan metode DP, Monte Carlo, TD, Q-learning, policy gradient, dan model-based RL.

| Bagian | Isi |
|---|---|
| 1 | Konsep dasar RL: agen, lingkungan, reward, kebijakan |
| 2 | Markov Decision Process (MDP), fungsi nilai, persamaan Bellman (intuisi, turunan, contoh) |
| 3 | Dynamic programming: policy evaluation, policy iteration, value iteration |
| 4 | Metode Monte Carlo |
| 5 | Temporal-Difference learning: TD(0), SARSA, Q-learning |
| 6 | Ikhtisar algoritma RL: model-free, Q-learning tabular |
| 7 | Q-learning dengan aproksimasi fungsi: regresi, generalisasi, DQN |
| 8 | Policy gradient: REINFORCE, baseline, actor-critic |
| 9 | Model-based RL: estimasi model, Dyna-Q; latihan dan ringkasan |

---

<!-- _class: divider -->

# Bagian 1 — Konsep Dasar RL

Belajar dari interaksi dan reward

---

# Apa Itu Reinforcement Learning?

- RL adalah cabang ML di mana **agen** belajar mengambil keputusan dengan **berinteraksi** dengan **lingkungan** (MIT 6.390, Bab 12).
- Tiga ciri pembeda dibanding supervised learning:
  1. Umpan balik berupa **reward**, bukan label jawaban benar.
  2. **Aksi agen memengaruhi data** yang diterimanya berikutnya.
  3. Agen memperbarui strateginya secara **bertahap** dari pengalaman.
- Tujuan: menemukan **kebijakan** (policy) $\pi$, pemetaan state ke aksi, yang memaksimalkan **reward kumulatif** (reward dari awal sampai goal didapatkan - episode).

| Paradigma | Data | Sinyal belajar |
|---|---|---|
| Supervised | pasangan $(x, y)$ tetap | label benar |
| Unsupervised | $x$ saja | struktur data |
| Reinforcement | dihasilkan oleh aksi agen sendiri | reward |

---

# Siklus Agen–Lingkungan

![w:900](images/rl_loop.png)

- Pada langkah $t$: agen mengamati state $s_t$, memilih aksi $a_t$, menerima reward $r_t$ dan state baru $s_{t+1}$.
- Data pengalaman berbentuk **tuple** $(s, a, r, s')$.

---

# Contoh dan Istilah Kunci

<div class="cols">
<div>

### Contoh masalah RL
- Robot mencari jalan di labirin
- Agen bermain gim (catur, Go, video game)
- Pengaturan lampu lalu lintas
- Rekomendasi konten bertahap
- Kendali mobil otonom

</div>
<div>

### Istilah
- **State** $s$: kondisi lingkungan
- **Aksi** $a$: pilihan agen
- **Reward** $r$: sinyal skalar baik/buruk
- **Kebijakan** $\pi(s)$ atau $\pi(a \mid s)$
- **Fungsi nilai** $V(s)$, $Q(s,a)$: reward jangka panjang harapan
- **Model**: $T$ (transisi) dan $R$ (reward)

</div>
</div>

> **Kredit tertunda (credit assignment):** aksi yang baik baru terlihat hasilnya beberapa langkah kemudian. **Eksplorasi vs eksploitasi:** mencoba aksi baru atau memakai aksi terbaik yang diketahui.

---

<!-- _class: divider -->

# Bagian 2 — Markov Decision Process

Model matematis untuk pengambilan keputusan berurutan

---

# Definisi MDP

MDP adalah tuple $\langle \mathcal S, \mathcal A, T, R, \gamma \rangle$ (MIT 6.390, Bab 11):

| Komponen | Arti |
|---|---|
| $\mathcal S$ | himpunan state (di kelas ini berhingga) |
| $\mathcal A$ | himpunan aksi (berhingga) |
| $T(s,a,s') = \Pr(S_{t+1} = s' \mid S_t = s, A_t = a)$ | model transisi, $\sum_{s'} T(s,a,s') = 1$ |
| $R(s,a)$ | reward langsung saat mengambil aksi $a$ di state $s$ |
| $\gamma \in [0, 1)$ | faktor diskon |

**Sifat Markov:** masa depan hanya bergantung pada state dan aksi saat ini.

$$\Pr(S_{t+1} \mid S_t, A_t, S_{t-1}, A_{t-1}, \dots, S_0, A_0) = \Pr(S_{t+1} \mid S_t, A_t)$$

---

# Contoh MDP: Mesin Cuci-Cat-Keluarkan

![w:1000](images/rl_machine_mdp.png)

Contoh dari MIT 6.390 (Bab 11). Halaman sumber tidak memberi nilai $\gamma$; di slide ini kita pakai $\gamma = 0{,}9$. State "keluar" bersifat terminal (menyerap, reward 0).

---

# Return dan Diskon

**Return** dari waktu $t$ (Sutton & Barto, Bab 3):

$$G_t = r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + \dots = \sum_{k=0}^{\infty} \gamma^k r_{t+k} = r_t + \gamma G_{t+1}$$

- $\gamma$ kecil: agen **rabun jauh**, mementingkan reward segera. $\gamma$ mendekati 1: agen **berpandangan jauh**.
- Dengan reward terbatas $\lvert r \rvert \le r_{\max}$ dan $\gamma < 1$: $\lvert G_t \rvert \le \dfrac{r_{\max}}{1 - \gamma}$, jadi return selalu berhingga.
- Interpretasi lain: setiap langkah agen "berhenti" dengan peluang $1 - \gamma$, sehingga umur harapan $1/(1-\gamma)$ langkah ($\gamma = 0{,}9$ memberi 10 langkah).

**Contoh:** reward $2, 0, -1, 3$ dengan $\gamma = 0{,}5$:
$G_0 = 2 + 0{,}5 \cdot 0 + 0{,}25 \cdot (-1) + 0{,}125 \cdot 3 = 2{,}125$.

---

# Value Function

**Fungsi nilai state** di bawah kebijakan $\pi$:

$$V^\pi(s) = \mathbb E\left[\sum_{t=0}^{\infty} \gamma^t r_t \,\middle|\, \pi, S_0 = s\right]$$

**Fungsi nilai aksi** (Q-function): mulai di $s$, ambil aksi $a$, lalu ikuti $\pi$:

$$Q^\pi(s,a) = R(s,a) + \gamma \sum_{s'} T(s,a,s')\, V^\pi(s')$$

**Horizon berhingga** (MIT 6.390): indeks $h$ = sisa langkah.

$$V_0^\pi(s) = 0, \qquad V_h^\pi(s) = R(s, \pi_h(s)) + \gamma \sum_{s'} T(s, \pi_h(s), s')\, V_{h-1}^\pi(s')$$

Kebijakan $\pi$ lebih baik dari $\bar\pi$ bila $V^\pi(s) \ge V^{\bar\pi}(s)$ untuk semua $s$, dan lebih besar untuk paling sedikit satu $s$.

---

# Persamaan Bellman: Intuisi

> **Analogi papan petunjuk jalan.** Anda di kota A dan ingin tahu "seberapa bagus" posisi Anda. Tidak perlu menelusuri seluruh rute ke tujuan: cukup tahu **biaya ke kota berikutnya** dan **nilai kota berikutnya**. Nilai kota berikutnya sendiri dihitung dengan cara yang sama.

$$\underbrace{V(s)}_{\text{nilai di sini}} = \underbrace{R(s,a)}_{\text{reward langkah ini}} + \gamma \cdot \underbrace{V(s')}_{\text{nilai tempat berikutnya}}$$

**Contoh rantai deterministik** ($\gamma = 0{,}9$): $A \xrightarrow{r = -1} B \xrightarrow{r = +10} C$ (terminal, $V(C) = 0$).

| Langkah | Perhitungan dari belakang | Nilai |
|---|---|---|
| 1 | $V(C)$ terminal | 0 |
| 2 | $V(B) = 10 + 0{,}9 \cdot V(C)$ | 10 |
| 3 | $V(A) = -1 + 0{,}9 \cdot V(B)$ | 8 |

Cek dengan definisi return: $G_A = -1 + 0{,}9 \cdot 10 = 8$. Sama, karena persamaan Bellman hanya **menulis ulang** definisi return secara rekursif.

---

# Menurunkan Persamaan Bellman

Mulai dari sifat rekursif return: $G_t = r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + \dots = r_t + \gamma\, G_{t+1}$.

Ambil ekspektasi dengan syarat $S_t = s$ dan agen mengikuti $\pi$:

$$\begin{aligned}
V^\pi(s) &= \mathbb E_\pi[G_t \mid S_t = s] = \mathbb E_\pi[r_t \mid S_t = s] + \gamma\, \mathbb E_\pi[G_{t+1} \mid S_t = s] \\
&= \sum_a \pi(a \mid s) \Big[ R(s,a) + \gamma \sum_{s'} T(s,a,s')\, \underbrace{\mathbb E_\pi[G_{t+1} \mid S_{t+1} = s']}_{V^\pi(s')} \Big]
\end{aligned}$$

Langkah kedua memakai **sifat Markov**: setelah tiba di $s'$, masa depan tidak bergantung pada bagaimana kita sampai di sana.

| Bentuk | Persamaan Bellman ekspektasi |
|---|---|
| kebijakan stokastik | $V^\pi(s) = \sum_a \pi(a \mid s)\big[R(s,a) + \gamma \sum_{s'} T(s,a,s') V^\pi(s')\big]$ |
| kebijakan deterministik | $V^\pi(s) = R(s,\pi(s)) + \gamma \sum_{s'} T(s,\pi(s),s') V^\pi(s')$ (MIT 6.390, pers. 11.8) |
| hubungan $V$ dan $Q$ | $V^\pi(s) = \sum_a \pi(a \mid s)\, Q^\pi(s,a)$, $\;Q^\pi(s,a) = R(s,a) + \gamma \sum_{s'} T(s,a,s') V^\pi(s')$ |

---

# Diagram Backup: Membaca Persamaan Bellman

<div class="cols">
<div>

```text
              (s)                <- state sekarang, V(s)
            /  |  \
    pi(a|s)/   |   \             <- kebijakan memilih aksi
          a1   a2   a3           <- Q(s,a) untuk tiap aksi
         / \        |
 T(s,a,s')  \       |            <- lingkungan memilih s'
       /     \      |
   r + g V(s1') ... r + g V(s3') <- reward + nilai berikutnya
```

Nilai dihitung **dari bawah ke atas** (*backup*): rata-rata atas $s'$ (bobot $T$), lalu rata-rata atas $a$ (bobot $\pi$).

</div>
<div>

**Dua sumber ketidakpastian:**
1. **Agen**: aksi mana yang dipilih, $\pi(a \mid s)$.
2. **Lingkungan**: ke mana aksi membawa, $T(s,a,s')$.

**Persamaan ekspektasi** merata-ratakan keduanya.

**Persamaan optimal** mengganti rata-rata atas aksi dengan **maksimum**:
$$V^*(s) = \max_a \Big[R(s,a) + \gamma \sum_{s'} T(s,a,s') V^*(s')\Big]$$

</div>
</div>

---

# Contoh: Memeriksa Persamaan Bellman di Gridworld

Gridworld 4×4 (dibahas di Bagian 3), kebijakan acak $\pi(a \mid s) = \tfrac14$, reward $-1$ per langkah, $\gamma = 1$. Nilai hasil konvergensi di sekitar sel (0,1):

<div class="cols">
<div>

| | kol 0 | kol 1 | kol 2 |
|---|---|---|---|
| baris 0 | **0** (terminal) | $-14$ | $-20$ |
| baris 1 | $-14$ | $-18$ | $-20$ |

</div>
<div>

| Aksi | $s'$ | $-1 + V(s')$ |
|---|---|---|
| atas | dinding, tetap (0,1) | $-1 - 14 = -15$ |
| bawah | (1,1) | $-1 - 18 = -19$ |
| kiri | terminal | $-1 + 0 = -1$ |
| kanan | (0,2) | $-1 - 20 = -21$ |

</div>
</div>

$$V^\pi(0,1) = \tfrac14\big(-15 - 19 - 1 - 21\big) = \tfrac{-56}{4} = -14 \quad\checkmark$$

> Fungsi nilai yang benar **konsisten dengan dirinya sendiri**: setiap state memenuhi persamaan Bellman terhadap tetangganya. Nilai $-14$ berarti rata-rata 14 langkah acak sampai terminal.

---

# Contoh: Menyelesaikan Bellman sebagai Sistem Linear

MDP mesin, $\gamma = 0{,}9$, kebijakan $\pi$: kotor **cuci**, bersih **cat**, dicat **keluarkan**. Tulis $V_k, V_b, V_d$.

| State | Persamaan Bellman |
|---|---|
| dicat | $V_d = 10 + 0{,}9 \cdot 0 = 10$ (keluarkan, lalu terminal) |
| bersih | $V_b = -3 + 0{,}9\,(0{,}8 \cdot 10 + 0{,}1 V_b + 0{,}1 V_k)$ |
| kotor | $V_k = -3 + 0{,}9\,(0{,}9 V_b + 0{,}1 V_k)$ |

Rapikan menjadi dua persamaan linear:

$$\begin{aligned}
0{,}91\, V_k - 0{,}81\, V_b &= -3 \\
-0{,}09\, V_k + 0{,}91\, V_b &= 4{,}2
\end{aligned}
\quad\Longrightarrow\quad V_k = 0{,}8898, \quad V_b = 4{,}7034$$

Secara umum: $\mathbf v^\pi = \mathbf r^\pi + \gamma \mathbf T^\pi \mathbf v^\pi \Rightarrow \mathbf v^\pi = (\mathbf I - \gamma \mathbf T^\pi)^{-1}\mathbf r^\pi$. Kompleksitas $O(n^3)$ untuk $n$ state, sehingga untuk $n$ besar dipakai iterasi (Bagian 3). Pembanding: kebijakan "selalu keluarkan" memberi $V = (0;\ 0;\ 10)$.

---

# Persamaan Bellman Optimal

Kebijakan optimal $\pi^*$ selalu ada (bisa lebih dari satu) dan bersifat **stasioner** pada horizon tak hingga, dengan $V^{\pi}(s) \le V^{\pi^*}(s)$ untuk semua $s, \pi$.

$$Q^*(s,a) = R(s,a) + \gamma \sum_{s'} T(s,a,s') \max_{a'} Q^*(s',a')$$

$$V^*(s) = \max_a Q^*(s,a), \qquad \pi^*(s) = \arg\max_a Q^*(s,a)$$

- Intuisi: "nilai terbaik di sini = pilih aksi yang memberi reward sekarang plus nilai **terbaik** di tempat berikutnya". Ini prinsip optimalitas Bellman: sisa rencana yang optimal juga optimal.
- Persamaan **tak linear** karena ada $\max$, tetapi solusinya **tunggal** (MIT 6.390).
- Fungsi nilai optimal tunggal, sedangkan kebijakan optimalnya **tidak harus** tunggal.
- Pada horizon berhingga, aksi terbaik bergantung pada **sisa langkah**: dengan 1 langkah tersisa ambil reward 5 terdekat, dengan 2 langkah tersisa kejar reward 100 yang lebih jauh.

---

# Contoh: Memeriksa Optimalitas di MDP Mesin

Apakah $V = (0{,}8898;\ 4{,}7034;\ 10)$ dari slide sebelumnya optimal? Hitung $Q(s,a) = R(s,a) + 0{,}9 \sum_{s'} T(s,a,s') V(s')$ untuk **semua** aksi:

| State | cuci | cat | keluarkan | $\max_a Q$ | sama dengan $V$? |
|---|---|---|---|---|---|
| kotor | **0,8898** | $-2{,}1992$ | 0 | 0,8898 | ya |
| bersih | 0,8898 | **4,7034** | 0 | 4,7034 | ya |
| dicat | 0,8898 | 6 | **10** | 10 | ya |

Contoh rinci, bersih–cuci: $-3 + 0{,}9\,(0{,}9 \cdot 4{,}7034 + 0{,}1 \cdot 0{,}8898) = 0{,}8898$.
Kotor–cat: $-3 + 0{,}9 \cdot 0{,}8898 = -2{,}1992$ (cat pada benda kotor tidak mengubah state).

> Karena $\max_a Q(s,a) = V(s)$ di setiap state, $V$ memenuhi persamaan Bellman optimal, sehingga $V = V^*$ dan kebijakan tadi **optimal**. Inilah cara memverifikasi kebijakan tanpa mencoba semua $3^3 = 27$ kebijakan deterministik.

---

# Mengapa Persamaan Bellman Penting?

| Persamaan | Bentuk | Dipakai oleh |
|---|---|---|
| Ekspektasi $V^\pi$ | linear | policy evaluation, TD(0), MC (target berbeda) |
| Ekspektasi $Q^\pi$ | linear | SARSA, Expected SARSA |
| Optimal $V^*$ | tak linear ($\max$) | value iteration |
| Optimal $Q^*$ | tak linear ($\max$) | Q-learning, DQN |

- **Hampir semua algoritma RL adalah cara berbeda untuk menyelesaikan persamaan Bellman**: dengan model (DP), dengan sampel (MC, TD), atau dengan aproksimasi fungsi (DQN).
- Operator Bellman adalah **kontraksi** untuk $\gamma < 1$: setiap penerapan memperkecil jarak maksimum ke solusi paling sedikit dengan faktor $\gamma$. Contoh: dengan $\gamma = 0{,}9$, galat awal 10 menjadi paling banyak $10 \cdot 0{,}9^{20} \approx 1{,}22$ setelah 20 iterasi. Karena itu iterasi selalu konvergen ke solusi tunggal (Sutton & Barto, Bab 4).

---

<!-- _class: divider -->

# Bagian 3 — Dynamic Programming

Merencanakan ketika model $T$ dan $R$ diketahui

---

# Policy Evaluation Iteratif

Selesaikan persamaan Bellman dengan **sapuan berulang** (Sutton & Barto, Bab 4):

$$V_{k+1}(s) = \sum_a \pi(a \mid s) \left[R(s,a) + \gamma \sum_{s'} T(s,a,s')\, V_k(s')\right]$$

**Gridworld 4×4** (Sutton & Barto, Contoh 4.1): sel pojok kiri atas dan kanan bawah terminal, setiap langkah reward $-1$, kebijakan acak ($\frac14$ per arah), $\gamma = 1$.

![w:1050](images/rl_grid_eval.png)

---

# Hitung Manual: $V_2$ untuk Sel (0,1)

Dari $V_1$: sel terminal 0, sel lain $-1$. Sel (0,1) berada di baris atas, di kanan terminal.

| Aksi | Sel tujuan | $-1 + V_1(s')$ |
|---|---|---|
| atas | menabrak dinding, tetap (0,1) | $-1 + (-1) = -2$ |
| bawah | (1,1) | $-1 + (-1) = -2$ |
| kiri | terminal (0,0) | $-1 + 0 = -1$ |
| kanan | (0,2) | $-1 + (-1) = -2$ |

$$V_2(0,1) = \tfrac14(-2 - 2 - 1 - 2) = -1{,}75$$

Setelah konvergen: $V_\pi(0,1) = -14$, yaitu rata-rata **14 langkah** sampai terminal bila berjalan acak.

---

# Policy Improvement dan Policy Iteration

<div class="cols">
<div>

**Teorema policy improvement:** jika $Q^\pi(s, \pi'(s)) \ge V^\pi(s)$ untuk semua $s$, maka $\pi'$ minimal sebaik $\pi$.

Kebijakan **greedy** terhadap $V^\pi$:
$$\pi'(s) = \arg\max_a \left[R(s,a) + \gamma \sum_{s'} T(s,a,s') V^\pi(s')\right]$$

**Policy iteration:** evaluasi, lalu perbaiki, ulangi sampai kebijakan tidak berubah.

$$\pi_0 \xrightarrow{E} V^{\pi_0} \xrightarrow{I} \pi_1 \xrightarrow{E} V^{\pi_1} \xrightarrow{I} \cdots \to \pi^*$$

</div>
<div>

![w:380](images/rl_grid_greedy.png)

Satu kali greedy terhadap $V$ kebijakan acak di gridworld sudah memberi kebijakan **optimal**. Pada MDP mesin, policy iteration dari "selalu cuci" berhenti setelah 4 putaran.

</div>
</div>

---

# Value Iteration

Gabungkan evaluasi dan perbaikan dalam **satu backup Bellman optimal** (MIT 6.390, algoritma Infinite-Horizon-Value-Iteration):

```text
input: S, A, T, R, gamma, eps
Q_old(s,a) <- 0 untuk semua s, a
loop:
    untuk setiap (s,a):
        Q_new(s,a) <- R(s,a) + gamma * sum_s' T(s,a,s') * max_a' Q_old(s',a')
    jika max_{s,a} |Q_old(s,a) - Q_new(s,a)| < eps: kembalikan Q_new
    Q_old <- Q_new
```

**Jaminan teori (MIT 6.390):**
- $\lVert Q_{\text{new}} - Q^* \rVert_\infty$ turun monoton setiap iterasi.
- Saat berhenti: $\lVert V^{\pi_{Q_{\text{new}}}} - V^{*} \rVert_\infty \le \dfrac{2\gamma\epsilon}{(1-\gamma)^2}$. Contoh $\gamma = 0{,}9$, $\epsilon = 0{,}01$: batas $= 1{,}8$.
- Pembaruan asinkron tetap konvergen asalkan setiap $(s,a)$ diperbarui tak hingga kali.

---

<!-- _class: small -->

# Value Iteration pada MDP Mesin ($\gamma = 0{,}9$)

| $Q_k(s,a)$ | $k=1$: cuci | cat | keluarkan | $k=2$: cuci | cat | keluarkan |
|---|---|---|---|---|---|---|
| kotor | $-3$ | $-3$ | 0 | $-3$ | $-3$ | 0 |
| bersih | $-3$ | $-3$ | 0 | $-3$ | **4,2** | 0 |
| dicat | $-3$ | $-3$ | **10** | $-3$ | 6 | **10** |

- $Q_2(\text{bersih}, \text{cat}) = -3 + 0{,}9\,(0{,}8 \cdot 10 + 0{,}1 \cdot 0 + 0{,}1 \cdot 0) = 4{,}2$
- $Q_3(\text{kotor}, \text{cuci}) = -3 + 0{,}9\,(0{,}9 \cdot 4{,}2 + 0{,}1 \cdot 0) = 0{,}402$

---

# Konvergensi Value Iteration pada MDP Mesin

![w:900](images/rl_vi_machine.png)

Konvergen ($\epsilon = 10^{-6}$) setelah 18 iterasi. $\pi^*$: kotor **cuci**, bersih **cat**, dicat **keluarkan**.

---

<!-- _class: divider -->

# Bagian 4 — Metode Monte Carlo

Belajar dari episode lengkap tanpa model

---

# Ide Monte Carlo (MC)

- Bila $T$ dan $R$ **tidak diketahui**, nilai diperkirakan dari **rata-rata return** yang benar-benar teramati (Sutton & Barto, Bab 5).
- Hanya untuk tugas **episodik** (episode selalu berakhir).
- **First-visit MC:** hanya kunjungan pertama ke $s$ per episode yang dihitung. **Every-visit MC:** semua kunjungan dihitung.
- **Tidak bootstrap:** estimasi tiap state tidak memakai estimasi state lain.

**Rata-rata inkremental** (tanpa menyimpan semua return):

$$V(s) \leftarrow V(s) + \frac{1}{N(s)}\big(G - V(s)\big) \quad\text{atau}\quad V(s) \leftarrow V(s) + \alpha\big(G - V(s)\big)$$

Bentuk umum yang akan sering muncul:

$$\text{estimasi baru} = \text{estimasi lama} + \text{langkah} \times (\text{target} - \text{estimasi lama})$$

---

# Contoh MC: Satu Episode

Episode ($\gamma = 1$): $A \xrightarrow{r=1} B \xrightarrow{r=0} A \xrightarrow{r=2}$ terminal.

Hitung return dari belakang, $G_t = r_t + G_{t+1}$:

| $t$ | $S_t$ | $r_t$ | $G_t$ |
|---|---|---|---|
| 2 | $A$ | 2 | 2 |
| 1 | $B$ | 0 | $0 + 2 = 2$ |
| 0 | $A$ | 1 | $1 + 2 = 3$ |

| Metode | $V(A)$ | $V(B)$ |
|---|---|---|
| First-visit MC | 3 | 2 |
| Every-visit MC | $(3 + 2)/2 = 2{,}5$ | 2 |

---

# MC untuk Kontrol

- Untuk memilih aksi tanpa model, estimasi **$Q(s,a)$**, bukan $V(s)$.
- Ikuti pola **generalized policy iteration (GPI)**: evaluasi $Q$ dari episode, lalu buat kebijakan greedy terhadap $Q$.
- Masalah: banyak pasangan $(s,a)$ tidak pernah dikunjungi. Solusinya:
  - **Exploring starts:** setiap episode dimulai dari $(s,a)$ acak.
  - **On-policy, kebijakan lunak:** $\pi(a \mid s) > 0$ untuk semua $a$, misalnya $\varepsilon$-greedy.
  - **Off-policy:** data dari kebijakan perilaku $\mu$, tetapi belajar kebijakan target $\pi$. Syarat cakupan: $\pi(a \mid s) > 0 \Rightarrow \mu(a \mid s) > 0$.

**Importance sampling** (off-policy): koreksi return dengan rasio

$$\rho_{t:T-1} = \prod_{k=t}^{T-1} \frac{\pi(A_k \mid S_k)}{\mu(A_k \mid S_k)}$$

*Ordinary IS* tak bias tetapi variansnya bisa tak terbatas; *weighted IS* bias tetapi variansnya jauh lebih kecil.

---

<!-- _class: divider -->

# Bagian 5 — Temporal-Difference Learning

Menggabungkan sampling (MC) dan bootstrap (DP)

---

# TD(0)

Perbarui setelah **satu langkah**, memakai estimasi state berikutnya sebagai pengganti sisa return (Sutton & Barto, Bab 6):

$$V(S_t) \leftarrow V(S_t) + \alpha \big[\underbrace{r_t + \gamma V(S_{t+1})}_{\text{TD target}} - V(S_t)\big]$$

$$\delta_t = r_t + \gamma V(S_{t+1}) - V(S_t) \quad (\text{TD error})$$

| | DP | Monte Carlo | TD |
|---|---|---|---|
| Butuh model | ya | tidak | tidak |
| Bootstrap | ya | tidak | ya |
| Sampling | tidak | ya | ya |
| Kapan update | sapuan penuh | akhir episode | setiap langkah |
| Target | $\mathbb E[r + \gamma V(s')]$ | $G_t$ | $r_t + \gamma V(S_{t+1})$ |

---

# Contoh TD(0) vs MC pada Episode yang Sama

Episode $A \xrightarrow{1} B \xrightarrow{0} A \xrightarrow{2} T$, $\gamma = 1$, $\alpha = 0{,}5$, awal $V = 0$, $V(T) = 0$.

| $t$ | update | target | $\delta$ | nilai baru |
|---|---|---|---|---|
| 0 | $V(A)$ | $1 + V(B) = 1$ | 1 | $V(A) = 0{,}5$ |
| 1 | $V(B)$ | $0 + V(A) = 0{,}5$ | 0,5 | $V(B) = 0{,}25$ |
| 2 | $V(A)$ | $2 + V(T) = 2$ | 1,5 | $V(A) = 1{,}25$ |

**MC dengan $\alpha$ konstan 0,5** (setelah episode selesai): target $G_0 = 3$, $G_1 = 2$, $G_2 = 2$.
$V(A)$: $0 \to 1{,}5 \to 1{,}75$; $V(B)$: $0 \to 1$.

> TD sudah belajar **di tengah episode**; MC harus menunggu episode selesai.

---

# Batch MC vs Batch TD (Sutton & Barto, Contoh 6.4)

Delapan episode: $A,0,B,0$ (sekali); $B,1$ (enam kali); $B,0$ (sekali). $\gamma = 1$.

| | $V(B)$ | $V(A)$ | Alasan |
|---|---|---|---|
| Batch MC | 0,75 | **0** | satu-satunya return dari $A$ bernilai 0 |
| Batch TD(0) | 0,75 | **0,75** | $A$ selalu pindah ke $B$ dengan reward 0 |

- Batch MC memberi solusi **kuadrat terkecil** pada data latih.
- Batch TD memberi solusi **certainty equivalence**: nilai pada model Markov kemungkinan maksimum yang dibangun dari data.
- TD memanfaatkan struktur Markov, sehingga sering lebih efisien data.

---

# Kontrol TD: SARSA, Q-learning, Expected SARSA

<div class="cols">
<div>

**SARSA** (on-policy), memakai tuple $(s, a, r, s', a')$:
$$Q(s,a) \leftarrow Q(s,a) + \alpha[r + \gamma Q(s',a') - Q(s,a)]$$

**Q-learning** (off-policy):
$$Q(s,a) \leftarrow Q(s,a) + \alpha[r + \gamma \max_{a'} Q(s',a') - Q(s,a)]$$

**Expected SARSA:**
$$\text{target} = r + \gamma \textstyle\sum_{a'} \pi(a' \mid s') Q(s',a')$$

</div>
<div>

**Contoh:** $Q(s,a) = 3$, $r = -1$, $\gamma = 0{,}9$, $\alpha = 0{,}5$. $Q(s', \cdot)$: atas 2, kanan 5, bawah $-1$. Aksi berikutnya yang terpilih ($\varepsilon$-greedy, $\varepsilon = 0{,}1$): **atas**.

| Metode | Target | $Q$ baru |
|---|---|---|
| Q-learning | $-1 + 0{,}9 \cdot 5 = 3{,}5$ | 3,25 |
| SARSA | $-1 + 0{,}9 \cdot 2 = 0{,}8$ | 1,9 |
| Exp. SARSA | 3,23 | 3,115 |

Expected SARSA: $\pi(\text{kanan}) = 0{,}9 + 0{,}1/3$, lainnya $0{,}1/3$; $\mathbb E = 4{,}7$.

</div>
</div>

---

# Cliff Walking: SARSA vs Q-learning

![w:1080](images/rl_cliff.png)

Grid 4×12, reward $-1$ per langkah, jatuh ke jurang $-100$ dan kembali ke S. $\alpha = 0{,}5$, $\varepsilon = 0{,}1$, 50 run × 500 episode (Sutton & Barto, Contoh 6.6).

- **Q-learning** belajar jalur **optimal** di tepi jurang (13 langkah), tetapi selama belajar sering jatuh karena eksplorasi: rata-rata reward 100 episode terakhir $-49{,}76$.
- **SARSA** memperhitungkan eksplorasinya sendiri, memilih jalur **aman** (17 langkah): rata-rata $-26{,}62$.

---

# Maximization Bias dan Double Q-learning

- Memakai sampel yang sama untuk **memilih** aksi maksimum dan **menilai** aksi itu membuat estimasi **bias ke atas**: $\mathbb E[\max_a \hat Q(a)] \ge \max_a \mathbb E[\hat Q(a)]$.
- **Double Q-learning:** simpan dua tabel $Q_1, Q_2$. Dengan peluang 0,5 perbarui $Q_1$:

$$A^* = \arg\max_a Q_1(s', a), \qquad Q_1(s,a) \leftarrow Q_1(s,a) + \alpha\big[r + \gamma Q_2(s', A^*) - Q_1(s,a)\big]$$

  dan sebaliknya untuk $Q_2$. Pemilihan dan penilaian memakai estimasi yang berbeda, sehingga biasnya hilang dalam ekspektasi.
- Ide yang sama dipakai pada **Double DQN** (van Hasselt dkk., 2016).

---

<!-- _class: divider -->

# Bagian 6 — Ikhtisar Algoritma RL

Model-free, value-based, policy-based, Q-learning tabular

---

# Peta Algoritma RL

<div class="cols">
<div>

**Model-based:** mempelajari $T$ dan $R$ secara eksplisit, lalu merencanakan.

**Model-free:** tidak mempelajari model.
- **Value-based:** pelajari $V$ atau $Q$, kebijakan diturunkan dari $\arg\max$ (Q-learning, SARSA, DQN).
- **Policy-based:** pelajari $\pi_\theta$ langsung (REINFORCE).
- **Actor-critic:** gabungan keduanya.

Pembagian ini **perkiraan**; riset modern sering menggabungkan nilai, kebijakan, dan model (MIT 6.390, 12.1).

</div>
<div>

| Metode | Model | Belajar |
|---|---|---|
| Value iteration | diketahui | $Q^*$ (perencanaan) |
| Monte Carlo | tidak | $V$/$Q$ dari $G_t$ |
| SARSA | tidak | $Q^\pi$, on-policy |
| Q-learning | tidak | $Q^*$, off-policy |
| DQN | tidak | $Q_\theta$ jaringan saraf |
| REINFORCE | tidak | $\pi_\theta$ |
| Actor-critic | tidak | $\pi_\theta$ dan $V_w$ |
| Dyna-Q | dipelajari | $Q$ + model |

</div>
</div>

---

# Q-learning: Value Iteration Tanpa Model

Value iteration butuh $T$ dan $R$:
$$Q(s,a) = R(s,a) + \gamma \textstyle\sum_{s'} T(s,a,s') \max_{a'} Q(s',a')$$

Q-learning mengganti ekspektasi dengan **sampel** $(s,a,r,s')$ (MIT 6.390, pers. 12.1 dan 12.2):

$$Q(s,a) \leftarrow (1-\alpha)\, Q(s,a) + \alpha\big(r + \gamma \max_{a'} Q(s',a')\big)$$
$$\Longleftrightarrow\; Q(s,a) \leftarrow Q(s,a) + \alpha\big((r + \gamma \max_{a'} Q(s',a')) - Q(s,a)\big)$$

- Tafsiran 1: **rata-rata berjalan** antara estimasi lama dan target satu langkah.
- Tafsiran 2: **koreksi** sebesar $\alpha$ kali TD error.
- **Konvergen** ke $Q^*$ bila ruang $(s,a)$ berhingga, setiap pasangan dikunjungi tak hingga kali, dan $\alpha$ menurun dengan tepat, misalnya $\sum_t \alpha_t = \infty$, $\sum_t \alpha_t^2 < \infty$ (Watkins & Dayan, 1992).

---

# Algoritma Q-learning Tabular dan $\varepsilon$-greedy

<div class="cols">
<div>

```text
Q-LEARNING(S, A, gamma, alpha, s0, max_iter)
  Q(s,a) <- 0 untuk semua s, a
  s <- s0
  ulangi max_iter kali:
      a <- pilih_aksi(s, Q)   # eps-greedy
      (r, s') <- jalankan(a)
      Q(s,a) <- (1-alpha) Q(s,a)
                + alpha (r + gamma max_a' Q(s',a'))
      s <- s'
  kembalikan Q
```

Tabel $Q$ dipertahankan **antar-episode**.

</div>
<div>

**$\varepsilon$-greedy:**
- peluang $1 - \varepsilon$: $\arg\max_a Q(s,a)$
- peluang $\varepsilon$: aksi acak seragam

Contoh $\lvert \mathcal A \rvert = 4$, $\varepsilon = 0{,}1$:
- aksi greedy: $0{,}9 + 0{,}1/4 = 0{,}925$
- tiap aksi lain: $0{,}025$

Eksplorasi murni acak biasanya buruk, karena membuang waktu pada state yang jarang dikunjungi kebijakan yang baik.

</div>
</div>

---

# Contoh MIT: Robot di Lorong

Robot di posisi 0. Kiri: reward +1 lalu kembali ke awal. Kanan: lorong 10 sel, di ujung reward +1000. $\alpha = 1$, $\gamma = 0{,}9$, robot selalu ke kanan:
$Q(i, \text{kanan}) = R(i, \text{kanan}) + 0{,}9 \max_a Q(i+1, a)$.

![w:700](images/rl_hallway.png)

Nilai merambat **satu sel per perjalanan**. Setelah 10 perjalanan $Q(i,\text{kanan}) = 1000 \cdot 0{,}9^{\,9-i}$. Catatan: halaman MIT menulis 420,5 untuk posisi 1, padahal $1000 \cdot 0{,}9^8 = 430{,}5$.

---

<!-- _class: divider -->

# Bagian 7 — Q-learning dengan Aproksimasi Fungsi

Dari tabel ke fungsi: belajar pada ruang state yang sangat besar

---

# Mengapa Tabel Tidak Cukup?

| Masalah | Ukuran ruang state | Tabel $Q$ |
|---|---|---|
| Gridworld 4×4, 4 aksi | 16 | 64 sel, mudah |
| Backgammon | sekitar $10^{20}$ (Sutton & Barto, 16.1) | mustahil disimpan |
| Atari: 4 frame 84×84, 256 tingkat abu-abu | $256^{84 \cdot 84 \cdot 4} \approx 10^{67.970}$ | mustahil |
| CartPole: posisi, kecepatan, sudut, kecepatan sudut | kontinu (tak hingga) | mustahil tanpa diskretisasi |

Dua masalah tabel:
1. **Memori**: tidak muat.
2. **Generalisasi**: tabel tidak belajar apa pun tentang state yang belum pernah dikunjungi. Pada ruang besar, hampir setiap state yang ditemui adalah state **baru**.

> **Intuisi:** tabel = **menghafal** harga setiap rumah yang pernah dilihat. Aproksimasi fungsi = **memahami pola** (luas, lokasi, jumlah kamar), sehingga bisa menaksir harga rumah yang belum pernah dilihat.

---

# Ide: Ganti Tabel dengan Fungsi Berparameter

$$Q(s,a) \;\approx\; Q_\theta(s,a), \qquad \theta \in \mathbb R^d,\quad d \ll \lvert \mathcal S \rvert \cdot \lvert \mathcal A \rvert$$

| Representasi | Bentuk $Q_\theta(s,a)$ | Catatan |
|---|---|---|
| Tabel (one-hot) | $\mathbf w^\top \boldsymbol\phi(s,a)$ dengan $\boldsymbol\phi$ one-hot | tabel adalah **kasus khusus** model linear |
| Linear + fitur buatan | $\mathbf w^\top \boldsymbol\phi(s,a)$: polinomial, RBF, tile coding | murah, teori lebih jelas |
| Jaringan saraf | $\text{NN}_\theta(s)[a]$ | fitur dipelajari sendiri (DQN) |

**Mengapa tabel adalah kasus khusus?** Bila $\boldsymbol\phi(s,a)$ bernilai 1 hanya pada posisi $(s,a)$, maka $\mathbf w^\top \boldsymbol\phi(s,a) = w_{s,a}$, dan gradiennya hanya mengubah satu bobot itu. Update semi-gradient di slide berikut lalu persis sama dengan Q-learning tabular.

**Tiga arsitektur jaringan** (MIT 6.390, 12.2):
1. satu jaringan per aksi, input $s$;
2. satu jaringan, input $s$, output vektor $\big(Q(s,a_1), \dots, Q(s,a_k)\big)$, paling umum (DQN);
3. input $(s,a)$ digabung, cocok untuk aksi kontinu, tetapi $\arg\max_a$ menjadi masalah optimasi tersendiri.

---

# Q-learning sebagai Regresi

Pada Q-learning tabular kita mendorong $Q(s,a)$ ke arah target. Dengan fungsi, kita **meregresikan** $Q_\theta(s,a)$ ke target Bellman (MIT 6.390, 12.2):

$$y = r + \gamma \max_{a'} Q_\theta(s',a'), \qquad L(\theta) = \tfrac12\big(y - Q_\theta(s,a)\big)^2$$

Turunkan terhadap $\theta$ **dengan menganggap $y$ konstan**:

$$\nabla_\theta L = -\big(y - Q_\theta(s,a)\big)\nabla_\theta Q_\theta(s,a)
\quad\Longrightarrow\quad
\theta \leftarrow \theta + \alpha\, \underbrace{\big(y - Q_\theta(s,a)\big)}_{\delta \text{ (TD error)}}\, \nabla_\theta Q_\theta(s,a)$$

- Untuk model linear: $\nabla_{\mathbf w} Q_{\mathbf w}(s,a) = \boldsymbol\phi(s,a)$, jadi $\mathbf w \leftarrow \mathbf w + \alpha\,\delta\,\boldsymbol\phi(s,a)$.
- Disebut **semi-gradient** karena $y$ juga bergantung pada $\theta$ tetapi turunannya diabaikan.

> **Intuisi semi-gradient:** kita memanah ke papan target yang ditentukan oleh tangan kita sendiri. Setiap kali tangan bergerak, papannya ikut bergeser. Dengan "membekukan" target selama satu langkah, kita setidaknya tahu ke arah mana harus membidik.

---

# Hitung Manual: Satu Langkah Q-learning Linear

$Q_{\mathbf w}(s,a) = \mathbf w^\top \boldsymbol\phi(s,a)$, $\mathbf w = (0{,}5;\ -0{,}2;\ 1)$, $\boldsymbol\phi(s,a) = (1;\ 2;\ 0)$, $r = 1$, $\gamma = 0{,}9$, $\alpha = 0{,}1$.
$\boldsymbol\phi(s',a_1) = (0;\ 1;\ 1)$, $\boldsymbol\phi(s',a_2) = (1;\ 0;\ 2)$.

| Langkah | Perhitungan | Hasil |
|---|---|---|
| $Q(s,a)$ | $0{,}5 - 0{,}4 + 0$ | 0,1 |
| $Q(s',a_1)$, $Q(s',a_2)$ | $-0{,}2 + 1$; $0{,}5 + 2$ | 0,8; 2,5 |
| target $y$ | $1 + 0{,}9 \cdot \max(0{,}8;\ 2{,}5)$ | 3,25 |
| TD error $\delta$ | $3{,}25 - 0{,}1$ | 3,15 |
| $\nabla_{\mathbf w} Q = \boldsymbol\phi(s,a)$ | | $(1;\ 2;\ 0)$ |
| $\mathbf w$ baru | $\mathbf w + 0{,}1 \cdot 3{,}15 \cdot (1;\ 2;\ 0)$ | $(0{,}815;\ 0{,}43;\ 1)$ |
| $Q(s,a)$ baru | $0{,}815 + 0{,}86$ | 1,675 |

Perhatikan: bobot ketiga tidak berubah karena fitur ketiga $\phi_3(s,a) = 0$. **Hanya fitur yang aktif yang ikut disalahkan atau dipuji.** Akibatnya $Q(s',a_1)$ juga ikut berubah, dari 0,8 menjadi $0{,}43 + 1 = 1{,}43$, walaupun $(s',a_1)$ tidak diperbarui. Inilah generalisasi.

---

# Intuisi: Generalisasi dan Risikonya

![w:1050](images/rl_fa_intuition.png)

<div class="cols">
<div>

**Kiri.** Lorong 10 state, fitur $\boldsymbol\phi(s) = (1;\ s/9)$, awal $\mathbf w = 0$. Satu update di $s = 8$ (reward 1, lalu terminal, $\alpha = 0{,}5$): $\delta = 1$, $\mathbf w = (0{,}5;\ 0{,}4444)$. **Semua** $\hat V(s)$ berubah, dari 0,5 di $s = 0$ sampai 0,9444 di $s = 9$. Tabel hanya mengubah $V(8)$.

</div>
<div>

**Kanan.** Dua state dengan $\hat V = w$ dan $2w$, transisi pertama ke kedua, reward 0 (Sutton & Barto 11.2). Update di state pertama: $w \leftarrow w + \alpha(\gamma \cdot 2w - w) = \big(1 + \alpha(2\gamma - 1)\big) w$. Dengan $\alpha = 0{,}1$: $\gamma = 0{,}9$ memberi faktor 1,08 per langkah, $w_{30} = 10{,}06$ (**meledak**); $\gamma = 0{,}4$ memberi faktor 0,98.

</div>
</div>

---

# Contoh Lengkap: Lorong Kontinu dengan Fitur RBF

![w:1000](images/rl_fa_continuous.png)

Posisi $x \in [0, 1)$, aksi kiri/kanan sejauh 0,05, reward 1 saat mencapai $x \ge 1$, $\gamma = 0{,}9$. $Q_{\mathbf w}(x,a) = \mathbf w_a^\top \boldsymbol\phi(x)$ dengan 11 RBF $\phi_i(x) = \exp\!\big(-(x - c_i)^2 / (2 \cdot 0{,}08^2)\big)$, total **22 parameter** untuk state yang kontinu. $\varepsilon = 0{,}1$, $\alpha = 0{,}1$, posisi awal acak.

| Episode | 10 | 50 | 300 |
|---|---|---|---|
| Rata-rata galat $\lvert \max_a Q_{\mathbf w} - V^* \rvert$ | 0,4392 | 0,2685 | 0,0131 |

Seperti pada contoh lorong MIT, nilai merambat **dari tujuan ke belakang**. Bedanya, di sini nilai di antara pusat RBF ikut terisi berkat generalisasi.

---

# Masalah Stabilitas: Deadly Triad

Kombinasi tiga unsur berikut dapat membuat pembelajaran **tidak stabil atau divergen** (Sutton & Barto, 11.3):

| Unsur | Pada Q-learning + NN |
|---|---|
| **Aproksimasi fungsi** | update satu state mengubah state lain |
| **Bootstrap** | target memakai estimasi sendiri, $\max_{a'} Q_\theta(s',a')$ |
| **Off-policy** | data dari $\varepsilon$-greedy, target dari kebijakan greedy |

Masalah tambahan pada jaringan saraf (MIT 6.390, 12.2):
- **Korelasi temporal:** transisi berurutan sangat mirip, tidak i.i.d. seperti data supervised yang diacak.
- **Catastrophic forgetting:** setelah lama berada di satu bagian lingkungan, jaringan "lupa" nilai di bagian lain.
- **Target bergerak:** $y$ berubah setiap kali $\theta$ berubah.
- Sedikit jaminan teori: bisa belajar baik lalu memburuk, walaupun dalam praktik sangat berhasil.

---

# Solusi Praktis dan Intuisinya

| Teknik | Cara kerja | Intuisi |
|---|---|---|
| **Experience replay** | simpan $(s,a,r,s')$ di buffer, latih dengan minibatch **acak** | belajar dari catatan kuliah yang dikocok, bukan hanya materi kemarin; korelasi pecah dan data dipakai ulang |
| **Target network** | $y = r + \gamma \max_{a'} Q_{\theta^-}(s',a')$, salin $\theta^- \leftarrow \theta$ tiap $C$ langkah | papan target ditahan diam selama $C$ langkah agar bisa dibidik |
| **Fitted Q-iteration** | kumpulkan data, bentuk dataset regresi, latih ulang sampai pas, ulangi | ubah RL menjadi rangkaian soal supervised biasa |
| **Double DQN** | pilih $a'$ dengan $\theta$, nilai dengan $\theta^-$ | atasi bias ke atas akibat $\max$ |
| **Huber loss, gradient clipping** | batasi besar langkah | satu target aneh tidak merusak jaringan |

MIT 6.390 menyarankan, misalnya, jendela geser sekitar 1000 pengalaman terakhir sebagai buffer replay.

---

<!-- _class: small -->

# Fitted Q-iteration (MIT 6.390, 12.2.1)

```text
FITTED-Q-LEARNING(A, s0, gamma, eps, m)
  s <- s0;  D <- {};  inisialisasi jaringan Q
  ulangi:
      D_new <- pengalaman m langkah dengan kebijakan eps-greedy terhadap Q
      D <- D gabung D_new                                 # tuple (s, a, s', r)
      D_sup <- {}
      untuk setiap (s, a, s', r) di D:
          x <- (s, a)
          y <- r + gamma * max_a' Q(s', a')               # target dari Q lama
          D_sup <- D_sup gabung {(x, y)}
      Q <- regresi-NN-supervised(D_sup)                   # latih sampai fit bagus
```

- Satu putaran luar = satu **iterasi nilai** yang dikerjakan dengan regresi.
- Fitted Q dan Q-learning dengan replay adalah **dua ujung spektrum**: fitted Q memperbarui target jarang dan melakukan banyak langkah gradien; Q-learning online memperbarui target setiap langkah dengan satu langkah gradien (MIT 6.390).

---

<!-- _class: small -->

# Algoritma DQN (Mnih dkk., 2015)

```text
inisialisasi buffer D (kapasitas N), jaringan Q_theta, target theta_minus <- theta
untuk setiap episode:
    s <- state awal
    untuk setiap langkah:
        a <- eps-greedy terhadap Q_theta(s, .)
        jalankan a, amati r, s', done
        simpan (s, a, r, s', done) ke D
        ambil minibatch acak {(s_j, a_j, r_j, s'_j, done_j)} dari D
        y_j <- r_j                                           jika done_j
        y_j <- r_j + gamma * max_a' Q_theta_minus(s'_j, a')   selainnya
        langkah gradien pada  sum_j (y_j - Q_theta(s_j, a_j))^2  terhadap theta
        setiap C langkah: theta_minus <- theta
        s <- s'
```

- DQN = Q-learning + jaringan konvolusi + experience replay + target network. Satu arsitektur dan hiperparameter yang sama mencapai level manusia pada banyak gim Atari 2600 dari piksel mentah.
- Contoh ukuran: MLP 4–64–64–2 (misalnya CartPole: 4 fitur state, 2 aksi) memiliki $(4 \cdot 64 + 64) + (64 \cdot 64 + 64) + (64 \cdot 2 + 2) = 4.610$ parameter, dibandingkan tabel yang tak hingga.

---

# Ringkasan: Tabular vs Aproksimasi Fungsi

| Aspek | Q-learning tabular | Q-learning + aproksimasi fungsi |
|---|---|---|
| Representasi | tabel $\lvert \mathcal S \rvert \times \lvert \mathcal A \rvert$ | parameter $\theta$, $d \ll \lvert \mathcal S \rvert \lvert \mathcal A \rvert$ |
| Update | $Q(s,a) \mathrel{+}= \alpha\delta$ | $\theta \mathrel{+}= \alpha\,\delta\,\nabla_\theta Q_\theta(s,a)$ |
| Generalisasi | tidak ada | ada: state mirip, nilai mirip |
| State kontinu | perlu diskretisasi | langsung |
| Jaminan konvergen | ya (syarat Watkins–Dayan) | umumnya tidak; bisa divergen |
| Trik stabilitas | tidak perlu | replay, target network, Double DQN |

> Target yang dikejar **tetap sama**: persamaan Bellman optimal $Q^*(s,a) = R + \gamma \sum T \max Q^*$. Yang berubah hanya **cara menyimpan** $Q$: dari tabel menjadi fungsi.

---

<!-- _class: divider -->

# Bagian 8 — Policy Gradient

Mengoptimasi kebijakan secara langsung

---

# Mengapa Policy Gradient?

- Kebijakan **berparameter** dan **stokastik** $\pi_\theta(a \mid s)$, misalnya softmax:
$$\pi_\theta(a \mid s) = \frac{\exp(h_\theta(s,a))}{\sum_b \exp(h_\theta(s,b))}$$
- Kelebihan (MIT 6.390, 12.3; Sutton & Barto, Bab 13):
  - cocok untuk aksi **kontinu atau sangat banyak** (tidak perlu $\arg\max_a Q$),
  - eksplorasi **bawaan** dari sifat stokastik,
  - dapat mempelajari kebijakan stokastik optimal,
  - perubahan kebijakan halus terhadap $\theta$.
- Kekurangan: estimasi gradien **bervarians tinggi**, efisiensi sampel rendah, bisa terjebak optimum lokal.

**Tujuan:** $J(\theta) = \mathbb E\left[\sum_{t=0}^{\infty} \gamma^t r_t \,\middle|\, a_t \sim \pi_\theta(\cdot \mid s_t)\right]$, dimaksimalkan dengan **gradient ascent** $\theta \leftarrow \theta + \alpha \nabla_\theta J(\theta)$.

---

# Teorema Policy Gradient dan REINFORCE

**Trik log-turunan:** $\nabla_\theta \pi_\theta = \pi_\theta \nabla_\theta \log \pi_\theta$. Hasilnya (Sutton dkk., 2000; Williams, 1992):

$$\nabla_\theta J(\theta) = \mathbb E_{\pi_\theta}\big[\, G_t \, \nabla_\theta \log \pi_\theta(A_t \mid S_t) \,\big]$$

- Tidak perlu turunan dari dinamika lingkungan; cukup sampel episode.
- **REINFORCE** (Monte Carlo policy gradient): untuk setiap langkah episode,

$$\theta \leftarrow \theta + \alpha\, \gamma^t\, G_t\, \nabla_\theta \log \pi_\theta(A_t \mid S_t)$$

- Intuisi: aksi dengan return tinggi dibuat **lebih mungkin**, aksi dengan return rendah atau negatif **kurang mungkin**.

**Softmax dengan preferensi $\theta_a$:** $\dfrac{\partial \log \pi(a)}{\partial \theta_b} = \mathbb 1[a = b] - \pi(b)$.

---

# Hitung Manual: Satu Langkah REINFORCE

Dua aksi, $\pi = \text{softmax}(\theta_1, \theta_2)$, awal $\theta = (0;\ 0)$, jadi $\pi = (0{,}5;\ 0{,}5)$. Aksi $a_1$ terpilih, $G = 1$, $\alpha = 0{,}1$.

| Langkah | Hasil |
|---|---|
| $\nabla_\theta \log \pi(a_1) = (1 - 0{,}5;\ 0 - 0{,}5)$ | $(0{,}5;\ -0{,}5)$ |
| $\theta$ baru $= \theta + 0{,}1 \cdot 1 \cdot (0{,}5;\ -0{,}5)$ | $(0{,}05;\ -0{,}05)$ |
| $\pi(a_1)$ baru $= 1/(1 + e^{-0{,}1})$ | 0,525 |

- Bila $a_2$ terpilih dengan $G = -1$: $\theta = (0;\ 0) - 0{,}1\,(-0{,}5;\ 0{,}5) = (0{,}05;\ -0{,}05)$, efeknya sama, $a_2$ dibuat kurang mungkin.
- Dengan **baseline** $b = 0{,}5$ ($a_1$, $G = 1$): langkah memakai $G - b = 0{,}5$, sehingga $\theta = (0{,}025;\ -0{,}025)$.

---

# Baseline: Mengurangi Varians

$$\nabla_\theta J(\theta) = \mathbb E\big[(G_t - b(S_t))\, \nabla_\theta \log \pi_\theta(A_t \mid S_t)\big]$$

Baseline yang tidak bergantung pada aksi **tidak mengubah ekspektasi** gradien, karena $\sum_a \nabla_\theta \pi_\theta(a \mid s) = \nabla_\theta 1 = 0$. Pilihan umum: $b(s) \approx V(s)$.

![w:900](images/rl_reinforce.png)

Bandit 3 lengan, reward $\sim \mathcal N(\mu, 1)$ dengan $\mu = 5{,}2;\ 5{,}5;\ 5{,}8$, $\alpha = 0{,}02$, 200 run. Tanpa baseline: $\pi$(terbaik) akhir 0,668, 27,5% run berakhir di bawah 0,5. Dengan baseline rata-rata berjalan: 0,843, tidak ada run di bawah 0,5.

---

# Actor-Critic

- Ganti $G_t$ (Monte Carlo, varians tinggi) dengan estimasi **bootstrap** dari critic $V_w$:

$$\delta_t = r_t + \gamma V_w(S_{t+1}) - V_w(S_t) \quad (\text{estimasi advantage } A(s,a) = Q(s,a) - V(s))$$

- **Critic** (TD): $\;w \leftarrow w + \alpha_w\, \delta_t\, \nabla_w V_w(S_t)$
- **Actor** (policy gradient): $\;\theta \leftarrow \theta + \alpha_\theta\, \delta_t\, \nabla_\theta \log \pi_\theta(A_t \mid S_t)$

| | REINFORCE | Actor-critic |
|---|---|---|
| Sinyal | $G_t$ atau $G_t - b$ | $\delta_t$ (TD error) |
| Bias | tak bias | bias (bootstrap) |
| Varians | tinggi | lebih rendah |
| Update | akhir episode | setiap langkah |

Keturunan modern: A2C/A3C, PPO, SAC, DDPG (aksi kontinu).

---

<!-- _class: divider -->

# Bagian 9 — Model-based RL

Mempelajari model, lalu merencanakan

---

# Estimasi Model dari Data

Hitung frekuensi dari pengalaman (MIT 6.390, 12.4):

$$\hat T(s,a,s') = \frac{\#(s,a,s')}{\#(s,a)}, \qquad \hat T_{\text{Laplace}}(s,a,s') = \frac{\#(s,a,s') + 1}{\#(s,a) + \lvert \mathcal S \rvert}$$

$\hat R(s,a)$ = rata-rata reward yang teramati (cukup satu observasi bila reward deterministik). Lalu **selesaikan MDP $\langle \mathcal S, \mathcal A, \hat T, \hat R, \gamma\rangle$** dengan value iteration.

**Contoh:** dari $(s,a)$ teramati 10 transisi ke 4 state dengan hitungan $6, 3, 1, 0$.

| | $s_1$ | $s_2$ | $s_3$ | $s_4$ |
|---|---|---|---|---|
| $\hat T$ | 0,6 | 0,3 | 0,1 | 0 |
| $\hat T_{\text{Laplace}}$ ($\div 14$) | 0,5 | 0,2857 | 0,1429 | 0,0714 |

Laplace mencegah peluang nol untuk transisi yang belum pernah terlihat. Cocok untuk masalah diskrit kecil; skala besar masih menjadi topik riset.

---

# Dyna-Q: Belajar + Merencanakan

<div class="cols">
<div>

Setiap langkah nyata (Sutton & Barto, Bab 8):
1. **Direct RL:** update Q-learning dari $(s,a,r,s')$.
2. **Model learning:** simpan $\text{Model}(s,a) \leftarrow (r, s')$.
3. **Planning:** ulangi $n$ kali: ambil $(s,a)$ yang pernah dilihat secara acak, ambil $(r,s')$ dari model, lakukan update Q-learning.

Pengalaman nyata dipakai ulang lewat **pengalaman simulasi**.

</div>
<div>

| $n$ | langkah episode 2 | rata-rata ep. 10–50 |
|---|---|---|
| 0 (Q-learning) | 740,3 | 36,2 |
| 5 | 166,1 | 17,3 |
| 50 | 39,8 | 16,6 |

Labirin 6×9, $\alpha = 0{,}1$, $\gamma = 0{,}95$, $\varepsilon = 0{,}1$, 30 run.

</div>
</div>

---

# Dyna-Q: Hasil Eksperimen

![w:1100](images/rl_dyna.png)

Dengan $n = 50$ langkah perencanaan per langkah nyata, rata-rata langkah per episode turun ke 25 atau kurang sejak episode 3, sedangkan Q-learning murni ($n = 0$) baru mencapainya pada episode 25. Episode pertama sama lambatnya (sekitar 800–900 langkah) karena model masih kosong.

---

# Model-free vs Model-based

| Aspek | Model-free | Model-based |
|---|---|---|
| Yang dipelajari | $Q$, $V$, atau $\pi$ | $\hat T$, $\hat R$ (+ nilai/kebijakan) |
| Efisiensi sampel | rendah | **tinggi** (data dipakai ulang lewat perencanaan) |
| Komputasi per langkah | murah | mahal (perencanaan) |
| Risiko | butuh banyak interaksi | **bias model**: rencana bagus pada model yang salah |
| Contoh | Q-learning, DQN, REINFORCE, PPO | value iteration pada $\hat T$, Dyna-Q, MCTS, MuZero |

> Di dunia nyata (robot, medis), interaksi mahal; model-based menarik karena hemat data. Gim dengan simulator murah lebih sering memakai model-free.

---

# Catatan: Bandit dan Eksplorasi

- **Bandit** = RL tanpa transisi state (MDP satu state). Fokus murni pada **eksplorasi vs eksploitasi** (MIT 6.390, 12.5).
- *k-armed bandit*: $k$ aksi, reward acak dengan distribusi $R_p(a, r) = \Pr(\text{reward} = r \mid \text{aksi} = a)$.
- Berbeda dari supervised learning: agen **mengendalikan datanya sendiri** dan **dihukum** atas kesalahan selama belajar.
- Horizon lebih panjang atau $\gamma$ lebih dekat ke 1 membenarkan eksplorasi lebih banyak.
- **Contextual bandit:** ada state, tetapi aksi tidak memengaruhi state berikutnya.
- Strategi umum (di luar cakupan MIT 6.390, lihat Sutton & Barto Bab 2): $\varepsilon$-greedy, *optimistic initial values*, UCB, gradient bandit (REINFORCE pada bandit, seperti eksperimen baseline tadi).

---

<!-- _class: divider -->

# Latihan

Kunci jawaban diverifikasi dengan `rl_demo.py`

---

<!-- _class: small -->

# Soal Latihan

1. **Return.** Reward $2, 0, -1, 3$ lalu episode berakhir, $\gamma = 0{,}5$. Hitung $G_0$.
2. **Value iteration.** MDP dua state $s_0, s_1$, aksi *tetap* dan *pindah* (deterministik: *tetap* tinggal, *pindah* ke state lain). $R(s_0,\text{tetap}) = 1$, $R(s_0,\text{pindah}) = 0$, $R(s_1,\text{tetap}) = 0$, $R(s_1,\text{pindah}) = 2$, $\gamma = 0{,}5$. (a) Hitung $Q_1$ dan $Q_2$. (b) Tentukan $Q^*$, $V^*$, $\pi^*$. (c) Hitung $V^\pi$ untuk kebijakan "selalu tetap".
3. **TD vs MC.** $V(X) = 2$, $V(Y) = 4$. Transisi $X \to Y$ dengan $r = 1$, $\gamma = 0{,}9$, $\alpha = 0{,}1$. Hitung $V(X)$ baru dengan TD(0). Bila return episode dari $X$ adalah $G = 5$, berapa $V(X)$ baru dengan MC?
4. **Q-learning vs SARSA.** $Q(s,a) = 1$, $r = 2$, $\gamma = 0{,}8$, $\alpha = 0{,}5$, $Q(s', a_0) = 0{,}5$, $Q(s', a_1) = 3$. Aksi berikutnya yang dipilih $a_0$. Hitung $Q(s,a)$ baru untuk kedua metode.
5. **REINFORCE.** Tiga aksi, softmax, $\theta = (0;0;0)$. Aksi $a_2$ (yang kedua) terpilih, $G = 2$, $\alpha = 0{,}3$. Hitung $\theta$ baru dan $\pi$ baru.
6. **Model-based.** Dari $(s,a)$ teramati 4 transisi ke tiga state dengan hitungan $3, 1, 0$. Hitung $\hat T$ biasa dan dengan Laplace smoothing.
7. **Konsep.** Jelaskan mengapa pada cliff walking Q-learning memilih jalur tepi jurang sedangkan SARSA memilih jalur aman.

---

<!-- _class: small -->

# Kunci Jawaban (1–4)

1. $G_0 = 2 + 0 - 0{,}25 + 0{,}375 =$ **2,125**.
2. (a) $Q_1 = R$: $(s_0)$ tetap 1, pindah 0; $(s_1)$ tetap 0, pindah 2.
   $Q_2(s_0,\text{tetap}) = 1 + 0{,}5 \cdot 1 = 1{,}5$; $Q_2(s_0,\text{pindah}) = 0 + 0{,}5 \cdot 2 = 1$; $Q_2(s_1,\text{tetap}) = 0 + 0{,}5 \cdot 2 = 1$; $Q_2(s_1,\text{pindah}) = 2 + 0{,}5 \cdot 1 = 2{,}5$.
   (b) $V^*(s_0) = \max(1 + 0{,}5 V^*(s_0),\ 0{,}5 V^*(s_1))$, $V^*(s_1) = \max(0{,}5 V^*(s_1),\ 2 + 0{,}5 V^*(s_0))$. Solusi: $V^* = (2;\ 3)$.
   $Q^*$: $s_0$ tetap 2, pindah 1,5; $s_1$ tetap 1,5, pindah 3. $\pi^*(s_0) =$ **tetap**, $\pi^*(s_1) =$ **pindah**.
   (c) $V^\pi(s_0) = 1/(1 - 0{,}5) = 2$, $V^\pi(s_1) = 0$.
3. TD: target $1 + 0{,}9 \cdot 4 = 4{,}6$; $V(X) = 2 + 0{,}1 \cdot 2{,}6 =$ **2,26**. MC: $2 + 0{,}1 \cdot (5 - 2) =$ **2,3**.
4. Q-learning: $1 + 0{,}5\,(2 + 0{,}8 \cdot 3 - 1) =$ **2,7**. SARSA: $1 + 0{,}5\,(2 + 0{,}8 \cdot 0{,}5 - 1) =$ **1,7**.

---

<!-- _class: small -->

# Kunci Jawaban (5–7)

5. $\pi = (\frac13;\frac13;\frac13)$, $\nabla \log \pi(a_2) = (-\frac13;\ \frac23;\ -\frac13)$.
   $\theta = 0{,}3 \cdot 2 \cdot (-\frac13;\ \frac23;\ -\frac13) =$ **$(-0{,}2;\ 0{,}4;\ -0{,}2)$**.
   $\pi$ baru $= (0{,}2616;\ 0{,}4767;\ 0{,}2616)$.
6. $\hat T = (3/4;\ 1/4;\ 0) = (0{,}75;\ 0{,}25;\ 0)$. Laplace: $(4/7;\ 2/7;\ 1/7) = (0{,}5714;\ 0{,}2857;\ 0{,}1429)$.
7. Q-learning bersifat **off-policy**: targetnya $\max_{a'} Q(s',a')$, yaitu nilai kebijakan greedy, sehingga mempelajari jalur optimal 13 langkah di tepi jurang tanpa memperhitungkan bahwa eksplorasi $\varepsilon$ kadang menjatuhkan agen. SARSA **on-policy**: targetnya $Q(s',a')$ dari aksi $\varepsilon$-greedy yang benar-benar diambil, sehingga risiko jatuh masuk ke estimasi nilai dan agen memilih jalur 17 langkah yang lebih jauh dari jurang. Selama belajar, SARSA mendapat reward rata-rata lebih tinggi ($-26{,}62$ vs $-49{,}76$).

---

# Ringkasan

| Topik | Inti |
|---|---|
| Konsep RL | agen memaksimalkan return terdiskon dari interaksi |
| MDP | $\langle \mathcal S, \mathcal A, T, R, \gamma\rangle$, sifat Markov, $V^\pi$, $Q^\pi$, Bellman |
| DP | model diketahui: policy evaluation, policy iteration, value iteration |
| Monte Carlo | rata-rata return episode lengkap, tanpa bootstrap |
| TD | bootstrap satu langkah: TD(0), SARSA (on), Q-learning (off) |
| Aproksimasi fungsi | $Q_\theta$ sebagai regresi ke target Bellman, generalisasi, deadly triad, replay + target network (DQN) |
| Policy gradient | $\nabla J = \mathbb E[G_t \nabla \log \pi_\theta]$, baseline, actor-critic |
| Model-based | estimasi $\hat T, \hat R$, rencanakan; Dyna-Q hemat sampel |

> Pola yang selalu muncul: **estimasi baru = estimasi lama + $\alpha$ (target $-$ estimasi lama)**. Perbedaan antarmetode ada pada **targetnya**.

---

<!-- _class: small -->

# Referensi

1. MIT 6.390 Introduction to Machine Learning. *Chapter 11: Markov Decision Processes*. https://introml.mit.edu/notes/mdp.html
2. MIT 6.390 Introduction to Machine Learning. *Chapter 12: Reinforcement Learning*. https://introml.mit.edu/notes/reinforcement_learning.html
3. Bowen (billy-inn). *Notes on Reinforcement Learning (1)–(4): Finite MDP, Dynamic Programming, Monte Carlo Methods, Temporal-Difference Learning*, Oktober 2016. https://billy-inn.github.io/blog/categories/reinforcement-learning/
4. Sutton, R. S., & Barto, A. G. (2018). *Reinforcement Learning: An Introduction* (2nd ed.). MIT Press. http://incompleteideas.net/book/the-book-2nd.html (Contoh 4.1, 6.4, 6.6, Bab 8, 13)
5. Watkins, C. J. C. H., & Dayan, P. (1992). Q-learning. *Machine Learning*, 8, 279–292.
6. Williams, R. J. (1992). Simple statistical gradient-following algorithms for connectionist reinforcement learning. *Machine Learning*, 8, 229–256.
7. Sutton, R. S., McAllester, D., Singh, S., & Mansour, Y. (2000). Policy gradient methods for reinforcement learning with function approximation. *NeurIPS 12*.
8. Mnih, V., dkk. (2015). Human-level control through deep reinforcement learning. *Nature*, 518, 529–533.
9. van Hasselt, H., Guez, A., & Silver, D. (2016). Deep reinforcement learning with double Q-learning. *AAAI*.

Kode: `rl_demo.py` (semua angka) dan `make_figures_rl.py` (semua gambar).
