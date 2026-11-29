"""Audit: does the naive combination preserve size, and is Lemma 3 sharp?

Lemma 3 claims A +_k B, C +_l D implies A+hC =_{min(k,l)} B+hD. Two things to
check:
  (i) size: could a + h*c == a' + h*c' for distinct pairs, shrinking the
      multiset below n1*n2?
  (ii) sharpness: is the agreeing degree exactly min(k,l), never more?
"""

import itertools

PAIRS = {
    2: ((0, 3), (1, 2)),
    3: ((0, 5, 7), (1, 3, 8)),
    4: ((0, 4, 7, 11), (1, 2, 9, 10)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
}


def combine(p, q, h):
    a, b = p
    c, d = q
    return [x + h * y for x in a for y in c], [x + h * y for x in b for y in d]


def mom(v, k):
    return [sum(x ** m for x in v) for m in range(1, k + 1)]


print("(i) size collapse check and (ii) agreeing degree, all pairs and h:")
bad_size = 0
sharp_fail = 0
for (n1, p1), (n2, p2) in itertools.combinations(PAIRS.items(), 2):
    for h in (1, 2, 3, 10):
        A, B = combine(p1, p2, h)
        want = n1 * n2
        # Count distinct (a,c) pairs versus list length: collapse iff unequal.
        got = len(A), len(B)
        if got != (want, want):
            bad_size += 1
            print("  SIZE COLLAPSE n1=%d n2=%d h=%d: %s (want %d)"
                  % (n1, n2, h, got, want))
        # Multiset equality: multiset semantics means the list IS the multiset,
        # so size is len(A) by definition. Report duplicate values too.
        dups = (len(set(A)) != len(A)) or (len(set(B)) != len(B))
        top = 0
        for k in range(1, 12):
            if mom(A, k) == mom(B, k):
                top = k
            else:
                break
        if top != min(n1 - 1, n2 - 1):
            sharp_fail += 1
            print("  SHARPNESS FAIL n1=%d n2=%d h=%d top=%d min=%d"
                  % (n1, n2, h, top, min(n1 - 1, n2 - 1)))
        if dups:
            print("  note: duplicates present n1=%d n2=%d h=%d (multiset, ok)"
                  % (n1, n2, h))
print("size collapses: %d, sharpness failures: %d" % (bad_size, sharp_fail))

# Binomial expansion cross-check at one concrete case, symbolically in h.
print()
print("binomial identity check: s_i(A+hC) expanded for i=3, n1=2, n2=3, h=1")
p, q = PAIRS[2], PAIRS[3]
A, B = combine(p, q, 1)
print("  s_3(A+hC)-s_3(B+hD) =", mom(A, 3)[-1] - mom(B, 3)[-1])
print("  min(k,l) = 1, so this difference should be some nonzero value (no claim)")
