#!/usr/bin/env python3
"""Verify the fixed-modulus fingerprint barrier construction (session 20261129T060748Z-p-np-overnight).

Checks, all with fixed seed:
1. Brute-force Subset Sum answers for the colliding pair (A,t) and (A',t')
   disagree for every tested modulus set.
2. For random statistics (linear hash, power sums, multilinear forms,
   bit probes, DFT-style root-of-unity evaluations), the statistic agrees on
   both inputs whenever the statistic is a function of fixed-modulus
   residues, as claimed by the proof.
3. Sharpness: a non-modular statistic (the exact integer value) does
   distinguish the pair, marking the model boundary.

Empirical only: this script checks the construction, not the theorem.
"""
import cmath
import math
import random

def subset_sum_decide(a, t):
    sums = {0}
    for x in a:
        sums |= {s + x for s in list(sums)}
    return t in sums

def colliding_pair(moduli):
    L = math.lcm(*moduli) if moduli else 2
    A = tuple([1] + [0] * 4)   # n = 5
    Ap = tuple([1 + L] + [0] * 4)
    return A, Ap, 1

def lin_hash(a, t, w, M):
    return (sum(wi * xi for wi, xi in zip(w, a)) + t) % M

def power_sums(a, t, degs, M):
    return tuple((sum(x ** d for x in a) + t ** d) % M for d in degs)

def multilinear(a, t, indices, M):
    # prod of selected items, mod M, plus t
    v = 1
    for i in indices:
        v = (v * a[i]) % M
    return (v + t) % M

def bit_probe(a, t, i, b):
    return (a[i] >> b) & 1

def dft_fingerprint(a, z):
    return math.prod(1.0 + z ** xi for xi in a)

def main():
    rng = random.Random(20261129)
    moduli_sets = [[7, 11], [2, 3, 5], [16, 9, 25], [31], [2, 2, 2], [1009, 1013]]
    n_checked = 0
    n_failed = 0

    # 1. answers disagree for the colliding pair on every modulus set
    for mods in moduli_sets:
        A, Ap, t = colliding_pair(mods)
        ans_A = subset_sum_decide(A, t)
        ans_Ap = subset_sum_decide(Ap, t)
        n_checked += 1
        if ans_A == ans_Ap:
            n_failed += 1
            print(f"FAIL answer collision: mods={mods} A={ans_A} Ap={ans_Ap}")
        assert ans_A is True and ans_Ap is False, (mods, ans_A, ans_Ap)
    print(f"answer-disagreement checks passed: {n_checked}")

    # 2. random fixed-modulus statistics agree on the pair
    mods = [7, 11, 13]
    L = math.lcm(*mods)
    A, Ap, t = colliding_pair(mods)
    for trial in range(2000):
        w = [rng.randint(-10**6, 10**6) for _ in A]
        degs = [rng.randint(1, 8) for _ in range(3)]
        idx = rng.sample(range(5), rng.randint(1, 3))
        for M in mods:
            assert lin_hash(A, t, w, M) == lin_hash(Ap, t, w, M)
            assert power_sums(A, t, degs, M) == power_sums(Ap, t, degs, M)
            assert multilinear(A, t, idx, M) == multilinear(Ap, t, idx, M)
        # DFT fingerprint at a root of unity of order dividing L
        m = rng.choice([d for d in range(2, 60) if L % d == 0] + [1])
        if m >= 2:
            z = cmath.exp(2j * cmath.pi / m)
            fA = dft_fingerprint(A, z)
            fAp = dft_fingerprint(Ap, z)
            assert abs(fA - fAp) < 1e-8, (m, fA, fAp)
        n_checked += 1
    print("random fixed-modulus statistic checks passed: 2000 trials x all stats")

    # 2b. bit probes. A bit of a_i is a function of a_i mod 2^(b+1), so the
    # modulus set used to build the colliding pair must contain 2^(b+1).
    # Testing a bit probe against a modulus set without that power of two
    # exercises a statistic outside the model and is not a valid check.
    for b in range(0, 16):
        mb = 1 << (b + 1)
        mods_b = mods + [mb]
        Ab, Apb, tb = colliding_pair(mods_b)
        assert subset_sum_decide(Ab, tb) is True
        assert subset_sum_decide(Apb, tb) is False
        for i in range(len(Ab)):
            assert bit_probe(Ab, tb, i, b) == bit_probe(Apb, tb, i, b), (i, b)
        n_checked += 1
    print("bit-probe checks passed: bits 0..15 with 2^(b+1) in the modulus set")

    # 3. sharpness: raw-value comparison distinguishes the pair
    assert A[0] != Ap[0]
    assert (A[0] <= 3) != (Ap[0] <= 3)
    print("sharpness checks passed: raw-value comparison distinguishes the pair")
    print(f"L for {mods} = {L}; A[0]=1 vs Ap[0]={Ap[0]}")

    # 4. model boundary: a statistic that is not a function of the residues
    # modulo the tested modulus set need not agree, and may separate the pair.
    A2, Ap2, t2 = colliding_pair([7, 11, 13])
    assert bit_probe(A2, t2, 0, 1) != bit_probe(Ap2, t2, 0, 1)
    print("model-boundary check passed: bit 1 separates the pair for moduli {7,11,13}")

if __name__ == "__main__":
    main()
