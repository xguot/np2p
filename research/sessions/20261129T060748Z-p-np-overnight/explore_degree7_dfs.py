"""DFS search for ideal PTE pairs at size 7 with entries in [0, R].

Bucket multisets by the moment signature (s_1..s_6); a collision is an ideal
pair. Maintains prefix moment sums so each leaf costs O(n) additions rather
than recomputing powers. Empirical only: a search, never a proof.
"""

import sys


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in sums}
    return sums


def search(n, R):
    powers = [[v ** m for m in range(1, n)] for v in range(R + 1)]
    seen = {}
    collisions = []
    cur = []
    acc = [0] * (n - 1)

    def rec(start):
        depth = len(cur)
        if depth == n:
            key = tuple(acc)
            prev = seen.get(key)
            if prev is None:
                seen[key] = tuple(cur)
            elif not (set(prev) & set(cur)):
                collisions.append((prev, tuple(cur)))
            return
        for v in range(start, R + 1):
            pv = powers[v]
            for i in range(n - 1):
                acc[i] += pv[i]
            cur.append(v)
            rec(v)
            cur.pop()
            for i in range(n - 1):
                acc[i] -= pv[i]

    rec(0)
    return len(seen), collisions


def main():
    n = int(sys.argv[1])
    R = int(sys.argv[2])
    buckets, collisions = search(n, R)
    print("n=%d R=%d: %d distinct signatures, %d disjoint collisions"
          % (n, R, buckets, len(collisions)))
    shown = 0
    for a, b in collisions:
        sa, sb = subset_sums(a), subset_sums(b)
        ts = [t for t in range(1, max(a + b) + 1) if (t in sa) != (t in sb)]
        if ts:
            print("  SEP A=%s B=%s target=%d" % (a, b, ts[0]))
            shown += 1
            if shown >= 10:
                break
    if collisions and not shown:
        print("  collisions exist but none separates on small targets")
        for a, b in collisions[:3]:
            print("   A=%s B=%s" % (a, b))


if __name__ == "__main__":
    main()
