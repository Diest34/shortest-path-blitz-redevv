"""Local test suite for main.py (Shortest Path Blitz).

Reference implementations here are written independently from main.py:
a per-query textbook Dijkstra (fresh dist list, adjacency list-of-lists,
no grouping, no early stop) and a per-source grouped variant with fresh
lists. main.py must agree with them on every case.

Run: python3 test_main.py
Exit code 0 only when every check passes.
"""

import os
import random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as solver

KIT = os.path.expanduser(
    "~/workspace/makefun/shortest-path-blitz-20261209-work/kit/unpacked/"
    "u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-kit"
)

PASS = 0
FAIL = 0


def check(name, got, want):
    global PASS, FAIL
    if got == want:
        PASS += 1
    else:
        FAIL += 1
        print(f"FAIL {name}: got {got!r} want {want!r}")


def fmt(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return ("\n".join(lines) + "\n").encode()


# ---------- independent references (textbook, deliberately plain) ----------

def ref_per_query(n, edges, queries):
    """One fresh Dijkstra per query; adjacency as list-of-lists."""
    from heapq import heappop, heappush
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u != v:
            adj[u].append((v, w))
    out = []
    for s, t in queries:
        if s == t:
            out.append(0)
            continue
        INF = float("inf")
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if u == t:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        out.append(-1 if dist[t] == INF else dist[t])
    return out


def ref_grouped(n, edges, queries):
    """One Dijkstra per distinct source, fresh dist list, no early stop."""
    from heapq import heappop, heappush
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u != v:
            adj[u].append((v, w))
    by_src = {}
    for qi, (s, t) in enumerate(queries):
        by_src.setdefault(s, []).append((t, qi))
    ans = [-1] * len(queries)
    for s, qlist in by_src.items():
        INF = float("inf")
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for t, qi in qlist:
            ans[qi] = 0 if s == t else (-1 if dist[t] == INF else dist[t])
    return ans


# ---------- e2e: subprocess, stdin closed, file I/O only ----------

def run_e2e(case_id, data):
    """Run main.py as a subprocess on one case; return (out bytes, seconds)."""
    with tempfile.TemporaryDirectory() as td:
        idir = os.path.join(td, "in")
        odir = os.path.join(td, "out")
        os.makedirs(idir)
        with open(os.path.join(idir, case_id + ".in"), "wb") as f:
            f.write(data)
        env = dict(os.environ)
        env["MAKEFUN_INPUT_DIR"] = idir
        env["MAKEFUN_OUTPUT_DIR"] = odir
        t0 = time.time()
        r = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=env, timeout=120,
        )
        dt = time.time() - t0
        if r.returncode != 0:
            raise RuntimeError(f"main.py exit {r.returncode}: {r.stderr.decode()[:500]}")
        with open(os.path.join(odir, case_id + ".out"), "rb") as f:
            return f.read(), dt


def e2e_public():
    for cid in ("ex1-brief", "ex2-edges", "ex3-single", "p1-practice"):
        with open(os.path.join(KIT, "examples", "input", cid + ".in"), "rb") as f:
            data = f.read()
        with open(os.path.join(KIT, "examples", "reference", cid + ".out"), "rb") as f:
            want = f.read()
        got, dt = run_e2e(cid, data)
        check(f"e2e {cid}", got.split(), want.split())
        print(f"  e2e {cid}: {dt:.3f}s wall (cap 1.6s)")
    # Determinism: p1 twice, byte-identical.
    with open(os.path.join(KIT, "examples", "input", "p1-practice.in"), "rb") as f:
        data = f.read()
    a, _ = run_e2e("p1-practice", data)
    b, _ = run_e2e("p1-practice", data)
    check("e2e p1 deterministic", a, b)


# ---------- hand-made edge cases (in-process) ----------

