"""Small-instance checks for exact algebraic BIP encodings.

This research verifier compares brute force with (1) vector-exponent
coefficient dictionaries and (2) collision-free mixed-radix exponents. It is
intentionally exponential and is not a BIP solver.
"""

from __future__ import annotations

import random
from itertools import product


def brute_count(A: list[list[int]], b: list[int], relation: str) -> int:
    m = len(A)
    n = len(A[0]) if m else 0
    count = 0
    for mask in range(1 << n):
        lhs = [
            sum(A[j][i] for i in range(n) if (mask >> i) & 1)
            for j in range(m)
        ]
        if relation == "eq":
            ok = lhs == b
        elif relation == "le":
            ok = all(lhs[j] <= b[j] for j in range(m))
        else:
            raise ValueError("relation must be 'eq' or 'le'")
        count += int(ok)
    return count


def vector_coefficient_count(
    A: list[list[int]], b: list[int], relation: str
) -> int:
    """Expand the exact integer polynomial as a dict of vector exponents."""
    m = len(A)
    n = len(A[0]) if m else 0
    zero = (0,) * m
    coeffs = {zero: 1}

    for i in range(n):
        col = tuple(A[j][i] for j in range(m))
        nxt = dict(coeffs)
        for v, count in coeffs.items():
            w = tuple(v[j] + col[j] for j in range(m))
            nxt[w] = nxt.get(w, 0) + count
        coeffs = nxt

    if relation == "le":
        for j in range(m):
            lo = sum(min(0, A[j][i]) for i in range(n))
            if b[j] < lo:
                return 0
            slack_max = b[j] - lo
            nxt = {}
            for v, count in coeffs.items():
                for s in range(slack_max + 1):
                    w = list(v)
                    w[j] += s
                    w = tuple(w)
                    nxt[w] = nxt.get(w, 0) + count
            coeffs = nxt
    elif relation != "eq":
        raise ValueError("relation must be 'eq' or 'le'")

    return coeffs.get(tuple(b), 0)


def mixed_radix_weights(A: list[list[int]], b: list[int], relation: str):
    """Return row weights and slack bounds for a no-alias scalar encoding."""
    m = len(A)
    n = len(A[0]) if m else 0
    slack_max = []
    widths = []
    for j in range(m):
        lo = sum(min(0, A[j][i]) for i in range(n))
        hi = sum(max(0, A[j][i]) for i in range(n))
        if relation == "le":
            if b[j] < lo:
                return None
            smax = b[j] - lo
        elif relation == "eq":
            if not lo <= b[j] <= hi:
                return None
            smax = 0
        else:
            raise ValueError("relation must be 'eq' or 'le'")
        slack_max.append(smax)
        widths.append(hi - lo + smax)

    weights = []
    weight = 1
    for width in widths:
        weights.append(weight)
        weight *= 2 * width + 1
    return weights, slack_max


def scalar_coefficient_count(
    A: list[list[int]], b: list[int], relation: str
) -> int:
    """Expand the same exact product after a collision-free scalar encoding."""
    setup = mixed_radix_weights(A, b, relation)
    if setup is None:
        return 0
    weights, slack_max = setup
    m = len(A)
    n = len(A[0]) if m else 0

    encoded_cols = [
        sum(weights[j] * A[j][i] for j in range(m)) for i in range(n)
    ]
    shift = -sum(min(0, e) for e in encoded_cols)
    coeffs = {shift: 1}
    for e in encoded_cols:
        nxt = dict(coeffs)
        for exponent, count in coeffs.items():
            key = exponent + e
            nxt[key] = nxt.get(key, 0) + count
        coeffs = nxt

    if relation == "le":
        for j in range(m):
            nxt = {}
            for exponent, count in coeffs.items():
                for s in range(slack_max[j] + 1):
                    key = exponent + s * weights[j]
                    nxt[key] = nxt.get(key, 0) + count
            coeffs = nxt

    target = sum(weights[j] * b[j] for j in range(m)) + shift
    return coeffs.get(target, 0)


