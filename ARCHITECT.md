# Tahap 2 — Architect: Rancangan Solver Adaptif

Bounty: Shortest Path Blitz — satu program Python 3.13, stdlib only, tanpa
jaringan. Dokumen analisis: `ANALYST.md`. Target: jawaban eksak + CPU time
seminimal mungkin pada graf berarah sparse besar, bobot non-negatif.

## 1. Struktur kode (`main.py`, satu file)

```
solve()                 — entry point: parse stdin cepat, deteksi indexing,
                          bangun graf, dispatch strategi, tulis stdout
_dijkstra(src, targets, adj, n)
                        — Dijkstra heap biner per source, early-exit saat
                          semua target source itu settled
_bidirectional(s, t, adj, radj, n)
                        — bidirectional Dijkstra per query (graf berarah:
                          maju di adj, mundur di reverse adj)
_build_adj(...)         — adjacency list (+ dedup min-edge bila menguntungkan)
```

Tidak ada dependensi, tidak ada I/O file, tidak ada `print` debug. Semua
fungsi murni (mudah diuji unit). Satu-satunya struktur data besar adalah
adjacency list dan array jarak per run.

## 2. Deteksi penomoran node (implementasi ANALYST.md §3)

Kumpulkan `min_label` dan `max_label` atas **semua** label edge (`u`, `v`)
dan query (`s`, `t`) saat parsing:

```
if min_label == 0:            # ada label 0 → 0-based
    offset = 0; size = max(N, max_label + 1)
elif max_label == N:          # label 1..N → 1-based
    offset = -1; size = N
else:                         # ambigu (label 1..N-1) → default 1-based
    offset = -1; size = N    # terbukti isomorfik, lihat ANALYST.md §3
```

Semua label dipetakan `label + offset` ke indeks internal `0..size-1`.
Label yang setelah pemetaan jatuh di luar `[0, size)` (input malformed,
seharusnya tidak terjadi) → query yang menyentuhnya dijawab `-1` tanpa
menjalankan Dijkstra.

## 3. Pembangunan graf

- Adjacency list: `adj = [[] for _ in range(size)]`, tiap entri list
  pasangan `(v, w)`.
- **Self-loop (`u == v`) dibuang** — lintasan kosong 0 selalu ≤ bobot loop
  (w ≥ 0), jadi loop tidak pernah memperbaiki jarak apa pun.
- **Multi-edge:** hanya bobot minimum per pasangan (u, v) yang relevan.
  Minimumisasi via dict per node berharga O(M) operasi dict — menguntungkan
  bila graf cukup padat sehingga duplikat mungkin banyak, merugikan bila
  graf sangat sparse (dict overhead > manfaat). Aturan:
  - `M > 8 * size` → bangun via `dict` per node (`d[v] = min(d.get(v), w)`),
    lalu konversi ke list pasangan. Duplikat terbuang sebelum Dijkstra.
  - Selain itu → append langsung; Dijkstra tetap benar (edge berat yang
    redundan hanya gagal memperbaiki jarak).
  Aturan ini hanya memengaruhi kecepatan, bukan kebenaran.
- **Reverse adjacency (`radj`)** hanya dibangun bila mode bidirectional
  terpilih (lihat §4) — menghemat waktu dan memori pada mode per-source.

## 4. Pemilihan strategi (adaptif)

Kelompokkan query per distinct source: `groups: src -> [(idx, target)]`.
Misal `S = len(groups)`, `Q` = jumlah query.

```
if Q == 0:                         → tidak ada output
elif S * 3 <= Q or S <= 4:        → MODE PER-SOURCE
else:                             → MODE BIDIRECTIONAL
```

Rasional ambang:

- Mode per-source menjalankan ≤ S Dijkstra; mode bidirectional menjalankan
  Q bidirectional-Dijkstra (masing-masing ~separuh eksplorasi satu Dijkstra
  penuh pada graf acak, tapi dengan overhead dua heap + reverse adj).
- Bila `S <= Q/3`, per-source menjalankan paling banyak sepertiga jumlah
  run — menang jelas, apalagi dengan early-exit (§5).
- `S <= 4` selalu per-source: ≤ 4 Dijkstra penuh hampir selalu lebih murah
  daripada Q bidirectional, dan tanpa biaya membangun `radj`.
