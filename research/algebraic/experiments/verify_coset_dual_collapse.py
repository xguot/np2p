#!/usr/bin/env python3
"""Exact finite checks for the affine-coset/LP duality counterexamples."""

from fractions import Fraction
from itertools import combinations_with_replacement
from math import gcd


def extended_gcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def bezout_vector(weights):
    common = 0
    coefficients = []
    for weight in weights:
        new_gcd, old_scale, new_scale = extended_gcd(common, weight)
        coefficients = [old_scale * c for c in coefficients]
        coefficients.append(new_scale)
        common = new_gcd
    return common, coefficients


def subset_sums(weights):
    reachable = {0}
    for weight in weights:
        reachable |= {value + weight for value in tuple(reachable)}
    return reachable


def check_minimal_example():
    weights = (1, 3)
    target = 2
    reachable = subset_sums(weights)
    assert reachable == {0, 1, 3, 4}
    assert target not in reachable
    common, coefficients = bezout_vector(weights)
    assert common == 1
    integer_solution = [target * c for c in coefficients]
    assert sum(a * u for a, u in zip(weights, integer_solution)) == target
    point = [Fraction(target, sum(weights))] * len(weights)
    assert all(0 < x < 1 for x in point)
    assert sum(Fraction(a) * x for a, x in zip(weights, point)) == target
    return integer_solution, point


def check_growing_family():
    checked = 0
    for exponent in range(3, 129):
        weights = (1, 3, 1 << exponent)
        target = 2
        assert gcd(*weights) == 1
        assert target not in subset_sums(weights)
        common, coefficients = bezout_vector(weights)
        assert common == 1
        integer_solution = [target * c for c in coefficients]
        assert sum(a * u for a, u in zip(weights, integer_solution)) == target
        point = [Fraction(target, sum(weights))] * len(weights)
        assert all(0 < x < 1 for x in point)
        assert sum(Fraction(a) * x for a, x in zip(weights, point)) == target
        checked += 1
    return checked


def check_dense_inverse_family():
    checked = 0
    for size in range(2, 17):
        weights = (2, 3) + (2,) * (size - 2)
        total = sum(weights)
        values = [
            Fraction(1, sum(weights[i] for i in range(size)
                            if mask >> i & 1) - 1)
            for mask in range(1 << size)
        ]
        coefficients = values[:]  # Boolean-lattice Mobius inversion.
        for bit in range(size):
            for mask in range(1 << size):
                if mask >> bit & 1:
                    coefficients[mask] -= coefficients[mask ^ (1 << bit)]
        assert len(coefficients) == 1 << size
        for mask, coefficient in enumerate(coefficients):
            expected_sign = (-1) ** (mask.bit_count() + 1)
            assert coefficient != 0
            assert (1 if coefficient > 0 else -1) == expected_sign
        assert 1 not in subset_sums(weights)
        assert sum(weights[i] * (-1 if i == 0 else 1 if i == 1 else 0)
                   for i in range(size)) == 1
        lp_point = [Fraction(1, total)] * size
        assert all(0 < value < 1 for value in lp_point)
        assert sum(Fraction(weight) * value
                   for weight, value in zip(weights, lp_point)) == 1
        checked += 1
    return checked


def exhaustive_interior_gaps():
    checked_vectors = 0
    checked_no_instances = 0
    first = None
    for size in range(2, 6):
        for weights in combinations_with_replacement(range(1, 13), size):
            common, coefficients = bezout_vector(weights)
            assert common == gcd(*weights)
            if common != 1:
                continue
            checked_vectors += 1
            reachable = subset_sums(weights)
            total = sum(weights)
            for target in range(1, total):
                if target in reachable:
                    continue
                integer_solution = [target * c for c in coefficients]
                assert sum(a * u for a, u in zip(weights, integer_solution)) == target
                point = [Fraction(target, total)] * size
                assert all(0 < x < 1 for x in point)
                assert sum(Fraction(a) * x for a, x in zip(weights, point)) == target
                checked_no_instances += 1
                if first is None:
                    first = (weights, target, integer_solution)

    # Exhaust the alleged smaller-coefficient boundary for two variables.
    for weights in ((1, 1), (1, 2), (2, 2)):
        common, _ = bezout_vector(weights)
        reachable = subset_sums(weights)
        for target in range(1, sum(weights)):
            if target % common == 0:
                assert target in reachable

    assert first == ((1, 3), 2, [2, 0])
    return checked_vectors, checked_no_instances, first


def main():
    integer_solution, point = check_minimal_example()
    family_count = check_growing_family()
    dense_sizes = check_dense_inverse_family()
    vector_count, no_count, first = exhaustive_interior_gaps()
    print("minimal_example=PASS")
    print(f"  unrestricted_integer_solution={integer_solution}")
    print(f"  exact_fractional_lp_witness={point}")
    print(f"growing_family_exponents_checked=3..128 ({family_count} cases)")
    print(f"dense_inverse_family_sizes_checked=2..16 ({dense_sizes} cases)")
    print(f"exhaustive_gcd_one_vectors_checked={vector_count}")
    print(f"interior_no_instances_checked={no_count}")
    print(f"first_lexicographic_counterexample={first}")
    print("result=PASS; finite checks corroborate, but do not prove, the theorem")


if __name__ == "__main__":
    main()
