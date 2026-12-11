# Tahap 1 — Analyst: Shortest Path Blitz: Fastest Solver Wins

Bounty: https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6
Hadiah: $2 total — 1st $1.30, 2nd $0.40, 3rd $0.30. Biaya masuk: **tidak tertulis**
di papan maupun halaman detail (pola papan: bounty berbiaya selalu menampilkan
"Entry fee $X"; bounty ini tidak menampilkan apa pun) → diperlakukan sebagai $0,
namun **wajib dikonfirmasi ulang saat submit**; bila alur entry meminta pembayaran,
BERHENTI dan laporkan, jangan membayar.
Deadline: Sabtu, 12 Des 2026 23:00 UTC = Minggu, 13 Des 2026 06:00 WIB
(sisa ~45 jam saat pipeline dimulai, 11 Des 2026 09:11 WIB).

## 1. Brief (terverifikasi dari halaman detail, 11 Des 2026)

- Satu program **Python 3.13, standard library saja, tanpa akses jaringan**.
- Menjawab shortest-path query pada graf berarah **sparse dan besar** dengan
  bobot edge integer **non-negatif**.
- Input dari **stdin**: satu baris `N M Q`, lalu `M` baris `u v w` (edge berarah
  u→v bobot w), lalu `Q` baris `s t` (query).
- Untuk tiap query tulis satu baris: jarak minimum eksak dari `s` ke `t`,
  atau `-1` bila `t` tak terjangkau.
- Penilaian: entri yang menjawab **semua** hidden case dengan benar di-timing
  berulang melawan kontrol do-nothing; **CPU time tersedikit menang**
  (net of do-nothing control, repeated timed runs).

## 2. Format I/O persis

- Input seluruhnya integer, dipisah whitespace. Parsing tercepat:
  `sys.stdin.buffer.read().split()` lalu `map(int, ...)` — tahan terhadap
  baris kosong dan spasi ekstra.
- Output: satu integer per baris, sebanyak `Q` baris, tanpa teks lain.
- Tidak ada batas eksplisit N, M, Q, atau bobot di brief; asumsinya grader
  punya timeout wajar — solver harus cepat pada graf besar sparse dan tidak
  boleh memakai algoritma yang kuadratik terhadap N (mis. Floyd-Warshall
  O(N³) atau Dijkstra naive O(N²) tanpa heap).

## 3. RISIKO #1 — Penomoran node: 0-based atau 1-based? (tidak dinyatakan brief)

Brief tidak menyatakan apakah label node dimulai dari 0 atau dari 1. Ini
risiko terbesar: salah tafsir menggeser seluruh graf dan **semua jawaban
salah** (bukan sekadar lambat).

**Strategi deteksi robust (dipakai solver, didokumentasikan di sini):**

| Observasi (atas semua label edge + query) | Keputusan |
|---|---|
| Ada label `0` | **0-based**: label dipakai apa adanya, node `0..N-1` |
| Tidak ada `0`, dan label maksimum `== N` | **1-based**: kurangi 1 dari semua label, node `1..N` → `0..N-1` |
| Tidak ada `0`, dan label maksimum `< N` (ambigu) | **Default 1-based** (kurangi 1) |

**Mengapa default ambigu aman:** bila label hanya `1..N-1` (tanpa `0`, tanpa
`N`), kedua tafsir menghasilkan graf yang **isomorfik lewat geseran +1**:
tafsir 0-based memetakan label `k` ke node `k`, tafsir 1-based ke node `k-1`;
edge dan query bergeser bersama-sama secara konsisten, node yang tidak
pernah disebut (`0` pada tafsir 0-based, `N` pada tafsir 1-based) sama-sama
terisolasi dan tidak pernah ditanya. Jadi jarak antar pasangan query
**identik** di kedua tafsir. Default 1-based dipilih karena label `1..N`
adalah konvensi yang lebih umum pada soal seperti ini; dan bila ternyata
skema aslinya 0-based dengan node `0` yang kebetulan tidak pernah muncul
di edge maupun query, jawabannya tetap sama persis karena alasan isomorfisme
di atas. Satu-satunya kasus yang benar-benar membedakan adalah bila label
`0` atau `N` muncul — dan kedua kasus itu terdeteksi secara pasti oleh dua
baris pertama tabel.

**Pengaman tambahan:** label di luar rentang node yang valid setelah
pemetaan (seharusnya tidak terjadi pada input valid) dijawab `-1`
(kecuali `s == t` yang valid → `0`); solver tidak pernah crash karenanya.
Self-loop `u == v` dibuang saat membangun adjacency (lintasan kosong 0
selalu ≤ bobot loop non-negatif, jadi loop tidak pernah memperbaiki jarak).

