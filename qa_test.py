#!/usr/bin/env python3
"""QA harness for main.py (NOT part of the submission).

1. Correctness vs Floyd-Warshall (independent reference, raw label space)
   on 300 random small cases + all edge cases.
2. Correctness vs naive O(N^2) Dijkstra (independent reference) on 60
   medium cases.
3. Cross-check of the two solver modes: forced per-source Dijkstra vs
   forced bidirectional Dijkstra on identical inputs.
4. Indexing equivalence: the same graph fed as 0-based and as 1-based
   must produce identical end-to-end output.
5. End-to-end stdin/stdout checks (exact I/O format, blank lines, Q=0,
   empty input).
6. Benchmarks: solver vs naive Dijkstra per query on large sparse graphs.
Exits non-zero on any mismatch.
"""

import random
import subprocess
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import main as solver
import gen_tests

INF = 10 ** 18


def floyd_warshall(n, edges, queries):
    """Independent reference on the RAW label space: nodes are the labels
    themselves (no 0/1-based assumption), so it also validates the
    solver's indexing detection.  Labels never mentioned are isolated
    and can never be a query endpoint with a finite distance except s==t.
    """
    labels = set()
    for u, v, _ in edges:
        labels.add(u)
        labels.add(v)
    for s, t in queries:
        labels.add(s)
        labels.add(t)
    idx = {x: i for i, x in enumerate(sorted(labels))}
    k = len(idx)
    d = [[INF] * k for _ in range(k)]
    for i in range(k):
        d[i][i] = 0
    for u, v, w in edges:
        i, j = idx[u], idx[v]
        if w < d[i][j]:
            d[i][j] = w
    for m in range(k):
        dm = d[m]
        for i in range(k):
            di = d[i]
            im = di[m]
            if im == INF:
                continue
            for j in range(k):
                nd = im + dm[j]
                if nd < di[j]:
                    di[j] = nd
    out = []
    for s, t in queries:
        dd = d[idx[s]][idx[t]]
        out.append(dd if dd != INF else -1)
    return out


def naive_dijkstra(n, edges, queries, one_based):
    """Independent reference: O(N^2) Dijkstra without a heap, one run per
    query, on internal 0-based indices (ground truth from the generator)."""
    base = 1 if one_based else 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u - base].append((v - base, w))
    out = []
    for s, t in queries:
        src, dst = s - base, t - base
        if src == dst:
            out.append(0)
            continue
        dist = [INF] * n
        done = [False] * n
        dist[src] = 0
        for _ in range(n):
            u = -1
            best = INF
            for i in range(n):
                if not done[i] and dist[i] < best:
                    best = dist[i]
                    u = i
            if u < 0:
                break
            done[u] = True
            if u == dst:
                break
            for v, w in adj[u]:
                nd = dist[u] + w
                if nd < dist[v]:
                    dist[v] = nd
        out.append(dist[dst] if dist[dst] != INF else -1)
    return out


def heap_dijkstra_per_query(n, edges, queries, one_based):
    """Baseline for benchmarks: plain heap Dijkstra, one full run per
    query (no grouping, no early exit, no bidirectional search).  The
    O(N^2) reference above is too slow to time on large graphs."""
    import heapq
    base = 1 if one_based else 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u - base].append((v - base, w))
    out = []
    for s, t in queries:
        src, dst = s - base, t - base
        if src == dst:
            out.append(0)
            continue
        dist = [INF] * n
        dist[src] = 0
        heap = [(0, src)]
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            if u == dst:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        out.append(dist[dst] if dist[dst] != INF else -1)
    return out


def run_solver_stdin(text):
    proc = subprocess.run([sys.executable, "main.py"], input=text.encode(),
                          capture_output=True,
                          cwd=__file__.rsplit("/", 1)[0])
    return proc


