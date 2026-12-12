# Shortest-path solver (Makefun speed contest)

[![make.fun entry](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![make.fun rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Overdrive8911/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![make.fun reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Overdrive8911/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

`main.py` answers many single-source shortest-path queries on a directed,
non-negatively weighted graph. `test_main.py` checks it against a brute-force
Floyd–Warshall implementation on randomised inputs.

## Input format

Each `*.in` file contains whitespace-separated integers:

```
N M Q
u1 v1 w1
...
uM vM wM
s1 t1
...
sQ tQ
```

- `N` — number of nodes, labelled `0 .. N-1`
- `M` — number of directed edges
- `Q` — number of queries
- each edge line `u v w` is a directed edge `u -> v` with weight `w >= 0`
  (parallel edges and self-loops are allowed)
- each query line `s t` asks for the length of the shortest path from `s` to `t`

Everything is read from one buffer and tokenised, so any amount of whitespace
(including newlines) is accepted. An empty file produces an empty output file.
`N M Q` must be present when the file is non-empty.

## Output format

For each input `foo.in` the solver writes `foo.out` with **one line per query,
in the same order as the queries appeared in the input**, containing the
shortest distance from `s` to `t`, or `-1` when `t` is unreachable from `s`.
A query `s s` yields `0`. A zero-query input produces an empty file.

## Algorithm

1. **Parse and build an adjacency list** `adj[u] = [(v, w), ...]`.
2. **Group queries by source.** All queries sharing the same `s` are stored
   together with their original index `qi`, so the output can be written in
   input order without re-scanning.
3. **One Dijkstra per distinct source.** For each group:
   - push `(0, s)` on a `heapq` binary heap (`0 <= w` guarantees correctness);
   - pop the smallest `(d, u)`; if `d > dist[u]` the entry is **stale**
     (a shorter path to `u` was found after it was pushed) and is skipped;
     this is faster than a per-node "visited" array and avoids a second heap;
   - relax each outgoing edge: if `d + w < dist[v]`, record `v`, update
     `dist[v]` and push `(d + w, v)`;
   - when the heap is empty, its group's answers are read straight from
     `dist`, mapping `INF` to `-1`.
4. **Reset only the touched nodes.** A single `dist` array of size `N` is
   allocated once and reused for every source. Whenever a node first gets a
   finite distance it is appended to `touched`, and after each Dijkstra only
   those nodes are set back to `INF`. This keeps the reset cost proportional to
   the part of the graph the search actually reached instead of `O(N)` per
   distinct source.

## Complexity

Let `R` be the number of distinct sources among the `Q` queries.

- Time: `O(Q + Σ over distinct sources ( M_visited log N_visited ) )`, i.e.
  `O(Q + R · (E log V))` in the worst case, where `E` and `V` are the edges and
  nodes reached per search. `R` Dijkstra runs, each `O((V + E) log V)` with this
  heap; grouping also removes all duplicate-source work.
- Space: `O(N + M + Q)` — adjacency list, one reused distance array, the
  queries and the answers. `INF` is `1 << 62`, so weights and path sums must
  stay well below that (they do for any 64-bit-safe instance).

## Running on input/output directories

The program does not take file arguments. It processes **every `*.in` file**
in an input directory and writes the matching `*.out` files into an output
directory:

| Variable               | Default    | Meaning                          |
| ---------------------- | ---------- | -------------------------------- |
| `MAKEFUN_INPUT_DIR`    | `/input`   | directory scanned for `*.in`     |
| `MAKEFUN_OUTPUT_DIR`   | `/output`  | directory for the `*.out` files  |

```sh
mkdir -p my_in my_out
cp sample1.in my_in/
MAKEFUN_INPUT_DIR=my_in MAKEFUN_OUTPUT_DIR=my_out python3 main.py
cat my_out/sample1.out
```

Files are processed in sorted name order (`sample1.in` -> `sample1.out`). The
output directory is created if missing; a missing or unreadable input directory
is treated as "no inputs" and the program exits quietly. The process finishes
with `os._exit(0)` after flushing stdout/stderr, so any buffered library
output must be flushed before that point.

## Tests

`test_main.py` generates random graphs (`N <= 8`, up to 16 edges, up to 10
queries, weights `1..10`), computes the reference answers with
Floyd–Warshall, runs `main.py` as a subprocess in a temporary directory with
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` set, and compares the output
token by token. It runs 300 seeded trials (`random.Random(12345)`), stops after
3 mismatching cases, and exits non-zero on failure.

```sh
python3 test_main.py
```

Expected output on success:

```
PASS: 300 random cases matched Floyd-Warshall
```

Note the test builds the input in one file named `case.in` that is overwritten
on each trial, and compares only the answer values, so line ordering is checked
implicitly through the sequence of tokens.
