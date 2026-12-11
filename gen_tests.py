#!/usr/bin/env python3
"""Test-case generator for the shortest-path solver (NOT part of the submission).

Generates deterministic (seeded) random graphs plus hand-built edge cases,
as (n, edges, queries, one_based) tuples.  Used by qa_test.py.
"""

import random


def random_graph(rng, n, m, w_max, one_based=False):
    """Random directed graph; node labels shifted by 1 when one_based."""
    base = 1 if one_based else 0
    edges = []
    for _ in range(m):
        u = rng.randrange(n) + base
        v = rng.randrange(n) + base
        w = rng.randint(0, w_max)
        edges.append((u, v, w))
    return edges


def random_queries(rng, n, q, one_based=False):
    base = 1 if one_based else 0
    return [(rng.randrange(n) + base, rng.randrange(n) + base)
            for _ in range(q)]


def random_case(rng, n, m, q, w_max, one_based=False):
    return (n, random_graph(rng, n, m, w_max, one_based),
            random_queries(rng, n, q, one_based), one_based)


def edge_cases():
    """Hand-built edge cases: (n, edges, queries, one_based, description).

    Expected answers are computed by the reference in qa_test.py, not
    hard-coded here (except where noted in the description).
    """
    return [
        # N=1, no edges: s==t -> 0.
        (1, [], [(0, 0)], False, "N=1, M=0, s==t"),
        # N=1, one self-loop: s==t -> 0.
        (1, [(0, 0, 5)], [(0, 0)], False, "N=1, self-loop only"),
        # M=0, distinct nodes -> -1.
        (3, [], [(0, 1), (2, 0), (1, 1)], False, "M=0, unreachable + s==t"),
        # Q=0 -> no output lines.
        (3, [(0, 1, 4)], [], False, "Q=0"),
        # Unreachable target.
        (4, [(0, 1, 1), (1, 2, 2)], [(0, 3), (0, 2), (3, 0)], False,
         "unreachable + reachable"),
        # Zero-weight edges (incl. a zero-weight path beating a positive one).
        (4, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (0, 3, 5)],
         [(0, 3), (0, 2)], False, "zero-weight path"),
        # Zero-weight cycle.
        (3, [(0, 1, 0), (1, 0, 0), (1, 2, 7)], [(0, 2)], False,
         "zero-weight cycle"),
        # Multi-edge: only the minimum matters.
        (3, [(0, 1, 9), (0, 1, 2), (0, 1, 5), (1, 2, 3)],
         [(0, 2), (0, 1)], False, "multi-edge min"),
        # Self-loops (positive and zero) must not change anything.
        (3, [(0, 0, 0), (1, 1, 100), (0, 1, 4), (1, 2, 1)],
         [(0, 2), (0, 0), (1, 1)], False, "self-loops ignored"),
        # Disconnected components.
        (6, [(0, 1, 1), (1, 2, 1), (3, 4, 2), (4, 5, 2)],
         [(0, 2), (0, 5), (3, 5), (5, 3)], False, "disconnected"),
        # Directed: reverse direction unreachable.
        (3, [(0, 1, 1), (1, 2, 1)], [(2, 0), (2, 1), (0, 2)], False,
         "directed asymmetry"),
        # 1-based labels, same graph as the directed case above.
        (3, [(1, 2, 1), (2, 3, 1)], [(3, 1), (3, 2), (1, 3)], True,
         "1-based directed"),
        # 1-based with label N present (forces 1-based detection).
        (4, [(1, 4, 3), (4, 2, 2), (2, 3, 1)], [(1, 3), (1, 4)], True,
         "1-based, label N present"),
        # 0-based with label 0 present.
        (4, [(0, 3, 3), (3, 1, 2), (1, 2, 1)], [(0, 2), (0, 3)], False,
         "0-based, label 0 present"),
        # Ambiguous labels 1..N-1 only (no 0, no N): default 1-based.
        (4, [(1, 2, 2), (2, 3, 3)], [(1, 3)], False,
         "ambiguous labels 1..N-1"),
        # Huge weights.
        (3, [(0, 1, 10**12), (1, 2, 10**12)], [(0, 2)], False,
         "huge weights"),
        # Long chain vs shortcut.
        (5, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (0, 4, 10)],
         [(0, 4)], False, "chain beats direct edge"),
        # Diamond: two paths, shorter one wins.
        (4, [(0, 1, 1), (0, 2, 5), (1, 3, 1), (2, 3, 1)],
         [(0, 3)], False, "diamond"),
        # Repeated queries, same source, many targets.
        (5, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)],
         [(0, 1), (0, 2), (0, 3), (0, 4), (0, 1)], False,
         "one source, repeated queries"),
    ]


def random_cases(seed=12345, count=300):
    """Random small cases suitable for Floyd-Warshall verification."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        n = rng.randint(1, 12)
        m = rng.randint(0, n * 3)
        q = rng.randint(0, 10)
        w_max = rng.choice([0, 1, 5, 10, 100])
        one_based = rng.random() < 0.5
        cases.append(random_case(rng, n, m, q, w_max, one_based))
    return cases


def medium_cases(seed=999, count=60):
    """Medium cases verified against an independent naive Dijkstra."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        n = rng.randint(13, 60)
        m = rng.randint(0, n * 4)
        q = rng.randint(1, 30)
        w_max = rng.choice([1, 10, 100, 1000])
        one_based = rng.random() < 0.5
        cases.append(random_case(rng, n, m, q, w_max, one_based))
    return cases


def bench_cases(seed=7):
    """Larger sparse graphs for timing benchmarks."""
    rng = random.Random(seed)
    cases = []
    # Few sources, many queries -> per-source mode should shine.
    n, m, q = 5000, 15000, 500
    edges = random_graph(rng, n, m, 100)
    queries = [(rng.randrange(5), rng.randrange(n)) for _ in range(q)]
    cases.append(("few-sources N=5000 M=15000 Q=500 S=5",
                  n, edges, queries, False))
    # Many distinct sources -> bidirectional mode.
    n, m, q = 5000, 15000, 500
    edges = random_graph(rng, n, m, 100)
    queries = random_queries(rng, n, q)
    cases.append(("many-sources N=5000 M=15000 Q=500 S~500",
                  n, edges, queries, False))
    # Bigger sparse graph, few sources.
    n, m, q = 20000, 60000, 200
    edges = random_graph(rng, n, m, 1000)
    queries = [(rng.randrange(3), rng.randrange(n)) for _ in range(q)]
    cases.append(("big-sparse N=20000 M=60000 Q=200 S=3",
                  n, edges, queries, False))
    # Bigger sparse graph, many sources.
    n, m, q = 20000, 60000, 200
    edges = random_graph(rng, n, m, 1000)
    queries = random_queries(rng, n, q)
    cases.append(("big-sparse-many-src N=20000 M=60000 Q=200",
                  n, edges, queries, False))
    # Long chain (worst case for bidirectional meeting point).
    n = 10000
    edges = [(i, i + 1, 1) for i in range(n - 1)]
    queries = [(0, n - 1), (0, 5000), (9999, 0)]
    cases.append(("chain N=10000", n, edges, queries, False))
    # Dense-ish graph (triggers dict min-edge dedup: M > 8N).
    n, m, q = 500, 6000, 100
    edges = random_graph(rng, n, m, 50)
    queries = random_queries(rng, n, q)
    cases.append(("dense-dedup N=500 M=6000 Q=100",
                  n, edges, queries, False))
    return cases
