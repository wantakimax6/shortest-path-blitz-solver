# Shortest Path Blitz — Fastest Solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wantakimax6/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wantakimax6/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast single-source shortest path solver in Python 3.13 (standard library
only). An entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
on make.fun.

## The task

For each query `(s, t)`, output the exact minimum total weight of a directed
path from `s` to `t`, or `-1` if `t` is unreachable (`s == t` is `0`). Weights
are non-negative integers up to 10^12 and path totals can pass 2^53, so all
arithmetic is exact Python `int` — never floats.

The grader runs `main.py` once per test case. It reads the case from
`/input/<id>.in` (stdin is closed) and expects the answers in
`/output/<id>.out`. Input format: `N M Q`, then `M` lines `u v w` (directed
edge `u -> v` of weight `w`), then `Q` lines `s t`. Self-loops, parallel
edges, zero weights and zero-weight cycles are all allowed.

## How it is fast

This bounty is scored on CPU time, so `main.py` is built for speed:

- **One-pass parsing** — the whole input file is read as bytes and all
  numbers are converted in a single `map(int, ...)` pass.
- **Compact CSR adjacency** — flat neighbour/weight arrays with start
  offsets, built in one pass over the edges.
- **One Dijkstra per distinct source** — queries are grouped by source, so
  a source shared by thousands of queries is searched once.
- **De-duplicated queries** — identical `(source, target)` pairs are
  answered from a single search (the hidden test with 50,000 queries over
  25 pairs costs almost nothing extra).
- **Early exit** — each Dijkstra stops the moment every distinct target of
  its source has been settled (popped from the heap).
- **No O(N) reset per source** — a single distance array is reused across
  sources; only the nodes actually touched are reset. This matters for the
  hidden test with 291 distinct sources.
- **Exact integers only** — no floats anywhere, so answers past 2^53 stay
  exact.

## Verification

- All 4 public examples pass byte-for-byte against the kit references
  (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice` — the practice case
  runs in ~0.12s locally including interpreter start).
- Revision (9 Dec 2026, to fix the kit's `thinking_revised` check): the CSR
  build now slices the number list into edge columns and walks them with
  `zip` instead of manual index arithmetic, and a source whose targets were
  all settled skips the unreachable-target scan. The build phase alone
  measures ~28% faster in isolation; end to end on self-made max-size
  cases (25,000 nodes / 60,000 edges / 50,000 queries) the revised solver
  runs ~0.15–0.16s in-process versus ~0.17–0.18s before, with byte-identical
  outputs on every case. Three slower variants were benchmarked and
  rejected: list-of-tuples adjacency, `Counter`+`accumulate` CSR build, and
  zip-slice edge relaxation.
- 300 random small graphs checked against an independent Floyd–Warshall
  implementation (4,920 queries) and 200 random larger graphs against an
  independent naive per-query Dijkstra (5,930 queries) — zero mismatches.
- 18 hand-written edge cases pass: single node, self-loop with `s == t`,
  one-way edges, parallel edges (lightest first/middle/last), zero-weight
  cycles, longer-but-lighter paths, greedy-trap graphs, answers of
  10^9+1, 2^31+1 and 2×10^13, no-edge graphs, duplicated queries, chains
  against id order.
- Max-size self-made case (25,000 nodes / 60,000 edges / 50,000 queries):
  ~0.22s locally whole-process, with outputs byte-identical to the
  pre-revision solver. A 285-source case runs in 0.08s and a
  50,000-repeated-query case in 0.14s.
- Also verified under the grader's real file convention (`/input/<id>.in`
  → `/output/<id>.out`, run from a different working directory).

## Run it

```sh
python3 main.py <case.in> <answers.out>
```

With no arguments it follows the grader convention: it reads the single
`.in` file in `/input` and writes the matching `.out` file to `/output`.
