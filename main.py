"""Shortest Path Blitz: exact fastest solver, Python 3.13 stdlib only.

Reads one case from /input/<id>.in and writes one answer per query to
/output/<id>.out. Standard input is closed and standard output is not read.

Input format: line 1 "N M Q", then M lines "u v w" (directed edge u->v of
weight w), then Q lines "s t" (query). Nodes are 0..N-1, weights are
integers 0..10^12. Output: one line per query, the exact minimum total
weight from s to t, or -1 when t is unreachable from s (0 when s == t).
Answers can exceed 2**53 (up to ~10**16), so exact Python ints throughout.

Method (exact in all paths): Dijkstra with a binary heap, run once per
distinct query source, with answers cached per source.
  * Adjacency is a flat CSR (compressed sparse row): one pair of arrays
    for all edge targets/weights, so the inner loop is tight index
    arithmetic with no tuple unpacking.
  * Distances and "is a target of this source" use stamp arrays instead
    of fresh N-sized lists per source, so a run with hundreds of sources
    pays no O(N) reset per source.
  * Each run stops the moment its last distinct target is settled, so
    sources whose targets are near never scan the whole reachable set.
  * Self-loops are dropped while building the CSR (weight >= 0, so a
    self-loop can never improve a distance); parallel edges are kept and
    Dijkstra picks the lightest use.
  * M == 0 is answered without building any graph: -1 except s == t.
"""

import os
from heapq import heappop, heappush

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def solve(data):
    """Solve one case given as raw input bytes; return the answer list."""
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    ans = [-1] * q

    # Group queries by source; s == t is answered at once (0) and never
    # enters a search. by_src: source -> list of (target, query index).
    by_src = {}
    p = 3 + 3 * m
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[qi] = 0
        else:
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(t, qi)]
            else:
                lst.append((t, qi))

    if not by_src or m == 0:
        # No edges: every non-trivial query is unreachable.
        return ans

    # ---- Build CSR adjacency, dropping self-loops. ----
    head = [0] * (n + 1)
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        p += 3
        if u != v:
            head[u + 1] += 1
    for i in range(n):
        head[i + 1] += head[i]
    ecount = head[n]
    to_arr = [0] * ecount
    w_arr = [0] * ecount
    cur = head[:n]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        if u != v:
            j = cur[u]
            cur[u] = j + 1
            to_arr[j] = v
            w_arr[j] = w

    # ---- One Dijkstra per distinct source. ----
    dist = [0] * n
    dmark = [0] * n
    tmark = [0] * n
    mark = 0
    for s, qlist in by_src.items():
        mark += 1
        remaining = 0
        for t, _ in qlist:
            if tmark[t] != mark:
                tmark[t] = mark
                remaining += 1
        dmark[s] = mark
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if tmark[u] == mark:
                remaining -= 1
                if remaining == 0:
                    break
            du = d
            for i in range(head[u], head[u + 1]):
                v = to_arr[i]
                nd = du + w_arr[i]
                if dmark[v] != mark or nd < dist[v]:
                    dmark[v] = mark
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for t, qi in qlist:
            if dmark[t] == mark:
                ans[qi] = dist[t]

    return ans


def main():
    names = os.listdir(INPUT_DIR)
    in_name = names[0]
    with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
        data = f.read()
    ans = solve(data)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, out_name), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
