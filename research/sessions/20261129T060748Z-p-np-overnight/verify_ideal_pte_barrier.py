"""Verify the ideal-PTE barrier pairs of iteration 4 (exact arithmetic).

Assert for n = 2..5 that the pairs recorded in notes/ideal-pte-barrier.md
- agree on s_1..s_{n-1} and differ on s_n by the Newton-predicted amount,
- have monic-product difference exactly the recorded constant c,
- answer NO (A) and YES (B) at target 1 by brute-force subset sums,
- survive scaling by L = lcm(2,3,5,7) with opposite answers at target L
  (combined residue-plus-moments barrier),
and record the refuted raising moves: symmetric concatenation leaves a
nonzero moment difference at j = n+1, and appending two roots to the
centered odd-form polynomial breaks the odd form.
"""

def moments(vals, upto):
    return [sum(v ** m for v in vals) for m in range(1, upto + 1)]


def product_poly(roots):
    """Return coeffs [c_n, ..., c_0] of prod (x - r), c_n = 1."""
    coeffs = [1]
    for r in roots:
        nxt = [0] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            nxt[i] += c          # multiply by x
            nxt[i + 1] -= r * c  # multiply by -r
        coeffs = nxt
    return coeffs


def elementary(roots, j):
    """Return e_j(roots) from prod (x - r) = sum_i c[n-i] x^i.

    product_poly returns coefficients highest degree first, so the constant
    term sits at index j for e_j: c[j] = c_{n-j} = (-1)^j e_j.
    """
    coeffs = product_poly(roots)
    return coeffs[j] * (1 if j % 2 == 0 else -1)


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in list(sums)}
    return sums


def check_ideal_pair(n, A, B, c, label):
    assert len(A) == len(B) == n, label
    assert set(A) & set(B) == set(), (label, "not disjoint")
    assert 0 in A and 1 in B, label
    assert min(a for a in A if a > 0) >= 2, label
    mA = moments(A, n)
    mB = moments(B, n)
    assert mA[: n - 1] == mB[: n - 1], (label, "moments", mA, mB)
    predicted = (-1) ** (n + 1) * n * (elementary(A, n) - elementary(B, n))
    assert mA[n - 1] - mB[n - 1] == predicted, (label, "Newton", mA, mB)
    fA = product_poly(A)
    fB = product_poly(B)
    diff = [x - y for x, y in zip(fA, fB)]
    assert diff == [0] * n + [c], (label, "poly diff", diff, c)
    sa, sb = subset_sums(A), subset_sums(B)
    assert 1 not in sa and 1 in sb, (label, "answers at 1")
    L = 210  # lcm(2,3,5,7)
    LA = [L * a for a in A]
    LB = [L * b for b in B]
    assert moments(LA, n)[: n - 1] == moments(LB, n)[: n - 1], (label, "scaled")
    sLA, sLB = subset_sums(LA), subset_sums(LB)
    assert L not in sLA and L in sLB, (label, "scaled answers")
    for M in (2, 3, 5, 7):
        assert all(a % M == 0 for a in LA) and all(b % M == 0 for b in LB)
        assert L % M == 0
    return True


PAIRS = {
    2: ((0, 3), (1, 2), -2),
    3: ((0, 5, 7), (1, 3, 8), 24),
    4: ((0, 4, 7, 11), (1, 2, 9, 10), -180),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18), 5040),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15), -14400),
}


def check_refuted_raisings():
    A, B = (0, 5, 7), (1, 3, 8)
    for m in (1, 4, 9):
        Ap = tuple(A) + tuple(b + m for b in B)
        Bp = tuple(B) + tuple(a + m for a in A)
        mp = moments(Ap, 6)
        mq = moments(Bp, 6)
        assert mp[:3] == mq[:3], (m, "concat low moments")
        assert mp[3] != mq[3], (m, "concat must differ at j = n+1")
        assert mp[3] - mq[3] == 4 * m * (moments(B, 4)[2] - moments(A, 4)[2])


def check_odd_form_rigidity():
    """Appending any two integer roots to a split x R(x^2) + e breaks the odd form."""
    D = (-4, 1, 3)
    assert product_poly(D) == [1, 0, -13, 12], product_poly(D)  # x^3 - 13x + 12
    for u, v in ((0, 6), (2, 2), (-5, 9)):
        poly2 = product_poly(list(D) + [u, v])
        mid_even = [poly2[1], poly2[3]]  # x^4 and x^2 coefficients
        assert any(x != 0 for x in mid_even), (u, v, poly2)


def main():
    for n, (A, B, c) in sorted(PAIRS.items()):
        check_ideal_pair(n, A, B, c, "n=%d" % n)
    check_refuted_raisings()
    check_odd_form_rigidity()
    print("ideal-pte-barrier: all assertions passed")


if __name__ == "__main__":
    main()
