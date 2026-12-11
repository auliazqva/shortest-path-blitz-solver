# Shortest Path Blitz solver.
#
# Queries are grouped by source, so one Dijkstra run serves every query
# sharing a source, and each run stops as soon as all of that source's
# targets are settled. With few sources a fresh distance list per source
# is cheapest; with many sources one list is reused and only the touched
# entries are reset. When every weight is a small integer (<= 64) and
# there are few sources, Dial's bucket queue replaces the binary heap:
# tentative distances then lie within [cur, cur + max_w], so a circular
# array of max_w + 1 buckets holds them, storing bare nodes. If bucket
# distances turn out far apart, the live queue is handed to a heap.
# Answers stay exact Python integers (paths can pass 2^53).
#
# Reads the single case in $MAKEFUN_INPUT_DIR (default /input) and
# writes answers to $MAKEFUN_OUTPUT_DIR (default /output).
import os
try:
    from _heapq import heappop, heappush, heapify
except ImportError:  # pragma: no cover
    from heapq import heappop, heappush, heapify

INF = 1 << 62


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            name = fn
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    ans = [None] * q

    # Group queries by source; s == t is answered 0 immediately.
    groups = {}
    qbase = 3 + 3 * m
    it = iter(nums[qbase:qbase + 2 * q])
    idx = 0
    for s, t in zip(it, it):
        if s == t:
            ans[idx] = "0"
        else:
            try:
                groups[s].append((t, idx))
            except KeyError:
                groups[s] = [(t, idx)]
        idx += 1

    if groups:
        if m == 0:
            for lst in groups.values():
                for t, i in lst:
                    ans[i] = "-1"
        else:
            adj = [[] for _ in range(n)]
            it = iter(nums[3:qbase])
            max_w = 0
            for u, v, w in zip(it, it, it):
                if u != v:  # a self-loop never shortens a path (w >= 0)
                    adj[u].append((v, w))
                    if w > max_w:
                        max_w = w
            del nums, data
            if max_w <= 64 and m >= 4096 and len(groups) <= 8:
                solve_dial(adj, n, groups, ans, max_w)
            elif len(groups) * n <= 120000:
                solve_heap_fresh(adj, n, groups, ans)
            else:
                solve_heap_reuse(adj, n, groups, ans)

    out = "\n".join(ans)
    if out:
        out += "\n"
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(out.encode())


def fill(dist, lst, ans):
    if len(lst) > 64:
        # Many queries per source often repeat targets; convert each
        # distinct distance to text once.
        cache = {}
        get = cache.get
        for t, i in lst:
            a = get(t)
            if a is None:
                d = dist[t]
                a = "-1" if d == INF else str(d)
                cache[t] = a
            ans[i] = a
    else:
        for t, i in lst:
            d = dist[t]
            ans[i] = "-1" if d == INF else str(d)


def solve_heap_fresh(adj, n, groups, ans):
    pop = heappop
    push = heappush
    for s, lst in groups.items():
        rem = {t for t, _ in lst}
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u in rem:
                rem.discard(u)
                if not rem:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        fill(dist, lst, ans)


def solve_heap_reuse(adj, n, groups, ans):
    pop = heappop
    push = heappush
    dist = [INF] * n
    for s, lst in groups.items():
        rem = {t for t, _ in lst}
        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u in rem:
                rem.discard(u)
                if not rem:
                    break
            for v, w in adj[u]:
                nd = d + w
                dv = dist[v]
                if nd < dv:
                    if dv == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        fill(dist, lst, ans)
        for v in touched:
            dist[v] = INF


def solve_dial(adj, n, groups, ans, max_w):
    size = max_w + 1
    for s, lst in groups.items():
        rem = {t for t, _ in lst}
        dist = [INF] * n
        dist[s] = 0
        buckets = [[] for _ in range(size)]
        buckets[0].append(s)
        queued = 1
        cur = 0
        while queued and rem:
            if cur > 20000:
                # Distances are far apart: finish with a binary heap
                # rather than scanning empty buckets.
                heap = [(dist[u], u) for b in buckets for u in b]
                heapify(heap)
                while heap and rem:
                    d, u = heappop(heap)
                    if d != dist[u]:
                        continue
                    if u in rem:
                        rem.discard(u)
                        if not rem:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            heappush(heap, (nd, v))
                break
            bucket = buckets[cur % size]
            while bucket:
                u = bucket.pop()
                queued -= 1
                if dist[u] != cur:
                    continue
                if u in rem:
                    rem.discard(u)
                    if not rem:
                        break
                for v, w in adj[u]:
                    nd = cur + w
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % size].append(v)
                        queued += 1
            cur += 1
        fill(dist, lst, ans)


if __name__ == "__main__":
    main()
