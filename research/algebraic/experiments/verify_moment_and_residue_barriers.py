"""Exact finite checks for moment and residue barrier witnesses.

These checks catch arithmetic, indexing, and model-construction mistakes.
The universal statements and their scope are proved in
investigations/moment-and-residue-barriers.md; finite runs are not proofs.
Run from the repository root with:

    python3 -B research/algebraic/experiments/verify_moment_and_residue_barriers.py
"""

from itertools import combinations_with_replacement
from math import lcm


IDEAL_PAIRS = {
    2: ((0, 3), (1, 2)),
    3: ((0, 4, 5), (1, 2, 6)),
    4: ((0, 6, 7, 13), (1, 3, 10, 12)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15)),
}

ALTERNATE_IDEAL_PAIRS = (
    ((0, 5, 7), (1, 3, 8)),
    ((0, 4, 7, 11), (1, 2, 9, 10)),
)


def moments(values, degree):
    """Return s_0 through s_degree, with the usual 0^0 = 1 convention."""
    return tuple(sum(x**j for x in values) for j in range(degree + 1))


def polynomial_low_first(roots):
    """Coefficients of product(x-r), in increasing degree order."""
    coeffs = [1]
    for root in roots:
        nxt = [0] * (len(coeffs) + 1)
        for degree, coeff in enumerate(coeffs):
            nxt[degree] -= root * coeff
            nxt[degree + 1] += coeff
        coeffs = nxt
    return coeffs


