Untuk menghitung hypervolume pada 3 dimensi (3 objektif), metode yang paling intuitif dan banyak digunakan dalam algoritma (seperti algoritma HSO — Hypervolume by Slicing Objectives) adalah mengiris ruang 3D menjadi beberapa lapisan 2D sepanjang sumbu ketiga (\(f_{3}\)).
Berikut adalah contoh perhitungan langkah demi langkah untuk masalah minimasi 3 objektif (\(f_1, f_2, f_3\)).

1. Persiapan Data dan Titik Referensi

Misalkan semua objektif sudah dinormalisasi dalam rentang \([0, 1]\), dengan titik referensi \(R = (1, 1, 1)\). Kita memiliki 3 titik solusi non-dominasi pada Pareto front:
• \(A\) = \((0.2, 0.5, 0.3)\)
• \(B\) = \((0.4, 0.2, 0.6)\)
• \(C\) = \((0.6, 0.4, 0.2)\)

2. Urutkan Titik Berdasarkan Sumbu Ketiga (\(f_{3}\))

Urutkan titik-titik tersebut berdasarkan nilai koordinat \(f_{3}\) dari terkecil ke terbesar:
1. \(C\) = \((0.6, 0.4, \mathbf{0.2})\)
2. \(A\) = \((0.2, 0.5, \mathbf{0.3})\)
3. \(B\) = \((0.4, 0.2, \mathbf{0.6})\)

3. Iris Ruang 3D Menjadi Lapisan 2D (Slicing)

Kita akan memotong ruang dari nilai \(f_{3}\) terkecil (\(0.2\)) naik ke titik referensi (\(1.0\)). Pada setiap lapisan, titik yang aktif adalah semua titik yang memiliki nilai \(f_3 \le\) batas bawah lapisan tersebut.

Lapisan 1: dari \(f_3 = 0.2\) hingga \(f_3 = 0.3\)

• Ketebalan irisan (\(\Delta f_3\)): \(0.3 - 0.2 = \mathbf{0.1}\)
• Titik yang aktif (\(f_3 \le 0.2\)): Hanya titik \(C = (0.6, 0.4)\)
• Luas 2D terhadap referensi \((1, 1)\):
\(\text{Luas}_{1}=(1-0.6)\times (1-0.4)=0.4\times 0.6=\mathbf{0.24}\)
• Volume Lapisan 1:
\(\text{Volume}_{1}=\text{Luas}_{1}\times \Delta f_{3}=0.24\times 0.1=\mathbf{0.024}\)

Lapisan 2: dari \(f_3 = 0.3\) hingga \(f_3 = 0.6\)

• Ketebalan irisan (\(\Delta f_3\)): \(0.6 - 0.3 = \mathbf{0.3}\)
• Titik yang aktif (\(f_3 \le 0.3\)): Titik \(C = (0.6, 0.4)\) dan \(A = (0.2, 0.5)\)
• Luas 2D gabungan (urutkan \(f_{1}\): \(A(0.2, 0.5)\), lalu \(C(0.6, 0.4)\)):
	• Irisan 2D dari \(A\): \((1 - 0.2) \times (1 - 0.5) = 0.8 \times 0.5 = 0.40\)
	• Irisan 2D dari \(C\): \((1 - 0.6) \times (0.5 - 0.4) = 0.4 \times 0.1 = 0.04\)
	• Total \(\text{Luas}_2 = 0.40 + 0.04 = \mathbf{0.44}\)
• Volume Lapisan 2:
\(\text{Volume}_{2}=\text{Luas}_{2}\times \Delta f_{3}=0.44\times 0.3=\mathbf{0.132}\)

Lapisan 3: dari \(f_3 = 0.6\) hingga \(f_3 = 1.0\) (batas referensi)

• Ketebalan irisan (\(\Delta f_3\)): \(1.0 - 0.6 = \mathbf{0.4}\)
• Titik yang aktif (\(f_3 \le 0.6\)): Semua titik aktif: \(A = (0.2, 0.5)\), \(B = (0.4, 0.2)\), dan \(C = (0.6, 0.4)\)
• Filter dominasi 2D: Perhatikan bahwa titik \(B(0.4, 0.2)\) memiliki nilai \(f_{1}\) dan \(f_{2}\) yang lebih kecil daripada \(C(0.6, 0.4)\). Artinya, di proyeksi 2D, titik \(C\) didominasi oleh \(B\), sehingga Pareto front 2D hanya tersisa \(A(0.2, 0.5)\) dan \(B(0.4, 0.2)\).
• Luas 2D gabungan:
	• Irisan 2D dari \(A\): \((1 - 0.2) \times (1 - 0.5) = 0.8 \times 0.5 = 0.40\)
	• Irisan 2D dari \(B\): \((1 - 0.4) \times (0.5 - 0.2) = 0.6 \times 0.3 = 0.18\)
	• Total \(\text{Luas}_3 = 0.40 + 0.18 = \mathbf{0.58}\)
• Volume Lapisan 3:
\(\text{Volume}_{3}=\text{Luas}_{3}\times \Delta f_{3}=0.58\times 0.4=\mathbf{0.232}\)

4. Jumlahkan Seluruh Volume Lapisan

\(\text{Total\ Hypervolume}=\text{Volume}_{1}+\text{Volume}_{2}+\text{Volume}_{3}\)
\(\text{Total\ Hypervolume}=0.024+0.132+0.232=\mathbf{0.388}\)

Implementasi Cepat di Python (pymoo)

Dalam praktiknya, untuk 3 dimensi atau lebih, Anda bisa langsung menghitungnya menggunakan pustaka pymoo:
python
import numpy as np
from pymoo.indicators.hv import HV

# Titik Pareto 3D (A, B, C)
F = np.array([
    [0.2, 0.5, 0.3],
    [0.4, 0.2, 0.6],
    [0.6, 0.4, 0.2]
])

# Reference point (1, 1, 1)
ref_point = np.array([1.0, 1.0, 1.0])

ind = HV(ref_point=ref_point)
print("Hypervolume:", ind(F))  # Output: 0.388
Use code with caution.
Apakah Anda ingin saya:
Membantu menghitungkan data titik 3D milik Anda sendiriMenjelaskan cara kerja algoritma HSO (Hypervolume by Slicing Objectives) secara lebih formal untuk penulisan metodologi skripsi/jurnal
Beri tahu kebutuhan Anda agar saya bisa langsung membantu.
