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

    answers = [0] * q

    # Group queries by source, keeping the original output position.
    # A query with s == t is answered 0 straight away, with no search, and is
    # not added to the grouping, so a source whose queries are all self-queries
    # triggers no Dijkstra run at all.
    by_source = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            answers[qi] = 0
            continue
        lst = by_source.get(s)
        if lst is None:
            by_source[s] = [(qi, t)]
        else:
            lst.append((qi, t))

    # One distance array reused across every Dijkstra run.
    dist = [INF] * n

    for s, queries in by_source.items():
        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        push = heappush
        pop = heappop
        d_get = dist

        # Early exit support: stop as soon as every queried target of this
        # source is final.  `pending` holds the targets not yet popped, and
        # `limit` caches max(d_get[t] for t in pending) -- the worst distance
        # still worth looking at.  A popped distance above `limit` cannot
        # improve any pending target (heap pops are non-decreasing and weights
        # are non-negative), so the loop can break and the answers be read from
        # the distance array.  `dirty` marks `limit` as stale; it only goes
        # stale when the target currently holding the maximum changes, so the
        # recompute is rare.
        pending = {t for _, t in queries}
        limit = INF
        dirty = False

        while heap:
            d, u = pop(heap)
            if d > d_get[u]:  # stale entry
                continue
            if pending:
                if dirty:
                    limit = max(d_get[t] for t in pending)
                    dirty = False
                if d > limit:
                    break  # no pending target can improve any more
            else:
                break  # every target already final
            if u in pending:
                pending.discard(u)
                if d_get[u] == limit:
                    dirty = True
                if not pending:
                    break
            for v, w in adj[u]:
                nd = d + w
                cur = d_get[v]
                if nd < cur:
                    if cur == INF:
                        touched.append(v)
                    if cur == limit:
                        dirty = True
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
