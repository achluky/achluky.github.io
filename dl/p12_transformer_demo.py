"""
Demo Pertemuan 12 — Transformer (Vaswani dkk., 2017) dengan SATU contoh berjalan.

Semua angka "hitung manual" di slide p12_transformer.md berasal dari skrip ini:
    terjemahan  "saya suka kopi"  ->  "I like coffee"
    d_model = 4, h = 2 head, d_k = d_v = 2, d_ff = 8, N = 1 layer encoder + 1 layer decoder

Penyederhanaan (dinyatakan juga di slide):
  - bobot dipilih bilangan sederhana (bukan hasil training);
  - decoder memakai bobot attention & FFN yang SAMA dengan encoder agar hitungan ringkas
    (pada model asli setiap sub-layer memiliki bobot sendiri);
  - tanpa bias, LayerNorm dengan gamma = 1, beta = 0; dropout tidak aktif (mode evaluasi).

    pip install numpy
    python p12_transformer_demo.py
"""
import numpy as np

np.set_printoptions(precision=3, suppress=True, linewidth=120)

# ---------------------------------------------------------------- kosakata & bobot
VOCAB = ["<bos>", "<eos>", "saya", "suka", "kopi", "I", "like", "coffee"]
IDX = {w: i for i, w in enumerate(VOCAB)}
D_MODEL, D_K = 4, 2

# matriks embedding BERSAMA (shared) sumber-target-output, ukuran |V| x d_model (paper §3.4)
E = np.array([
    [0.0, 0.0, 0.5, -0.5],    # <bos>
    [-0.5, 0.0, 0.0, 0.5],    # <eos>
    [0.5, -0.5, 0.5, 0.0],    # saya
    [0.0, 0.5, 0.0, 0.5],     # suka
    [0.5, 0.5, -0.5, 0.0],    # kopi
    [0.5, -0.5, 0.0, 0.5],    # I
    [0.0, 0.5, 0.5, 0.0],     # like
    [0.5, 0.5, -0.5, -0.5],   # coffee
])

# proyeksi head 1 dan head 2 (masing-masing d_model x d_k)
WQ1 = np.array([[1, 0], [0, 1], [1, 0], [0, 1]], float)
WK1 = np.array([[0, 1], [1, 0], [0, 1], [1, 0]], float)
WV1 = np.array([[1, 0], [0, 1], [0, 0], [1, 1]], float)
WQ2 = np.array([[1, 1], [0, 0], [0, 1], [1, 0]], float)
WK2 = np.array([[1, 0], [1, 0], [0, 1], [0, 1]], float)
WV2 = np.array([[0, 1], [1, 0], [1, 0], [0, 1]], float)
WO = 0.5 * np.array([[1, 0, 0, 1], [0, 1, 1, 0], [1, 0, 1, 0], [0, 1, 0, 1]], float)

# FFN: W1 = [I | -I] (4x8), W2 = [geser-siklik ; -0.5 I] (8x4)
#  => FFN(x) = (maks(x4,0), maks(x1,0), maks(x2,0), maks(x3,0)) + 0.5 * min(x, 0)
W1 = np.hstack([np.eye(4), -np.eye(4)])
W2 = np.vstack([np.roll(np.eye(4), 1, axis=1), -0.5 * np.eye(4)])