## 4. Risiko lain

- **Zero-weight edge (w = 0):** Dijkstra dengan heap biner tetap benar untuk
  bobot non-negatif (termasuk 0). Tidak perlu 0-1 BFS (bobot bukan hanya 0/1)
  dan tidak perlu Dial's algorithm (bobot bisa besar). Jebakan: implementasi
  Dijkstra yang mengasumsikan bobot > 0 untuk early-exit tetap aman karena
  simpul yang di-pop dari heap sudah final berapa pun bobotnya.
- **Multi-edge (beberapa edge u→v):** hanya bobot minimum yang relevan.
  Diduplikasi-minimumkan bila murah (lihat ARCHITECT.md §3); bila tidak,
  Dijkstra tetap benar karena edge yang lebih berat tidak pernah memperbaiki
  jarak — hanya membuang sedikit waktu.
- **Self-loop:** dibuang (lihat §3); loop bobot 0 juga tidak berguna.
- **Graf tak terhubung / query tak terjangkau:** jawab `-1`; Dijkstra
  per-source yang kehabisan heap sebelum semua target settled sudah
  menanganinya (jarak tetap INF → `-1`).
- **Q besar dengan source berulang:** ini peluang optimasi terbesar — satu
  Dijkstra per distinct source menjawab semua query dari source itu
  (lihat ARCHITECT.md §4). Sebaliknya bila hampir semua source berbeda,
  bidirectional Dijkstra per query lebih murah.
- **s == t:** jawab `0` (lintasan kosong), bahkan bila node terisolasi.
  Tidak perlu menjalankan Dijkstra untuk query seperti ini.
- **Q = 0:** output kosong, return code 0. **N = 1 / M = 0:** semua query
  antar node berbeda → `-1`, `s == t` → `0`.
- **Bobot / jarak besar:** jarak total bisa melebihi 32-bit (M × w_max);
  Python int tak terbatas jadi aman; INF internal `10**18` cukup karena
  jarak valid apa pun di bawah itu selama bobot per edge < 10**18/M —
  pada input wajar selalu terpenuhi. Solver memakai int, bukan float.
- **Input tidak rapi:** baris kosong / spasi ekstra ditangani parser
  `split()`; input kosong → output kosong.

## 5. Kandidat algoritma

| Algoritma | Kompleksitas | Menang saat | Kalah saat |
|---|---|---|---|
| Dijkstra heap biner per distinct source + early-exit | O(S·(M+N) log N), S = distinct source | source berulang (S ≪ Q) | S ≈ Q (bayar Dijkstra penuh per query) |
| Bidirectional Dijkstra per query | ~½ eksplorasi tiap arah pada graf acak | S ≈ Q, target jauh dari source | graf sangat asimetris / target dekat (overhead 2 heap) |
| Dijkstra naive O(N²) tanpa heap | O(S·N²) | N sangat kecil | N besar — kalah telak |
| Floyd-Warshall | O(N³) waktu, O(N²) memori | tidak pernah di sini (N besar, sparse) | selalu — ditolak |
| 0-1 BFS / Dial | O(M + C·N) | bobot 0/1 atau C kecil | bobot sembarang besar — ditolak |
| A* | butuh heuristik admissible | — | tidak ada heuristik dari brief — ditolak |

## 6. Strategi yang dipilih

Solver adaptif (detail di `ARCHITECT.md`):

1. Deteksi skema penomoran (§3) + bangun adjacency list (buang self-loop,
   minimumkan multi-edge bila graf cukup padat untuk itu).
2. Kelompokkan query per distinct source.
3. Bila distinct source sedikit dibanding Q → satu Dijkstra per source
   dengan early-exit saat semua target source itu settled.
4. Bila distinct source hampir sebanyak query → bidirectional Dijkstra
   per query (dengan cache pasangan (s,t) yang berulang persis).
5. I/O cepat: `sys.stdin.buffer.read()` + `map(int, ...)`; output digabung
   sekali lewat `"\n".join`.

## 7. Risiko sisa

- Skema penomoran: dimitigasi deteksi §3; kasus ambigu terbukti isomorfik.
- Ukuran hidden suite tidak diketahui; ambang adaptif dipilih konservatif
  (Dijkstra per source tetap benar apa pun ambangnya — ambang hanya
  memengaruhi kecepatan, bukan kebenaran).
- Biaya masuk belum 100% terkonfirmasi $0 (tidak tertulis) → gate di
  `SUBMISSION.md`.
