"""Shortest Path Blitz: fastest exact Dijkstra solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Standard input is closed and stdout is not read, so everything goes
through those files.

Method: parse the whole input as ints, build a directed adjacency list,
group queries by source (duplicate (s, t) pairs share one answer), and
run one heapq Dijkstra per distinct source, stopping as soon as every
target that source was asked about has settled. Distances are exact
Python ints (answers can pass 2**53), never floats. Zero-weight edges
and zero cycles are handled by plain Dijkstra, which stays correct for
non-negative weights. Distance arrays are reused across sources with a
generation stamp, so a run with many sources never pays an O(N) reset.
"""

import os
from heapq import heappop, heappush


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    name = names[0]
    case_id = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    # Materialize the ints first: list(map(...)) converts in one C loop,
    # and next() on a list iterator is cheaper than on a lazy map.
    it = iter(list(map(int, data.split())))
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    ans = [0] * q

    if m == 0:
        # No edges: only s == t is reachable, at distance 0.
        for i in range(q):
            s = next(it)
            t = next(it)
            if s != t:
                ans[i] = -1
    else:
        # Group query indices by source, then by target (dedupe pairs).
        by_source = {}
        for i in range(q):
            s = next(it)
            t = next(it)
            if s == t:
                ans[i] = 0
                continue
            d = by_source.get(s)
            if d is None:
                by_source[s] = {t: [i]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [i]
                else:
                    lst.append(i)

        dist = [0] * n
        seen = [0] * n
        wanted = [0] * n
        gen = 0
        push = heappush
        pop = heappop
        for s, targets in by_source.items():
            gen += 1
            dist[s] = 0
            seen[s] = gen
            for t in targets:
                wanted[t] = gen
            heap = [(0, s)]
            remaining = len(targets)
            while heap and remaining:
                d, u = pop(heap)
                if d != dist[u]:
                    continue  # stale heap entry
                if wanted[u] == gen:
                    # u is a target of this source and just settled:
                    # its distance is final (non-negative weights).
                    for i in targets[u]:
                        ans[i] = d
                    wanted[u] = 0  # answered; never counted twice
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if seen[v] != gen or nd < dist[v]:
                        seen[v] = gen
                        dist[v] = nd
                        push(heap, (nd, v))
            # Whatever targets are left were never settled: unreachable.
            for t, idxs in targets.items():
                if wanted[t] == gen:
                    for i in idxs:
                        ans[i] = -1

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "wb") as f:
        f.write("\n".join(map(str, ans)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
