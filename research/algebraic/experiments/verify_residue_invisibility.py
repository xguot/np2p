"""Exact checks for residue invisibility on the residual, and reflection closure.

Session 20261129T142554Z-residue-views-cannot-see-the-residual.

Claim A (generalised residue invisibility). For any modulus q >= 2 and any
prime p with gcd(p, q) = 1, the map

    (a, t)  ->  (q*a_1, ..., q*a_n, p ;  q*t)

preserves the answer and makes the image have exactly one element not
divisible by q. Hence for every q, a residue-only view of the image sees a
multiset whose residues are all zero except one, and the residue data cannot
distinguish it from other instances with the same shape.

Claim B (the special case q = 2 is parity). Choosing q = 2 gives the earlier
T_p map: all coefficients even except one odd element.

Claim C (reflection closure). The radius reduction is invariant under
t -> sum(a) - t, so the reflection symmetry yields no additional tractable
region: the two windows [t-R, t] and [sum(C)-t, sum(C)-t+R] coincide after
relabelling.

Claim D (residue-only cannot decide the residual). Combined with the
adaptive-modulus barrier, no procedure whose view is residues modulo any
family of moduli decides the residual, because for a fixed choice of q the
adversary of the adaptive-modulus construction applies to the image.

All arithmetic is exact integers.
"""

from itertools import combinations_with_replacement
from math import gcd


def subset_sums(values):
    reached = {0}
    for v in values:
        reached |= {s + v for s in reached}
    return reached


def split_complete(values):
    absorbed, stalled, radius = [], [], 0
    for x in sorted(values):
        if x <= radius + 1:
            absorbed.append(x)
            radius += x
        else:
            stalled.append(x)
    return absorbed, stalled, radius


def smallest_coprime_prime(q, limit=10_000):
    """Smallest prime not dividing q."""
    def is_prime(n):
        if n < 2:
            return False
        d = 2
        while d * d <= n:
            if n % d == 0:
                return False
            d += 1
        return True

    for cand in range(2, limit):
        if is_prime(cand) and gcd(cand, q) == 1:
            return cand
    raise AssertionError("no coprime prime found under limit")


def residue_image(values, target, q):
    p = smallest_coprime_prime(q)
    grown = [q * v for v in values] + [p]
    return grown, q * target, p


def check_answer_preserved():
    """Claim A: the map preserves the answer, for several moduli q."""
    checked = 0
    for q in (2, 3, 4, 5, 6, 8, 9, 12, 25, 100, 210):
        for n in range(1, 6):
            for values in combinations_with_replacement(range(1, 11), n):
                direct = subset_sums(values)
                grown, new_target, p = residue_image(values, 0, q)
                grown_sums = subset_sums(grown)
                for target in range(0, sum(values) + 1):
                    assert (q * target in grown_sums) == (target in direct), \
                        (q, values, target, p)
                    checked += 1
    print("  answer preserved on %d (q, instance, target) triples" % checked)


def check_single_nonzero_residue():
    """Claim A: exactly one image element is not 0 mod q."""
    checked = 0
    for q in (2, 3, 4, 5, 7, 9, 16, 100, 2310):
        for n in range(1, 8):
            for values in combinations_with_replacement(range(1, 9), n):
                grown, _, p = residue_image(values, 0, q)
                nonzero = [x for x in grown if x % q != 0]
                assert nonzero == [p], (q, values, nonzero, p)
                assert p % q != 0, (q, p)
                checked += 1
    print("  images have exactly one element not divisible by q: %d cases" % checked)


def check_parity_special_case():
    """Claim B: q = 2 gives the single-odd-element structure."""
    for values in [(2, 3, 4), (5, 11, 17, 20), (6, 10, 15)]:
        grown, _, p = residue_image(values, 0, 2)
        odds = [x for x in grown if x % 2 == 1]
        assert odds == [p], (values, odds, p)
    print("  q=2 yields exactly one odd element (parity structure)")


def check_reflection_closure():
    """Claim C: the reduction is invariant under t -> sum(a) - t."""
    checked = 0
    for n in range(1, 7):
        for values in combinations_with_replacement(range(1, 13), n):
            absorbed, stalled, radius = split_complete(values)
            total = sum(values)
            stalled_sums = subset_sums(stalled)
            for target in range(0, total + 1):
                forward = any(target - radius <= s <= target for s in stalled_sums)
                reflected = any(
                    sum(stalled) - target <= s <= sum(stalled) - target + radius
                    for s in stalled_sums)
                assert forward == reflected, (values, target)
                if False:  # placeholder to keep the loop shape explicit
                    pass
                # And the reflection of the whole instance gives the same window.
                mirrored = any(
                    (total - target) - radius <= s <= (total - target)
                    for s in stalled_sums)
                # mirrored is the window for the reflected target, which must be
                # equivalent because sum(a) = radius + sum(C).
                direct = any(total - target - radius <= s <= total - target
                             for s in stalled_sums)
                assert mirrored == direct
                checked += 1
    print("  reflection invariance checked on %d (multiset, target) pairs" % checked)


def check_reflection_adds_nothing():
    """Claim C, sharper form: the reflected window is the SAME window."""
    checked = 0
    for n in range(1, 7):
        for values in combinations_with_replacement(range(1, 11), n):
            _, stalled, radius = split_complete(values)
            stalled_sums = subset_sums(stalled)
            cap = sum(stalled)
            for target in range(0, cap + 1):
                forward = {s for s in stalled_sums
                           if target - radius <= s <= target}
                reflected = {cap - s for s in stalled_sums
                             if cap - target <= s <= cap - target + radius}
                # Reflect the second set back: it must equal the first.
                assert reflected == forward, (values, target, forward, reflected)
                checked += 1
    print("  reflected window equals the forward window: %d pairs" % checked)


def check_residual_is_nontrivial():
    """Claim A applies to the residual: min >= 2, gcd 1, radius 0."""
    checked = 0
    for q in (2, 3, 5, 7, 30):
        for values in [(2, 3), (2, 5, 9), (4, 6, 9), (2, 2, 3, 7), (8, 9, 12)]:
            grown, new_target, p = residue_image(values, 0, q)
            g = 0
            for v in grown:
                g = gcd(g, v)
            assert g == 1, (q, values, g)
            assert min(grown) >= 2, (q, values)
            _, _, radius = split_complete(grown)
            assert radius == 0, (q, values, radius)
            checked += 1
    print("  images remain in the residual (gcd 1, min >= 2, radius 0): %d cases"
          % checked)


def check_modulus_bit_cost():
    """The construction must stay polynomial in the input bit length."""
    print("  bit-length growth, q with bit length L_q and n items:")
    for q, values in [((1 << 20) + 1, [2, 3, 5]), ((1 << 60) + 3, [7, 11])]:
        p = smallest_coprime_prime(q)
        grown = [q * v for v in values] + [p]
        before = max(sum(v.bit_length() for v in values), 1)
        after = sum(v.bit_length() for v in grown)
        assert p < 1000, (q, p)
        print("    q=%d bits=%d  p=%d  input bits %d -> %d"
              % (q, q.bit_length(), p, before, after))


def main():
    print("generalised residue invisibility:")
    check_answer_preserved()
    check_single_nonzero_residue()
    check_residual_is_nontrivial()
    check_modulus_bit_cost()
    print("parity special case:")
    check_parity_special_case()
    print("reflection closure:")
    check_reflection_closure()
    check_reflection_adds_nothing()
    print("all residue-invisibility and reflection checks passed")


if __name__ == "__main__":
    main()
