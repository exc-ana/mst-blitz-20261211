import os
import sys
from operator import itemgetter

_WS_TO_COMMA = bytes.maketrans(b" \t\r\n", b",,,,")


def _parse(data):
    # Large inputs: the C JSON parser reads a comma-separated int list about
    # twice as fast as split()+map(int). Anything non-canonical (leading
    # zeros, blank lines, '+' signs) makes it raise, and we fall back.
    if len(data) > 262144:
        try:
            from json import loads

            return loads(b"[" + data.translate(_WS_TO_COMMA).strip(b",") + b"]")
        except Exception:
            pass
    return list(map(int, data.split()))


def _kruskal_uvw(edges, parent, size, need):
    total = taken = 0
    for u, v, w in edges:
        if parent[u] == parent[v]:
            continue  # same parent (or u == v): already one component
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total, taken


def _kruskal_wuv(edges, parent, size, total, taken, need):
    for w, u, v in edges:
        if parent[u] == parent[v]:
            continue
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total, taken


def solve(data):
    nums = _parse(data)
    if len(nums) < 2:
        return 0
    n = nums[0]
    if n <= 1:
        return 0
    m = (len(nums) - 2) // 3
    parent = list(range(n))
    size = [1] * n
    need = n - 1

    # Dense graph with a wide weight range: build (w, u, v) tuples, heapify
    # (C) and pop only until the tree is complete, instead of sorting every
    # edge. With few distinct weights Timsort is faster, so that case stays
    # on the sort path. If pops run long (e.g. disconnected), sort the
    # remainder and scan it.
    if m > 50000 and m > 16 * n:
        weights = nums[4::3]
        if max(weights) - min(weights) > 8192:
            edges = list(zip(weights, nums[2::3], nums[3::3]))
            del nums, weights
            from heapq import heapify, heappop

            heapify(edges)
            total = taken = pops = 0
            cap = 8 * n
            while edges and taken < need and pops < cap:
                w, u, v = heappop(edges)
                pops += 1
                if parent[u] == parent[v]:
                    continue
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += w
                    taken += 1
            if taken < need and edges:
                edges.sort(key=itemgetter(0))
                total, taken = _kruskal_wuv(
                    edges, parent, size, total, taken, need
                )
            return total if taken == need else -1
        del weights

    # Sort path: (u, v, w) tuples from a shared iterator (cheaper to build
    # than strided zips), ordered by weight.
    it = iter(nums)
    next(it)
    next(it)
    edges = list(zip(it, it, it))
    del nums
    edges.sort(key=itemgetter(2))
    total, taken = _kruskal_uvw(edges, parent, size, need)
    return total if taken == need else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    files = [name for name in names if name.endswith(".in")]
    if files:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        for name in files:
            with open(os.path.join(in_dir, name), "rb") as f:
                ans = solve(f.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(str(ans))
                f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write(str(solve(data)))
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
