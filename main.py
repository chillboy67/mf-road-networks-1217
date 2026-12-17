"""32 road networks: multi-source Dijkstra, tuned for raw CPU time.

Input is one whitespace-separated integer stream: T maps, each with
'N M S', S hub indices, then M directed roads 'u v w' (w >= 0). For each
map we print how many nodes are reachable from the nearest hub and the sum
of those shortest distances.

Speed choices: the whole input is parsed in one map(int, ...) sweep over
split bytes; adjacency is a list of lists of (v, w) tuples built with local
variable references; distances live in a plain list with a large sentinel;
the heap holds (distance, node) pairs and stale entries are skipped by
comparing against the distance array. Zero-weight roads need no special
case: Dijkstra only requires non-negative weights.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve_bytes(raw: bytes) -> bytes:
    data = list(map(int, raw.split()))
    if not data:
        return b""
    pos = 0
    t = data[pos]
    pos += 1
    out = []
    push = heappush
    pop = heappop
    for _ in range(t):
        n = data[pos]
        m = data[pos + 1]
        s = data[pos + 2]
        pos += 3
        hubs = data[pos:pos + s]
        pos += s
        adj = [[] for _ in range(n)]
        for _ in range(m):
            u = data[pos]
            v = data[pos + 1]
            w = data[pos + 2]
            pos += 3
            adj[u].append((v, w))
        dist = [INF] * n
        heap = []
        for h in hubs:
            if dist[h] != 0:
                dist[h] = 0
                push(heap, (0, h))
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        reachable = 0
        total = 0
        for d in dist:
            if d < INF:
                reachable += 1
                total += d
        out.append(f"{reachable} {total}")
    return ("\n".join(out) + "\n").encode() if out else b""


def solve() -> None:
    # The harness hands one case as /input/<id>.in -> /output/<id>.out
    # (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR under the process driver);
    # with no input file present, fall back to stdin -> stdout.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = [n for n in sorted(os.listdir(in_dir)) if n.endswith(".in")]
    if not names:
        sys.stdout.buffer.write(solve_bytes(sys.stdin.buffer.read()))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(solve_bytes(raw))


if __name__ == "__main__":
    solve()
