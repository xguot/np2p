"""Structured search for ideal PTE partners via reflection B = c - A (scratch).

If s_m(A) = s_m(c - A) for m <= n-1 and A != c - A, the pair (A, c - A) is an
ideal PTE solution of size n with equal power sums s_1..s_{n-1}. The reflection
ansatz makes P_A(t) + P_A(c - t) constant, which is the polynomial form of the
moment conditions.
"""

import itertools
import sys


def moments(vals, k):
    return tuple(sum(v ** m for v in vals) for m in range(1, k + 1))


def sums(vals):
    s = {0}
    for v in vals:
        s |= {x + v for x in s}
    return s


def sep_targets(a, b, bound):
    sa, sb = sums(a), sums(b)
    return [t for t in range(bound + 1) if (t in sa) != (t in sb)]


def scan(n, c):
    hits = []
    for a in itertools.combinations(range(c + 1), n):
        b = tuple(sorted(c - x for x in a))
        if b == a:
            continue
        if moments(a, n - 1) == moments(b, n - 1):
            hits.append((a, b))
    return hits


def main():
    n = int(sys.argv[1])
    lo = int(sys.argv[2])
    hi = int(sys.argv[3])
    found = 0
    for c in range(lo, hi + 1):
        hits = scan(n, c)
        for a, b in hits:
            st = sep_targets(a, b, 2 * c + 2)
            print("n=%d c=%d A=%s B=%s targets=%s"
                  % (n, c, a, b, st[:5]))
            found += 1
        if hits:
            print("  c=%d hits=%d" % (c, len(hits)))
    print("total reflected ideal pairs found: %d" % found)


if __name__ == "__main__":
    main()
