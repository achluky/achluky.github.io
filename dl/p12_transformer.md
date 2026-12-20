---
marp: true
theme: default
paginate: true
size: 16:9
math: mathjax
header: 'Pertemuan 12 · Transformer'
footer: 'Deep Learning · Sains Data ITERA · Ahmad Luky Ramdani'
style: |
  :root { --primary: #1e3a8a; --accent: #0ea5e9; --warn: #dc2626; --ok: #16a34a; --muted: #64748b; }
  section { font-family: 'Inter', 'Segoe UI', 'Helvetica Neue', sans-serif; font-size: 24px; padding: 56px 66px; color: #0f172a; background: #fff; }
  h1 { color: var(--primary); font-size: 1.45em; border-bottom: 3px solid var(--accent); padding-bottom: 6px; }
  h2 { color: var(--primary); font-size: 1.15em; }
  h3 { color: var(--accent); font-size: 1.0em; margin-bottom: 4px; }
  strong { color: var(--primary); }
  table { font-size: 0.72em; margin: 0 auto; }
  th { background: var(--primary); color: #fff; }
  pre { font-size: 0.62em; line-height: 1.35; border-radius: 8px; }
  blockquote { border-left: 5px solid var(--accent); background: #f0f9ff; padding: 8px 18px; font-style: normal; color: #0f172a; }
  header, footer { color: var(--muted); font-size: 0.55em; }
  img { display: block; margin: 0 auto; }
  section.two { display: block; column-count: 2; column-gap: 34px; }
  section.two h1, section.two blockquote.full { column-span: all; }
  section.two pre, section.two table, section.two ul, section.two ol, section.two p, section.two blockquote { break-inside: avoid; }
  section.two h3 { break-after: avoid; }
  section.two h3 ~ h3 { break-before: column; }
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

# Transformer
## Membedah "Attention Is All You Need" (Vaswani dkk., 2017)

### Pertemuan 12 — Deep Learning
**Sains Data ITERA · Ganjil 2026/2025**

---

# Capaian Pembelajaran & Agenda

> Mahasiswa mampu menjelaskan arsitektur **Transformer** mengikuti alur paper aslinya, serta menjelaskan perkembangan dan penerapan Transformer saat ini.

| Bagian | Isi | Paper |
|---|---|---|
| 1 | Pendahuluan & latar belakang: mengapa meninggalkan RNN/CNN | 1–2 |
| 2 | Konsep dasar: kemiripan vektor, softmax, **contoh berjalan** | prasyarat 3.2 |
| 3 | Arsitektur: embedding, positional encoding, attention, multi-head, FFN, encoder, decoder, softmax | 3 |
| 4 | Mengapa self-attention: kompleksitas & panjang lintasan | 4 |
| 5 | Training: data, optimizer, regularisasi, loss | 5 |
| 6 | Hasil, variasi model, inferensi, kesimpulan | 6–7 |
| 7 | Setelah 2017: LLM modern, aplikasi, implementasi, latihan | — |

<br/>

*Prasyarat: materi Minggu 0 — Attention Layers, Embedding Layers, Normalization, Residual.*

---

# Contoh

Contoh sesuai dengan task yang dilakukan pada paper (terjemahan):

$$\underbrace{\text{saya suka kopi}}_{\text{sumber (encoder)}} \;\longrightarrow\; \underbrace{\text{I like coffee}}_{\text{target (decoder)}}$$

| Hiperparameter | Contoh kita | Transformer base (paper) |
|---|---|---|
| $d_{model}$ | 4 | 512 |
| Jumlah head $h$, $d_k = d_v = d_{model}/h$ | 2, $d_k = 2$ | 8, $d_k = 64$ |
| $d_{ff}$ | 8 ($= 4 d_{model}$) | 2048 ($= 4 d_{model}$) |
| Layer encoder / decoder $N$ | 1 / 1 | 6 / 6 |
| Kosakata | 8 token | ≈ 37.000 token (BPE) |

<br/>

**Penyederhanaan**: decoder memakai bobot attention/FFN yang **sama** dengan encoder

---

<!-- _class: divider -->

# Bagian 1 — Pendahuluan & Latar Belakang (1–2)

Masalah apa yang ingin diselesaikan paper ini?

---

# 1 Masalah Model Sekuensial (RNN)

Sebelum 2017, model terbaik untuk terjemahan adalah **RNN/LSTM/GRU encoder–decoder** + attention (Bahdanau dkk., 2015). RNN menghitung *hidden state* **berurutan**:
$$h_t = f(h_{t-1},\; x_t)$$

| Konsekuensi | Penjelasan |
|---|---|
| Tidak dapat diparalelkan **di dalam satu kalimat** | $h_t$ harus menunggu $h_{t-1}$ |
| Kritis untuk kalimat panjang | Memori membatasi *batching* antar-contoh |
| Relasi jarak jauh sulit | Sinyal harus melewati banyak langkah (*vanishing gradient*) |

Attention sudah terbukti membantu memodelkan dependensi **tanpa memandang jarak** — tetapi hampir selalu **ditempelkan pada RNN**.

> **Paper**: Transformer — arsitektur yang **sepenuhnya berbasis attention**, tanpa rekurensi dan konvolusi. Hasilnya lebih paralel dan mencapai *state of the art* terjemahan setelah dilatih **12 jam pada 8 GPU P100**.

---

<!-- _class: small -->
<img src= 'image.png' width='400'>

---

# 2 Latar Belakang: Upaya Sebelumnya

Model berbasis **CNN** juga berusaha mengurangi komputasi sekuensial:

| Model | Jumlah operasi untuk menghubungkan dua posisi berjarak $n$ |
|---|---|
| ConvS2S (Gehring dkk., 2017) | tumbuh **linear** terhadap jarak |
| ByteNet (Kalchbrenner dkk., 2016) | tumbuh **logaritmik** terhadap jarak |
| **Transformer** | **konstan** — dibayar dengan resolusi efektif yang berkurang akibat rata-rata berbobot, lalu diatasi dengan **Multi-Head Attention** |

- **Self-attention** (*intra-attention*): attention yang menghubungkan posisi-posisi berbeda **dalam satu urutan yang sama** untuk membentuk representasinya.
- Transformer adalah **model pertama** yang hanya mengandalkan self-attention.

**Kerangka encoder–decoder (3)**: encoder memetakan $(x_1, \ldots, x_n)$ ke representasi kontinu $\mathbf{z} = (z_1, \ldots, z_n)$; decoder menghasilkan $(y_1, \ldots, y_m)$ **satu token per langkah** secara *auto-regressive* (token yang sudah dihasilkan menjadi input langkah berikutnya).

---

<!-- _class: divider -->

# Bagian 2 — Konsep Dasar

Kemiripan vektor, softmax, dan contoh berjalan

---

# Ukuran Jarak & Kemiripan Antar-Vektor

Untuk $\mathbf{a}, \mathbf{b} \in \mathbb{R}^d$:

| Ukuran | Rumus | Sifat |
|---|---|---|
| **Euclidean** ($L_2$) | $\lVert \mathbf{a}-\mathbf{b}\rVert_2 = \sqrt{\sum_i (a_i-b_i)^2}$ | Jarak: kecil = mirip |
| **Dot product** | $\mathbf{a}\cdot\mathbf{b} = \sum_i a_i b_i = \lVert\mathbf{a}\rVert\lVert\mathbf{b}\rVert\cos\theta$ | Kemiripan: besar = mirip; dipengaruhi panjang vektor |
| **Cosine** | $\cos\theta = \dfrac{\mathbf{a}\cdot\mathbf{b}}{\lVert\mathbf{a}\rVert\lVert\mathbf{b}\rVert} \in [-1, 1]$ | Kemiripan arah, tidak bergantung panjang |

**Hubungan penting** — jarak Euclidean dan dot product saling terkait:
$$\lVert\mathbf{a}-\mathbf{b}\rVert_2^2 = \lVert\mathbf{a}\rVert^2 + \lVert\mathbf{b}\rVert^2 - 2\,\mathbf{a}\cdot\mathbf{b}$$

Jika semua vektor dinormalisasi ($\lVert\cdot\rVert = 1$): dot product = cosine, dan memaksimalkan dot product ⇔ meminimalkan jarak Euclidean.

> Paper (3.2.1) memilih **dot product** karena dapat dihitung untuk semua pasangan sekaligus lewat **perkalian matriks** $QK^\top$ yang sangat teroptimasi.

---

<!-- _class: small -->

# Contoh: Kosakata & Embedding

Matriks embedding $E \in \mathbb{R}^{8 \times 4}$ — **satu matriks dipakai bersama** oleh encoder, decoder, dan lapisan output (3.4). Kolom kanan: $\sqrt{d_{model}}\,\mathbf{e} = 2\mathbf{e}$ (dipakai pada Langkah 1).

| ID | Token | Embedding $\mathbf{e}$ | $2\mathbf{e}$ |
|---|---|---|---|
| 0 | `<bos>` (awal kalimat) | (0; 0; 0,5; −0,5) | (0; 0; 1; −1) |
| 1 | `<eos>` (akhir kalimat) | (−0,5; 0; 0; 0,5) | (−1; 0; 0; 1) |
| 2 | saya | (0,5; −0,5; 0,5; 0) | (1; −1; 1; 0) |
| 3 | suka | (0; 0,5; 0; 0,5) | (0; 1; 0; 1) |
| 4 | kopi | (0,5; 0,5; −0,5; 0) | (1; 1; −1; 0) |
| 5 | I | (0,5; −0,5; 0; 0,5) | (1; −1; 0; 1) |
| 6 | like | (0; 0,5; 0,5; 0) | (0; 1; 1; 0) |
| 7 | coffee | (0,5; 0,5; −0,5; −0,5) | (1; 1; −1; −1) |

*Tokenisasi pada contoh ini per kata. Paper memakai byte-pair encoding (BPE) dengan kosakata bersama sumber–target ≈ 37.000 token (5.1).*

---

# Kemiripan pada Embedding Contoh

Vektor $2\mathbf{e}$: kopi $= (1, 1, -1, 0)$, coffee $= (1, 1, -1, -1)$, suka $= (0, 1, 0, 1)$, I $= (1, -1, 0, 1)$

Panjang: $\lVert\text{kopi}\rVert = \sqrt{3} = 1{,}732$; $\lVert\text{coffee}\rVert = 2$; $\lVert\text{suka}\rVert = \sqrt{2} = 1{,}414$; $\lVert\text{I}\rVert = \sqrt{3}$

| Pasangan | Dot product | Euclidean | Cosine |
|---|---|---|---|
| kopi, coffee | $1+1+1+0 = \mathbf{3}$ | $\sqrt{0+0+0+1} = \mathbf{1{,}000}$ | $3/(1{,}732 \cdot 2) = \mathbf{0{,}866}$ |
| kopi, suka | $0+1+0+0 = \mathbf{1}$ | $\sqrt{1+0+1+1} = \mathbf{1{,}732}$ | $1/(1{,}732 \cdot 1{,}414) = \mathbf{0{,}408}$ |
| kopi, I | $1-1+0+0 = \mathbf{0}$ | $\sqrt{0+4+1+1} = \mathbf{2{,}449}$ | $\mathbf{0}$ (tegak lurus) |

Cek hubungan: $\lVert\text{kopi}-\text{coffee}\rVert^2 = 3 + 4 - 2(3) = 1$ ✓

> Semua ukuran sepakat: **kopi paling mirip coffee**. Embedding yang baik menempatkan kata bermakna serupa saling berdekatan — pada model sebenarnya, kedekatan ini **dipelajari**.

---

# Dari Skor Kemiripan ke Bobot: Softmax

Skor $s_1, \ldots, s_n$ diubah menjadi **bobot** non-negatif yang berjumlah 1:
$$\alpha_i = \text{softmax}(\mathbf{s})_i = \frac{e^{s_i}}{\sum_{j=1}^{n} e^{s_j}}$$

**Contoh**: query *kopi* terhadap key *kopi, coffee, suka, I* → skor dot product $(3, 3, 1, 0)$

| Kunci | Skor $s_i$ | $e^{s_i - 3}$ | $\alpha_i$ |
|---|---|---|---|
| kopi | 3 | 1,0000 | **0,458** |
| coffee | 3 | 1,0000 | **0,458** |
| suka | 1 | 0,1353 | **0,062** |
| I | 0 | 0,0498 | **0,023** |
| | | Σ = 2,1851 | 1,000 |


> Inilah **soft lookup**: bukan memilih satu kunci, melainkan **campuran berbobot** — kunci yang paling mirip mendapat bobot terbesar. Attention = kemiripan → softmax → rata-rata berbobot.

---

<!-- _class: divider -->

# Bagian 3 — Arsitektur Model (3)

Mengikuti aliran data: embedding → positional encoding → encoder → decoder → softmax

---

# 3.1 Gambaran Arsitektur Encoder–Decoder

![w:780](images/p12_architecture.png)

---

<!-- _class: small -->

# Langkah-Langkah model Transformer

Paper menjelaskan 3 dari atas ke bawah (blok → komponen → input). Agar dapat **dihitung berurutan**, contoh  mengikuti **aliran data**; nomor bagian paper dicantumkan di setiap slide.

| Langkah | Proses | Paper | Hasil pada contoh |
|---|---|---|---|
| 1 | Embedding × $\sqrt{d_{model}}$ | 3.4 | $2\mathbf{e}$ untuk saya, suka, kopi |
| 2 | + Positional encoding | 3.5 | $X \in \mathbb{R}^{3\times4}$ |
| 3–5 | Scaled dot-product attention (head 1) | 3.2.1 | $A^{(1)}, Z^{(1)}$ |
| 6 | Multi-head: head 2, concat, $W^O$ | 3.2.2 | $\text{MHA}(X)$ |
| 7 | Residual + LayerNorm | 3.1 | $H_1$ |
| 8 | Position-wise FFN + Add & Norm | 3.3 | $H_{enc}$ (keluaran encoder) |
| 9 | Decoder: input digeser + masked self-attention | 3.1, 3.2.3 | $G_1$ |
| 10 | Cross-attention (encoder–decoder) | 3.2.3 | $G_2$ |
| 11 | FFN decoder + Add & Norm | 3.3 | $D$ |
| 12 | Linear (bobot embedding bersama) + softmax | 3.4 | peluang token berikutnya |
| 13 | Loss, label smoothing, gradien | 5.4 | $\mathcal{L}$ |
| 14 | Decoding (inferensi) | 6.1 | prediksi |

---

# Langkah 1 — 3.4 Embedding

Token → ID → baris ke-ID dari matriks $E$, lalu **dikalikan** $\sqrt{d_{model}}$:

> "In the embedding layers, we multiply those weights by $\sqrt{d_{model}}$." (3.4)

Kalimat sumber **saya suka kopi** → ID $(2, 3, 4)$, $\sqrt{4} = 2$:

| pos | Token | $\mathbf{e}$ | $2\mathbf{e}$ |
|---|---|---|---|
| 0 | saya | (0,5; −0,5; 0,5; 0) | (1; −1; 1; 0) |
| 1 | suka | (0; 0,5; 0; 0,5) | (0; 1; 0; 1) |
| 2 | kopi | (0,5; 0,5; −0,5; 0) | (1; 1; −1; 0) |

- Paper memakai **satu matriks bobot yang sama** untuk embedding sumber, embedding target, dan transformasi linear sebelum softmax (*weight tying*, Press & Wolf, 2017) → kita akan memakainya lagi di Langkah 12.
- Mengapa dikali $\sqrt{d_{model}}$? Skala embedding disesuaikan dengan positional encoding yang nilainya di $[-1, 1]$, agar informasi token tidak tenggelam.

---

# Langkah 2 — 3.5 Positional Encoding

Attention **tidak mengenal urutan**, sehingga posisi harus ditambahkan:
$$PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d_{model}}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d_{model}}}\right)$$

