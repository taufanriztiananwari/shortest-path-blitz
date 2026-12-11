# Tahap 5 — Submission: Shortest Path Blitz

Bounty: **Shortest Path Blitz: Fastest Solver Wins**
https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6
Hadiah: $2 total (1st $1.30, 2nd $0.40, 3rd $0.30). Deadline: Sabtu, 12 Des 2026
23:00 UTC = Minggu, 13 Des 2026 06:00 WIB. Akun submit: Taufan R A (@taufan-r-a).

## Status pipeline

| Tahap | Status |
|---|---|
| 1. Analyst | Selesai — `ANALYST.md` |
| 2. Architect | Selesai — `ARCHITECT.md` |
| 3. Developer | Selesai — `main.py` (solver), `gen_tests.py` (generator, bukan submission) |
| 4. QA Auditor | **LOLOS** — `QA-REPORT.md` (0 failures; 379+ case kebenaran) |
| 5. Submission Specialist | Dokumen ini. **Entri BELUM ter-submit** — langkah tertunda di bawah |

## Ringkasan entri

Satu program Python 3.13 (`main.py`, stdlib saja, tanpa jaringan) yang membaca
satu case dari stdin (`N M Q`, lalu `M` baris `u v w` edge berarah bobot
non-negatif, lalu `Q` baris `s t`) dan menulis satu baris jarak minimum eksak
per query, atau `-1` bila tak terjangkau. Solver adaptif: satu Dijkstra
(heap biner) per distinct source dengan early-exit saat semua target source
itu settled bila source berulang; bidirectional Dijkstra per query (maju di
graf, mundur di graf terbalik) bila source hampir sebanyak query. Penomoran
node dideteksi otomatis (0-based bila ada label 0; 1-based bila label maks
== N; default 1-based pada kasus ambigu yang terbukti isomorfik — lihat
`ANALYST.md` §3). Detail di `README.md`, `ANALYST.md`, `ARCHITECT.md`.

## Cara menjalankan

```bash
python3 main.py < input.txt
```

Contoh:

```
$ printf '4 5 4\n0 1 1\n1 2 2\n0 2 5\n2 3 1\n1 3 10\n0 3\n0 2\n3 0\n1 1\n' | python3 main.py
4
3
-1
0
```

## Teks submission untuk make.fun

> **Shortest Path Blitz — adaptive exact solver (Python 3.13, stdlib only)**
>
> A single-file Python solver that reads one case — from `/input/<id>.in` in grading (answers to `/output/<id>.out`), or from stdin when run locally — (N M Q, M directed edges with non-negative integer weights, Q queries) and writes the exact minimum distance per query, or -1 when unreachable. It adapts
> to the query pattern: one binary-heap Dijkstra per distinct source with
> early exit once all of that source's targets are settled when sources
> repeat, and bidirectional Dijkstra per query (forward on the graph,
> backward on the reversed graph) when sources are nearly as numerous as
> queries. Node numbering is auto-detected (0-based if any label is 0,
> 1-based if the max label equals N; the ambiguous case is provably
> equivalent either way). No heuristics — every answer is the exact
> optimum. Verified against Floyd-Warshall (300 random cases), an
> independent naive Dijkstra (60 medium cases), and 19 edge cases
> (zero-weight edges, self-loops, multi-edges, disconnected graphs, N=1,
> Q=0, 1-based and 0-based inputs) with zero mismatches, plus per-source
> vs bidirectional cross-checks and end-to-end I/O tests. Benchmarks on
> large sparse graphs: N=20000, M=60000, Q=200 in 0.80s (22.5x faster
> than per-query Dijkstra); N=5000, M=15000, Q=500 in 0.21s (25.5x).
>
> Repo: https://github.com/taufanriztiananwari/shortest-path-blitz
> (link diisi setelah repo dibuat — lihat langkah tertunda di bawah)

## ⚠️ Biaya masuk — KONFIRMASI ULANG SAAT SUBMIT

Halaman bounty **tidak menampilkan entry fee** (pola papan: bounty berbiaya
selalu menampilkan "Entry fee $X"; bounty ini tidak menampilkan apa pun),
sehingga diperlakukan sebagai $0. Namun karena tidak tertulis eksplisit,
**wajib dikonfirmasi ulang pada alur entry saat submit. Bila alur entry
meminta pembayaran apa pun: BERHENTI, jangan membayar, laporkan ke Bapak.**

## Langkah yang MASIH TERTUNDA (jangan jalankan di run ini)

1. **Repo GitHub publik** — butuh Bapak (lewat browser): buat repo publik di
   akun **taufanriztiananwari** dengan nama saran **`shortest-path-blitz`**,
   push isi folder `~/workspace/makefun/shortest-path-blitz/` (minimal
   `main.py`, `README.md`; file QA/dokumen boleh ikut), catat commit SHA.
   Dilarang membuat repo via integrasi GitHub (403).
2. **Kit make.fun + transcript bundle + `check` 100% PASS** — JANGAN diunduh /
   dijalankan di run ini. Langkah ini ditandai pemeriksaan keamanan pada run
   sebelumnya dan menunggu penanganan Bapak.
3. **Submit di make.fun** — via browser sebagai **Taufan R A**, dengan Bapak
   menandatangani pesan entri di Phantom. Jangan submit via CLI. Jangan buat
   `wallet.json`. Jangan minta/proses kredensial atau seed phrase.
