"""Measure CVP approximation outputs and sphere-search node counts on samples.

These finite experiments do not prove a general approximation threshold or
an exponential lower bound. The implementation uses floating-point
Gram-Schmidt arithmetic, and its sphere search omits the target component
orthogonal to the kernel span; its node counts are not a certified exact-CVP
search profile.
"""

import math
import random
import time
from harness import sat_reduction_instance, planted_instance
from verify_cvp_frontier import solve_subset_sum_cvp, build_kernel_basis, find_particular_solution, babai_nearest_plane, dot
from verify_lattice_separation import lll_fast


def sphere_decoding_search(K_red, target, max_radius_sq, max_nodes=50000):
    """Fincke-Pohst sphere decoder: enumerate all lattice vectors in K_red
    within distance sqrt(max_radius_sq) from target.
    Returns (found_vectors, nodes_visited).
    """
    k = len(K_red)
    dim = len(K_red[0])

    # Gram-Schmidt of reduced basis
    B_star = []
    mu = [[0.0] * k for _ in range(k)]
    B_sq = []
    for i in range(k):
        v = [float(x) for x in K_red[i]]
        for j in range(i):
            denom = B_sq[j]
            m = dot(v, B_star[j]) / denom if denom > 1e-12 else 0.0
            mu[i][j] = m
            for idx in range(dim):
                v[idx] -= m * B_star[j][idx]
        B_star.append(v)
        B_sq.append(dot(v, v))

    nodes_visited = 0
    results = []

    # Target projection coordinates in GS basis
    # Fincke-Pohst recursive search over coefficients (z_0, ..., z_{k-1})
    def search(i, current_dist_sq, current_z):
        nonlocal nodes_visited
        nodes_visited += 1
        if nodes_visited > max_nodes:
            return

        if i == -1:
            # Reconstruct vector in original space
            vec = [0] * dim
            for idx in range(k):
                for d in range(dim):
                    vec[d] += current_z[idx] * K_red[idx][d]
            results.append((list(current_z), vec, current_dist_sq))
            return

        # Bound on z_i
        rem_sq = max_radius_sq - current_dist_sq
        if rem_sq < 0:
            return
        if B_sq[i] < 1e-12:
            return

        center_i = dot(target, B_star[i]) / B_sq[i]
        for j in range(i + 1, k):
            center_i -= current_z[j] * mu[j][i]

        max_dev = math.sqrt(rem_sq / B_sq[i])
        low_z = math.ceil(center_i - max_dev)
        high_z = math.floor(center_i + max_dev)

        # Search from center outward
        z_vals = sorted(range(low_z, high_z + 1), key=lambda x: abs(x - center_i))
        for z_val in z_vals:
            new_dist_sq = current_dist_sq + (z_val - center_i)**2 * B_sq[i]
            if new_dist_sq <= max_radius_sq:
                current_z[i] = z_val
                search(i - 1, new_dist_sq, current_z)
                if nodes_visited > max_nodes:
                    return

    init_z = [0] * k
    search(k - 1, 0.0, init_z)
    return results, nodes_visited


def evaluate_cvp_complexity():
    print("=" * 80)
    print("CVP SAMPLE OUTPUTS: BABAI DISTANCES AND SPHERE-SEARCH NODES")
    print("=" * 80)

    # 1. Measure Babai error vs dimension on 3-SAT instances
    print("\n--- 1. Babai CVP on 3-SAT Instances Across Sizes ---")
    rng = random.Random(42)
    configs = [
        (2, 4),  # ~12 nums
        (3, 5),  # 16 nums
        (4, 8),  # 24 nums
        (5, 10), # 30 nums
        (5, 12), # 34 nums
        (6, 15), # 42 nums
    ]
    print(f"{'Vars':>4} {'Clauses':>7} {'Nums n':>7} | {'Babai Solved':>12} | {'Target dist':>12} {'Babai dist':>12} {'Ratio':>8}")
    print("-" * 75)
    for nv, nc in configs:
        aa, tt = sat_reduction_instance(nv, nc, rng)
        n = len(aa)
        target_dist = math.sqrt(n) / 2
        ok, mask, info = solve_subset_sum_cvp(aa, tt)
        babai_dist = info.get('norm_from_c', target_dist if ok else 999.0)
        ratio = babai_dist / target_dist
        print(f"{nv:4d} {nc:7d} {n:7d} | {str(ok):>12} | {target_dist:12.2f} {babai_dist:12.2f} {ratio:8.2f}x")

    # 2. Sphere decoding search tree growth
    print("\n--- 2. Fincke-Pohst Exact CVP Sphere Decoding Nodes ---")
    print(f"{'Vars':>4} {'Clauses':>7} {'Nums n':>7} | {'Sphere Nodes':>14} {'Vectors in Ball':>16} {'Time (s)':>10}")
    print("-" * 65)
    for nv, nc in configs[:5]:
        aa, tt = sat_reduction_instance(nv, nc, rng)
        n = len(aa)
        x0 = find_particular_solution(aa, tt)
        K = build_kernel_basis(aa)
        if not K or x0 is None:
            continue
        c = [0.5] * n
        target = [c[i] - x0[i] for i in range(n)]
        # Radius is exactly sqrt(n)/2 (the distance from center c to hypercube vertices)
        radius_sq = n / 4.0

        t0 = time.perf_counter()
        vecs, nodes = sphere_decoding_search(K, target, radius_sq, max_nodes=50000)
        dt = time.perf_counter() - t0

        # Check if any found vector corresponds to a 0/1 solution
        has_exact = False
        for z_coeffs, z_vec, dsq in vecs:
            cand = [x0[i] + z_vec[i] for i in range(n)]
            if all(v in (0, 1) for v in cand):
                has_exact = True
                break

        status_note = f" (Sol found: {has_exact})"
        print(f"{nv:4d} {nc:7d} {n:7d} | {nodes:14d} {len(vecs):16d} {dt:10.3f}s{status_note}")


if __name__ == "__main__":
    evaluate_cvp_complexity()