$d_{model} = 4$ → penyebut $10000^{0} = 1$ ($i = 0$) dan $10000^{2/4} = 100$ ($i = 1$):

| pos | $\sin(pos)$ | $\cos(pos)$ | $\sin(pos/100)$ | $\cos(pos/100)$ |
|---|---|---|---|---|
| 0 (saya) | 0,000 | 1,000 | 0,000 | 1,000 |
| 1 (suka) | 0,841 | 0,540 | 0,010 | 1,000 |
| 2 (kopi) | 0,909 | −0,416 | 0,020 | 1,000 |

![w:820](images/p12_positional_encoding.png)

---

# Langkah 2 (lanjutan): Input Encoder $X$

$$X = \sqrt{d_{model}}\,E_{\text{sumber}} + PE = \begin{bmatrix} 1&-1&1&0\\ 0&1&0&1\\ 1&1&-1&0 \end{bmatrix} + \begin{bmatrix} 0&1&0&1\\ 0{,}841&0{,}540&0{,}010&1\\ 0{,}909&-0{,}416&0{,}020&1 \end{bmatrix} = \begin{bmatrix} 1&0&1&1\\ 0{,}841&1{,}540&0{,}010&2\\ 1{,}909&0{,}584&-0{,}980&1 \end{bmatrix}$$

- Baris = token (saya, suka, kopi), kolom = dimensi $d_{model} = 4$.
- Panjang gelombang membentuk deret geometri dari $2\pi$ hingga $10000 \cdot 2\pi$; untuk offset $k$ tetap, $PE_{pos+k}$ adalah fungsi linear dari $PE_{pos}$ → memudahkan model memperhatikan **posisi relatif**.
- Paper juga mencoba *learned positional embedding*: hasil hampir sama (Tabel 3 baris E); sinusoidal dipilih karena mungkin dapat **mengekstrapolasi** ke kalimat yang lebih panjang daripada saat training.
- Paper menerapkan **dropout** pada jumlah embedding + PE (5.4); pada contoh ini dropout tidak aktif.

---

# 3.2 Attention: Query, Key, Value

> "An attention function can be described as mapping a query and a set of key-value pairs to an output … computed as a weighted sum of the values." (3.2)

$$\boxed{\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V} \qquad Q = XW^Q,\; K = XW^K,\; V = XW^V$$

| Peran | Analogi pencarian | Pertanyaan |
|---|---|---|
| **Query** $\mathbf{q}_i$ | Kata kunci yang diketik | "Informasi apa yang saya cari?" |
| **Key** $\mathbf{k}_j$ | Judul/indeks dokumen | "Informasi apa yang saya tawarkan?" |
| **Value** $\mathbf{v}_j$ | Isi dokumen | "Isi yang diberikan jika dipilih" |

**Mengapa dibagi** $\sqrt{d_k}$? (catatan kaki 4 paper) Jika komponen $\mathbf{q}, \mathbf{k}$ independen dengan rata-rata 0 dan varians 1, maka $\mathbf{q}\cdot\mathbf{k} = \sum_{i=1}^{d_k} q_i k_i$ memiliki rata-rata 0 dan **varians $d_k$**. Untuk $d_k$ besar, skor membesar → softmax 'jenuh' (hampir *one-hot*) → gradien sangat kecil.

*Additive attention* (Bahdanau) memakai jaringan feed-forward; dot-product jauh lebih cepat dalam praktik karena berupa perkalian matriks.

---

# Langkah 3 — 3.2.1 Proyeksi Q, K, V (Head 1)

$$W^Q_1 = \begin{bmatrix} 1&0\\0&1\\1&0\\0&1 \end{bmatrix}\quad W^K_1 = \begin{bmatrix} 0&1\\1&0\\0&1\\1&0 \end{bmatrix}\quad W^V_1 = \begin{bmatrix} 1&0\\0&1\\0&0\\1&1 \end{bmatrix} \;\Rightarrow\; \begin{aligned} \mathbf{q} &= (x_1{+}x_3,\; x_2{+}x_4)\\ \mathbf{k} &= (x_2{+}x_4,\; x_1{+}x_3)\\ \mathbf{v} &= (x_1{+}x_4,\; x_2{+}x_4) \end{aligned}$$

Baris "saya" $\mathbf{x} = (1, 0, 1, 1)$: $\mathbf{q} = (1{+}1,\; 0{+}1) = (2, 1)$, $\mathbf{k} = (1, 2)$, $\mathbf{v} = (1{+}1,\; 0{+}1) = (2, 1)$

Baris "suka" $\mathbf{x} = (0{,}841;\; 1{,}540;\; 0{,}010;\; 2)$: $\mathbf{q} = (0{,}851;\; 3{,}540)$, $\mathbf{v} = (2{,}841;\; 3{,}540)$

$$Q = \begin{bmatrix} 2&1\\ 0{,}851&3{,}540\\ 0{,}929&1{,}584 \end{bmatrix}\qquad K = \begin{bmatrix} 1&2\\ 3{,}540&0{,}851\\ 1{,}584&0{,}929 \end{bmatrix}\qquad V = \begin{bmatrix} 2&1\\ 2{,}841&3{,}540\\ 2{,}909&1{,}584 \end{bmatrix}$$

*(Bobot dipilih bilangan sederhana agar mudah dihitung; dalam praktik diinisialisasi acak lalu dipelajari.)*

---

# Langkah 4 — Skor $QK^\top / \sqrt{d_k}$

Baris "saya": $\mathbf{q}_1 = (2, 1)$ terhadap setiap key:
- $\mathbf{q}_1\cdot\mathbf{k}_1 = 2(1) + 1(2) = 4$
- $\mathbf{q}_1\cdot\mathbf{k}_2 = 2(3{,}540) + 1(0{,}851) = 7{,}932$
- $\mathbf{q}_1\cdot\mathbf{k}_3 = 2(1{,}584) + 1(0{,}929) = 4{,}097$

$$QK^\top = \begin{bmatrix} 4&7{,}932&4{,}097\\ 7{,}932&6{,}029&4{,}638\\ 4{,}097&4{,}638&2{,}943 \end{bmatrix}
\;\xrightarrow{\;\div\sqrt{2}\,=\,1{,}414\;}\;
S = \begin{bmatrix} 2{,}828&5{,}609&2{,}897\\ 5{,}609&4{,}263&3{,}280\\ 2{,}897&3{,}280&2{,}081 \end{bmatrix}$$

> Matriks skor berukuran $n \times n$: setiap token (baris = query) dibandingkan dengan **semua** token (kolom = key), termasuk dirinya sendiri.

