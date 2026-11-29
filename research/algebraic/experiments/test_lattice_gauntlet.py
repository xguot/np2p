"""Test lattice reduction on the standard gauntlet:
1. Traps: a=[5], t=4 and a=[3,3,3,1], t=8
2. Paired-tag instances
3. 3-SAT Karp reduction instances
4. Integer lattice kernel vs 0/1 cube separation
"""

import math
import random
from verify_lattice_separation import solve_subset_sum_lattice, build_cjloss_lattice, lll_fast, dot
from harness import sat_reduction_instance
from carry_dag_demo import brute


def test_lattice_gauntlet():
    print("=" * 75)
    print("GAUNTLET EVALUATION OF LATTICE REDUCTION")
    print("=" * 75)

    # 1. Traps
    traps = [
        ([5], 4, False, "a=[5], t=4"),
        ([3, 3, 3, 1], 8, False, "a=[3,3,3,1], t=8"),
        ([2, 3], 1, False, "a=[2,3], t=1 (gcd=1 divides t=1 over Z)"),
    ]
    print("\n--- 1. Relaxation Traps ---")
    for aa, tt, expected, label in traps:
        ok, mask, info = solve_subset_sum_lattice(aa, tt)
        print(f"Trap {label}:")
        print(f"  Expected: {expected}, Lattice solver found: {ok} ({info.get('status')})")
        if not ok and info.get('is_kernel'):
            print(f"  Shortest vector: {info['row']}")

    # 2. Integer Kernel vs Hypercube Separation (The SNF / Lattice-Cube Gap)
    print("\n--- 2. Unconstrained Z-Kernel vs Hypercube Separation ---")
    # For a=[2,3], gcd(2,3)=1, so 2*x1 + 3*x2 = 1 has infinitely many integer solutions:
    # (x1, x2) = (-1, 1), (2, -1), (5, -3)...
    # But ZERO solutions in {0,1}^2!
    a_gap = [2, 3]
    t_gap = 1
    B = build_cjloss_lattice(a_gap, t_gap)
    red = lll_fast(B)
    print(f"Instance a={a_gap}, t={t_gap}:")
    print("Reduced lattice basis rows:")
    for r in red:
        print(f"  row: {r}")
        if r[-1] == 0:
            print("  -> The embedding's final coordinate vanishes; this alone is not a subset-sum witness.")
            if all(val % 2 for val in r[:-1]):
                candidates = [
                    [(val + 1) // 2 for val in r[:-1]],
                    [(1 - val) // 2 for val in r[:-1]],
                ]
                valid = [z for z in candidates
                         if all(v in (0, 1) for v in z)
                         and sum(a_gap[i] * z[i] for i in range(len(z))) == t_gap]
                if valid:
                    print(f"     exact binary witness: {valid[0]}")
                else:
                    print("     the tested odd-coordinate encodings do not give a verified binary witness")
            else:
                print("     even coordinates do not have the required 2x-1 cube-certificate form")

    # 3. 3-SAT Karp Reduction Instances
    print("\n--- 3. 3-SAT Karp Reduction Instances ---")
    rng = random.Random(42)
    for nv, nc in [(3, 5), (4, 8), (5, 12), (6, 15)]:
        aa, tt = sat_reduction_instance(nv, nc, rng)
        n_nums = len(aa)
        m_bits = max(x.bit_length() for x in aa + [tt])
        d = n_nums / m_bits
        true_sol = brute(aa, tt) if n_nums <= 16 else "Unknown (NP-hard)"
        ok, mask, info = solve_subset_sum_lattice(aa, tt)
        print(f"3-SAT ({nv} vars, {nc} clauses) -> {n_nums} nums, {m_bits} bits (density d={d:.2f}):")
        print(f"  Brute exact: {true_sol}")
        print(f"  Lattice solver: {ok} ({info.get('status')}, shortest_norm={info.get('shortest_norm', info.get('norm')):.2f}, target_norm={math.sqrt(n_nums):.2f})")

    # 4. Paired-Tag Instances
    print("\n--- 4. Paired-Tag Instances ---")
    for n in [8, 12, 16, 20]:
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        # Pick a target with known half subset
        t = sum(aa[i] for i in range(0, n, 2))
        ok, mask, info = solve_subset_sum_lattice(aa, t)
        print(f"Paired-tag n={n}:")
        print(f"  Lattice solver: {ok} ({info.get('status')})")


if __name__ == "__main__":
    test_lattice_gauntlet()
