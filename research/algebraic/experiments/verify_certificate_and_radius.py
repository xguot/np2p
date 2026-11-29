"""Exact checks for certificate limits and the completeness-radius reduction.

Session 20261129T140645Z-compact-bip-circuit-certificates.

Three claims are checked here, all with exact integer and Fraction arithmetic:

1. Invertibility criterion. For f(x) = sum_i a_i x_i - t, the multilinear
   inverse of f on the Boolean cube exists if and only if the instance is
   INFEASIBLE. This makes the inverse-Nullstellensatz certificate complete and
   circular: its existence is the answer.

2. Completeness-radius reduction. Splitting the sorted multiset into the
   greedily absorbed part B and the stalled part C gives the EXACT equivalence
     t is a subset sum  <=>  some subset sum of C lies in [t - R, t],
   where R = sum(B). Checked exhaustively against direct enumeration.

3. Boundary sharpness. The map (a, t) -> (2a + {p}, 2t) for an odd prime p not
   dividing gcd(a) preserves the answer, forces min element >= 2 and gcd 1.
   So the residual case of the reduction, where nothing is absorbed, is
   NP-hard and the reduction cannot be extended past it by better window
   handling.

This is a bug check on the constructions. The general statements are proved in
notes/certificate-limits.md and notes/completeness-radius.md.
"""

from fractions import Fraction
from itertools import combinations_with_replacement
from math import gcd


def subset_sums(values):
    reached = {0}
    for v in values:
        reached |= {s + v for s in reached}
    return reached


def split_complete(values):
    """Greedy split into absorbed B (with [0,R] reachable) and stalled C."""
    ordered = sorted(values)
    absorbed, stalled = [], []
    radius = 0
    for x in ordered:
        if x <= radius + 1:
            absorbed.append(x)
            radius += x
        else:
            stalled.append(x)
    return absorbed, stalled, radius


def solved_by_reduction(values, target):
    """Decide target via the exact radius reduction (enumerating stalled sums)."""
    absorbed, stalled, radius = split_complete(values)
    total = sum(values)
    if target < 0 or target > total:
        return False
    if target <= radius:
        return True
    sums = subset_sums(stalled)
    return any(target - radius <= s <= target for s in sums)


def check_reduction_exhaustive():
    """Compare the reduction against direct enumeration on small instances."""
    checked = 0
    for n in range(1, 7):
        for values in combinations_with_replacement(range(1, 13), n):
            direct = subset_sums(values)
            total = sum(values)
            for target in range(0, total + 1):
                via = solved_by_reduction(values, target)
                assert via == (target in direct), (values, target, via)
                checked += 1
    print("  reduction matches direct enumeration on %d (instance, target) pairs"
          % checked)


def check_absorbed_is_interval():
    """sum(B) is exactly [0, R], which is what makes the reduction exact."""
    checked = 0
    for n in range(1, 8):
        for values in combinations_with_replacement(range(1, 15), n):
            absorbed, _, radius = split_complete(values)
            got = subset_sums(absorbed)
            assert got == set(range(radius + 1)), (values, absorbed, radius, sorted(got))
            assert radius == sum(absorbed)
            checked += 1
    print("  sum(B) == [0, R] exactly on %d multisets" % checked)


def check_boundary_sharpness():
    """The residual case (nothing absorbed) is reachable from any instance."""
    def grow(values):
        g = 0
        for v in values:
            g = gcd(g, v)
        for p in (3, 5, 7, 11, 13):
            if g % p != 0:
                return [2 * v for v in values] + [p], p
        raise AssertionError("no usable prime")

    checked = 0
    for n in range(1, 6):
        for values in combinations_with_replacement(range(1, 10), n):
            direct = subset_sums(values)
            grown, p = grow(values)
            grown_sums = subset_sums(grown)
            # Answer preserved at the doubled target.
            for target in range(0, sum(values) + 1):
                assert (2 * target in grown_sums) == (target in direct), (values, target, p)
            # Min element at least two, gcd one: the reduction cannot absorb.
            assert min(grown) >= 2, (values, p)
            g2 = 0
            for v in grown:
                g2 = gcd(g2, v)
            assert g2 == 1, (values, p, g2)
            absorbed, stalled, radius = split_complete(grown)
            assert absorbed == [] and radius == 0 and stalled == sorted(grown), (values, p)
            checked += 1
    print("  answer-preserving growth forces min >= 2, gcd 1, radius 0: %d cases"
          % checked)


