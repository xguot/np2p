"""Search reflected ideal pairs for odd n (n = 7, 9, ...).

For odd n a reflected pair is A = {d_i}, B = {-d_i} with the odd power sums
s_1, s_3, ..., s_{n-2} all zero. Then s_m(A) = (-1)^m s_m(B), so all odd
moments up to n-1 agree, and the even moments agree automatically. Translating
both sides by a common c keeps moment agreement, and makes the values positive.

This is a search for a Diophantine certificate; any pair it prints must be
re-checked exactly. Empirical only.
"""

import itertools
import sys


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in sums}
    return sums


def odd_moments_zero(ds, upto):
    return all(sum(d ** m for d in ds) == 0 for m in range(1, upto + 1, 2))


def search(n, R, limit_report=6):
    assert n % 2 == 1, "reflected construction targets odd n"
    odd_degs = list(range(1, n - 1, 2))  # 1, 3, ..., n-2
    found = []
    # Enumerate n-subsets of [-R, R] with sum zero, then test higher odd sums.
    pool = list(range(-R, R + 1))
    for combo in itertools.combinations(pool, n):
        if sum(combo) != 0:
            continue
        if not odd_moments_zero(combo, n - 2):
            continue
        d = tuple(combo)
        # Disjointness: no 0, no mirror pair (d and -d both present).
        if 0 in d:
            continue
        if any(-x in set(d) for x in d):
            continue
        found.append(d)
        if len(found) >= limit_report:
            break
    return found


def make_positive_pair(ds):
    c = max(abs(x) for x in ds) + 1
    A = tuple(sorted(x + c for x in ds))
    B = tuple(sorted(-x + c for x in ds))
    return A, B


def main():
    n = int(sys.argv[1])
    R = int(sys.argv[2])
    found = search(n, R)
    print("n=%d R=%d: %d reflected candidate sets" % (n, R, len(found)))
    for d in found:
        A, B = make_positive_pair(d)
        if set(A) & set(B):
            continue
        sa, sb = subset_sums(A), subset_sums(B)
        ts = [t for t in range(1, max(A + B) + 1) if (t in sa) != (t in sb)]
        ma = [sum(x ** m for x in A) for m in range(1, n)]
        mb = [sum(x ** m for x in B) for m in range(1, n)]
        ok = ma == mb
        print("  d=%s" % (d,))
        print("    A=%s" % (A,))
        print("    B=%s" % (B,))
        print("    s_1..s_%d equal: %s ; separating targets: %s"
              % (n - 1, ok, ts[:5]))


if __name__ == "__main__":
    main()
