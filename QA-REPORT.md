# Tahap 4 — QA Report: Shortest Path Blitz

Tanggal: 2026-12-11 (WIB). Harness: `qa_test.py` (+ `gen_tests.py`),
dijalankan dengan `python3 -u qa_test.py` (Python 3.12.3 di VM; target
submission Python 3.13 — kode hanya memakai fitur dasar yang sama di keduanya).
Log lengkap run final: `qa_run.log`. **TOTAL FAILURES: 0.**

## 1. Kebenaran

| Uji | Referensi independen | Jumlah case | Hasil |
|---|---|---|---|
| [1] Acak kecil | Floyd-Warshall (ruang label mentah — tanpa asumsi 0/1-based) | 300 (N ≤ 12, bobot 0–100, 0-based & 1-based acak) | 300 OK, 0 FAIL (0,20 dtk) |
| [2] Edge | Floyd-Warshall (ruang label mentah) | 19 | 19 OK, 0 FAIL |
| [3] Sedang | Dijkstra naive O(N²) tanpa heap | 60 (N 13–60) | 60 OK, 0 FAIL (0,07 dtk) |
| [4] Cross-check mode | Dijkstra per-source vs bidirectional vs end-to-end, input sama | 30 trial | OK semua |
| [5] Ekuivalensi indexing | Graf sama diumpan 0-based dan 1-based | 10 trial | OK semua |
| [6] End-to-end stdin/stdout | Output eksak yang diharapkan | 6 skenario | OK semua |

Edge case yang diuji (semua OK): N=1, M=0, s==t; N=1 self-loop saja;
M=0 (unreachable + s==t); Q=0; unreachable + reachable; zero-weight path;
zero-weight cycle; multi-edge (hanya minimum yang dipakai); self-loop
(positif & nol) diabaikan; disconnected; asimetri berarah; 1-based
(label N hadir); 0-based (label 0 hadir); label ambigu 1..N-1 (default
1-based); bobot sangat besar (10^12, jawaban 2×10^12); chain vs shortcut;
diamond; satu source dengan query berulang.

End-to-end: graf 4 node (`0→1→2→3` + shortcut) → output `4, 3, -1, 0`
persis seperti diharapkan, identik untuk versi 0-based dan 1-based;
toleran baris kosong/spasi ekstra; input kosong → output kosong, rc 0;
Q=0 → output kosong, rc 0.

## 2. Temuan dan perbaikan (1 bug harness, diperbaiki QA)

1. **Bug pengukuran benchmark (bukan bug solver, ditemukan pada run QA
   pertama):** waktu solver diukur dengan `time.process_time()` atas
   `subprocess.run` — `process_time()` tidak menghitung CPU time proses
   anak, sehingga solver tampak 0,001 dtk (mustahil, startup Python saja
   ~0,03–0,08 dtk). Perbaikan: harness memakai `time.perf_counter()`
   (wall clock) untuk semua benchmark. Angka di §3 adalah hasil rerun
   penuh setelah perbaikan (EXIT=0).

Tidak ada bug solver yang ditemukan: 0 mismatch di semua uji kebenaran
pada run pertama maupun rerun.

## 3. Benchmark kecepatan (`perf_counter`, terbaik dari 3 run; solver =
subprocess termasuk startup Python, baseline = heap Dijkstra per query
tanpa grouping/early-exit/bidirectional)

| Case | Solver | Naive per query | Speedup |
|---|---|---|---|
| few-sources N=5000 M=15000 Q=500 S=5 | 0,212 dtk | 5,387 dtk | 25,5× |
| many-sources N=5000 M=15000 Q=500 S~500 | 0,769 dtk | 5,774 dtk | 7,5× |
| big-sparse N=20000 M=60000 Q=200 S=3 | 0,803 dtk | 18,098 dtk | 22,5× |
| big-sparse-many-src N=20000 M=60000 Q=200 | 1,078 dtk | 13,723 dtk | 12,7× |
| chain N=10000 | 0,103 dtk | 0,015 dtk | 0,1× |
| dense-dedup N=500 M=6000 Q=100 | 0,123 dtk | 0,114 dtk | 0,9× |

Catatan jujur atas dua baris terakhir (bukan kegagalan, keduanya benar):

- **Chain N=10000 (0,1×):** pada rantai murni heap selalu berisi 1 simpul,
  jadi Dijkstra naive per query sangat murah; solver membayar startup
  Python + satu Dijkstra penuh dari source (early-exit tetap harus
  menjelajah sampai target terjauh). Waktu absolut solver tetap kecil
  (0,103 dtk) dan kasus rantai murni bukan profil "large sparse graph"
  yang ditargetkan brief.
- **Dense-dedup N=500 (0,9×):** graf kecil (N=500) — startup Python dan
  overhead mode bidirectional mendominasi; Dijkstra per query atas 500
  node memang murah. Waktu absolut ~0,12 dtk untuk kedua belah pihak.

Pada profil yang ditargetkan brief — graf sparse besar (N=5000–20000) —
solver **7,5×–25,5× lebih cepat** daripada baseline Dijkstra per query,
di kedua mode (source berulang maupun source hampir sebanyak query).

## 4. Keputusan

**QA LOLOS.** 0 mismatch di 379+ case kebenaran, 30 trial cross-check
mode, 10 trial ekuivalensi indexing, dan semua uji end-to-end. Solver
final adalah `main.py` (rerun penuh QA setelah perbaikan harness:
EXIT=0).

## 5. Addendum — perbaikan file I/O pasca-QA (2026-12-11, Tahap 5)

**Temuan Tahap 5 (bukan bug solver):** brief di halaman bounty menyebut
stdin/stdout, tetapi `competition.yaml` rules + `RULES.txt` kit resmi
menetapkan entri membaca file dan menulis file — tiap test dibaca dari
`/input/<id>.in` dan jawaban ditulis ke `/output/<id>.out`; stdin ditutup
dan stdout tidak dibaca saat grading ("a program that only prints its
answers writes none"). `main.py` versi QA hanya stdin/stdout, sehingga
tanpa perbaikan entri tidak menulis apa pun saat grading.

**Perbaikan (minimal, logika solver tidak berubah):** `main.py` kini
mendeteksi mode file — bila `/input` berisi tepat satu file `.in`, case
dibaca dari file itu dan jawaban ditulis ke `/output/<id>.out` (folder
dibuat bila belum ada); bila tidak, tetap stdin/stdout seperti semula.
Docstring modul, `README.md`, dan teks submission di `SUBMISSION.md`
diperbarui mengikuti. Ditambah `LICENSE` (MIT) dan 3 badge make.fun di
`README.md` sesuai `RULES.txt` / `readme_template` requirements.

**Verifikasi ulang setelah perbaikan (2026-12-11):**
- Rerun penuh `qa_test.py`: **TOTAL FAILURES: 0** (300 Floyd-Warshall,
  19 edge, 60 naive Dijkstra, 30 cross-check mode, 10 ekuivalensi
  indexing, 6 end-to-end; benchmark few-sources 29,8×, many-sources
  7,6×, big-sparse 18,8×, big-sparse-many-src 13,8×).
- Simulasi grading file-mode (stdin ditutup via `/dev/null`, satu case
  di `/input`, stdout 0 byte): **4/4 contoh kit byte-identik** dengan
  `examples/reference/*.out` (ex1-brief, ex2-edges, ex3-single,
  p1-practice).
