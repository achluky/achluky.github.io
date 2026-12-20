"""Buat jadwal_presentasi_mlops.csv dari data/summary.json.

Aturan sama dengan app.js: semua kelas berurutan (RA, RB, RC; kelompok menurut nomor),
sesi pagi 08.00-09.45, sesi siang mulai 13.00, slot 15 menit = 10 presentasi + 5 tanya jawab.

    python make_jadwal.py
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
SESI = [("Sesi pagi", 8 * 60, 9 * 60 + 45), ("Sesi siang", 13 * 60, None)]
SLOT, PRESENTASI = 15, 10


def hhmm(m):
    return f"{m // 60:02d}.{m % 60:02d}"


def gnum(s):
    return int(re.sub(r"\D", "", s) or 0)


def main():
    data = json.loads((HERE / "data" / "summary.json").read_text(encoding="utf-8"))
    queue = [(c["kelas"], g) for c in data["classes"]
             for g in sorted(c["groups"], key=lambda g: gnum(g["kelompok"]))]
    rows, q, no = [], 0, 1
    for nama, mulai, selesai in SESI:
        t = mulai
        while q < len(queue) and (selesai is None or t + SLOT <= selesai):
            kelas, g = queue[q]
            rows.append([no, nama, hhmm(t), hhmm(t + SLOT), f"{hhmm(t)}-{hhmm(t + PRESENTASI)}",
                         f"{hhmm(t + PRESENTASI)}-{hhmm(t + SLOT)}", kelas, g["kelompok"], g["judul"],
                         g.get("url") or g.get("repo", "")])
            q, no, t = q + 1, no + 1, t + SLOT
    out = HERE / "jadwal_presentasi_mlops.csv"
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["No", "Sesi", "Mulai", "Selesai", "Presentasi", "Tanya jawab", "Kelas", "Kelompok",
                    "Judul proyek", "Repositori"])
        w.writerows(rows)
    print(f"{len(rows)} kelompok, {rows[0][2]}-{rows[-1][3]} -> {out}")


if __name__ == "__main__":
    main()
