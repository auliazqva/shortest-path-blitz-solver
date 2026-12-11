# Shortest Path Blitz — Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/auliazqva/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/auliazqva/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the [make.fun bounty "Shortest Path Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6):
exact directed shortest paths for up to 50,000 queries on graphs up to
25,000 nodes / 60,000 edges, weights up to 10^12, answers exact past 2^53.
Pure Python 3.13 standard library, single file `main.py`. It reads the one
case in `$MAKEFUN_INPUT_DIR` (default `/input`) and writes answers to
`$MAKEFUN_OUTPUT_DIR` (default `/output`).

## Algorithm

- Fast parse: one `read()` + `list(map(int, data.split()))`; adjacency as
  list-of-lists of `(v, w)` tuples, self-loops dropped.
- Queries grouped by source — one Dijkstra run serves every query sharing
  a source, stopping as soon as all of that source's targets are settled.
  `s == t` answers 0 immediately; `M = 0` short-circuits.
- Few sources: fresh distance list per source. Many sources: one list
  reused, only touched entries reset (no fresh N-list per source).
- Small integer weights (max ≤ 64, few sources): Dial's bucket queue —
  tentative distances lie within `[cur, cur + max_w]`, so a circular
  array of `max_w + 1` buckets of bare nodes replaces heap tuples. If
  distances turn out far apart, the live queue is handed to a binary heap.
- Repeated targets convert to text once per source (cache), then a single
  `"\n".join` writes all answers.

## Verification & benchmarks (local, Python 3.12, shared VM)

- All 4 public examples match byte-for-byte, including the practice case
  (13,003 nodes, 27,207 edges, 10,000 queries) in ~122 ms incl. startup.
- Fuzz vs a naive per-query Dijkstra reference: 300 small random graphs
  (zero weights, parallel edges, self-loops, unreachable, 10^12 weights),
  8 Dial-path graphs, exact 3×10^13 chain answer, `M = 0` — all match.
- Simulated hidden-style cases (best of 5, incl. interpreter startup):
  sparse 15k/30k ≈ 96 ms, many-ties grid (Dial) ≈ 84 ms, chain 20k ≈ 99 ms,
  road grid ≈ 94 ms, fan-out ≈ 110 ms, many-sources ≈ 107 ms, no-edges
  ≈ 29 ms. Dial measured 2.1× faster than heap Dijkstra on the ties case
  (16.7 ms vs 35.4 ms solve-only). A naive per-query Dijkstra needed
  ~86 s solve-only on the sparse case where grouping needs ~20 ms.

## License

MIT — see [LICENSE](LICENSE).
