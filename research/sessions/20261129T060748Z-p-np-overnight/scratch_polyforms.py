"""Scratch: exact polynomial forms and n=6 pair data for the note."""

import itertools


def poly(roots):
    coeffs = [1]
    for r in roots:
        nxt = [0] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            nxt[i] += c
            nxt[i + 1] -= r * c
        coeffs = nxt
    return coeffs


def moments(vals, k):
    return [sum(v ** m for v in vals) for m in range(1, k + 1)]


def sums(vals):
    s = {0}
    for v in vals:
        s |= {x + v for x in s}
    return s


CASES = {
    2: ((0, 3), (1, 2)),
    3: ((0, 5, 7), (1, 3, 8)),
    4: ((0, 4, 7, 11), (1, 2, 9, 10)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15)),
}

for n, (a, b) in sorted(CASES.items()):
    pa, pb = poly(a), poly(b)
    diff = [x - y for x, y in zip(pa, pb)]
    ma, mb = moments(a, n), moments(b, n)
    sa, sb = sums(a), sums(b)
    ts = [t for t in range(1, max(a + b) + 1) if (t in sa) != (t in sb)]
    print("n=%d" % n)
    print("  F = %s" % (pa,))
    print("  G = %s" % (pb,))
    print("  F-G = %s" % (diff,))
    print("  s_1..s_%d agree: %s ; s_n = %d vs %d" % (n - 1, ma[:n - 1] == mb[:n - 1], ma[-1], mb[-1]))
    print("  t=1 in A,B: %s %s ; first differing target %s" %
          (1 in sa, 1 in sb, ts[0] if ts else None))
    print("  disjoint: %s" % (set(a).isdisjoint(b)))

# Newton cross-check sign at n=4
n = 4
a, b = CASES[4]
ea = poly(a)[n] * (1 if n % 2 == 0 else -1)
eb = poly(b)[n] * (1 if n % 2 == 0 else -1)
print()
print("n=4 e_4(A)=%d e_4(B)=%d ; s_4 diff=%d ; (-1)^(n+1) n (eA-eB)=%d"
      % (ea, eb, moments(a, n)[-1] - moments(b, n)[-1],
         (-1) ** (n + 1) * n * (ea - eb)))