---

# Langkah 4 (lanjutan) — Softmax per Baris

Baris "saya": $e^{2{,}828} = 16{,}919$; $e^{5{,}609} = 272{,}80$; $e^{2{,}897} = 18{,}115$; jumlah $= 307{,}84$

$$\alpha_{1\cdot} = \left(\tfrac{16{,}919}{307{,}84};\; \tfrac{272{,}80}{307{,}84};\; \tfrac{18{,}115}{307{,}84}\right) = (0{,}055;\; 0{,}886;\; 0{,}059)$$

| Baris (query) | $e^{s_{i1}}$ | $e^{s_{i2}}$ | $e^{s_{i3}}$ | Σ | $\alpha_{i\cdot}$ |
|---|---|---|---|---|---|
| saya | 16,919 | 272,80 | 18,115 | 307,84 | (0,055; 0,886; 0,059) |
| suka | 272,80 | 71,025 | 26,571 | 370,40 | (0,737; 0,192; 0,072) |
| kopi | 18,115 | 26,571 | 8,015 | 52,701 | (0,344; 0,504; 0,152) |

$$A^{(1)} = \begin{bmatrix} 0{,}055&0{,}886&0{,}059\\ 0{,}737&0{,}192&0{,}072\\ 0{,}344&0{,}504&0{,}152 \end{bmatrix} \quad (\text{tiap baris berjumlah } 1)$$

---

# Langkah 5 — Keluaran Head 1: $Z^{(1)} = A^{(1)}V$

Baris "saya" = rata-rata berbobot **semua value**:
$$\mathbf{z}_1 = 0{,}055\,(2;\,1) + 0{,}886\,(2{,}841;\,3{,}540) + 0{,}059\,(2{,}909;\,1{,}584) = (2{,}799;\; 3{,}286)$$

$$Z^{(1)} = \begin{bmatrix} 0{,}055&0{,}886&0{,}059\\ 0{,}737&0{,}192&0{,}072\\ 0{,}344&0{,}504&0{,}152 \end{bmatrix}\begin{bmatrix} 2&1\\ 2{,}841&3{,}540\\ 2{,}909&1{,}584 \end{bmatrix} = \begin{bmatrix} 2{,}799&3{,}286\\ 2{,}227&1{,}529\\ 2{,}562&2{,}370 \end{bmatrix}$$

![w:1000](images/p12_attention_manual.png)

---

# Langkah 6 — 3.2.2 Multi-Head Attention

> "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this." (3.2.2)

$$\text{MultiHead}(Q,K,V) = \text{Concat}(\text{head}_1, \ldots, \text{head}_h)\,W^O, \qquad \text{head}_i = \text{Attention}(QW_i^Q, KW_i^K, VW_i^V)$$

**Head 2** — proses Langkah 3–5 diulang dengan bobot lain:
$$W^Q_2 = \begin{bmatrix} 1&1\\0&0\\0&1\\1&0 \end{bmatrix}\; W^K_2 = \begin{bmatrix} 1&0\\1&0\\0&1\\0&1 \end{bmatrix}\; W^V_2 = \begin{bmatrix} 0&1\\1&0\\1&0\\0&1 \end{bmatrix}
\;\Rightarrow\;
A^{(2)} = \begin{bmatrix} 0{,}115&0{,}827&0{,}058\\ 0{,}043&0{,}695&0{,}262\\ 0{,}041&0{,}715&0{,}243 \end{bmatrix},\;
Z^{(2)} = \begin{bmatrix} 1{,}374&2{,}748\\ 1{,}016&2{,}823\\ 1{,}054&2{,}823 \end{bmatrix}$$

Head 1 membuat "suka" memperhatikan "saya" (0,737), sedangkan head 2 membuat "suka" memperhatikan dirinya (0,695) → **pola relasi yang berbeda**.

Paper: $h = 8$, $d_k = d_v = d_{model}/h = 64$ → biaya total mirip satu head berdimensi penuh.

---

# Langkah 6 (lanjutan) — Concat & Proyeksi $W^O$

$$\text{Concat} = [Z^{(1)} \,|\, Z^{(2)}] = \begin{bmatrix} 2{,}799&3{,}286&1{,}374&2{,}748\\ 2{,}227&1{,}529&1{,}016&2{,}823\\ 2{,}562&2{,}370&1{,}054&2{,}823 \end{bmatrix}, \qquad W^O = \tfrac{1}{2}\begin{bmatrix} 1&0&0&1\\0&1&1&0\\1&0&1&0\\0&1&0&1 \end{bmatrix}$$

Baris "saya", kolom 1: $\tfrac12(2{,}799 + 1{,}374) = 2{,}087$; kolom 2: $\tfrac12(3{,}286 + 2{,}748) = 3{,}017$; kolom 3: $\tfrac12(3{,}286 + 1{,}374) = 2{,}330$; kolom 4: $\tfrac12(2{,}799 + 2{,}748) = 2{,}774$

$$\text{MHA}(X) = \text{Concat}\cdot W^O = \begin{bmatrix} 2{,}087&3{,}017&2{,}330&2{,}774\\ 1{,}621&2{,}176&1{,}273&2{,}525\\ 1{,}808&2{,}596&1{,}712&2{,}693 \end{bmatrix} \in \mathbb{R}^{3 \times 4}$$

> $W^O \in \mathbb{R}^{h d_v \times d_{model}}$ mengembalikan dimensi ke $d_{model} = 4$ agar dapat dijumlahkan dengan **residual** $X$.

---

<!-- _class: small -->

# Bentuk Tensor & Kompleksitas Attention

Untuk *batch* $B$, panjang urutan $n$, $h$ head, $d_k = d_{model}/h$:

| Tahap | Bentuk tensor | Contoh kita ($B = 1$) |
|---|---|---|
| Input $X$ | $(B, n, d_{model})$ | $(1, 3, 4)$ |
| $Q, K, V$ setelah proyeksi & dipecah per head | $(B, h, n, d_k)$ | $(1, 2, 3, 2)$ |
| Skor $QK^\top$ dan $A$ | $(B, h, n, n)$ ← **kuadratik** terhadap $n$ | $(1, 2, 3, 3)$ |
| Keluaran per head → concat → $W^O$ | $(B, h, n, d_v) \to (B, n, d_{model})$ | $(1, 3, 4)$ |

**Contoh skala besar**: $n = 8{.}192$ token, $h = 32$ head, fp16 (2 byte) → matriks skor satu layer $= 32 \times 8192^2 \times 2$ byte $= 4$ GiB **per sampel** → alasan lahirnya **FlashAttention** (Bagian 7).

> Self-attention bersifat *permutation-equivariant*: menukar urutan token hanya menukar urutan baris keluaran. Karena itulah Langkah 2 (positional encoding) wajib.

---

# Langkah 7 — 3.1 Residual + Layer Normalization

> "The output of each sub-layer is $\text{LayerNorm}(x + \text{Sublayer}(x))$." (3.1)

$$\text{LN}(\mathbf{x}) = \gamma \odot \frac{\mathbf{x} - \mu}{\sqrt{\sigma^2 + \epsilon}} + \beta, \qquad \mu = \tfrac{1}{d}\textstyle\sum_i x_i, \quad \sigma^2 = \tfrac{1}{d}\textstyle\sum_i (x_i - \mu)^2$$

Baris "saya": $\mathbf{x} + \text{MHA} = (1;0;1;1) + (2{,}087;\,3{,}017;\,2{,}330;\,2{,}774) = (3{,}087;\; 3{,}017;\; 3{,}330;\; 3{,}774)$

| Langkah | Hasil |
|---|---|
| $\mu$ | $(3{,}087 + 3{,}017 + 3{,}330 + 3{,}774)/4 = 3{,}302$ |
| $\sigma^2$ | $(0{,}046 + 0{,}081 + 0{,}001 + 0{,}223)/4 = 0{,}088$ → $\sqrt{\sigma^2+\epsilon} = 0{,}296$ |
| $\text{LN}$ | $(3{,}087 - 3{,}302)/0{,}296 = -0{,}726$, dst. → $(-0{,}726;\; -0{,}962;\; 0{,}095;\; 1{,}593)$ |

$$H_1 = \text{LN}(X + \text{MHA}(X)) = \begin{bmatrix} -0{,}726&-0{,}962&0{,}095&1{,}593\\ -0{,}433&0{,}584&-1{,}391&1{,}240\\ 0{,}721&0{,}284&-1{,}706&0{,}701 \end{bmatrix}$$

*Residual (He dkk., 2016) memberi jalur gradien langsung; LayerNorm (Ba dkk., 2016) menormalkan per token, tidak bergantung batch.*

---

# Langkah 8 — 3.3 Position-wise Feed-Forward Network

$$\text{FFN}(\mathbf{x}) = \max(0,\; \mathbf{x}W_1 + \mathbf{b}_1)\,W_2 + \mathbf{b}_2 \qquad (\text{paper: } d_{ff} = 2048 = 4 d_{model})$$

Diterapkan **pada setiap token secara terpisah dan identik** (setara konvolusi kernel 1). Contoh: $W_1 = [\,I \mid -I\,] \in \mathbb{R}^{4\times8}$, $W_2 = \begin{bmatrix} P \\ -\tfrac12 I \end{bmatrix} \in \mathbb{R}^{8\times4}$ ($P$ = geser siklik), bias 0, sehingga
$$\text{FFN}(\mathbf{x}) = \big(\max(x_4,0),\, \max(x_1,0),\, \max(x_2,0),\, \max(x_3,0)\big) + \tfrac12\min(\mathbf{x}, 0)$$

Baris "saya" $\mathbf{h} = (-0{,}726;\; -0{,}962;\; 0{,}095;\; 1{,}593)$:

| | dim 1 | dim 2 | dim 3 | dim 4 |
|---|---|---|---|---|
| ReLU tergeser | $\max(1{,}593, 0) = 1{,}593$ | $\max(-0{,}726, 0) = 0$ | $\max(-0{,}962, 0) = 0$ | $\max(0{,}095, 0) = 0{,}095$ |
| $\tfrac12\min(\mathbf{h}, 0)$ | $-0{,}363$ | $-0{,}481$ | $0$ | $0$ |
| **FFN** | **1,230** | **−0,481** | **0** | **0,095** |

> MHA **mencampur informasi antar-token**; FFN **mengolah informasi di dalam setiap token** (dan memuat ≈ 2/3 parameter layer).

---

# Langkah 8 (lanjutan) — Add & Norm → Keluaran Encoder

$$\text{FFN}(H_1) = \begin{bmatrix} 1{,}230&-0{,}481&0&0{,}095\\ 1{,}023&0&-0{,}111&0\\ 0{,}701&0{,}721&-0{,}569&0 \end{bmatrix}
\quad
H_1 + \text{FFN}(H_1) = \begin{bmatrix} 0{,}504&-1{,}442&0{,}095&1{,}688\\ 0{,}590&0{,}584&-1{,}502&1{,}240\\ 1{,}421&1{,}005&-2{,}274&0{,}701 \end{bmatrix}$$

Baris "saya": $\mu = 0{,}211$, $\sigma^2 = 1{,}253$, $\sqrt{\sigma^2 + \epsilon} = 1{,}120$ → $(0{,}262;\; -1{,}477;\; -0{,}104;\; 1{,}319)$

