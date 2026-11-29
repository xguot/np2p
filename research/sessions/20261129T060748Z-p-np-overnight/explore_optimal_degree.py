"""Exploratory search for ideal PTE separating pairs (scratch, not a verifier).

For size n, look for disjoint n-multisets A, B with equal power sums
s_1..s_{n-1} whose subset-sum answers differ. Bucket all n-multisets with
entries in [0, R] by their moment signature.
"""

import itertools
import sys
from collections import defaultdict


def moments(vals, upto):
    return tuple(sum(v ** m for v in vals) for m in range(1, upto + 1))


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in list(sums)}
    return sums


def search(n, R, multiset=True):
    gen = (itertools.combinations_with_replacement if multiset
           else itertools.combinations)(range(R + 1), n)
    buckets = defaultdict(list)
    total = 0
    for tup in gen:
        total += 1
        buckets[moments(tup, n - 1)].append(tup)
    pairs = []
    for sig, bucket in buckets.items():
        if len(bucket) < 2:
            continue
        for a, b in itertools.combinations(bucket, 2):
            if set(a) & set(b):
                continue
            pairs.append((a, b, sig))
    return total, len(buckets), pairs


def separates(a, b, bound):
    sa, sb = subset_sums(a), subset_sums(b)
    return [t for t in range(bound + 1) if (t in sa) != (t in sb)]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    R = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    ms = (sys.argv[3] != "sets") if len(sys.argv) > 3 else True
    total, nb, pairs = search(n, R, ms)
    print("n=%d R=%d multisets=%s: %d tuples, %d buckets, %d disjoint moment pairs"
          % (n, R, ms, total, nb, len(pairs)))
    shown = 0
    for a, b, sig in pairs:
        targets = separates(a, b, R + 2)
        if targets:
            print("  pair A=%s B=%s targets=%s sig=%s" % (a, b, targets[:6], sig))
            shown += 1
            if shown >= 8:
                break
    if not shown and pairs:
        print("  disjoint moment pairs exist but none separates on small targets")
        for a, b, sig in pairs[:3]:
            print("   A=%s B=%s" % (a, b))


if __name__ == "__main__":
    main()
