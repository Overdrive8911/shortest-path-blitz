import os
import glob
import heapq


def solve_file(path):
    with open(path, 'rb') as f:
        toks = f.read().split()
    n = len(toks)
    i = 0
    N = int(toks[i]); i += 1
    M = int(toks[i]); i += 1
    Q = int(toks[i]); i += 1

    adj = [[] for _ in range(N)]
    for _ in range(M):
        u = int(toks[i]); v = int(toks[i + 1]); w = int(toks[i + 2]); i += 3
        adj[u].append((v, w))

    qs = [0] * Q
    ts = [0] * Q
    for k in range(Q):
        qs[k] = int(toks[i]); ts[k] = int(toks[i + 1]); i += 2

    by_src = {}
    for idx in range(Q):
        s = qs[idx]
        bucket = by_src.get(s)
        if bucket is None:
            by_src[s] = [idx]
        else:
            bucket.append(idx)

    dist = [None] * N
    ans = [0] * Q
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, idxs in by_src.items():
        dist[s] = 0
        heap = [(0, s)]
        seen = [s]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                dv = dist[v]
                if dv is None:
                    dist[v] = nd
                    seen.append(v)
                    heappush(heap, (nd, v))
                elif nd < dv:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for idx in idxs:
            t = ts[idx]
            dt = dist[t]
            ans[idx] = dt if dt is not None else -1
        for node in seen:
            dist[node] = None

    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    out_name = os.path.splitext(os.path.basename(path))[0] + '.out'
    out_path = os.path.join(output_dir, out_name)
    os.makedirs(output_dir, exist_ok=True)
    with open(out_path, 'w') as f:
        f.write('\n'.join(map(str, ans)))
        if ans:
            f.write('\n')


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    for path in sorted(glob.glob(os.path.join(input_dir, '*.in'))):
        solve_file(path)


if __name__ == '__main__':
    main()
