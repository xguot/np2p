"""Scratch checks for the optimal-degree design (not a verifier)."""

import itertools


def powers(vals, k):
    return tuple(sum(v ** m for v in vals) for m in range(1, k + 1))


def char_poly(vals):
    # Monic polynomial prod(t - v), coefficients low to high, exact ints.
    coeffs = [1]
    for v in vals:
        new = [0] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            new[i] += -v * c
            new[i + 1] += c
        coeffs = new
    return coeffs


def sums(vals):
    s = {0}
    for v in vals:
        s |= {x + v for x in s}
    return s


def sep_targets(a, b, bound):
    sa, sb = sums(a), sums(b)
    return [t for t in range(bound + 1) if (t in sa) != (t in sb)]


PAIRS = {
    2: ((0, 3), (1, 2)),
    3: ((0, 4, 5), (1, 2, 6)),
    4: ((0, 6, 7, 13), (1, 3, 10, 12)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15)),
}

for n, (a, b) in PAIRS.items():
    pa, pb = powers(a, n - 1), powers(b, n - 1)
    print("n=%d moments equal=%s" % (n, pa == pb))
    ca, cb = char_poly(a), char_poly(b)
    diff = [x - y for x, y in zip(ca, cb)]
    print("   charpoly diff nonzero entries at degrees %s"
          % [i for i, d in enumerate(diff) if d != 0])
    print("   separating targets small:", sep_targets(a, b, 8))
    sa, sb = sums(a), sums(b)
    print("   subset-sum sets equal:", sa == sb, "| |A|=%d |B|=%d" % (len(a), len(b)))

# Do all ideal pairs found for n=5 and n=6 separate?
print()
print("n=5 pairs from the R=26 scan:")
N5 = [
    ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
    ((0, 6, 8, 17, 19), (1, 3, 12, 14, 20)),
    ((1, 5, 9, 17, 18), (2, 3, 11, 15, 19)),
    ((1, 7, 9, 18, 20), (2, 4, 13, 15, 21)),
    ((2, 6, 10, 18, 19), (3, 4, 12, 16, 20)),
    ((2, 8, 10, 19, 21), (3, 5, 14, 16, 22)),
    ((3, 7, 11, 19, 20), (4, 5, 13, 17, 21)),
    ((3, 9, 11, 20, 22), (4, 6, 15, 17, 23)),
]
for a, b in N5:
    ok = powers(a, 4) == powers(b, 4)
    st = sep_targets(a, b, 30)
    print("  moments=%s sums_equal=%s first_target=%s"
          % (ok, sums(a) == sums(b), st[:3]))