$$\boxed{H_{enc} = \text{LN}\big(H_1 + \text{FFN}(H_1)\big) = \begin{bmatrix} 0{,}262&-1{,}477&-0{,}104&1{,}319\\ 0{,}350&0{,}344&-1{,}674&0{,}979\\ 0{,}828&0{,}543&-1{,}705&0{,}334 \end{bmatrix}}$$

> Satu **layer encoder** selesai: $X \to$ [MHA + Add & Norm] $\to$ [FFN + Add & Norm] $\to H_{enc}$. Paper menumpuk $N = 6$ layer identik (bobot berbeda tiap layer); keluaran layer terakhir menjadi **memori** bagi decoder.

---

# 3.2.3 Tiga Cara Attention Dipakai

| Jenis | Query dari | Key & Value dari | Mask |
|---|---|---|---|
| **Self-attention encoder** | layer encoder sebelumnya | layer encoder sebelumnya | tidak ada — setiap posisi melihat semua posisi |
| **Masked self-attention decoder** | layer decoder sebelumnya | layer decoder sebelumnya | posisi $i$ hanya melihat posisi $\le i$ |
| **Encoder–decoder (cross) attention** | layer decoder sebelumnya | **keluaran encoder** $H_{enc}$ | tidak ada — decoder melihat seluruh kalimat sumber |

**Decoder (3.1)**: $N = 6$ layer, masing-masing **tiga** sub-layer (masked self-attention, cross-attention, FFN), semuanya dengan residual + LayerNorm.

> "This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for position $i$ can depend only on the known outputs at positions less than $i$." (3.1)

Mask diimplementasikan dengan mengisi skor yang terlarang dengan $-\infty$ **sebelum softmax** → $e^{-\infty} = 0$.

---

# Langkah 9 — Input Decoder (*Shifted Right*)

Target **I like coffee** digeser satu posisi ke kanan dengan token awal `<bos>`:

| pos | Input decoder | Target yang harus diprediksi |
|---|---|---|
| 0 | `<bos>` | **I** |
| 1 | I | **like** |
| 2 | like | **coffee** |

Embedding (bobot $E$ yang sama) × 2 + PE posisi 0–2 (tabel Langkah 2):

$$Y = \begin{bmatrix} 0&0&1&-1\\ 1&-1&0&1\\ 0&1&1&0 \end{bmatrix} + \begin{bmatrix} 0&1&0&1\\ 0{,}841&0{,}540&0{,}010&1\\ 0{,}909&-0{,}416&0{,}020&1 \end{bmatrix} = \begin{bmatrix} 0&1&1&0\\ 1{,}841&-0{,}460&0{,}010&2\\ 0{,}909&0{,}584&1{,}020&1 \end{bmatrix}$$

*(Pada paper, target juga diakhiri `<eos>`; di sini dihilangkan agar ringkas.)*

---

# Langkah 9 (lanjutan) — Masked Self-Attention

Head 1 (rumus proyeksi sama seperti Langkah 3): $\mathbf{q} = (x_1{+}x_3,\, x_2{+}x_4)$ → $Q = \begin{bmatrix} 1&1\\1{,}851&1{,}540\\1{,}929&1{,}584 \end{bmatrix}$, $K = \begin{bmatrix} 1&1\\1{,}540&1{,}851\\1{,}584&1{,}929 \end{bmatrix}$, $V = \begin{bmatrix} 0&1\\3{,}841&1{,}540\\1{,}909&1{,}584 \end{bmatrix}$

$$\frac{QK^\top}{\sqrt 2} + M = \begin{bmatrix} 1{,}414&-\infty&-\infty\\ 2{,}398&4{,}033&-\infty\\ 2{,}484&4{,}175&4{,}321 \end{bmatrix}
\xrightarrow{\text{softmax}}
A^{(1)}_{dec} = \begin{bmatrix} 1&0&0\\ 0{,}163&0{,}837&0\\ 0{,}079&0{,}427&0{,}494 \end{bmatrix}$$

Baris 2 ("I"): $e^{2{,}398} = 11{,}005$, $e^{4{,}033} = 56{,}428$, $e^{-\infty} = 0$ → $(11{,}005;\, 56{,}428)/67{,}432 = (0{,}163;\; 0{,}837;\; 0)$

---

# Langkah 9 (lanjutan) — Masked Self-Attention

Baris 1 (`<bos>`) hanya dapat melihat dirinya → bobot 1 → $\mathbf{z}_1 = \mathbf{v}_1 = (0, 1)$.

Head 2 → $A^{(2)}_{dec}$ baris 2–3: $(0{,}086;\, 0{,}914;\, 0)$ dan $(0{,}065;\, 0{,}429;\, 0{,}506)$. Concat, $W^O$, Add & Norm:

$$G_1 = \text{LN}(Y + \text{MaskedMHA}(Y)) = \begin{bmatrix} -0{,}277&0{,}277&1{,}387&-1{,}387\\ 0{,}285&-0{,}464&-1{,}268&1{,}448\\ -0{,}321&-0{,}177&-1{,}119&1{,}617 \end{bmatrix}$$


---

# Langkah 10 — Cross-Attention (Encoder–Decoder)

Query dari **decoder** ($G_1$), key & value dari **encoder** ($H_{enc}$), head 1:

$$Q = G_1W^Q_1 = \begin{bmatrix} 1{,}109&-1{,}109\\ -0{,}983&0{,}983\\ -1{,}440&1{,}440 \end{bmatrix}\quad K = H_{enc}W^K_1 = \begin{bmatrix} -0{,}158&0{,}158\\ 1{,}323&-1{,}323\\ 0{,}877&-0{,}877 \end{bmatrix}\quad V = H_{enc}W^V_1 = \begin{bmatrix} 1{,}581&-0{,}158\\ 1{,}329&1{,}323\\ 1{,}162&0{,}877 \end{bmatrix}$$

Baris 3 (query "like", akan memprediksi "coffee"): $\mathbf{q} = (-1{,}440;\; 1{,}440)$
- skor ke saya: $(-1{,}440)(-0{,}158) + 1{,}440(0{,}158) = 0{,}454 \to /\sqrt2 = 0{,}321$
- ke suka: $-3{,}810 \to -2{,}694$; ke kopi: $-2{,}525 \to -1{,}786$
- softmax: $(1{,}378;\; 0{,}068;\; 0{,}168)/1{,}614 = (0{,}854;\; 0{,}042;\; 0{,}104)$

---

# Langkah 10 — Cross-Attention (Encoder–Decoder)


| Query decoder | Head 1 → (saya, suka, kopi) | Head 2 → (saya, suka, kopi) |
|---|---|---|
| `<bos>` | (0,061; 0,627; 0,311) | (0,971; 0,023; 0,006) |
| I | (0,733; 0,093; 0,174) | (0,005; 0,213; **0,781**) |
| like | (0,854; 0,042; 0,104) | (0,005; 0,212; **0,783**) |

> Matriks skor cross-attention berukuran $n_{tgt} \times n_{src}$. Idealnya saat memprediksi "coffee" model memberi bobot besar pada "kopi" — **head 2** sudah melakukannya (0,783), head 1 belum. Bobot ini **belum dilatih**; training yang akan membentuk pola penyelarasan (*alignment*) yang benar.

---

# Langkah 10–11 — Add & Norm, FFN Decoder → $D$

Setelah concat dan $W^O$:
$$G_2 = \text{LN}(G_1 + \text{CrossMHA}(G_1, H_{enc})) = \begin{bmatrix} -1{,}243&1{,}243&0{,}675&-0{,}675\\ 0{,}009&-0{,}120&-1{,}355&1{,}466\\ -0{,}321&0{,}026&-1{,}241&1{,}535 \end{bmatrix}$$

FFN yang sama (Langkah 8), baris 3: $\big(\max(1{,}535,0),\, 0,\, \max(0{,}026,0),\, 0\big) + \tfrac12(-0{,}321;\, 0;\, -1{,}241;\, 0) = (1{,}375;\; 0;\; -0{,}594;\; 0)$, kemudian Add & Norm:

$$\boxed{D = \text{LN}(G_2 + \text{FFN}(G_2)) = \begin{bmatrix} -1{,}436&0{,}685&1{,}146&-0{,}394\\ 0{,}893&-0{,}246&-1{,}534&0{,}887\\ 0{,}664&-0{,}131&-1{,}570&1{,}037 \end{bmatrix}}$$

> Setiap baris $D$ adalah representasi akhir untuk **memprediksi token berikutnya** pada posisi tersebut. Satu layer decoder selesai (paper: $N = 6$).

---

# Langkah 12 — 3.4 Linear + Softmax

Lapisan linear memakai **bobot embedding yang sama** (*weight tying*): $\text{logit} = D E^\top \in \mathbb{R}^{3 \times 8}$, lalu softmax.

Baris 3 ($\mathbf{d}_3 = (0{,}664;\, -0{,}131;\, -1{,}570;\, 1{,}037)$), contoh token *coffee* $\mathbf{e} = (0{,}5;\, 0{,}5;\, -0{,}5;\, -0{,}5)$:
$$z_{coffee} = 0{,}332 - 0{,}065 + 0{,}785 - 0{,}518 = 0{,}534$$

| Token | `<bos>` | `<eos>` | saya | suka | kopi | I | like | **coffee** |
|---|---|---|---|---|---|---|---|---|
| logit $z$ | −1,304 | 0,186 | −0,388 | 0,453 | 1,052 | 0,916 | −0,851 | 0,534 |
| $e^{z}$ | 0,272 | 1,205 | 0,679 | 1,573 | 2,864 | 2,499 | 0,427 | 1,705 |
| $p$ ($\Sigma e^z = 11{,}223$) | 0,024 | 0,107 | 0,060 | 0,140 | **0,255** | 0,223 | 0,038 | **0,152** |

---

# Langkah 12 — 3.4 Linear + Softmax

**Semua posisi** (peluang terbesar | peluang target):

| Posisi (input) | Prediksi argmax | $p(\text{target})$ |
|---|---|---|
| 1 (`<bos>`) | like (0,270) | $p(\text{I}) = 0{,}031$ |
| 2 (I) | kopi (0,258) | $p(\text{like}) = 0{,}036$ |
| 3 (like) | kopi (0,255) | $p(\text{coffee}) = 0{,}152$ |

> Model **belum dilatih** → prediksi salah. Bagian 5 menunjukkan bagaimana loss mengukur kesalahan ini dan memulai perbaikan bobot.

---

<!-- _class: small -->

# Skala Paper: Jumlah Parameter Satu Layer Encoder

Transformer **base**: $d_{model} = 512$, $h = 8$, $d_{ff} = 2048$, $N = 6$

| Komponen | Rumus | Jumlah |
|---|---|---|
| MHA: $W^Q, W^K, W^V, W^O$ + bias | $4 \times (512 \times 512 + 512)$ | 1.050.624 |
| FFN: $W_1, \mathbf{b}_1$ | $512 \times 2048 + 2048$ | 1.050.624 |
| FFN: $W_2, \mathbf{b}_2$ | $2048 \times 512 + 512$ | 1.049.088 |
| 2 × LayerNorm ($\gamma, \beta$) | $2 \times 2 \times 512$ | 2.048 |
| **Total per layer** | | **3.152.384** |
| **6 layer encoder** | | **18.914.304** |