- Bila `S ≈ Q`, tiap source hanya menjawab ~1 query: bidirectional yang
  berhenti saat kedua frontier bertemu jauh lebih murah daripada Dijkstra
  penuh dari source (yang menjelajah sampai target settled — bisa hampir
  seluruh graf bila target jauh).

### Mode per-source — `_dijkstra(src, targets, adj, n)`

- `dist = [INF] * n`, `dist[src] = 0`, heap `[(0, src)]`.
- `remaining` = himpunan target unik kecuali `src` (jarak `src` = 0).
- Pop simpul: bila `d != dist[u]` lewati (entri basi). Bila `u` adalah
  target, hapus dari `remaining`; bila `remaining` kosong → **berhenti**
  (semua jarak target sudah final — simpul yang di-pop dari heap Dijkstra
  bersifat final, jadi tidak perlu melanjutkan).
- Relaksasi biasa `nd = d + w; bila nd < dist[v]` → update + push.
- Jawaban query: `dist[t]` bila `< INF`, else `-1`; `s == t` → `0`
  (sudah tercakup karena `dist[src] = 0`).

Early-exit adalah kemenangan besar saat target-target dekat dengan source
atau berkelompok — Dijkstra berhenti jauh sebelum menjelajah seluruh graf.

### Mode bidirectional — `_bidirectional(s, t, adj, radj, n)`

- Bila `s == t` → `0` langsung (tanpa heap).
- Dua Dijkstra simultan: maju dari `s` di `adj`, mundur dari `t` di `radj`
  (edge dibalik — benar untuk graf berarah).
- `best` = jarak s–t terbaik yang ditemukan lewat simpul pertemuan
  (`d_f[u] + d_b[u]`), diperbarui tiap kali simpul/relaksasi menyentuh sisi
  lain. Tiap iterasi kembangkan sisi yang `heap[0]`-nya lebih kecil.
- **Kondisi berhenti:** `min(hf) + min(hb) >= best` → tidak ada lintasan
  lebih baik yang bisa ditemukan (semua lintasan belum ditemukan melewati
  kedua frontier dengan total ≥ jumlah minimum itu). Ini kondisi berhenti
  standar bidirectional Dijkstra dan eksak.
- Bila heap salah satu sisi habis tanpa pertemuan → `-1`.
- **Cache pasangan:** `cache[(s, t)]` — query (s, t) yang berulang persis
  dijawab dari cache tanpa menjalankan ulang.

## 5. Optimasi kecepatan (detail implementasi)

- **I/O:** `data = list(map(int, sys.stdin.buffer.read().split()))` — satu
  kali baca + satu kali konversi C-level; output `"\n".join` sekali.
- **Binding lokal:** `heappush`/`heappop` di-bind ke variabel lokal di
  dalam loop panas; `adj[u]` diakses sekali per pop.
- **Array jarak list Python berisi int** — `10**18` sebagai INF (int, bukan
  float, supaya `d + w` tetap int eksak; jarak valid selalu < INF pada
  input wajar).
- **Tanpa rekursi** (tidak ada risiko recursion depth), tanpa struktur
  data eksotis.
- **Tidak ada pekerjaan per query yang berulang** di mode per-source:
  pengelompokan dilakukan sekali; di mode bidirectional, cache pasangan.

## 6. Rencana pengujian (dijalankan Tahap 4, QA)

- `gen_tests.py`: generator case acak (seed tetap) + edge case + bench case.
- `qa_test.py`:
  - Kebenaran vs Floyd-Warshall (referensi independen, N kecil) pada
    ratusan case acak + semua edge (unreachable, self-loop, bobot 0,
    multi-edge, disconnect, N=1, M=0, Q=0, 1-based vs 0-based, graf besar
    sparse).
  - Kebenaran vs Dijkstra naive O(N²) (referensi independen kedua) pada
    case sedang.
  - Cross-check kedua mode: paksa mode per-source dan mode bidirectional
    pada input yang sama → jawaban harus identik.
  - Kebenaran deteksi indexing: input 1-based dan 0-based yang ekuivalen
    harus menghasilkan jawaban yang sama.
  - End-to-end stdin/stdout (format persis, baris kosong, input kosong).
  - Benchmark: solver vs Dijkstra naive per query pada graf besar sparse;
    bandingkan kedua mode pada S kecil vs S ≈ Q.
- Kriteria lolos: **0 mismatch** di semua uji kebenaran; benchmark
  menunjukkan solver jauh lebih cepat daripada baseline naive per query.