def edge_cases():
    cases = [
        ("single node, no edges, s==t", 1, [], [(0, 0)], [0]),
        ("single node self-loop, s==t", 1, [(0, 0, 5)], [(0, 0)], [0]),
        ("one-way edge, reverse unreachable", 2, [(0, 1, 7)], [(1, 0)], [-1]),
        ("one-way edge, forward", 2, [(0, 1, 7)], [(0, 1)], [7]),
        ("parallel lightest first", 2, [(0, 1, 1), (0, 1, 9), (0, 1, 5)], [(0, 1)], [1]),
        ("parallel lightest middle", 2, [(0, 1, 9), (0, 1, 1), (0, 1, 5)], [(0, 1)], [1]),
        ("parallel lightest last", 2, [(0, 1, 9), (0, 1, 5), (0, 1, 1)], [(0, 1)], [1]),
        ("zero edge", 3, [(0, 1, 0), (1, 2, 4)], [(0, 2)], [4]),
        ("zero cycle", 3, [(0, 1, 0), (1, 0, 0), (1, 2, 3)], [(0, 2)], [3]),
        ("longer path lighter", 4, [(0, 3, 10), (0, 1, 1), (1, 2, 1), (2, 3, 1)], [(0, 3)], [3]),
        ("lightest edge first misses", 4, [(0, 1, 1), (1, 3, 100), (0, 2, 2), (2, 3, 1)], [(0, 3)], [3]),
        ("node first reached heavier", 4, [(0, 1, 5), (0, 2, 1), (2, 1, 1), (1, 3, 1)], [(0, 3)], [3]),
        ("answer 10^9+1", 3, [(0, 1, 10**9), (1, 2, 1)], [(0, 2)], [10**9 + 1]),
        ("answer 2^31", 3, [(0, 1, 2147483647), (1, 2, 1)], [(0, 2)], [2147483648]),
        ("answer 2e13", 21, [(i, i + 1, 10**12) for i in range(20)], [(0, 20)], [2 * 10**13]),
        ("answer past 2^53", 10001, [(i, i + 1, 10**12) for i in range(10000)], [(0, 10000)], [10**16]),
        ("source no edge out", 3, [(1, 2, 1)], [(0, 2), (0, 0), (1, 2)], [-1, 0, 1]),
        ("one target from three sources", 4, [(0, 3, 5), (1, 3, 2), (2, 3, 9)],
         [(0, 3), (1, 3), (2, 3)], [5, 2, 9]),
        ("chain against id order", 5, [(4, 3, 1), (3, 2, 2), (2, 1, 3), (1, 0, 4)], [(4, 0)], [10]),
        ("duplicate queries", 2, [(0, 1, 4)], [(0, 1), (0, 1), (0, 1)], [4, 4, 4]),
        ("zero-weight chain", 5, [(i, i + 1, 0) for i in range(4)], [(0, 4)], [0]),
        ("disconnected components", 6, [(0, 1, 1), (2, 3, 1), (4, 5, 1)],
         [(0, 3), (2, 5), (4, 5), (5, 4)], [-1, -1, 1, -1]),
        ("self-loop plus real edge", 2, [(0, 0, 0), (0, 1, 3), (1, 1, 1)], [(0, 1)], [3]),
    ]
    for name, n, edges, queries, want in cases:
        got = solver.solve(fmt(n, edges, queries))
        check("edge " + name, got, want)


# ---------- differential: random small/medium vs textbook per-query ----------

def differential():
    rng = random.Random(20261209)
    weight_sets = [
        [0, 1, 2],
        [0, 1, 2, 5, 100],
        [10**9, 10**12, 1, 0],
        [10**12],
    ]
    for k in range(200):
        n = rng.randint(2, 60)
        m = rng.randint(0, min(3 * n, 180))
        ws = weight_sets[k % len(weight_sets)]
        edges = [(rng.randrange(n), rng.randrange(n), rng.choice(ws)) for _ in range(m)]
        q = rng.randint(1, 40)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        data = fmt(n, edges, queries)
        got = solver.solve(data)
        want = ref_per_query(n, edges, queries)
        check(f"diff small #{k} n={n} m={m} q={q}", got, want)
    for k in range(30):
        n = rng.randint(100, 300)
        m = rng.randint(n, 3 * n)
        edges = [(rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 2, 7, 10**6, 10**12]))
                 for _ in range(m)]
        q = rng.randint(50, 200)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        data = fmt(n, edges, queries)
        got = solver.solve(data)
        want = ref_per_query(n, edges, queries)
        check(f"diff medium #{k} n={n} m={m} q={q}", got, want)


def structured_diff():
    # Grid with many zero weights, chain, fan-out, star — vs grouped ref.
    rng = random.Random(777)
    # Grid 40x40, weights 0/1/2 + shortcuts.
    n = 1600
    edges = []
    for r in range(40):
        for c in range(40):
            u = r * 40 + c
            if c < 39:
                edges.append((u, u + 1, rng.choice([0, 1, 2])))
            if r < 39:
                edges.append((u, u + 40, rng.choice([0, 1, 2])))
    for _ in range(8):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randint(1, 64)))
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(500)]
    check("struct grid", solver.solve(fmt(n, edges, queries)),
          ref_grouped(n, edges, queries))
    # Long chain with back edges and dearer shortcuts.
    n = 5000
    edges = [(i, i + 1, rng.randint(10**11, 10**12)) for i in range(n - 1)]
    edges += [(i + 50, i, 7) for i in range(0, n - 50, 500)]
    edges += [(i, i + 100, 10**13) for i in range(0, n - 100, 700)]
    queries = [(0, n - 1), (0, 2500), (100, n - 1), (2500, 100), (4999, 0)]
    check("struct chain", solver.solve(fmt(n, edges, queries)),
          ref_grouped(n, edges, queries))
    # Fan-out hub.
    n = 3001
    edges = [(0, i, rng.randint(1, 1000)) for i in range(1, 2001)]
    edges += [(i, 2999 + (i % 2), rng.randint(1, 100)) for i in range(1, 2001)]
    queries = [(0, 2999), (0, 3000), (0, 1500), (1500, 2999)]
    check("struct fanout", solver.solve(fmt(n, edges, queries)),
          ref_grouped(n, edges, queries))


# ---------- timing at hidden-test scale (subprocess wall, caps as bounds) ----------

