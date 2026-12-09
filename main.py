# Shortest Path Blitz — single-source shortest path queries, fast.
#
# Entry for the make.fun bounty "Shortest Path Blitz: Fastest Solver Wins"
# (u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).
#
# The grader runs this once per test case: it reads the case from
# /input/<id>.in (the only file in /input; stdin is closed) and expects the
# answers in /output/<id>.out. Input: N M Q, then M lines "u v w" (a directed
# edge u -> v of weight w), then Q lines "s t". Output: one line per query,
# the exact minimum total weight from s to t, or -1 when t is unreachable
# (s == t is 0). Weights are non-negative integers up to 10^12 and a path
# total can pass 2**53, so all arithmetic is exact Python int, never float.
#
# Speed plan (this bounty is scored on CPU time):
#   * read the whole file as bytes and convert all numbers in one pass;
#   * store the graph once as a compact CSR (flat neighbour/weight arrays);
#   * group the queries by distinct source and de-duplicate identical
#     (source, target) pairs, so repeated queries cost nothing;
#   * run one Dijkstra (binary heap) per distinct source and stop as soon
#     as every distinct target of that source has been settled;
#   * reuse a single distance array across sources, resetting only the
#     nodes that were touched, so many-source cases pay no O(N) reset.
#
# Python 3.13, standard library only, no network.

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def locate_io():
    """Return (input_path, output_path) for the grader's file convention.

    The grader mounts one case at /input/<id>.in and expects
    /output/<id>.out. For local testing, an explicit path on the command
    line is honoured, and otherwise stdin/stdout are used.
    """
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            stem = names[0][:-3]
            os.makedirs(out_dir, exist_ok=True)
            return os.path.join(in_dir, names[0]), os.path.join(
                out_dir, stem + ".out"
            )
    if len(sys.argv) > 1:
        out = sys.argv[2] if len(sys.argv) > 2 else None
        return sys.argv[1], out
    return None, None


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- build CSR adjacency: start[u] .. start[u+1] are u's edges ----
    degree = [0] * (n + 1)
    pos = 3
    for _ in range(m):
        degree[nums[pos] + 1] += 1
        pos += 3
    start = [0] * (n + 1)
    for i in range(n):
        start[i + 1] = start[i] + degree[i + 1]
    to_arr = [0] * m
    w_arr = [0] * m
    cursor = start[:]  # next free slot per node (cursor[n] unused)
    pos = 3
    for _ in range(m):
        u = nums[pos]
        v = nums[pos + 1]
        w = nums[pos + 2]
        slot = cursor[u]
        cursor[u] = slot + 1
        to_arr[slot] = v
        w_arr[slot] = w
        pos += 3

    # ---- group queries by source, de-duplicated by target ----
    # by_src[s] = {t: [query indexes asking s -> t]}
    by_src = {}
    answers = [0] * q
    pos = 3 + 3 * m
    for qi in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        if s == t:
            answers[qi] = 0
            continue
        targets = by_src.get(s)
        if targets is None:
            by_src[s] = {t: [qi]}
        else:
            lst = targets.get(t)
            if lst is None:
                targets[t] = [qi]
            else:
                lst.append(qi)

    # ---- one Dijkstra per distinct source, early exit ----
    dist = [INF] * n
    touched = []  # nodes whose dist was set this run, to reset afterwards
    for s, targets in by_src.items():
        remaining = len(targets)
        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            lst = targets.get(u)
            if lst is not None:
                for qi in lst:
                    answers[qi] = d
                remaining -= 1
                if remaining == 0:
                    break
            nxt = start[u + 1]
            i = start[u]
            while i < nxt:
                v = to_arr[i]
                nd = d + w_arr[i]
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
                i += 1
        # unreachable targets keep the default -1
        for t, lst in targets.items():
            if dist[t] == INF:
                for qi in lst:
                    answers[qi] = -1
        for node in touched:
            dist[node] = INF
        touched.clear()

    return "\n".join(map(str, answers)) + "\n"


def main():
    in_path, out_path = locate_io()
    if in_path is None:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))
        return
    with open(in_path, "rb") as fh:
        data = fh.read()
    result = solve(data)
    if out_path is None:
        sys.stdout.write(result)
        return
    with open(out_path, "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
