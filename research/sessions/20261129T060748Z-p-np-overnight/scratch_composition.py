"""Scratch: elevation family and classical PTE composition data."""

import itertools


def moments(vals, k):
    return tuple(sum(v ** m for v in vals) for m in range(1, k + 1))


def sums(vals):
    s = {0}
    for v in vals:
        s |= {x + v for x in s}
    return s


def sep(a, b, hi):
    sa, sb = sums(a), sums(b)
    return [t for t in range(hi + 1) if (t in sa) != (t in sb)]


def elevate(a, b):
    m = max(a + b) + 1
    A = tuple(sorted(list(a) + [m - y for y in b]))
    B = tuple(sorted(list(b) + [m - x for x in a]))
    return A, B, m


BASE = {
    2: ((0, 3), (1, 2)),
    4: ((0, 6, 7, 13), (1, 3, 10, 12)),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15)),
}

print("ELEVATION (source optimal pair of even size n, k=n-1 odd):")
for n, (a, b) in BASE.items():
    A, B, m = elevate(a, b)
    deg = n
    ok = moments(A, deg) == moments(B, deg)
    ts = sep(A, B, 40)
    print("  n=%2d -> size %2d, m=%2d, equal s_1..s_%d: %s, first target %s"
          % (n, len(A), m, deg, ok, ts[0] if ts else None))
    print("      A'=%s" % (A,))
    print("      B'=%s" % (B,))

print()
print("CLASSICAL COMPOSITION test: (A + h*C) vs (B + h*D)")
P = ((0, 3), (1, 2))          # degree 1, size 2
Q = ((0, 4, 5), (1, 2, 6))    # degree 2, size 3
R4 = ((0, 6, 7, 13), (1, 3, 10, 12))  # degree 3, size 4


def compose(pair1, pair2, h):
    a, b = pair1
    c, d = pair2
    A = tuple(sorted(x + h * y for x in a for y in c))
    B = tuple(sorted(x + h * y for x in b for y in d))
    return A, B


for name, p1, p2, expect in [("1+2+1", P, Q, 4), ("1+3+1", P, R4, 5), ("2+3+1", Q, R4, 6)]:
    for h in (1, 3, 10, 40):
        A, B = compose(p1, p2, h)
        degs = [k for k in range(1, expect + 2) if moments(A, k) == moments(B, k)]
        top = degs[-1] if degs else 0
        ts = sep(A, B, 3 * h + 30)
        print("  %s h=%d: size %d, max agreeing degree %d (expect %d), first target %s"
              % (name, h, len(A), top, expect, ts[0] if ts else None))