def elementary_from_moments(sums):
    """Recover e_0,...,e_k using Newton's identities."""
    elementary = [1]
    for j in range(1, len(sums)):
        numerator = sum(
            (-1) ** (i - 1) * elementary[j - i] * sums[i]
            for i in range(1, j + 1)
        )
        assert numerator % j == 0, (j, numerator)
        elementary.append(numerator // j)
    return elementary


def subset_sums(values):
    reached = {0}
    for value in values:
        reached |= {s + value for s in reached}
    return reached


def thue_morse_pair(k):
    universe = range(1 << (k + 1))
    a = tuple(j for j in universe if j.bit_count() % 2 == 0)
    b = tuple(j for j in universe if j.bit_count() % 2 == 1)
    return a, b


def check_thue_morse():
    for k in range(10):
        a, b = thue_morse_pair(k)
        assert len(a) == len(b) == 1 << k
        assert moments(a, k) == moments(b, k), (k, "low moments")
        assert moments(a, k + 1) != moments(b, k + 1), (k, "sharpness")
        assert 1 not in subset_sums(a) and 1 in subset_sums(b), (k, "target")
    print("Thue-Morse: exact moments, sharpness, and target separation for k=0..9")


def equal_length_transform(a0, b0, degree, moduli):
    """Translate/scale a witness so all visible bit lengths and residues match."""
    ell = lcm(*moduli) if moduli else 1
    bound = max(max(a0), max(b0)) + 1
    q = 1 << (ell * bound).bit_length()  # power of two strictly above ell*bound
    offset = (q + ell - 1) // ell
    a = tuple(sorted(ell * (offset + x) for x in a0))
    b = tuple(sorted(ell * (offset + x) for x in b0))
    target = ell * (offset + 1)

    assert len(a) == len(b)
    assert moments(a, degree) == moments(b, degree)
    assert all(q <= x < 2 * q for x in a + b + (target,))
    assert len({x.bit_length() for x in a + b + (target,)}) == 1
    for modulus in moduli:
        assert all(x % modulus == 0 for x in a + b + (target,))

    # The base witnesses have exactly one zero in A, no item 1 in A, and a 1
    # in B. The transform maps that item in B to the target.
    assert 0 in a0 and 1 in b0 and 1 not in a0
    assert target in b
    zero_image = ell * offset
    assert zero_image < target
    other_a = [x for x in a if x != zero_image]
    assert all(x > target for x in other_a)
    if len(a) > 1:
        assert 2 * zero_image > target
    return a, b, target


def check_residue_pairs():
    for moduli in ((), (7, 11, 13), (16, 9, 25), (2, 3, 5, 7)):
        ell = lcm(*moduli) if moduli else 1
        x = 1 << ell.bit_length()
        assert x > ell and x + ell < 2 * x
        first, second, target = (x,), (x + ell,), x
        for modulus in moduli:
            assert first[0] % modulus == second[0] % modulus
        assert target in subset_sums(first)
        assert target not in subset_sums(second)
        assert first[0].bit_length() == second[0].bit_length() == target.bit_length()
    print("finite-modulus witnesses: same residues and bit lengths, opposite answers")


def check_combined_ptm_pairs():
    moduli = (7, 11, 13)
    for k in range(8):
        a0, b0 = thue_morse_pair(k)
        a, b, target = equal_length_transform(a0, b0, k, moduli)
        assert target in subset_sums(b)
        assert target not in subset_sums(a)
    print("combined PTM witnesses: moments, finite residues, lengths, answers")


def check_ideal_pairs():
    cases = list(IDEAL_PAIRS.values()) + list(ALTERNATE_IDEAL_PAIRS)
    for a, b in cases:
        n = len(a)
        assert len(b) == n
        assert moments(a, n - 1) == moments(b, n - 1)
        assert set(a).isdisjoint(b)
        assert 0 in a and 1 in b and 1 not in a
        assert 1 not in subset_sums(a) and 1 in subset_sums(b)

        fa, fb = polynomial_low_first(a), polynomial_low_first(b)
        diff = [x - y for x, y in zip(fa, fb)]
        assert diff[1:] == [0] * n
        c = diff[0]
        ea = elementary_from_moments(moments(a, n))[n]
        eb = elementary_from_moments(moments(b, n))[n]
        assert c == (-1) ** n * (ea - eb)
        sa, sb = moments(a, n)[-1], moments(b, n)[-1]
        assert sa - sb == (-1) ** (n + 1) * n * (ea - eb)

        scaled_a, scaled_b, target = equal_length_transform(
            a, b, n - 1, (7, 11, 13)
        )
        assert target in subset_sums(scaled_b)
        assert target not in subset_sums(scaled_a)
    print("ideal pairs: polynomial constants, Newton signs, answers, combined views")


def translated_barrier(pair):
    """Turn any ideal pair into equal-length instances with opposite answers.

    Shift the pair to nonnegative values, choose a power of two C above the
    largest value, add C to every item, and use C + a for a in A as target.
    A reaches it with a singleton; B cannot, because the pair is disjoint and
    two items exceed C + (largest value).
    """
    a0, b0 = pair
    n = len(a0)
    shift = -min(min(a0), min(b0))
    a = tuple(sorted(x + shift for x in a0))
    b = tuple(sorted(x + shift for x in b0))
    largest = max(a + b)
    c = 1 << largest.bit_length()
    shifted_a = tuple(sorted(c + x for x in a))
    shifted_b = tuple(sorted(c + x for x in b))
    outcomes = []
    for item in a:
        target = c + item
        outcomes.append((target,
                         target in subset_sums(shifted_a),
                         target in subset_sums(shifted_b)))
    return shifted_a, shifted_b, outcomes, n


def check_translation_theorem():
    for n, pair in IDEAL_PAIRS.items():
        a, b, outcomes, size = translated_barrier(pair)
        assert size == n
        lengths = {x.bit_length() for x in a + b + tuple(t for t, _, _ in outcomes)}
        assert len(lengths) == 1, (n, "bit lengths must agree")
        for target, in_a, in_b in outcomes:
            assert in_a and not in_b, (n, target, in_a, in_b)
        assert moments(a, n - 1) == moments(b, n - 1), (n, "moments survive shift")
    print("translation theorem: every ideal pair yields equal-length separated instances")


def diagonal_compose(pair1, pair2, h):
    a, b = pair1
    c, d = pair2
    return (
        tuple(x + h * y for x in a for y in c),
        tuple(x + h * y for x in b for y in d),
    )


def cross_compose(pair1, pair2, h):
    a, b = pair1
    c, d = pair2
    left = tuple(x + h * y for x in a for y in c) + tuple(
        x + h * y for x in b for y in d
    )
    right = tuple(x + h * y for x in a for y in d) + tuple(
        x + h * y for x in b for y in c
    )
    return left, right


def check_compositions():
    sizes = (2, 3, 4, 5)
    for n1, n2 in zip(sizes, sizes[1:]):
        p, q = IDEAL_PAIRS[n1], IDEAL_PAIRS[n2]
        k1, k2 = n1 - 1, n2 - 1
        for h in (1, 3, 10):
            diag_a, diag_b = diagonal_compose(p, q, h)
            assert moments(diag_a, k1) == moments(diag_b, k1)
            assert moments(diag_a, k1 + 1) != moments(diag_b, k1 + 1)

    p, q = IDEAL_PAIRS[2], IDEAL_PAIRS[3]
    for h in (1, 3, 10):
        a, b = cross_compose(p, q, h)
        assert len(a) == len(b) == 2 * 2 * 3
        assert moments(a, (2 - 1) + (3 - 1) + 1) == moments(
            b, (2 - 1) + (3 - 1) + 1
        )
        assert 1 not in subset_sums(a) and 1 in subset_sums(b)
    print("compositions: diagonal cap for unequal sizes; cross-product identity")


def check_small_box():
    # The finite search is deliberately modest. It is not evidence about
    # unbounded coefficients or an algorithmic lower bound.
    n, bound = 7, 14
    seen = set()
    count = 0
    for values in combinations_with_replacement(range(bound + 1), n):
        count += 1
        signature = moments(values, n - 1)[1:]
        assert signature not in seen
        seen.add(signature)
    assert count == 116_280
    print("finite search: no degree-6 collision among 116,280 7-multisets in [0,14]")


def weight_span(values):
    """Return (sum of negative entries, sum of positive entries)."""
    return (sum(min(0, x) for x in values), sum(max(0, x) for x in values))


def check_span_escape():
    """A weight span defeats residues alone but not residues plus moments."""
    moduli = (2, 3, 5, 7)
    ell = lcm(*moduli)
    x = 1 << ell.bit_length()
    self_span = weight_span((x,))
    other_span = weight_span((x + ell,))
    assert self_span != other_span, "span must separate the modular-only pair"

    for k in range(1, 6):
        a0, b0 = thue_morse_pair(k)
        a, b, _ = equal_length_transform(a0, b0, k, moduli)
        assert moments(a, k) == moments(b, k), (k, "moments")
        assert weight_span(a) == weight_span(b), (k, "span must agree")
    # The degenerate n=1 case is the only one the span separates.
    a0, b0 = thue_morse_pair(0)
    a, b, _ = equal_length_transform(a0, b0, 0, moduli)
    assert weight_span(a) != weight_span(b)
    print("span escape: separates residues alone, not residues plus moments")


def main():
    check_thue_morse()
    check_residue_pairs()
    check_combined_ptm_pairs()
    check_ideal_pairs()
    check_translation_theorem()
    check_span_escape()
    check_compositions()
    check_small_box()
    print("all moment/residue barrier checks passed")


if __name__ == "__main__":
    main()
