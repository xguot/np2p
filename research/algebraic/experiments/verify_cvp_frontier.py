"""Frontier 1: Kernel Deflation and Direct Affine CVP for Subset Sum.

Instead of embedding target t into an (n+1)-dimensional lattice where short kernel
vectors (norm sqrt(8)) in layer z_{n+1} = 0 trap LLL, we:
1. Find a particular integer solution x0 in Z^n such that sum(x0_i * a_i) = t (via extended GCD / SNF).
2. Compute a basis for the integer kernel Lambda_0 = ker_Z(A) = {z in Z^n : sum z_i a_i = 0}.
3. LLL-reduce the basis of Lambda_0.
4. Use Babai's Nearest Plane algorithm to find the closest lattice vector in Lambda_0
   to the target point (c - x0), where c = (1/2, 1/2, ..., 1/2).
   If x = x0 + z in {0, 1}^n, then ||x - c|| = sqrt(n)/2.

We test whether this direct CVP / Kernel Deflation formulation solves:
- The Karp 3-SAT instances where standard CJLOSS failed.
- The traps a=[5], t=4 and a=[3,3,3,1], t=8.
- Planted instances at density d ~ 1.
"""

import math
import random
from harness import sat_reduction_instance, planted_instance
from verify_lattice_separation import dot, lll_fast


def extended_gcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return g, x, y


def find_particular_solution(a, t):
    """Find an integer vector x0 in Z^n such that sum(x0_i * a_i) = t,
    or return None if gcd(a_1, ..., a_n) does not divide t.
    """
    n = len(a)
    # Compute prefix GCDs
    g = a[0]
    coeffs = [1]
    for i in range(1, n):
        g, u, v = extended_gcd(g, a[i])
        # Update existing coefficients
        coeffs = [c * u for c in coeffs]
        coeffs.append(v)

    if t % g != 0:
        return None  # Infeasible over Z

    scale = t // g
    return [c * scale for c in coeffs]


def build_kernel_basis(a):
    """Heuristically extract kernel vectors using a fixed penalty and float LLL.

    This is not a certified kernel-basis routine: the fixed penalty is not
    justified for arbitrary coefficient bit lengths, and LLL uses floats.
    """
    n = len(a)
    # Use LLL on an (n x (n + 1)) matrix with large weight N on the equation
    N = 10**8
    B = []
    for i in range(n):
        row = [0] * (n + 1)
        row[i] = 1
        row[n] = N * a[i]
        B.append(row)

    red = lll_fast(B)
    # Vectors with last coordinate 0 belong to ker_Z(A)
    kernel_basis = []
    for row in red:
        if row[n] == 0:
            kernel_basis.append(row[:n])

    return kernel_basis


def babai_nearest_plane(B_red, target):
    """Babai's Nearest Plane algorithm for CVP in lattice spanned by B_red.
    Target is a list of floats. Returns closest lattice vector found.
    """
    k = len(B_red)
    if k == 0:
        return [0] * len(target)
    dim = len(B_red[0])

    # Gram-Schmidt of reduced basis
    B_star = []
    mu = [[0.0] * k for _ in range(k)]
    B_sq = []
    for i in range(k):
        v = [float(x) for x in B_red[i]]
        for j in range(i):
            denom = B_sq[j]
            m = dot(v, B_star[j]) / denom if denom > 1e-12 else 0.0
            mu[i][j] = m
            for idx in range(dim):
                v[idx] -= m * B_star[j][idx]
        B_star.append(v)
        B_sq.append(dot(v, v))

    b = list(target)
    curr_vec = [0] * dim

    for i in range(k - 1, -1, -1):
        c = dot(b, B_star[i]) / B_sq[i] if B_sq[i] > 1e-12 else 0.0
        c_round = round(c)
        for idx in range(dim):
            curr_vec[idx] += c_round * B_red[i][idx]
            b[idx] -= c_round * B_red[i][idx]

    return curr_vec


