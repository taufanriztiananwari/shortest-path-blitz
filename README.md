# Shortest Path Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/taufanriztiananwari/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/taufanriztiananwari/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty
[Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
($2 total: 1st $1.30, 2nd $0.40, 3rd $0.30; deadline Sat, Dec 12, 2026,
11:00 PM UTC / Sun, Dec 13, 2026, 06:00 WIB).

## What it is

A single Python 3.13 program (`main.py`, standard library only, no network)
that reads one shortest-path case and writes one line per query with the
exact minimum distance, or `-1` when the target is unreachable. Every
answer is the exact optimum — no heuristics, no approximations. In grading
the case comes from `/input/<id>.in` and answers go to `/output/<id>.out`
(stdin is closed there); run locally it reads stdin and writes stdout.

## Run

```bash
python3 main.py < input.txt
```

Input format: first line `N M Q`, then `M` lines `u v w` (directed edge
u→v, non-negative integer weight), then `Q` lines `s t`. Output: one
integer per line.

Example:

```
$ printf '4 5 4\n0 1 1\n1 2 2\n0 2 5\n2 3 1\n1 3 10\n0 3\n0 2\n3 0\n1 1\n' | python3 main.py
4
3
-1
0
```

## How it wins on CPU time

The solver is **adaptive** — it picks the cheapest exact strategy for the
query pattern:

| Strategy | Used when |
|---|---|
| Dijkstra (binary heap) per distinct source, early-exit once all of that source's targets are settled | distinct sources ≤ Q/3, or ≤ 4 sources |
| Bidirectional Dijkstra per query (forward on the graph, backward on the reversed graph), with an exact-match cache | distinct sources ≈ number of queries |

Fast I/O (`sys.stdin.buffer.read()` + `map(int, ...)`), self-loops dropped,
and multi-edges reduced to their minimum weight when the graph is dense
enough for that to pay off.

## Node numbering

The brief does not state whether nodes are 0-based or 1-based. The solver
auto-detects it: any label `0` means 0-based; no `0` and max label `== N`
means 1-based; the remaining ambiguous case (labels `1..N-1` only)
defaults to 1-based, which is provably equivalent there (the two readings
are isomorphic under a +1 shift, so every query distance is identical).
See `ANALYST.md` §3 for the full reasoning.

## Files

- `main.py` — the solver (the submission; the only file that matters).
- `ANALYST.md` — Stage 1: brief analysis, the 0-based vs 1-based risk.
- `ARCHITECT.md` — Stage 2: adaptive design, per-algorithm detail, test plan.
- `QA-REPORT.md` — Stage 4: correctness + benchmark results (concrete numbers).
- `SUBMISSION.md` — Stage 5: submission text and pending steps.
- `gen_tests.py`, `qa_test.py` — test generator + QA harness (not submitted).

## Verification

See `QA-REPORT.md`: 300 random cases verified against Floyd-Warshall
(0 mismatches), 19 edge cases (zero-weight edges, self-loops, multi-edges,
disconnected graphs, N=1, Q=0, 1-based and 0-based inputs), 60 medium cases
against an independent naive Dijkstra (0 mismatches), per-source vs
bidirectional mode cross-checks (30 trials, identical), indexing-equivalence
checks (10 trials), end-to-end stdin/stdout checks, and benchmarks showing
the solver is 7.5×–25.5× faster than per-query Dijkstra on large sparse
graphs (N=5000–20000).