- FFN ≈ **2/3** parameter setiap layer — bukan attention!
- Bandingkan contoh kita: MHA $= 3 \times 2 \times (4\times2) + 4\times4 = 64$, FFN $= 4\times8 + 8\times4 = 64$, embedding $= 8\times4 = 32$.
- Model base total ≈ **65 juta** parameter; model *big* ≈ **213 juta** (Tabel 3 paper).

---

<!-- _class: divider -->

# Bagian 4 — Mengapa Self-Attention? (4)

---

# 4 Tiga Kriteria Perbandingan

Paper membandingkan layer self-attention, rekuren, dan konvolusi berdasarkan: (1) **kompleksitas komputasi per layer**, (2) **operasi sekuensial minimum** (tingkat paralelisme), (3) **panjang lintasan maksimum** antar dua posisi (semakin pendek, semakin mudah mempelajari dependensi jarak jauh).

| Jenis layer | Kompleksitas per layer | Operasi sekuensial | Panjang lintasan maks. |
|---|---|---|---|
| Self-attention | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| Rekuren | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| Konvolusi (kernel $k$) | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k n)$ |
| Self-attention terbatas (jendela $r$) | $O(r \cdot n \cdot d)$ | $O(1)$ | $O(n/r)$ |

*Sumber: Vaswani dkk. (2017), Tabel 1.*

---

# 4 Tiga Kriteria Perbandingan

**Hitung ** — kalimat $n = 50$ token, $d = 512$:
- Self-attention: $n^2 d = 2.500 \times 512 = 1{.}280{.}000$
- Rekuren: $n d^2 = 50 \times 262.144 = 13{.}107{.}200$ → self-attention ≈ **10× lebih murah** karena $n < d$

> Self-attention lebih cepat selama **$n < d$** — umumnya benar untuk kalimat. Untuk urutan sangat panjang, biaya $n^2$ menjadi masalah (lihat Bagian 7). Bonus: pola attention dapat **diinterpretasi**.

---

<!-- _class: divider -->

# Bagian 5 — Training (5)

---

<!-- _class: small -->

# 5.1–5.3 Data, Hardware, Optimizer

| Komponen | Nilai (Vaswani dkk., 2017) |
|---|---|
| Data | WMT 2014 EN–DE ≈ 4,5 juta pasangan kalimat (BPE ≈ 37.000 token bersama); EN–FR 36 juta kalimat (32.000 word-piece) |
| Batching | Pasangan dikelompokkan menurut panjang; tiap batch ≈ 25.000 token sumber + 25.000 token target |
| Hardware | 1 mesin, 8 GPU NVIDIA P100; base: 0,4 detik/step × 100.000 step = **12 jam**; big: 1,0 detik/step × 300.000 step = **3,5 hari** |
| Optimizer | Adam, $\beta_1 = 0{,}9$, $\beta_2 = 0{,}98$, $\epsilon = 10^{-9}$ |
| Learning rate | $lr = d_{model}^{-0{,}5} \cdot \min(step^{-0{,}5},\; step \cdot warmup^{-1{,}5})$, $warmup = 4000$ |

**Hitung manual learning rate** ($d_{model} = 512$ → $512^{-0{,}5} = 0{,}0442$):

| step | $step^{-0{,}5}$ | $step \cdot 4000^{-1{,}5}$ | $lr$ |
|---|---|---|---|
| 1.000 | 0,0316 | 0,0040 | $0{,}0442 \times 0{,}0040 = 1{,}75 \times 10^{-4}$ (naik linear) |
| 4.000 (puncak) | 0,0158 | 0,0158 | $6{,}99 \times 10^{-4}$ |
| 16.000 | 0,0079 | 0,0632 | $3{,}49 \times 10^{-4}$ (turun $\propto 1/\sqrt{step}$) |
| 100.000 | 0,0032 | 0,3953 | $1{,}40 \times 10^{-4}$ |

---

# Langkah 13 — Loss Cross-Entropy (Teacher Forcing)

**Teacher forcing**: input decoder adalah target yang digeser (Langkah 9), bukan prediksi model. Berkat causal mask, **ketiga posisi dilatih paralel** dalam satu *forward pass*:

$$\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T} \log P(y_t \mid y_{<t}, \mathbf{x})$$

Dari tabel Langkah 12:

| Posisi | Target | $p(\text{target})$ | $-\ln p$ |
|---|---|---|---|
| 1 | I | 0,031 | 3,483 |
| 2 | like | 0,036 | 3,337 |
| 3 | coffee | 0,152 | 1,884 |
| | | **Rata-rata** | $\mathcal{L} = \mathbf{2{,}901}$ |

Pembanding: menebak acak dari 8 token → $-\ln(1/8) = 2{,}079$. Model kita **lebih buruk dari tebakan acak** — wajar karena bobot belum dilatih. *Perplexity* $= e^{\mathcal{L}} = e^{2{,}901} = 18{,}2$.

---

# Langkah 13 (lanjutan) — Gradien Awal Backpropagation

Untuk softmax + cross-entropy, gradien terhadap logit sangat sederhana:
$$\frac{\partial \mathcal{L}_t}{\partial z_k} = p_k - y_k \qquad (y = \text{one-hot target})$$

Posisi 3 (target *coffee*):

| Token | `<bos>` | `<eos>` | saya | suka | kopi | I | like | **coffee** |
|---|---|---|---|---|---|---|---|---|
| $p_k$ | 0,024 | 0,107 | 0,060 | 0,140 | 0,255 | 0,223 | 0,038 | 0,152 |
| $y_k$ | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| $p_k - y_k$ | 0,024 | 0,107 | 0,060 | 0,140 | 0,255 | 0,223 | 0,038 | **−0,848** |

- Gradien negatif → logit *coffee* akan **dinaikkan**; logit token lain (terutama *kopi* 0,255 dan *I* 0,223) **diturunkan**.
- Gradien ini mengalir mundur melalui $E$, FFN, cross-attention, ..., hingga embedding — semua bobot pada Langkah 1–12 diperbarui oleh Adam dengan $lr$ dari jadwal warmup.

---

# 5.4 Regularisasi: Dropout & Label Smoothing

**Residual dropout** ($P_{drop} = 0{,}1$): diterapkan pada keluaran setiap sub-layer **sebelum** dijumlahkan dengan residual dan dinormalisasi, serta pada jumlah embedding + PE.

**Label smoothing** ($\epsilon_{ls} = 0{,}1$, Szegedy dkk., 2016): target tidak lagi one-hot 100%:
$$y'_k = (1 - \epsilon)\,y_k + \frac{\epsilon}{|V|} \;\Rightarrow\; y'_{coffee} = 0{,}9 + \tfrac{0{,}1}{8} = 0{,}9125, \qquad y'_{lain} = \tfrac{0{,}1}{8} = 0{,}0125$$

Posisi 3: $\ln p = (-3{,}722;\, -2{,}232;\, -2{,}806;\, -1{,}965;\, -1{,}366;\, -1{,}502;\, -3{,}269;\, -1{,}884)$
$$\mathcal{L}_{ls} = -\textstyle\sum_k y'_k \ln p_k = 0{,}9125(1{,}884) + 0{,}0125(3{,}722 + 2{,}232 + 2{,}806 + 1{,}965 + 1{,}366 + 1{,}502 + 3{,}269) = \mathbf{1{,}930}$$

> "This hurts perplexity, as the model learns to be more unsure, but improves accuracy and BLEU score." (5.4) — model dicegah terlalu yakin.

---

<!-- _class: divider -->

# Bagian 6 — Hasil, Variasi Model & Kesimpulan (6–7)

---

# Langkah 14 — Inferensi: Decoding Autoregresif

Saat inferensi tidak ada target: decoder menghasilkan **satu token per langkah**, lalu token itu dimasukkan kembali.

| Langkah | Input decoder | Keluaran (greedy = argmax) |
|---|---|---|
| 1 | `<bos>` | token $\hat y_1$ |
| 2 | `<bos>` $\hat y_1$ | token $\hat y_2$ |
| ⋮ | ⋮ | berhenti saat `<eos>` atau panjang maks. |

Pada model kita yang belum dilatih: langkah 1 → **like** ($p = 0{,}270$), padahal seharusnya **I** → kesalahan awal ikut terbawa ke langkah berikutnya.

**Pengaturan inferensi paper (6.1)**:
- **Beam search** ukuran 4, *length penalty* $\alpha = 0{,}6$ (bukan greedy)
- Panjang keluaran maksimum = panjang input + 50, berhenti lebih awal bila memungkinkan
- **Checkpoint averaging**: rata-rata 5 checkpoint terakhir (base) atau 20 (big)

---

<!-- _class: small -->

# 6.1 Hasil: Terjemahan Mesin WMT 2014

| Model | BLEU EN–DE | BLEU EN–FR | Biaya training EN–DE (FLOP) |
|---|---|---|---|
| ByteNet | 23,75 | — | — |
| GNMT + RL | 24,6 | 39,92 | $2{,}3 \times 10^{19}$ |
| ConvS2S | 25,16 | 40,46 | $9{,}6 \times 10^{18}$ |
| ConvS2S Ensemble | 26,36 | **41,29** | $7{,}7 \times 10^{19}$ |
| **Transformer (base)** | 27,3 | 38,1 | $\mathbf{3{,}3 \times 10^{18}}$ |
| **Transformer (big)** | **28,4** | 41,0 | $2{,}3 \times 10^{19}$ |

*Sumber: Vaswani dkk. (2017), Tabel 2.*

**Hitung manual biaya training** — paper: FLOP ≈ waktu × jumlah GPU × kapasitas GPU (P100 = 9,5 TFLOPS):
- Base: $12 \text{ jam} \times 3600 \times 8 \times 9{,}5\times10^{12} = 3{,}28 \times 10^{18}$ ✓
- Big: $3{,}5 \text{ hari} \times 86.400 \times 8 \times 9{,}5\times10^{12} = 2{,}30 \times 10^{19}$ ✓

> Transformer big unggul **> 2 BLEU** atas model terbaik sebelumnya (termasuk ensemble) pada EN–DE; model base pun sudah melampaui semua model sebelumnya dengan biaya jauh lebih kecil.

---

<!-- _class: small -->

# 6.2 Variasi Model: Komponen Mana yang Penting?

Diuji pada EN–DE dev (newstest2013), dibandingkan model base (BLEU 25,8):

| Baris | Perubahan | BLEU | Pelajaran |
|---|---|---|---|
| (A) | $h = 1$ ($d_k = 512$) | 24,9 | Satu head **0,9 BLEU lebih buruk** |
| (A) | $h = 4 / 16 / 32$ | 25,5 / 25,8 / 25,4 | Terlalu banyak head juga menurunkan kualitas |
| (B) | $d_k = 16$ / $32$ | 25,1 / 25,4 | $d_k$ terlalu kecil merugikan |
| (C) | $N = 2$ / $N = 8$ | 23,7 / 25,5 | Kedalaman penting |
| (C) | $d_{model} = 1024$ / $d_{ff} = 4096$ | 26,0 / 26,2 | **Model lebih besar lebih baik** |
| (D) | $P_{drop} = 0{,}0$ | 24,6 | **Dropout sangat membantu** |
| (E) | Learned positional embedding | 25,7 | ≈ sinusoidal |
| big | $d_{model} = 1024$, $d_{ff} = 4096$, $h = 16$, $P_{drop} = 0{,}3$, 300K step | **26,4** | 213 juta parameter |

