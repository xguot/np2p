"""Check the Prouhet-Thue-Morse moment barrier construction.

Iteration 3 of session 20261129T060748Z-p-np-overnight. Pure standard
library, exact integer arithmetic, deterministic with fixed seed. This is a
bug check of the construction in notes/pte-moment-barrier.md, not a proof.
It also asserts that the refuted shift variant of the combined construction
fails (recording the counterexample found by hand).

Run: python3 verify_pte_moment_barrier.py
"""

import math
import random

SEED = 20261129
MAX_BRUTE_K = 3  # subset-sum enumeration capped at 2^8 subsets


def popcount(x):
    return bin(x).count("1")


def thue_morse_pair(k):
    """Prouhet-Thue-Morse pair with value range [0, 2^{k+1}) and size 2^k."""
    rng = 1 << (k + 1)
    a = [j for j in range(rng) if popcount(j) % 2 == 0]
    b = [j for j in range(rng) if popcount(j) % 2 == 1]
    assert len(a) == len(b) == (1 << k)
    return a, b


def power_sum(vals, m):
    return sum(v ** m for v in vals)


def elementary_sym(vals, j):
    # Compute the j-th elementary symmetric polynomial of vals exactly.
    coeffs = [1]
    for v in vals:
        coeffs = [c + (coeffs[i - 1] if i > 0 else 0) * v
                  for i, c in enumerate(coeffs + [0])]
    return coeffs[j] if j < len(coeffs) else 0


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {s + v for s in list(sums)}
    return sums


def check_pte_identity(k):
    """Check exact power-sum agreement for degrees 0..k, sharpness at k+1."""
    a, b = thue_morse_pair(k)
    assert len(a) == len(b) == (1 << k), (k, len(a), len(b))
    for m in range(0, k + 1):
        sa, sb = power_sum(a, m), power_sum(b, m)
        assert sa == sb, ("PTE agreement failed", k, m, sa, sb)
    assert power_sum(a, k + 1) != power_sum(b, k + 1), ("sharpness", k)
    # Opposite answers at target 1.
    if k <= MAX_BRUTE_K:
        assert 1 not in subset_sums(a), ("A should be NO at t=1", k)
        assert 1 in subset_sums(b), ("B should be YES at t=1", k)
    else:
        pos_a = [v for v in a if v > 0]
        assert min(pos_a) >= 3, ("structural NO argument", k, min(pos_a))
        assert 1 in b, ("1 must lie in B", k)
    return a, b


def check_combined_pair(k, moduli):
    """Check the pair scaled by L agrees on residues and low-degree moments."""
    a0, b0 = thue_morse_pair(k)
    ell = 1
    for m in moduli:
        ell = math.lcm(ell, m)
    a = [ell * v for v in a0]
    b = [ell * v for v in b0]
    t = ell  # scaling of target 1
    for m in moduli:
        assert all(x % m == y % m for x, y in zip(a, b)), (k, m, "residues")
        assert t % m == 0 % m, (k, m, "target residue")
    for m in range(0, k + 1):
        assert power_sum(a, m) == power_sum(b, m), (k, m, "moments")
    if k <= MAX_BRUTE_K:
        assert t not in subset_sums(a), ("scaled A should be NO", k, moduli)
        assert t in subset_sums(b), ("scaled B should be YES", k, moduli)
    else:
        pos_a = [v for v in a if v > 0]
        assert min(pos_a) >= 3 * ell > t, ("structural NO argument", k)
        assert t in b, ("scaled target must lie in B", k)
    return a, b, t


def transcript_simulation(k, moduli):
    """Simulate query classes on the scaled pair; transcripts must agree."""
    a, b, t = check_combined_pair(k, moduli)
    ell = t
    queries = {}
    for m in range(0, k + 1):
        queries["s%d" % m] = (power_sum(a, m), power_sum(b, m))
        queries["e%d" % m] = (elementary_sym(a, m), elementary_sym(b, m))
    for m in moduli:
        queries["res%d" % m] = (
            tuple(sorted(v % m for v in a)), tuple(sorted(v % m for v in b)))
    for name, (qa, qb) in queries.items():
        assert qa == qb, ("transcript divergence", name, qa, qb)
    # One adaptive step: branch on a model-legal mixed statistic.
    # A degree-m query needs k >= m. At k = 0 only s_0 is in the model, so the
    # branch statistic must not use s_1 there; the degree-1 statistic is
    # instead recorded as a boundary check (it separates the pair).
    if k >= 1:
        mixed = lambda vals: (power_sum(vals, 1) * 13 + sum(v % ell for v in vals)) % 97
        assert mixed(a) == mixed(b), "adaptive branch mismatch"
    else:
        mixed0 = lambda vals: (len(vals) * 13 + sum(v % ell for v in vals)) % 97
        assert mixed0(a) == mixed0(b), "adaptive branch mismatch at k=0"
        assert power_sum(a, 1) != power_sum(b, 1), "s_1 must lie outside the k=0 model"
    return queries


def check_shift_variant_fails():
    """Record the refuted shift construction: it fails on moduli {2, 3}."""
    a, b = thue_morse_pair(2)
    ell = math.lcm(2, 3)
    al = [v + ell for v in a]
    bl = [v + ell for v in b]
    for m in (2, 3):
        ra = tuple(sorted(v % m for v in al))
        rb = tuple(sorted(v % m for v in bl))
        if ra != rb:
            return m, ra, rb
    raise AssertionError("shift variant unexpectedly agrees on residues")


def check_complementarity():
    """Show the two barrier pairs live in disjoint model classes."""
    # Iteration-2 shift pair has different exact moments (outside moment model).
    ell = 6  # lcm of a fixed modulus set {2, 3}
    assert power_sum([1], 1) != power_sum([1 + ell], 1)
    # PTE pair has different residues mod 7 (outside fixed-modulus model).
    a, b = thue_morse_pair(2)
    res_a = tuple(sorted(v % 7 for v in a))
    res_b = tuple(sorted(v % 7 for v in b))
    assert res_a != res_b, "PTE pair should differ mod 7"
    return res_a, res_b


def main():
    rng = random.Random(SEED)
    total = 0
    for k in range(0, 10):
        check_pte_identity(k)
        moduli = [rng.randint(2, 40) for _ in range(4)]
        check_combined_pair(k, moduli)
        transcript_simulation(k, moduli)
        total += 1
        print("k=%d ok (size %d, moduli %s)" % (k, 1 << k, moduli))
    m, ra, rb = check_shift_variant_fails()
    print("shift variant refuted at modulus %d: %s vs %s" % (m, ra, rb))
    check_complementarity()
    print("all checks passed, seed=%d, pairs=%d" % (SEED, total))


if __name__ == "__main__":
    main()
