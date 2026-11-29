"""Investigation of Attack Line 2: Generating Functions and the Coefficient Extraction Barrier.

We test whether evaluating P(z) = prod_i (1 + z^{a_i}) at roots of unity or using
multi-modulus DFT / Chinese Remainder Theorem can extract [z^t] P(z) in polynomial time.

Quantifies:
1. Signal-to-noise ratio: Signal [z^t] vs Aliasing Noise sum_{r != 0} [z^{t + r N}].
2. Modulus threshold: To eliminate aliasing, N must exceed sum(a_i) ~ 2^m, requiring O(2^m) DFT evaluations.
3. Multi-modulus CRT aliasing: Small moduli N_1, ..., N_k produce simultaneous alias collisions
   at t + lcm(N_1, ..., N_k).
"""

import cmath
import math
import random
from harness import planted_instance
from carry_dag_demo import brute


def evaluate_P_at_omega(a, k, N):
    """Evaluate P(omega_N^k) = prod_{j=1}^n (1 + omega_N^{k * a_j}) in O(n) time."""
    val = 1.0 + 0.0j
    for x in a:
        angle = 2.0 * math.pi * (k * x % N) / N
        val *= (1.0 + cmath.rect(1.0, angle))
    return val


def dft_coefficient(a, t, N):
    """Compute the aliased coefficient c_N(t) = 1/N sum_{k=0}^{N-1} P(omega_N^k) * omega_N^{-k*t}.
    This equals sum_{r in Z} [z^{t + r*N}] P(z), the number of subsets with sum = t (mod N).
    """
    total = 0.0 + 0.0j
    for k in range(N):
        p_val = evaluate_P_at_omega(a, k, N)
        angle = -2.0 * math.pi * (k * t % N) / N
        total += p_val * cmath.rect(1.0, angle)
    return total.real / N


def test_dft_aliasing_and_snr():
    print("=" * 80)
    print("GENERATING-FUNCTION ALIASING AND SAMPLE RESIDUE COUNTS")
    print("=" * 80)

    # 1. Concrete Witness of Aliasing False Positive
    print("\n--- 1. Single-Modulus Aliasing Witness ---")
    # Instance where t has NO solution, but t + N DOES have a solution
    a = [5, 7, 11]
    # Subsets: 0, 5, 7, 11, 12, 16, 18, 23
    # Target t = 4 (Infeasible!)
    # Choose N = 8: t + 8 = 12 (subset {5,7} has sum 12 = 4 mod 8!)
    t = 4
    N = 8
    exact_feasible = t in {0, 5, 7, 11, 12, 16, 18, 23}
    c_N = dft_coefficient(a, t, N)
    print(f"Instance a={a}, t={t}, N={N}:")
    print(f"  Exact [z^{t}] P(z) = {exact_feasible} (Target is completely infeasible)")
    print(f"  DFT coefficient c_{N}({t}) = {c_N:.4f} (Aliased count from subset {{5,7}} with sum 12 = 4 mod 8)")
    print(f"  => Single-modulus DFT is UNSOUND: reports c_{N} > 0 when [z^t] == 0.")

    # 2. Multi-Modulus Sieve: Can multiple small moduli eliminate false positives?
    print("\n--- 2. Multi-Modulus CRT Simultaneous Aliasing ---")
    # We choose primes p1=3, p2=5, p3=7. lcm = 105.
    # Target t = 1. If there is a subset summing to 106, all three moduli report positive!
    primes = [3, 5, 7, 11]
    lcm_val = 3 * 5 * 7 * 11  # 1155
    t_test = 2
    # Construct a with one element = t_test + lcm_val = 1157
    a_multi = [1157, 100, 200]
    # Exact: t=2 is impossible since min(a_multi) = 100 > 2!
    print(f"Multi-modulus test with primes {primes} (lcm = {lcm_val}):")
    print(f"  Numbers: a={a_multi}, target t={t_test}")
    print(f"  Exact feasibility: {brute(a_multi, t_test)}")
    all_positive = True
    for p in primes:
        c_p = dft_coefficient(a_multi, t_test, p)
        print(f"  c_{p}({t_test}) = {c_p:.4f} (Positive: {c_p > 0.5})")
        if c_p < 0.5:
            all_positive = False
    print(f"  All moduli accept false target? {all_positive}")
    print(f"  => Multi-modulus sieve is blind to shifts of lcm(p_1, ..., p_k)!")

    # 3. The Signal-to-Noise Catastrophe in Hard Regime
    print("\n--- 3. Sample Signal-to-Aliasing Ratios (uniform-residue heuristic) ---")
    rng = random.Random(42)
    print(f"{'n':>3} {'m':>3} {'Sum(a)':>8} | {'Exact [z^t]':>11} | {'Mod N':>6} {'c_N(t)':>12} {'Aliasing Noise':>16} {'SNR':>10}")
    print("-" * 80)
    for n in [8, 12, 16]:
        m = n
        a_rand, t_rand, _ = planted_instance(n, m, rng)
        sum_a = sum(a_rand)
        # Choose a small modulus N = 2*n
        N_small = 2 * n
        c_val = dft_coefficient(a_rand, t_rand, N_small)
        # Expected noise is 2^n / N
        expected_noise = (2**n) / N_small
        snr = 1.0 / expected_noise if expected_noise > 0 else 0
        print(f"{n:3d} {m:3d} {sum_a:8d} | {'1 (Planted)':>11} | {N_small:6d} {c_val:12.1f} {expected_noise:16.1f} {snr:10.2e}")


if __name__ == "__main__":
    test_dft_aliasing_and_snr()