# ---------------------------------------------------------------- fungsi dasar
def softmax(z, axis=-1):
    z = z - z.max(axis=axis, keepdims=True)          # trik numerik: kurangi maksimum
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def positional_encoding(n, d=D_MODEL):
    """PE(pos, 2i) = sin(pos / 10000^(2i/d)), PE(pos, 2i+1) = cos(...)  (paper §3.5)."""
    P = np.zeros((n, d))
    for pos in range(n):
        for i in range(d // 2):
            P[pos, 2 * i] = np.sin(pos / 10000 ** (2 * i / d))
            P[pos, 2 * i + 1] = np.cos(pos / 10000 ** (2 * i / d))
    return P


def embed(tokens):
    """Embedding x sqrt(d_model) + positional encoding (paper §3.4–3.5)."""
    return E[[IDX[t] for t in tokens]] * np.sqrt(D_MODEL) + positional_encoding(len(tokens))


def attention(Xq, Xkv, WQ, WK, WV, causal=False):
    """Scaled dot-product attention satu head (paper §3.2.1)."""
    Q, K, V = Xq @ WQ, Xkv @ WK, Xkv @ WV
    S = Q @ K.T / np.sqrt(WK.shape[1])
    if causal:                                       # mask -inf di atas diagonal
        S = S + np.triu(np.full(S.shape, -np.inf), 1)
    A = softmax(S)
    return {"Q": Q, "K": K, "V": V, "S": S, "A": A, "Z": A @ V}


def multi_head(Xq, Xkv, causal=False):
    """MultiHead = Concat(head1, head2) W^O (paper §3.2.2)."""
    h1 = attention(Xq, Xkv, WQ1, WK1, WV1, causal)
    h2 = attention(Xq, Xkv, WQ2, WK2, WV2, causal)
    concat = np.hstack([h1["Z"], h2["Z"]])
    return h1, h2, concat, concat @ WO


def layer_norm(x, eps=1e-5):
    mu = x.mean(-1, keepdims=True)
    var = x.var(-1, keepdims=True)
    return (x - mu) / np.sqrt(var + eps)


def ffn(x):
    """FFN(x) = max(0, x W1) W2 (paper §3.3; bias = 0)."""
    hidden = np.maximum(0, x @ W1)
    return hidden, hidden @ W2


# ---------------------------------------------------------------- jalankan contoh
def run(src=("saya", "suka", "kopi"), tgt_in=("<bos>", "I", "like"), tgt_out=("I", "like", "coffee")):
    r = {}
    # ---- encoder
    r["PE"] = positional_encoding(len(src))
    r["X"] = embed(src)
    r["h1"], r["h2"], r["concat"], r["mha"] = multi_head(r["X"], r["X"])
    r["H1"] = layer_norm(r["X"] + r["mha"])                    # Add & Norm 1
    r["hidden"], r["F"] = ffn(r["H1"])
    r["Henc"] = layer_norm(r["H1"] + r["F"])                    # Add & Norm 2
    # ---- decoder
    r["Y"] = embed(tgt_in)
    r["d1"], r["d2"], r["dconcat"], r["dmha"] = multi_head(r["Y"], r["Y"], causal=True)
    r["G1"] = layer_norm(r["Y"] + r["dmha"])
    r["c1"], r["c2"], r["cconcat"], r["cmha"] = multi_head(r["G1"], r["Henc"])
    r["G2"] = layer_norm(r["G1"] + r["cmha"])
    _, r["Fd"] = ffn(r["G2"])
    r["D"] = layer_norm(r["G2"] + r["Fd"])
    # ---- output: linear (bobot embedding bersama) + softmax
    r["logits"] = r["D"] @ E.T
    r["P"] = softmax(r["logits"])
    t = [IDX[w] for w in tgt_out]
    r["ce"] = -np.log(r["P"][np.arange(len(t)), t])
    r["target"] = t
    return r


if __name__ == "__main__":
    r = run()
    print("== Konsep dasar: kemiripan vektor 2E (embedding x sqrt(d_model)) ==")
    e2 = {w: 2 * E[IDX[w]] for w in VOCAB}
    for a, b in [("kopi", "coffee"), ("kopi", "suka"), ("kopi", "I")]:
        u, w = e2[a], e2[b]
        print(f"{a:>5}-{b:<6} dot={u @ w:.0f} euclid={np.linalg.norm(u - w):.3f} "
              f"cos={u @ w / np.linalg.norm(u) / np.linalg.norm(w):.3f}")
    s = np.array([e2["kopi"] @ e2[w] for w in ["kopi", "coffee", "suka", "I"]])
    print("skor kopi vs (kopi, coffee, suka, I) =", s, "-> softmax", softmax(s))

    print("\n== Encoder ==")
    print("PE =\n", r["PE"], "\nX = 2E + PE =\n", r["X"])
    for name in ("h1", "h2"):
        for k in "QKVSAZ":
            print(f"{name} {k} =\n", r[name][k])
    print("Concat =\n", r["concat"], "\nMHA = Concat W^O =\n", r["mha"])
    print("X + MHA =\n", r["X"] + r["mha"], "\nH1 = LN(X + MHA) =\n", r["H1"])
    print("hidden FFN =\n", r["hidden"], "\nFFN(H1) =\n", r["F"])
    print("H1 + FFN =\n", r["H1"] + r["F"], "\nH_enc =\n", r["Henc"])

    print("\n== Decoder ==")
    print("Y =\n", r["Y"])
    for k in "QKVSAZ":
        print(f"masked h1 {k} =\n", r["d1"][k])
    print("masked h2 A =\n", r["d2"]["A"], "\nmasked h2 Z =\n", r["d2"]["Z"])
    print("masked MHA =\n", r["dmha"], "\nG1 =\n", r["G1"])
    for k in "QKVSAZ":
        print(f"cross h1 {k} =\n", r["c1"][k])
    print("cross h2 A =\n", r["c2"]["A"], "\ncross h2 Z =\n", r["c2"]["Z"])
    print("cross MHA =\n", r["cmha"], "\nG2 =\n", r["G2"])
    print("FFN(G2) =\n", r["Fd"], "\nD =\n", r["D"])

    print("\n== Output ==")
    print("logits =\n", r["logits"], "\nP =\n", r["P"])
    print("prediksi greedy:", [VOCAB[i] for i in r["P"].argmax(1)])
    print("CE per posisi:", r["ce"], " rata-rata:", r["ce"].mean().round(3))
    p3, y = r["P"][2], np.eye(len(VOCAB))[IDX["coffee"]]
    print("gradien dL/dz posisi 3 = p - y =", p3 - y)
    eps = 0.1
    q = (1 - eps) * y + eps / len(VOCAB)
    print("label smoothing target =", q, " loss =", -(q * np.log(p3)).sum().round(3))

    print("\n== Training: learning rate schedule (d_model = 512, warmup = 4000) ==")
    for step in (1000, 4000, 16000, 100000):
        lr = 512 ** -0.5 * min(step ** -0.5, step * 4000 ** -1.5)
        print(f"step {step:>6}: lr = {lr:.3e}")
    print("FLOPs base = 12 jam x 8 GPU x 9.5 TFLOPS =", f"{12 * 3600 * 8 * 9.5e12:.2e}")
    print("FLOPs big  = 3.5 hari x 8 GPU x 9.5 TFLOPS =", f"{3.5 * 86400 * 8 * 9.5e12:.2e}")

    print("\n== Setelah paper ==")
    z = r["logits"][2]
    for T in (0.5, 1.0, 2.0):
        print(f"temperature T={T}: p =", softmax(z / T))
    p = softmax(z)
    order = np.argsort(-p)
    print("top-p: urutan", [VOCAB[i] for i in order], "p", p[order], "kumulatif", np.cumsum(p[order]))
    v = (r["X"] + r["mha"])[0]
    print("RMSNorm(X+MHA baris 1) =", v / np.sqrt((v ** 2).mean() + 1e-5), " RMS =", np.sqrt((v ** 2).mean()))

    def rot(a):
        return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    q, k, th = r["h1"]["Q"][0], r["h1"]["K"][0], 0.5
    for m, n in [(0, 0), (1, 1), (0, 2), (3, 5), (10, 12), (2, 0)]:
        print(f"RoPE q(saya)@pos{m} . k(saya)@pos{n} =", round((rot(m * th) @ q) @ (rot(n * th) @ k), 3))
    h = r["Henc"][2]
    top = np.argsort(-h)[:2]
    print("MoE router g = h_kopi =", h, "top-2 expert", top + 1, "bobot", softmax(h[top]))
    print("KV cache contoh (1 layer, 2 head, d_head 2, fp16) per token =", 2 * 1 * 2 * 2 * 2, "byte")
    print("KV Llama 2 7B per token =", 2 * 32 * 32 * 128 * 2 // 1024, "KiB;",
          "Llama 3 8B =", 2 * 32 * 8 * 128 * 2 // 1024, "KiB")