def solve_subset_sum_cvp(a, t):
    """Solve Subset Sum via direct affine CVP:
    1. Find x0 in Z^n with sum(x0_i * a_i) = t.
    2. Build and reduce basis for ker_Z(A).
    3. Run Babai CVP to find z in ker_Z(A) closest to c - x0.
    4. Candidate x = x0 + z. Check if x in {0, 1}^n.
    """
    n = len(a)
    if t == 0:
        return True, 0, {'status': 'trivial_zero'}
    if sum(a) == t:
        return True, (1 << n) - 1, {'status': 'trivial_all'}

    x0 = find_particular_solution(a, t)
    if x0 is None:
        return False, None, {'status': 'infeasible_over_Z'}

    # Check if x0 is already a 0/1 solution
    if all(x in (0, 1) for x in x0):
        mask = sum(x0[i] << i for i in range(n))
        return True, mask, {'status': 'found_particular'}

    # Target in CVP: c - x0 where c = (0.5, ..., 0.5)
    c = [0.5] * n
    target_cvp = [c[i] - x0[i] for i in range(n)]

    # Kernel basis of size n - 1
    K = build_kernel_basis(a)
    if not K:
        return False, None, {'status': 'empty_kernel'}

    # Run Babai
    z = babai_nearest_plane(K, target_cvp)
    x_cand = [x0[i] + z[i] for i in range(n)]

    # Check if x_cand is in {0, 1}^n and sums to t
    if all(v in (0, 1) for v in x_cand) and sum(a[i] for i in range(n) if x_cand[i]) == t:
        mask = sum(x_cand[i] << i for i in range(n))
        return True, mask, {'status': 'found_cvp', 'dist': math.sqrt(sum((x_cand[i] - 0.5)**2 for i in range(n)))}

    # Measure distance from hypercube
    dist_cube = sum(min(abs(v), abs(v - 1)) for v in x_cand)
    return False, None, {
        'status': 'cvp_missed_hypercube',
        'x_cand_sample': x_cand[:min(n, 6)],
        'dist_cube': dist_cube,
        'norm_from_c': math.sqrt(sum((x_cand[i] - 0.5)**2 for i in range(n))),
        'expected_norm': math.sqrt(n) / 2
    }


def test_cvp_frontier():
    print("=" * 80)
    print("FRONTIER 1 EVALUATION: DIRECT AFFINE CVP (KERNEL DEFLATION)")
    print("=" * 80)

    # 1. Test Traps
    print("\n--- 1. Traps ---")
    for a, t in [([5], 4), ([3, 3, 3, 1], 8), ([2, 3], 1)]:
        ok, mask, info = solve_subset_sum_cvp(a, t)
        print(f"Trap a={a}, t={t}: found={ok}, status={info.get('status')}")

    # 2. Test 3-SAT Instances (where CJLOSS failed with sqrt(8) slack collision!)
    print("\n--- 2. Karp 3-SAT Instances ---")
    rng = random.Random(42)
    for nv, nc in [(3, 5), (4, 8), (5, 12), (6, 15)]:
        aa, tt = sat_reduction_instance(nv, nc, rng)
        n_nums = len(aa)
        m_bits = max(x.bit_length() for x in aa + [tt])
        ok, mask, info = solve_subset_sum_cvp(aa, tt)
        print(f"3-SAT ({nv} vars, {nc} clauses) -> {n_nums} nums, {m_bits} bits:")
        print(f"  CVP Solver found: {ok} ({info.get('status')})")
        if not ok:
            print(f"  Candidate prefix: {info.get('x_cand_sample')}")
            print(f"  Norm from center c: {info.get('norm_from_c', 0):.2f}, Expected for 0/1 cube: {info.get('expected_norm', 0):.2f}")

    # 3. Test Random Planted Instances across Densities
    print("\n--- 3. Planted Instances across Densities (n=12) ---")
    for m in [30, 20, 15, 12, 10]:
        d = 12 / m
        success = 0
        trials = 15
        for _ in range(trials):
            aa, tt, _ = planted_instance(12, m, rng)
            ok, mask, info = solve_subset_sum_cvp(aa, tt)
            if ok:
                success += 1
        print(f"  m={m:2d} (d={d:.2f}): CVP success rate = {success}/{trials} ({success/trials*100:.1f}%)")


if __name__ == "__main__":
    test_cvp_frontier()
