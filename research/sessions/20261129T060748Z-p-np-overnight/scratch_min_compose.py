"""Scratch: naive cartesian combination preserves exactly degree min(k, l)."""

import itertools

P = {
    2: ((0, 3), (1, 2)),
    3: ((0, 4, 5), (1, 2, 6)),
    4: ((0, 6, 7, 13), (1, 3, 10, 12)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
}


def mom(v, k):
    return [sum(x ** m for x in v) for m in range(1, k + 1)]


def comp(p1, p2, h):
    a, b = p1
    c, d = p2
    return (tuple(sorted(x + h * y for x in a for y in c)),
            tuple(sorted(x + h * y for x in b for y in d)))


def agreeing_degree(A, B, maxk=12):
    top = 0
    for k in range(1, maxk + 1):
        if mom(A, k) == mom(B, k):
            top = k
        else:
            break
    return top


for (n1, p1), (n2, p2) in itertools.combinations(P.items(), 2):
    k1, k2 = n1 - 1, n2 - 1
    for h in (1, 3, 10):
        A, B = comp(p1, p2, h)
        top = agreeing_degree(A, B)
        print("h=%2d k=%d l=%d -> size %2d, agreeing degree %2d, min(k,l)=%d %s"
              % (h, k1, k2, len(A), top, min(k1, k2),
                 "OK" if top == min(k1, k2) else "MISMATCH"))