def check_invertibility_criterion():
    """f is invertible on the cube exactly when no Boolean point is a root."""
    checked = 0
    for n in range(1, 6):
        for values in combinations_with_replacement(range(1, 9), n):
            sums = subset_sums(values)
            total = sum(values)
            for target in range(0, total + 2):
                feasible = target in sums
                # f(x) = sum a_i x_i - t vanishes at a Boolean point iff some
                # subset sum equals t. So f is invertible iff infeasible.
                all_nonzero = all(
                    sum(a for a, bit in zip(values, bits) if bit) - target != 0
                    for bits in _boolean_points(n)
                )
                assert all_nonzero == (not feasible), (values, target)
                checked += 1
    print("  invertible iff infeasible on %d (multiset, target) pairs" % checked)


def _boolean_points(n):
    for mask in range(1 << n):
        yield [(mask >> i) & 1 for i in range(n)]


def check_multilinear_inverse_matches_reciprocal():
    """The multilinear inverse equals 1/f pointwise on the cube."""
    checked = 0
    cases = [((2, 3, 4), 1), ((2, 3), 5), ((1, 2, 5, 9), 4),
             ((3, 5, 7), 2), ((2, 2, 3, 3), 1)]
    for values, target in cases:
        n = len(values)
        sums = subset_sums(values)
        if target in sums:
            continue                      # f has a root; no inverse exists
        # Mobius coefficient of the multilinear inverse.
        coeff = {}
        for size in range(n + 1):
            for S in combinations_with_replacement(range(n), size):
                if len(set(S)) != size:
                    continue
                c = Fraction(0)
                for j in range(size + 1):
                    for T in combinations_with_replacement(S, j):
                        if len(set(T)) != j:
                            continue
                        fv = sum(values[i] for i in T) - target
                        assert fv != 0, "root inside Mobius sum"
                        c += Fraction((-1) ** (size - j), fv)
                coeff[S] = c
        # Evaluate at every Boolean point and compare with 1/f.
        for bits in _boolean_points(n):
            support = tuple(i for i in range(n) if bits[i])
            value = Fraction(0)
            for S, c in coeff.items():
                if set(S) <= set(support):
                    value += c
            fv = sum(values[i] for i in support) - target
            assert value == Fraction(1, fv), (values, target, bits, value)
        checked += 1
    print("  multilinear inverse equals 1/f at every cube point: %d instances" % checked)


def check_radius_algorithm_cost():
    """Report |C| and sum(C) for structured families, to size the residual.

    The algorithm normalises by the gcd first: gcd is a lower bound on every
    achievable positive sum, so dividing it out is exact for targets it
    divides and immediately NO otherwise. This is what makes progression
    families tractable, not the radius alone.
    """
    families = {
        "complete 1..n": list(range(1, 9)),
        "superincreasing 1,2,4,..": [1, 2, 4, 8, 16, 32],
        "no unit (2a + 3)": [2, 4, 6, 8, 10, 3],
        "dense plus one huge": [1, 2, 3, 4, 5, 6, 1000],
        "progression 3,6,9,..": [3, 6, 9, 12, 15],
    }
    for name, values in families.items():
        g = 0
        for v in values:
            g = gcd(g, v)
        normalized = [v // g for v in values]
        absorbed, stalled, radius = split_complete(normalized)
        print("    %-24s gcd=%d |B|=%d R=%-5d |C|=%d sum(C)=%d"
              % (name, g, len(absorbed), radius, len(stalled), sum(stalled)))


def main():
    print("exact reduction:")
    check_absorbed_is_interval()
    check_reduction_exhaustive()
    print("boundary sharpness:")
    check_boundary_sharpness()
    print("certificate circularity:")
    check_invertibility_criterion()
    check_multilinear_inverse_matches_reciprocal()
    print("residual size on families:")
    check_radius_algorithm_cost()
    print("all certificate and radius checks passed")


if __name__ == "__main__":
    main()