*Sumber: Vaswani dkk. (2017), Tabel 3.*

---

# 7 Kesimpulan Paper

1. Transformer adalah **model transduksi pertama yang sepenuhnya berbasis attention**, menggantikan layer rekuren pada arsitektur encoder–decoder dengan **multi-head self-attention**.
2. Untuk terjemahan, Transformer dapat dilatih **jauh lebih cepat** daripada arsitektur berbasis RNN atau CNN.
3. Mencapai *state of the art* baru pada WMT 2014 EN–DE dan EN–FR; pada EN–DE bahkan mengungguli semua ensemble sebelumnya.

**Rencana penulis** (7) — dan yang benar-benar terjadi setelahnya:

| Rencana di paper (2017) | Realisasi |
|---|---|
| Menerapkan ke modalitas selain teks: gambar, audio, video | ViT, Whisper, model multimodal (Bagian 7) |
| Attention lokal/terbatas untuk input besar | Sliding window, Swin, FlashAttention |
| Membuat generasi tidak terlalu sekuensial | Speculative decoding, model non-autoregresif |

---

<!-- _class: divider -->

# Bagian 7 — Setelah 2017: Perkembangan, Aplikasi, Implementasi

---

# Tiga Keluarga Transformer

| | **Encoder-only** | **Decoder-only** | **Encoder–decoder** |
|---|---|---|---|
| Bagian dari paper | Tumpukan encoder (Langkah 1–8) | Tumpukan decoder **tanpa** cross-attention | Arsitektur lengkap (Langkah 1–12) |
| Attention | Dua arah (*bidirectional*) | Kausal (kiri→kanan) | Encoder dua arah + decoder kausal |
| Objektif pretraining | *Masked LM*: tebak 15% token yang ditutup | *Causal LM*: tebak token berikutnya | *Span corruption* / denoising |
| Contoh | **BERT** (2019), RoBERTa, IndoBERT | **GPT** (2018–), Llama, Mistral, Qwen, DeepSeek | **T5** (2020), BART, mT5, Whisper |
| Kekuatan | Pemahaman: klasifikasi, NER, *embedding* | Generasi teks, *chat*, kode, penalaran | Seq2seq: terjemahan, ringkasan, speech-to-text |

> Hampir semua LLM populer saat ini adalah **decoder-only**: satu objektif sederhana (next-token prediction) yang dapat diskalakan pada data teks berukuran sangat besar, lalu disesuaikan lewat *instruction tuning* dan *preference tuning* (RLHF/DPO).

---

# Strategi Decoding Selain Beam Search

Model bahasa modern umumnya memakai **sampling**. Contoh: logit posisi 3 dari Langkah 12.

**Temperature** $p = \text{softmax}(\mathbf{z}/T)$ (empat token teratas ditampilkan):

| $T$ | kopi | I | coffee | suka | Karakter |
|---|---|---|---|---|---|
| 0,5 | 0,373 | 0,284 | 0,132 | 0,112 | Tajam, mendekati greedy |
| 1,0 | 0,255 | 0,223 | 0,152 | 0,140 | Distribusi asli |
| 2,0 | 0,190 | 0,177 | 0,146 | 0,140 | Lebih seragam, lebih beragam |

**Top-p / nucleus** (Holtzman dkk., 2020), $p = 0{,}8$: urutkan peluang → kumulatif kopi 0,255 → I 0,478 → coffee 0,630 → suka 0,770 → `<eos>` **0,877 ≥ 0,8** → sampling hanya dari 5 token tersebut setelah dinormalisasi ulang ($\div 0{,}877$).

**Top-k**: sampling dari $k$ token teratas saja.

![w:700](images/p12_temperature.png)

---

<!-- _class: small -->

# Dari Transformer 2017 ke Blok LLM Modern

![w:760](images/p12_modern_block.png)

| Komponen | Paper 2017 | Praktik umum LLM modern | Alasan |
|---|---|---|---|
| Posisi LayerNorm | Post-LN (Langkah 7) | **Pre-Norm** (Xiong dkk., 2020) | Training lebih stabil, warmup tidak sekritis Post-LN |
| Normalisasi | LayerNorm | **RMSNorm** | Lebih sederhana & cepat |
| Aktivasi FFN | ReLU (Langkah 8) | **SwiGLU** (Shazeer, 2020) | Kualitas lebih baik pada jumlah parameter setara |
| Posisi | Sinusoidal absolut (Langkah 2) | **RoPE** (Su dkk., 2021) | Relatif, ekstrapolasi konteks lebih baik |
| Attention | MHA (Langkah 6) | **GQA** (Ainslie dkk., 2023) | KV cache jauh lebih kecil |

*Contoh: Llama 2 & Llama 3 memakai RMSNorm, SwiGLU, RoPE; GQA dipakai Llama 2 70B dan seluruh ukuran Llama 3.*

---

# RMSNorm & Pre-Norm pada Contoh Berjalan

**RMSNorm** (Zhang & Sennrich, 2019) membuang pengurangan rata-rata dan $\beta$:
$$\text{RMSNorm}(\mathbf{x}) = \gamma \odot \frac{\mathbf{x}}{\sqrt{\tfrac{1}{d}\sum_i x_i^2 + \epsilon}}$$

Vektor yang sama dengan Langkah 7: $\mathbf{x} = (3{,}087;\; 3{,}017;\; 3{,}330;\; 3{,}774)$
- $\text{RMS} = \sqrt{(3{,}087^2 + 3{,}017^2 + 3{,}330^2 + 3{,}774^2)/4} = \sqrt{10{,}989} = 3{,}315$
- $\text{RMSNorm}(\mathbf{x}) = (0{,}931;\; 0{,}910;\; 1{,}004;\; 1{,}138)$
- Bandingkan LayerNorm (Langkah 7): $(-0{,}726;\; -0{,}962;\; 0{,}095;\; 1{,}593)$ — LN memusatkan ke rata-rata 0, RMSNorm hanya menyamakan skala.

**Pre-Norm** mengubah urutan Langkah 7:
$$\text{Post-LN (paper)}: \; \mathbf{x} \leftarrow \text{LN}(\mathbf{x} + f(\mathbf{x})) \qquad\qquad \text{Pre-Norm}: \; \mathbf{x} \leftarrow \mathbf{x} + f(\text{LN}(\mathbf{x}))$$

> Pada Pre-Norm, jalur residual $\mathbf{x}$ tidak pernah dinormalisasi → gradien mengalir lebih lancar melalui puluhan hingga ratusan layer.

---

# RoPE: Rotary Position Embedding

Ide (Su dkk., 2021): ganti PE yang **dijumlahkan** (Langkah 2) dengan **rotasi** query/key sebesar sudut sebanding posisi:
$$R(m\theta) = \begin{bmatrix} \cos m\theta & -\sin m\theta \\ \sin m\theta & \cos m\theta \end{bmatrix}, \qquad \mathbf{q}'_m = R(m\theta)\,\mathbf{q}, \quad \mathbf{k}'_n = R(n\theta)\,\mathbf{k}$$

Karena $R(a)^\top R(b) = R(b-a)$: $\;\mathbf{q}'_m \cdot \mathbf{k}'_n = \mathbf{q}^\top R\big((n-m)\theta\big)\,\mathbf{k}$ → **hanya bergantung pada jarak relatif**.

**Contoh berjalan**: query & key "saya" dari Langkah 3, $\mathbf{q} = (2, 1)$, $\mathbf{k} = (1, 2)$, $\theta = 0{,}5$:

| Posisi query $m$, key $n$ | $n - m$ | $\mathbf{q}'_m \cdot \mathbf{k}'_n$ |
|---|---|---|
| (0, 0), (1, 1) | 0 | **4,000** (= $\mathbf{q}\cdot\mathbf{k}$ biasa) |
| (0, 2), (3, 5), (10, 12) | 2 | **−0,363** |
| (2, 0) | −2 | 4,686 |

Pada $d_k$ dimensi: $d_k/2$ pasangan dengan frekuensi $\theta_i = 10000^{-2i/d_k}$ — mirip PE sinusoidal paper.

---

<!-- _class: small -->

# KV Cache & Grouped-Query Attention

Saat decoding (Langkah 14), **K dan V** token lama tidak berubah → disimpan (*KV cache*) agar tidak dihitung ulang:
$$\text{KV per token} = 2 \times n_{layer} \times n_{kv\text{-}head} \times d_{head} \times \text{byte}$$

| Model (fp16, 2 byte) | $n_{layer}$ | Head query | Head KV | $d_{head}$ | KV per token | Konteks | KV per urutan |
|---|---|---|---|---|---|---|---|
| **Contoh kita** | 1 | 2 | 2 | 2 | $2 \cdot 1 \cdot 2 \cdot 2 \cdot 2$ = **16 byte** | 3 | 48 byte |
| Llama 2 7B (MHA) | 32 | 32 | 32 | 128 | $2 \cdot 32 \cdot 32 \cdot 128 \cdot 2$ = **512 KiB** | 4.096 | **2 GiB** |
| Llama 3 8B (GQA) | 32 | 32 | **8** | 128 | $2 \cdot 32 \cdot 8 \cdot 128 \cdot 2$ = **128 KiB** | 8.192 | **1 GiB** |

| Varian | Head KV | Ukuran cache |
|---|---|---|
| **MHA** (paper 2017) | $= h$ | 1× |
| **MQA** (Shazeer, 2019) | 1 | $1/h$ — tercepat, kualitas bisa turun |
| **GQA** (Ainslie dkk., 2023) | $g$ kelompok ($1 < g < h$) | $g/h$ — kompromi kualitas–kecepatan |
| **MLA** (DeepSeek-V2, 2024) | KV dikompresi ke vektor laten berdimensi rendah | lebih kecil lagi |

> Pada inferensi LLM, **memori KV cache** — bukan jumlah FLOP — sering menjadi pembatas jumlah pengguna dan panjang konteks.

---

# FlashAttention: Attention Sadar-Hardware

**Masalah**: implementasi standar menulis matriks $n \times n$ (skor $S$ dan $A$ pada Langkah 4) ke memori GPU (HBM) yang lambat. Untuk konteks panjang, waktu didominasi **perpindahan data**, bukan perhitungan.

**FlashAttention** (Dao dkk., 2022):
- Memecah $Q, K, V$ menjadi **blok** (*tiling*) yang muat di SRAM on-chip yang cepat
- Menghitung softmax secara **bertahap** (*online softmax*): menyimpan maksimum dan jumlah sementara, lalu mengoreksi hasil saat blok baru datang — perluasan dari trik "kurangi maksimum" di Bagian 2
- Tidak pernah menyimpan matriks $n \times n$ penuh → memori **linear** $O(n)$
- Hasil **eksak** (bukan aproksimasi) dan lebih cepat; FlashAttention-2 (Dao, 2023) dan FlashAttention-3 (2024) mengoptimalkan GPU generasi baru