def fermat_indicator_count(A: list[list[int]], b: list[int], p: int) -> int:
    """Directly sum the exact common-assignment indicator modulo prime p."""
    m = len(A)
    n = len(A[0]) if m else 0
    total = 0
    for mask in range(1 << n):
        term = 1
        for j in range(m):
            residual = sum(A[j][i] for i in range(n) if (mask >> i) & 1) - b[j]
            term *= (1 - pow(residual % p, p - 1, p)) % p
            term %= p
        total = (total + term) % p
    return total


def witness_checks() -> None:
    # The two rows have separate witnesses but no shared binary assignment.
    A = [[1], [1]]
    b = [0, 1]
    assert brute_count(A, b, "eq") == 0
    assert vector_coefficient_count(A, b, "eq") == 0
    assert scalar_coefficient_count(A, b, "eq") == 0
    assert fermat_indicator_count(A, b, 5) == 0

    # A single small modulus accepts 12 as a false alias for target 4.
    values, target, modulus = [5, 7, 11], 4, 8
    assert not any(sum(v for i, v in enumerate(values) if mask >> i & 1) == target
                   for mask in range(1 << len(values)))
    assert (5 + 7 - target) % modulus == 0

    # Several moduli can share a false witness when their product is too small.
    alias, target = 1157, 2
    assert min([alias, 100, 200]) > target
    for prime in (3, 5, 7, 11):
        assert (alias - target) % prime == 0

    # A count modulo the field characteristic can vanish on a nonempty set.
    assert (1 << 2) % 2 == 0


def random_cross_checks(seed: int = 20261128, trials: int = 300) -> None:
    rng = random.Random(seed)
    for relation in ("eq", "le"):
        for _ in range(trials):
            m = rng.randint(1, 3)
            n = rng.randint(1, 7)
            A = [[rng.randint(-3, 4) for _ in range(n)] for _ in range(m)]
            b = [rng.randint(-8, 12) for _ in range(m)]
            exact = brute_count(A, b, relation)
            by_vector = vector_coefficient_count(A, b, relation)
            by_scalar = scalar_coefficient_count(A, b, relation)
            assert by_vector == exact, (relation, A, b, exact, by_vector)
            assert by_scalar == exact, (relation, A, b, exact, by_scalar)
            if relation == "eq":
                assert fermat_indicator_count(A, b, 257) == exact


def exhaustive_cross_checks() -> int:
    """Enumerate all tiny signed matrices and targets for both relations."""
    cases = 0
    for m, n in ((1, 1), (1, 2), (2, 1), (2, 2)):
        entries = range(-2, 3)
        targets = range(-4, 5)
        for flat in product(entries, repeat=m * n):
            A = [list(flat[j * n : (j + 1) * n]) for j in range(m)]
            for b in product(targets, repeat=m):
                b = list(b)
                for relation in ("eq", "le"):
                    exact = brute_count(A, b, relation)
                    by_vector = vector_coefficient_count(A, b, relation)
                    by_scalar = scalar_coefficient_count(A, b, relation)
                    assert by_vector == exact, (relation, A, b, exact, by_vector)
                    assert by_scalar == exact, (relation, A, b, exact, by_scalar)
                    if relation == "eq":
                        assert fermat_indicator_count(A, b, 17) == exact
                    cases += 1
    return cases


if __name__ == "__main__":
    witness_checks()
    cases = exhaustive_cross_checks()
    random_cross_checks()
    print("Algebraic counterexample witnesses: passed (not polynomial-time evidence).")
    print(f"{cases:,} exhaustive tiny signed BIP cases: vector and scalar coefficients match brute force; Fermat indicators match for equalities.")
    print("300 random equality and 300 random inequality instances: vector and scalar coefficients match brute force; Fermat indicators match for equalities.")
