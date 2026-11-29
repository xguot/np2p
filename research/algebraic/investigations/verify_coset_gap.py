"""Small exact checks for the binary-slack and infinity-gap lemmas.

This is a research verifier, not a BIP solver. It uses exhaustive enumeration
only at small sizes and has no dependency on the project's future evaluator.
"""

from __future__ import annotations

import random
from itertools import product


def slack_weights(upper: int) -> list[int]:
    """Return O(log U) positive weights whose subset sums are [0, U]."""
    if upper < 0:
        raise ValueError("upper bound must be nonnegative")
    if upper == 0:
        return []
    k = upper.bit_length()
    weights = [1 << j for j in range(k - 1)]
    weights.append(upper - sum(weights))
    return weights


def feasible_le(A: list[list[int]], b: list[int], x: tuple[int, ...]) -> bool:
    return all(sum(row[i] * x[i] for i in range(len(x))) <= bound
               for row, bound in zip(A, b))


def check_binary_slack_completeness(max_upper: int = 512) -> int:
    checked = 0
    for upper in range(max_upper + 1):
        weights = slack_weights(upper)
        assert sum(weights) == upper
        sums = {0}
        for weight in weights:
            sums |= {s + weight for s in tuple(sums)}
        assert sums == set(range(upper + 1)), (upper, weights, sums)
        checked += 1
    return checked


def check_bip_inequality_encoding(seed: int = 20261128, trials: int = 500) -> int:
    rng = random.Random(seed)
    assignments_checked = 0
    for _ in range(trials):
        m = rng.randint(1, 3)
        n = rng.randint(1, 6)
        A = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(m)]
        b = [rng.randint(-12, 18) for _ in range(m)]
        lows = [sum(min(0, value) for value in row) for row in A]
        uppers = [bound - low for bound, low in zip(b, lows)]

        for x in product((0, 1), repeat=n):
            original = feasible_le(A, b, x)
            encoded = all(
                0 <= b[j] - sum(A[j][i] * x[i] for i in range(n)) <= uppers[j]
                and b[j] - sum(A[j][i] * x[i] for i in range(n))
                in set_subset_sums(slack_weights(uppers[j]))
                for j in range(m)
            ) if all(u >= 0 for u in uppers) else False
            assert original == encoded, (A, b, x, original, encoded)
            assignments_checked += 1
    return assignments_checked


def set_subset_sums(weights: list[int]) -> set[int]:
    sums = {0}
    for weight in weights:
        sums |= {s + weight for s in tuple(sums)}
    return sums


def check_integer_center_gap() -> int:
    checked = 0
    for coordinate in range(-8, 10):
        distance = abs(coordinate - 0.5)
        assert distance == 0.5 if coordinate in (0, 1) else distance >= 1.5
        checked += 1
    for vector in product(range(-2, 4), repeat=3):
        distance = max(abs(value - 0.5) for value in vector)
        assert distance == 0.5 if all(value in (0, 1) for value in vector) else distance >= 1.5
        checked += 1
    assert 2 * (-1) + 3 * 1 == 1
    assert max(abs(-1 - 0.5), abs(1 - 0.5)) == 1.5
    assert not any(2 * x + 3 * y == 1 for x in (0, 1) for y in (0, 1))
    assert 2 * 0.5 + 3 * 0 == 1
    assert max(abs(0.5 - 0.5), abs(0 - 0.5)) == 0.5
    checked += 1
    return checked


if __name__ == "__main__":
    weight_cases = check_binary_slack_completeness()
    assignments = check_bip_inequality_encoding()
    gap_cases = check_integer_center_gap()
    print(f"Binary slack weights: {weight_cases} bounds exhaustively cover [0,U].")
    print(f"Signed BIP inequalities: {assignments} assignment checks match slack encoding.")
    print(f"Integer center distances: {gap_cases} scalar/vector checks satisfy the 1/2 vs 3/2 gap.")