Di PyTorch ≥ 2.0 tersedia lewat `torch.nn.functional.scaled_dot_product_attention`, yang otomatis memilih kernel efisien bila tersedia.

---

# Mixture of Experts (MoE)

Ganti satu FFN (Langkah 8) dengan $E$ **expert** (FFN) + **router**; tiap token hanya diproses $k$ expert:
$$\mathbf{y} = \sum_{i \in \text{Top-}k(\mathbf{g})} \text{softmax}(\mathbf{g}_{\text{Top-}k})_i \; \text{FFN}_i(\mathbf{x}), \qquad \mathbf{g} = \mathbf{x}W_g$$

**Contoh berjalan** — token "kopi" dari $H_{enc}$: $\mathbf{x} = (0{,}828;\; 0{,}543;\; -1{,}705;\; 0{,}334)$, 4 expert, $k = 2$, $W_g = I$ (agar sederhana) → $\mathbf{g} = \mathbf{x}$
1. Top-2: expert 1 ($0{,}828$) dan expert 2 ($0{,}543$)
2. Bobot: $\text{softmax}(0{,}828;\; 0{,}543) = \left(\frac{1}{1 + e^{-0{,}285}},\; \cdot\right) = (0{,}571;\; 0{,}429)$
3. $\mathbf{y} = 0{,}571\,\text{FFN}_1(\mathbf{x}) + 0{,}429\,\text{FFN}_2(\mathbf{x})$ — expert 3 dan 4 **tidak dihitung**

| Model | Expert | Aktif per token | Total vs aktif |
|---|---|---|---|
| Switch Transformer (Fedus dkk., 2022) | hingga 2.048 | 1 | — |
| Mixtral 8x7B (Jiang dkk., 2024) | 8 | 2 | 47 miliar total, 13 miliar aktif |

> MoE menaikkan **kapasitas** (total parameter) tanpa menaikkan biaya komputasi per token secara proporsional. Tantangan: **load balancing** antar-expert.

---

<!-- _class: small -->

# Scaling Laws & Tren Terkini

Tabel 3 paper sudah menunjukkan "model lebih besar lebih baik". **Scaling laws** (Kaplan dkk., 2020): loss turun mengikuti *power law* terhadap parameter $N$, data $D$, dan komputasi $C$. **Chinchilla** (Hoffmann dkk., 2022): untuk anggaran komputasi tetap, optimal $D \approx 20N$ token.

**Hitung manual**: model $N = 7 \times 10^9$ parameter → $D \approx 20 \times 7 \times 10^9 = 1{,}4 \times 10^{11}$ token. Komputasi training $C \approx 6ND = 6 \times 7\times10^9 \times 1{,}4\times10^{11} = 5{,}9 \times 10^{21}$ FLOP — sekitar 256× biaya Transformer big ($2{,}3 \times 10^{19}$).

| Tren | Contoh |
|---|---|
| Training jauh melampaui "Chinchilla-optimal" agar inferensi murah | Llama 3 8B dilatih pada ±15 triliun token |
| Konteks panjang | RoPE scaling, FlashAttention, KV cache terkompresi |
| MoE skala besar | Mixtral, DeepSeek-V3 (671 miliar total, 37 miliar aktif) |
| Multimodal | Teks + gambar + audio dalam satu Transformer |
| *Reasoning* / *test-time compute* | Model menghasilkan rantai penalaran lebih panjang sebelum menjawab |
| Alternatif/hibrida attention | State space model **Mamba** (Gu & Dao, 2023); hibrida attention + SSM |

> Arsitektur inti hampir tidak berubah sejak 2017 — kemajuan terbesar berasal dari **skala, data, efisiensi, dan cara training**.

---

# Vision Transformer (ViT)

Mewujudkan rencana 7 paper (modalitas gambar): **gambar = urutan patch** (Dosovitskiy dkk., 2021).

**Hitung manual** (ViT-B/16, input $224 \times 224 \times 3$):

| Langkah | Perhitungan | Hasil | Padanan contoh berjalan |
|---|---|---|---|
| Jumlah patch | $(224/16) \times (224/16) = 14 \times 14$ | **196** patch | jumlah token $n$ |
| Dimensi patch mentah | $16 \times 16 \times 3$ | **768** nilai | — |
| Proyeksi linear ke $d_{model}$ | $768 \to 768$ | token patch | Langkah 1 (embedding) |
| Tambah token `[CLS]` | $196 + 1$ | **197** token | — |
| + positional embedding (dipelajari) | | | Langkah 2 |
| 12 layer encoder, 12 head | | ≈ 86 juta parameter | Langkah 3–8 |
| Klasifikasi | MLP pada keluaran `[CLS]` | | Langkah 12 |

- Dengan data pretraining **besar** (ImageNet-21k, JFT-300M), ViT menyaingi/mengungguli CNN; pada data kecil CNN masih kuat karena memiliki *inductive bias* lokalitas.
- Turunan: **Swin Transformer** (attention dalam jendela lokal — realisasi "restricted self-attention" 4), DeiT, DINOv2, SAM.

---

<!-- _class: small -->

# Transformer di Berbagai Domain

| Domain | Model | Cara memakai Transformer |
|---|---|---|
| **NLP — pemahaman** | BERT, IndoBERT | Encoder; *fine-tune* untuk sentimen, NER, QA |
| **NLP — generasi / chat** | GPT, Llama, Claude, Gemini | Decoder-only + instruction & preference tuning |
| **Terjemahan / ringkasan** | T5, mT5, NLLB | Encoder–decoder (seperti contoh berjalan) |
| **Computer vision** | ViT, Swin, DINOv2 | Patch gambar sebagai token |
| **Multimodal** | **CLIP** (Radford dkk., 2021) | Encoder teks & gambar dilatih agar pasangan yang cocok memiliki **cosine similarity** tinggi (kembali ke Bagian 2!) |
| **Speech** | **Whisper** (Radford dkk., 2023) | Encoder spektrogram log-Mel + decoder teks; dilatih 680 ribu jam audio |
| **Biologi** | **AlphaFold 2** (Jumper dkk., 2021) | Modul Evoformer berbasis attention memprediksi struktur protein |
| **Generasi gambar** | **DiT** (Peebles & Xie, 2023) | Transformer menggantikan U-Net pada model difusi |
| **Deret waktu, tabular, kode, graf** | PatchTST, TabPFN, Codex | Data diubah menjadi urutan token |

---

<!-- _class: small -->

# Implementasi (1): Contoh Berjalan dalam NumPy

```python
import numpy as np                                     # cuplikan p12_transformer_demo.py
def softmax(z):  z = z - z.max(-1, keepdims=True); e = np.exp(z); return e / e.sum(-1, keepdims=True)
def attention(Xq, Xkv, WQ, WK, WV, causal=False):     # 3.2.1
    Q, K, V = Xq @ WQ, Xkv @ WK, Xkv @ WV
    S = Q @ K.T / np.sqrt(WK.shape[1])
    if causal: S = S + np.triu(np.full(S.shape, -np.inf), 1)
    return softmax(S) @ V
def multi_head(Xq, Xkv, causal=False):                 # 3.2.2
    Z = [attention(Xq, Xkv, *W, causal) for W in [(WQ1, WK1, WV1), (WQ2, WK2, WV2)]]
    return np.hstack(Z) @ WO
def layer_norm(x): return (x - x.mean(-1, keepdims=True)) / np.sqrt(x.var(-1, keepdims=True) + 1e-5)
def ffn(x):        return np.maximum(0, x @ W1) @ W2   # 3.3

X    = embed(["saya", "suka", "kopi"])                  # Langkah 1–2: 2E + PE
H1   = layer_norm(X + multi_head(X, X))                 # Langkah 3–7
Henc = layer_norm(H1 + ffn(H1))                         # Langkah 8
Y    = embed(["<bos>", "I", "like"])                    # Langkah 9
G1   = layer_norm(Y + multi_head(Y, Y, causal=True))
G2   = layer_norm(G1 + multi_head(G1, Henc))            # Langkah 10: cross-attention
D    = layer_norm(G2 + ffn(G2))                         # Langkah 11
P    = softmax(D @ E.T)                                 # Langkah 12: weight tying
loss = -np.log(P[[0, 1, 2], [5, 6, 7]]).mean()          # Langkah 13 -> 2.901
```

---

<!-- _class: small -->

# Implementasi (2): PyTorch & Hugging Face

```python
import torch, torch.nn as nn
model = nn.Transformer(d_model=512, nhead=8, num_encoder_layers=6, num_decoder_layers=6,
                       dim_feedforward=2048, dropout=0.1, batch_first=True)   # = konfigurasi base paper
src = torch.randn(2, 10, 512)                         # (batch, n_src, d_model) — sudah embedding + PE
tgt = torch.randn(2, 7, 512)                          # (batch, n_tgt, d_model) — target digeser kanan
tgt_mask = nn.Transformer.generate_square_subsequent_mask(7)   # causal mask (-inf di atas diagonal)
print(model(src, tgt, tgt_mask=tgt_mask).shape)       # torch.Size([2, 7, 512]) -> lalu Linear + softmax
```

- `nn.Transformer` **tidak** menyertakan embedding, positional encoding, dan lapisan output — harus ditambahkan sendiri (Langkah 1–2 dan 12).
- `norm_first=True` → varian **Pre-Norm**; default (`False`) = Post-LN seperti paper.

```python
from transformers import pipeline                     # Hugging Face: model encoder–decoder pra-latih
translate = pipeline("translation", model="Helsinki-NLP/opus-mt-id-en")
print(translate("saya suka kopi"))
```

---

# Kesalahan Umum

| Kesalahan | Akibat | Perbaikan |
|---|---|---|
| Lupa membagi $\sqrt{d_k}$ | Softmax jenuh, gradien kecil | Gunakan scaled dot-product (Langkah 4) |
| Softmax pada sumbu yang salah | Bobot tidak berjumlah 1 per query | Softmax **per baris** (sumbu key) |
| Lupa causal mask saat training decoder | Model "menyontek" token masa depan → loss rendah palsu | `tgt_mask` / `is_causal=True` |
| Lupa *padding mask* | Token `<pad>` ikut diperhatikan | `key_padding_mask` |
| Tidak menambahkan informasi posisi | Model buta urutan ("kopi suka saya" = "saya suka kopi") | PE / RoPE (Langkah 2) |
| Input decoder tidak digeser | Model melihat jawaban yang harus diprediksi | *Shift right* dengan `<bos>` (Langkah 9) |
| Salah bentuk tensor (`batch_first`) | Error dimensi / hasil salah diam-diam | `nn.MultiheadAttention` default `batch_first=False` |

---

<!-- _class: divider -->

# Bagian 8 — Latihan

---

<!-- _class: small -->

# Latihan Hitung Manual (Lanjutan Contoh Berjalan)

Kalimat sumber diganti menjadi **"saya suka teh"** dengan token baru *teh*: $\mathbf{e}_{teh} = (0;\; 0{,}5;\; -0{,}5;\; 0{,}5)$. Bobot lain sama seperti di slide.

