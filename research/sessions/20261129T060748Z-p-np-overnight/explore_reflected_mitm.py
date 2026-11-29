"""Meet-in-the-middle search for reflected ideal pairs at odd size n.

Goal: find n distinct integers d with s_1 = s_3 = ... = s_{n-2} = 0, no 0 and no
mirror pair. Split the n values into a left block of size n//2 and a right block
of size n - n//2. Bucket right blocks by their (s_1, s_3, ..., s_{n-2}) vector
and look up the exact negation among left blocks. This turns a product search
into a linear one in the number of blocks.

Empirical only: any hit must be re-checked exactly.
"""

import itertools
import sys
from collections import defaultdict


def sig(vals, degs):
    return tuple(sum(v ** m for v in vals) for m in degs)


def subset_sums(vals):
    s = {0}
    for v in vals:
        s |= {x + v for x in s}
    return s


def search(n, R, want=4):
    degs = list(range(1, n - 1, 2))
    half = n // 2
    pool = list(range(-R, R + 1))
    right = defaultdict(list)
    for combo in itertools.combinations(pool, n - half):
        right[sig(combo, degs)].append(combo)
    hits = []
    for left in itertools.combinations(pool, half):
        target = tuple(-x for x in sig(left, degs))
        for rcombo in right.get(target, ()):
            d = left + rcombo
            if len(set(d)) != n or 0 in d:
                continue
            sd = set(d)
            if any(-x in sd for x in d):
                continue
            hits.append(tuple(sorted(d)))
            if len(hits) >= want:
                return hits
    return hits


def make_positive_pair(ds):
    c = max(abs(x) for x in ds) + 1
    return (tuple(sorted(x + c for x in ds)), tuple(sorted(-x + c for x in ds)))


def main():
    n = int(sys.argv[1])
    R = int(sys.argv[2])
    hits = search(n, R)
    print("n=%d R=%d: %d reflected candidate sets" % (n, R, len(hits)))
    for d in hits:
        A, B = make_positive_pair(d)
        if set(A) & set(B):
            print("  d=%s -> mirror-intersecting, skipped" % (d,))
            continue
        sa, sb = subset_sums(A), subset_sums(B)
        ts = [t for t in range(1, max(A + B) + 1) if (t in sa) != (t in sb)]
        ma = [sum(x ** m for x in A) for m in range(1, n)]
        mb = [sum(x ** m for x in B) for m in range(1, n)]
        print("  d=%s moments equal=%s targets=%s" % (d, ma == mb, ts[:5]))
        print("    A=%s" % (A,))
        print("    B=%s" % (B,))


if __name__ == "__main__":
    main()
