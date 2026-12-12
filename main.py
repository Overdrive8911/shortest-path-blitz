#!/usr/bin/env python3
"""Shortest-path solver for the Makefun speed contest.

Reads every *.in file from $MAKEFUN_INPUT_DIR (default /input) and writes one
*.out file per input to $MAKEFUN_OUTPUT_DIR (default /output).

Query groups are answered with one Dijkstra run per distinct source.
"""

import os
import sys
from heapq import heappush, heappop

INF = 1 << 62


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    it = iter(map(int, data.split()))

    try:
        n = next(it)
    except StopIteration:
        with open(out_path, "w") as f:
            pass
        return
    m = next(it)
    q = next(it)

    # Adjacency list: adj[u] -> list of (v, w)
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    # Group queries by source, keeping the original output position.
    by_source = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        lst = by_source.get(s)
        if lst is None:
            by_source[s] = [(qi, t)]
        else:
            lst.append((qi, t))

    answers = [0] * q

    # One distance array reused across every Dijkstra run.
    dist = [INF] * n

    for s, queries in by_source.items():
        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        push = heappush
        pop = heappop
        d_get = dist

        while heap:
            d, u = pop(heap)
            if d > d_get[u]:  # stale entry
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < d_get[v]:
                    if d_get[v] == INF:
                        touched.append(v)
                    d_get[v] = nd
                    push(heap, (nd, v))

        for qi, t in queries:
            dt = d_get[t]
            answers[qi] = -1 if dt == INF else dt

        # Reset only the nodes this search touched.
        for v in touched:
            d_get[v] = INF

    if q:
        out = "\n".join(map(str, answers))
        out += "\n"
    else:
        out = ""
    with open(out_path, "w") as f:
        f.write(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass

    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    except OSError:
        names = []

    for name in names:
        base = name[:-3]
        solve(os.path.join(in_dir, name), os.path.join(out_dir, base + ".out"))

    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