1. **Kemiripan**: hitung $2\mathbf{e}_{teh}$, lalu dot product, jarak Euclidean, dan cosine similarity terhadap *kopi* $(1, 1, -1, 0)$. Hitung juga cosine terhadap *suka*.
2. **Input**: hitung baris ke-3 matriks $X$ (token *teh* pada posisi 2).
3. **Proyeksi**: hitung $\mathbf{q}_3, \mathbf{k}_3, \mathbf{v}_3$ head 1 untuk *teh*.
4. **Attention**: hitung bobot attention head 1 baris ke-3 ($\mathbf{q}_3$ terhadap $\mathbf{k}_1 = (1, 2)$, $\mathbf{k}_2 = (3{,}540;\, 0{,}851)$, $\mathbf{k}_3$) dan keluaran $\mathbf{z}_3$.
5. **Causal mask**: jika self-attention encoder di atas diberi causal mask, baris mana yang hasilnya **tidak berubah**? Mengapa?
6. **LayerNorm & FFN**: hitung $\text{LN}(2, 4, 6, 8)$, lalu FFN contoh (Langkah 8) pada hasilnya.
7. **Loss**: dari tabel Langkah 12 posisi 1 ($p(\text{I}) = 0{,}031$), hitung cross-entropy; lalu hitung loss dengan label smoothing $\epsilon = 0{,}1$ jika $\sum_k \ln p_k$ posisi 1 $= -18{,}895$ dan $\ln p(\text{I}) = -3{,}483$.
8. **Learning rate**: hitung $lr$ pada step 8.000 (konfigurasi base).
9. **KV cache**: model 16 layer, 8 head KV, $d_{head} = 64$, fp16. Berapa KV cache untuk 2.048 token?
10. **Parameter**: hitung jumlah parameter MHA (dengan bias) untuk $d_{model} = 768$.

---

<!-- _class: small -->

# Kunci Jawaban

1. $2\mathbf{e}_{teh} = (0, 1, -1, 1)$; dot $= 0 + 1 + 1 + 0 = \mathbf{2}$; Euclidean $= \sqrt{1+0+0+1} = \mathbf{1{,}414}$; cosine $= 2/(\sqrt3\cdot\sqrt3) = \mathbf{0{,}667}$; cosine terhadap suka $= 2/(\sqrt3 \cdot \sqrt2) = \mathbf{0{,}816}$
2. $\mathbf{x}_3 = (0, 1, -1, 1) + (0{,}909;\, -0{,}416;\, 0{,}020;\, 1) = (0{,}909;\; 0{,}584;\; -0{,}980;\; 2)$
3. $\mathbf{q}_3 = (0{,}909 - 0{,}980;\; 0{,}584 + 2) = (-0{,}071;\; 2{,}584)$; $\mathbf{k}_3 = (2{,}584;\; -0{,}071)$; $\mathbf{v}_3 = (2{,}909;\; 2{,}584)$
4. $\mathbf{q}_3 K^\top = (5{,}097;\; 1{,}950;\; -0{,}365)$ → $\div\sqrt2$: $(3{,}604;\; 1{,}379;\; -0{,}258)$ → $e^{s}$: $(36{,}739;\; 3{,}969;\; 0{,}772)$, Σ $= 41{,}481$ → $\boldsymbol\alpha_3 = (0{,}886;\; 0{,}096;\; 0{,}019)$ → $\mathbf{z}_3 = 0{,}886(2,1) + 0{,}096(2{,}841;\, 3{,}540) + 0{,}019(2{,}909;\, 2{,}584) = (2{,}097;\; 1{,}273)$
5. Baris **terakhir** (*teh*): ia memang sudah boleh melihat semua token sebelumnya dan dirinya, sehingga mask tidak menghapus apa pun.
6. $\text{LN} = (-1{,}342;\; -0{,}447;\; 0{,}447;\; 1{,}342)$; FFN $= (1{,}342;\, 0;\, 0;\, 0{,}447) + (-0{,}671;\, -0{,}224;\, 0;\, 0) = (0{,}671;\; -0{,}224;\; 0;\; 0{,}447)$
7. $\mathcal{L} = 3{,}483$; $\mathcal{L}_{ls} = 0{,}9125(3{,}483) + 0{,}0125(18{,}895 - 3{,}483) = 3{,}178 + 0{,}193 = \mathbf{3{,}371}$
8. $\min(8000^{-0{,}5},\; 8000 \cdot 4000^{-1{,}5}) = \min(0{,}01118;\; 0{,}03162) = 0{,}01118$ → $lr = 0{,}0442 \times 0{,}01118 = \mathbf{4{,}94 \times 10^{-4}}$
9. $2 \times 16 \times 8 \times 64 \times 2 = 32{.}768$ byte = 32 KiB per token → $\times 2048 = \mathbf{64}$ **MiB**
10. $4 \times (768^2 + 768) = 4 \times 590{.}592 = \mathbf{2{.}362{.}368}$

---

# Ringkasan

1. **Masalah (1–2)**: RNN sekuensial dan sulit menangkap relasi jarak jauh → Transformer memakai **attention saja**.
2. **Konsep dasar**: dot product mengukur kemiripan; softmax mengubah skor menjadi bobot → attention = *soft lookup*.
3. **Arsitektur (3)** — satu contoh dari awal sampai akhir: embedding × $\sqrt{d_{model}}$ + PE → $\text{softmax}(QK^\top/\sqrt{d_k})V$ per head → concat × $W^O$ → Add & Norm → FFN → Add & Norm; decoder menambah **masked self-attention** dan **cross-attention**; output memakai **bobot embedding bersama** + softmax.
4. **Mengapa (4)**: lintasan $O(1)$, paralel penuh, lebih murah dari RNN saat $n < d$.
5. **Training (5)**: teacher forcing + cross-entropy, Adam dengan warmup, dropout, label smoothing; gradien awal $p - y$.
6. **Hasil (6–7)**: BLEU 28,4 (EN–DE) dan 41,0 (EN–FR) dengan biaya jauh lebih kecil; multi-head, ukuran model, dan dropout terbukti penting.
7. **Setelah 2017**: Pre-Norm, RMSNorm, SwiGLU, RoPE, GQA, KV cache, FlashAttention, MoE, scaling laws; aplikasi di NLP, ViT, CLIP, Whisper, AlphaFold, DiT.

---

<!-- _class: tiny -->

# Referensi (1)

1. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems 30 (NIPS 2017)*. — **paper utama; seluruh nomor bagian () merujuk paper ini**.
2. Bahdanau, D., Cho, K., & Bengio, Y. (2015). Neural machine translation by jointly learning to align and translate. *ICLR*.
3. Ba, J. L., Kiros, J. R., & Hinton, G. E. (2016). Layer normalization. *arXiv:1607.06450*.
4. He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. *CVPR*, 770–778.
5. Press, O., & Wolf, L. (2017). Using the output embedding to improve language models. *EACL*.
6. Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the Inception architecture for computer vision. *CVPR*.
7. Gehring, J., Auli, M., Grangier, D., Yarats, D., & Dauphin, Y. N. (2017). Convolutional sequence to sequence learning. *ICML*.
8. Kalchbrenner, N., dkk. (2016). Neural machine translation in linear time. *arXiv:1610.10099*.
9. Sennrich, R., Haddow, B., & Birch, A. (2016). Neural machine translation of rare words with subword units. *ACL*.
10. Zhang, B., & Sennrich, R. (2019). Root mean square layer normalization. *NeurIPS*.
11. Xiong, R., dkk. (2020). On layer normalization in the Transformer architecture. *ICML*.
12. Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional Transformers for language understanding. *NAACL*.
13. Radford, A., Narasimhan, K., Salimans, T., & Sutskever, I. (2018). Improving language understanding by generative pre-training. *OpenAI technical report*.
14. Raffel, C., dkk. (2020). Exploring the limits of transfer learning with a unified text-to-text Transformer. *JMLR*, 21.
15. Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). The curious case of neural text degeneration. *ICLR*.
16. Shazeer, N. (2019). Fast transformer decoding: One write-head is all you need. *arXiv:1911.02150*.
17. Shazeer, N. (2020). GLU variants improve Transformer. *arXiv:2002.05202*.
18. Su, J., Lu, Y., Pan, S., Murtadha, A., Wen, B., & Liu, Y. (2021). RoFormer: Enhanced Transformer with rotary position embedding. *arXiv:2104.09864*.
19. Ainslie, J., dkk. (2023). GQA: Training generalized multi-query Transformer models from multi-head checkpoints. *EMNLP*.

---

<!-- _class: tiny -->

# Referensi (2)

20. Dao, T., Fu, D. Y., Ermon, S., Rudra, A., & Ré, C. (2022). FlashAttention: Fast and memory-efficient exact attention with IO-awareness. *NeurIPS*.
21. Dao, T. (2023). FlashAttention-2: Faster attention with better parallelism and work partitioning. *arXiv:2307.08691*.
22. Fedus, W., Zoph, B., & Shazeer, N. (2022). Switch Transformers: Scaling to trillion parameter models with simple and efficient sparsity. *JMLR*, 23.
23. Jiang, A. Q., dkk. (2024). Mixtral of experts. *arXiv:2401.04088*.
24. DeepSeek-AI (2024). DeepSeek-V2: A strong, economical, and efficient mixture-of-experts language model. *arXiv:2405.04434*.
25. DeepSeek-AI (2024). DeepSeek-V3 technical report. *arXiv:2412.19437*.
26. Touvron, H., dkk. (2023). Llama 2: Open foundation and fine-tuned chat models. *arXiv:2307.09288*.
27. Grattafiori, A., dkk. (2024). The Llama 3 herd of models. *arXiv:2407.21783*.
28. Kaplan, J., dkk. (2020). Scaling laws for neural language models. *arXiv:2001.08361*.
29. Hoffmann, J., dkk. (2022). Training compute-optimal large language models. *NeurIPS*.
30. Gu, A., & Dao, T. (2023). Mamba: Linear-time sequence modeling with selective state spaces. *arXiv:2312.00752*.
31. Dosovitskiy, A., dkk. (2021). An image is worth 16x16 words: Transformers for image recognition at scale. *ICLR*.
32. Liu, Z., dkk. (2021). Swin Transformer: Hierarchical vision Transformer using shifted windows. *ICCV*.
33. Radford, A., dkk. (2021). Learning transferable visual models from natural language supervision (CLIP). *ICML*.
34. Radford, A., dkk. (2023). Robust speech recognition via large-scale weak supervision (Whisper). *ICML*.
35. Jumper, J., dkk. (2021). Highly accurate protein structure prediction with AlphaFold. *Nature*, 596, 583–589.
36. Peebles, W., & Xie, S. (2023). Scalable diffusion models with Transformers. *ICCV*.
37. Phuong, M., & Hutter, M. (2022). Formal algorithms for Transformers. *arXiv:2207.09238*.
38. Prince, S. J. D. (2023). *Understanding Deep Learning*, Bab 12: Transformers. MIT Press.
39. Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J. (2023). *Dive into Deep Learning*, Bab 11: Attention Mechanisms and Transformers. Cambridge University Press.

---

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _header: '' -->

# Terima Kasih

### Pertemuan berikutnya: **GAN — Generative Adversarial Networks**

Kerjakan latihan hitung manual dan jalankan `p12_transformer_demo.py`