def timed_case(name, n, edges, queries, cap, ref_check=True):
    data = fmt(n, edges, queries)
    got, dt = run_e2e("timed", data)
    got_list = [int(x) for x in got.split()]
    print(f"  timed {name}: {dt:.3f}s wall (cap {cap}s)")
    check(f"timed {name} under cap", dt < cap, True)
    if ref_check:
        want = ref_grouped(n, edges, queries)
        check(f"timed {name} correct", got_list, want)


def timing():
    rng = random.Random(424242)
    # 1. Max-scale random sparse, 2 sources, 50k queries (reach-bounded shape).
    n, m, q = 25000, 60000, 50000
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 10**9)) for _ in range(m)]
    queries = [(rng.choice([0, 1]), rng.randrange(n)) for _ in range(q)]
    timed_case("max sparse 2src", n, edges, queries, 1.65)
    # 2. Many sources: 150 small components, 291 sources.
    edges, queries = [], []
    base = 0
    for c in range(150):
        cn = rng.randint(40, 200)
        for _ in range(rng.randint(cn, 2 * cn)):
            edges.append((base + rng.randrange(cn), base + rng.randrange(cn),
                          rng.choice([0, 1, 2, 100, 10**9])))
        for _ in range(7):
            queries.append((base + rng.randrange(cn), base + rng.randrange(cn)))
        base += cn
    n = base
    timed_case("many sources", n, edges, queries, 1.65)
    # 3. No edges, 50k queries (hidden test has 603; use 50k to be safe).
    timed_case("no edges", 1000, [], [(rng.randrange(1000), rng.randrange(1000)) for _ in range(50000)],
               0.6, ref_check=False)
    # 4. Edge-graphs shape: 220 small random components, 458 sources.
    edges, queries = [], []
    base = 0
    for c in range(220):
        cn = rng.randint(2, 60)
        for _ in range(rng.randint(0, 2 * cn)):
            edges.append((base + rng.randrange(cn), base + rng.randrange(cn),
                          rng.choice([0, 1, 2, 5, 10**9, 10**12])))
        for _ in range(7):
            queries.append((base + rng.randrange(cn), base + rng.randrange(cn)))
        base += cn
    n = base
    timed_case("edge graphs", n, edges, queries, 1.2)
    # 5. Long chain 20k nodes, weights 1e11..1e12, 3 sources, 10k queries.
    n = 20000
    chain_w = [rng.randint(10**11, 10**12) for _ in range(n - 1)]
    edges = [(i, i + 1, chain_w[i]) for i in range(n - 1)]
    edges += [(i + 200, i, 5) for i in range(0, n - 200, 1000)]
    edges += [(i, i + 500, 10**13) for i in range(0, n - 500, 1500)]
    queries = [(rng.choice([0, 1, 2]), rng.randrange(n)) for _ in range(10001)]
    timed_case("long chain", n, edges, queries, 1.65)
    # 6. Wide fan-out: hub 15k edges out, 10k queries, 2 sources.
    n = 21003
    edges = [(0, i, rng.randint(1, 1000)) for i in range(1, 15001)]
    edges += [(i, 20000 + (i % 3), rng.randint(1, 100)) for i in range(1, 15001)]
    edges += [(15000, 1, 50)]
    queries = [(rng.choice([0, 15000]), rng.randrange(n)) for _ in range(10001)]
    timed_case("fan-out", n, edges, queries, 1.65)
    # 7. Repeated pairs: 50k queries over 25 pairs, 6 sources.
    n = 7500
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 10**9)) for _ in range(17500)]
    pairs = [(rng.randrange(n), rng.randrange(n)) for _ in range(25)]
    queries = [pairs[rng.randrange(25)] for _ in range(50000)]
    timed_case("repeated pairs", n, edges, queries, 1.65)
    # 8. Many ties: grid + random, weights 0/1/2, 3 sources, 10k queries.
    n = 12345
    edges = []
    for _ in range(35249):
        edges.append((rng.randrange(n), rng.randrange(n), rng.choice([0, 1, 2])))
    queries = [(rng.choice([0, 1, 2]), rng.randrange(n)) for _ in range(10000)]
    timed_case("many ties", n, edges, queries, 1.65)
    # 9. Road grid ~12k crossings, 3 sources incl. corners, 10k queries.
    side = 110
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c < side - 1:
                edges.append((u, u + 1, rng.randint(1, 1000)))
            if r < side - 1:
                edges.append((u, u + side, rng.randint(1, 1000)))
    for _ in range(20):
        a, b = rng.randrange(n), rng.randrange(n)
        edges.append((a, b, rng.randint(1, 27692)))
    queries = [(rng.choice([0, side - 1, n - 1]), rng.randrange(n)) for _ in range(10000)]
    timed_case("road grid", n, edges, queries, 1.65)


if __name__ == "__main__":
    print("== public examples (e2e) ==")
    e2e_public()
    print("== edge cases ==")
    edge_cases()
    print("== differential small/medium ==")
    differential()
    print("== structured differential ==")
    structured_diff()
    print("== timing at hidden scale ==")
    timing()
    print(f"\n{PASS} PASS, {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)