def to_input(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return "\n".join(lines) + "\n"


def time_it(fn, *args, repeat=1):
    # Wall clock (perf_counter): process_time() does NOT count CPU time
    # of child processes, so it would report ~0 for the subprocess solver.
    best = None
    res = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        res = fn(*args)
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return res, best


def main():
    failures = 0

    # --- 1. Random small cases vs Floyd-Warshall ---
    cases = gen_tests.random_cases()
    f0 = failures
    t0 = time.process_time()
    for n, edges, queries, one_based in cases:
        proc = run_solver_stdin(to_input(n, edges, queries))
        got = [int(x) for x in proc.stdout.decode().split()] if proc.stdout else []
        want = floyd_warshall(n, edges, queries)
        if proc.returncode != 0 or got != want:
            failures += 1
            print(f"MISMATCH FW: n={n} edges={edges} queries={queries} "
                  f"one_based={one_based} got={got} want={want} "
                  f"rc={proc.returncode} stderr={proc.stderr.decode()[:300]}",
                  flush=True)
    print(f"[1] Floyd-Warshall reference: {len(cases)} random cases, "
          f"{len(cases) - (failures - f0)} OK, {failures - f0} FAIL "
          f"({time.process_time() - t0:.2f}s)", flush=True)

    # --- 2. Edge cases vs Floyd-Warshall (end-to-end) ---
    f0 = failures
    for n, edges, queries, one_based, desc in gen_tests.edge_cases():
        proc = run_solver_stdin(to_input(n, edges, queries))
        got = [int(x) for x in proc.stdout.decode().split()] if proc.stdout else []
        want = floyd_warshall(n, edges, queries)
        ok = proc.returncode == 0 and got == want
        if not ok:
            failures += 1
        print(f"    edge {desc}: got={got} want={want} {'OK' if ok else 'FAIL'}")
    print(f"[2] edge cases: {len(gen_tests.edge_cases())} cases, "
          f"{len(gen_tests.edge_cases()) - (failures - f0)} OK")

    # --- 3. Medium cases vs naive O(N^2) Dijkstra ---
    f0 = failures
    med = gen_tests.medium_cases()
    t0 = time.process_time()
    for n, edges, queries, one_based in med:
        proc = run_solver_stdin(to_input(n, edges, queries))
        got = [int(x) for x in proc.stdout.decode().split()] if proc.stdout else []
        want = naive_dijkstra(n, edges, queries, one_based)
        if proc.returncode != 0 or got != want:
            failures += 1
            print(f"MISMATCH naive Dijkstra: n={n} q={len(queries)} "
                  f"one_based={one_based} got={got} want={want}", flush=True)
    print(f"[3] naive-Dijkstra reference: {len(med)} medium cases, "
          f"{len(med) - (failures - f0)} OK, {failures - f0} FAIL "
          f"({time.process_time() - t0:.2f}s)")

    # --- 4. Mode cross-check: per-source vs bidirectional on same input ---
    f0 = failures
    rng = random.Random(777)
    for trial in range(30):
        n = rng.randint(5, 40)
        m = rng.randint(0, n * 4)
        q = rng.randint(1, 25)
        edges = gen_tests.random_graph(rng, n, m, rng.choice([1, 10, 100]))
        queries = gen_tests.random_queries(rng, n, q)
        # Build internal adjacency exactly as the solver would (0-based).
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            if u != v:
                adj[u].append((v, w))
        radj = [[] for _ in range(n)]
        for u in range(n):
            for v, w in adj[u]:
                radj[v].append((u, w))
        # Per-source answers.
        groups = {}
        for i, (s, t) in enumerate(queries):
            groups.setdefault(s, []).append((i, t))
        ans_a = [-1] * q
        for src, items in groups.items():
            dist = solver._dijkstra(src, {ti for _, ti in items}, adj, n)
            for i, ti in items:
                ans_a[i] = dist[ti] if dist[ti] != INF else -1
                if src == ti:
                    ans_a[i] = 0
        # Bidirectional answers.
        ans_b = [solver._bidirectional(s, t, adj, radj, n) for s, t in queries]
        # End-to-end solver answer (whichever mode it picks).
        proc = run_solver_stdin(to_input(n, edges, queries))
        ans_c = [int(x) for x in proc.stdout.decode().split()]
        if not (ans_a == ans_b == ans_c):
            failures += 1
            print(f"MISMATCH modes trial {trial}: per-source={ans_a} "
                  f"bidir={ans_b} end-to-end={ans_c}", flush=True)
    print(f"[4] mode cross-check (per-source vs bidir vs end-to-end): "
          f"30 trials, {'OK' if failures == f0 else 'FAIL'}")

    # --- 5. Indexing equivalence: same graph 0-based vs 1-based ---
    f0 = failures
    rng = random.Random(2024)
    for trial in range(10):
        n = rng.randint(2, 15)
        edges0 = gen_tests.random_graph(rng, n, rng.randint(0, n * 3), 20)
        queries0 = gen_tests.random_queries(rng, n, rng.randint(1, 8))
        edges1 = [(u + 1, v + 1, w) for u, v, w in edges0]
        queries1 = [(s + 1, t + 1) for s, t in queries0]
        out0 = run_solver_stdin(to_input(n, edges0, queries0)).stdout
        out1 = run_solver_stdin(to_input(n, edges1, queries1)).stdout
        if out0 != out1:
            failures += 1
            print(f"MISMATCH indexing trial {trial}: 0-based={out0!r} "
                  f"1-based={out1!r}", flush=True)
    print(f"[5] indexing equivalence (0-based vs 1-based): 10 trials, "
          f"{'OK' if failures == f0 else 'FAIL'}")

    # --- 6. End-to-end I/O format ---
    inp = ("4 5 4\n0 1 1\n1 2 2\n0 2 5\n2 3 1\n1 3 10\n"
           "0 3\n0 2\n3 0\n1 1\n")
    want_out = "4\n3\n-1\n0\n"
    proc = run_solver_stdin(inp)
    ok = proc.returncode == 0 and proc.stdout.decode() == want_out
    if not ok:
        failures += 1
    print(f"[6] end-to-end: rc={proc.returncode} stdout={proc.stdout.decode()!r} "
          f"expected={want_out!r} {'OK' if ok else 'FAIL'}")
    if proc.stderr:
        print(f"    stderr: {proc.stderr.decode()[:500]}")

    # 1-based version of the same graph must give the same output.
    inp1 = ("4 5 4\n1 2 1\n2 3 2\n1 3 5\n3 4 1\n2 4 10\n"
            "1 4\n1 3\n4 1\n2 2\n")
    proc1 = run_solver_stdin(inp1)
    ok1 = proc1.returncode == 0 and proc1.stdout.decode() == want_out
    if not ok1:
        failures += 1
    print(f"[6b] end-to-end 1-based: stdout={proc1.stdout.decode()!r} "
          f"{'OK' if ok1 else 'FAIL'}")

    # Blank lines / extra whitespace + empty input + Q=0.
    proc2 = run_solver_stdin("\n\n4 5 4\n\n0 1 1\n1 2 2\n0 2 5\n2 3 1\n1 3 10\n\n0 3\n0 2\n3 0\n1 1\n\n")
    ok2 = proc2.returncode == 0 and proc2.stdout.decode() == want_out
    if not ok2:
        failures += 1
    print(f"[6c] whitespace tolerance: {'OK' if ok2 else 'FAIL'} "
          f"stdout={proc2.stdout.decode()!r}")
    proc3 = run_solver_stdin("")
    ok3 = proc3.returncode == 0 and proc3.stdout == b""
    if not ok3:
        failures += 1
    print(f"[6d] empty input: {'OK' if ok3 else 'FAIL'}")
    proc4 = run_solver_stdin("3 1 0\n0 1 4\n")
    ok4 = proc4.returncode == 0 and proc4.stdout == b""
    if not ok4:
        failures += 1
    print(f"[6e] Q=0: {'OK' if ok4 else 'FAIL'} stdout={proc4.stdout!r}")

    # --- 7. Benchmarks ---
    print("[7] benchmarks (perf_counter wall clock, solver = subprocess incl. startup):")
    bench_results = []
    for name, n, edges, queries, one_based in gen_tests.bench_cases():
        text = to_input(n, edges, queries)
        _, t_solver = time_it(
            lambda: subprocess.run([sys.executable, "main.py"],
                                   input=text.encode(), capture_output=True,
                                   cwd=__file__.rsplit("/", 1)[0]),
            repeat=3)
        # Naive baseline: heap Dijkstra per query (in-process, no startup).
        # (The O(N^2) reference is exact but far too slow to time here.)
        _, t_naive = time_it(heap_dijkstra_per_query, n, edges, queries,
                             one_based, repeat=1)
        # Sanity: solver output must equal naive reference.
        proc = subprocess.run([sys.executable, "main.py"], input=text.encode(),
                              capture_output=True,
                              cwd=__file__.rsplit("/", 1)[0])
        got = [int(x) for x in proc.stdout.decode().split()]
        want = heap_dijkstra_per_query(n, edges, queries, one_based)
        agree = got == want
        if not agree:
            failures += 1
        bench_results.append((name, t_solver, t_naive))
        print(f"    {name}: solver={t_solver:.3f}s naive-per-query={t_naive:.3f}s "
              f"speedup={t_naive / max(t_solver, 1e-9):.1f}x "
              f"agree={'OK' if agree else 'FAIL'}", flush=True)

    print(f"\nTOTAL FAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
