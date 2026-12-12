#!/usr/bin/env python3
"""Randomized correctness test: main.py vs brute-force Floyd-Warshall."""

import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")
INF = float("inf")


def floyd_warshall(n, edges):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            for j in range(n):
                nd = dik + dk[j]
                if nd < di[j]:
                    di[j] = nd
    return d


def make_case(rng, max_n=8, max_m=16, max_q=10):
    n = rng.randint(1, max_n)
    m = rng.randint(0, max_m)
    q = rng.randint(0, max_q)
    edges = []
    for _ in range(m):
        u = rng.randrange(n)
        v = rng.randrange(n)
        w = rng.randint(1, 10)
        edges.append((u, v, w))
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
    return n, edges, queries


def expected(n, edges, queries):
    d = floyd_warshall(n, edges)
    out = []
    for s, t in queries:
        val = d[s][t]
        out.append(-1 if val == INF else val)
    return out


def run_case(n, edges, queries, in_dir, out_dir):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    with open(os.path.join(in_dir, "case.in"), "w") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))

    env = dict(os.environ)
    env["MAKEFUN_INPUT_DIR"] = in_dir
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    proc = subprocess.run(
        [sys.executable, MAIN], env=env, capture_output=True, timeout=60
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "main.py failed rc=%d\nstderr:\n%s"
            % (proc.returncode, proc.stderr.decode(errors="replace"))
        )

    with open(os.path.join(out_dir, "case.out")) as f:
        text = f.read()
    got = [int(x) for x in text.split()]
    return got


def main():
    rng = random.Random(12345)
    trials = 300
    failures = 0

    with tempfile.TemporaryDirectory() as tmp:
        in_dir = os.path.join(tmp, "in")
        out_dir = os.path.join(tmp, "out")
        os.makedirs(in_dir)
        os.makedirs(out_dir)

        for i in range(1, trials + 1):
            n, edges, queries = make_case(rng)
            want = expected(n, edges, queries)
            got = run_case(n, edges, queries, in_dir, out_dir)
            if got != want:
                failures += 1
                print("MISMATCH on trial %d" % i)
                print("  n=%d edges=%r" % (n, edges))
                print("  queries=%r" % (queries,))
                print("  want=%r" % (want,))
                print("  got =%r" % (got,))
                if failures >= 3:
                    break

    if failures == 0:
        print("PASS: %d random cases matched Floyd-Warshall" % trials)
        return 0
    print("FAIL: %d mismatching case(s)" % failures)
    return 1


if __name__ == "__main__":
    sys.exit(main())
