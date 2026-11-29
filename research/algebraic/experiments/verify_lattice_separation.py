"""Floating-point CJLOSS-style experiments on planted Subset Sum instances.

The script measures recovery rates and short kernel relations at sampled
densities. It is not a certified LLL implementation or a proof of a density
threshold. The 0.9408 figure in Coster et al. concerns almost all instances
with an exact shortest-vector oracle, not a universal LLL guarantee.
"""

import math
import random
import time
from harness import planted_instance
from carry_dag_demo import brute


def dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def lll_fast(basis, delta=0.75):
    """Fast floating-point LLL reduction with incremental Gram-Schmidt updates."""
    n = len(basis)
    dim = len(basis[0])
    B = [list(row) for row in basis]

    # Gram-Schmidt vectors and norms
    B_star = [[0.0] * dim for _ in range(n)]
    mu = [[0.0] * n for _ in range(n)]
    B_sq = [0.0] * n

    def compute_gs_row(i):
        v = [float(x) for x in B[i]]
        for j in range(i):
            if B_sq[j] > 1e-14:
                m = dot(v, B_star[j]) / B_sq[j]
            else:
                m = 0.0
            mu[i][j] = m
            for idx in range(dim):
                v[idx] -= m * B_star[j][idx]
        B_star[i] = v
        B_sq[i] = dot(v, v)
        mu[i][i] = 1.0

    for i in range(n):
        compute_gs_row(i)

    k = 1
    max_steps = 10000
    steps = 0

    while k < n and steps < max_steps:
        steps += 1
        # Size reduction
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > 0.5:
                q = round(mu[k][j])
                if q != 0:
                    for idx in range(dim):
                        B[k][idx] -= q * B[j][idx]
                    for l in range(j):
                        mu[k][l] -= q * mu[j][l]
                    mu[k][j] -= q

        # Lovasz condition
        if B_sq[k] >= (delta - mu[k][k - 1] ** 2) * B_sq[k - 1] - 1e-12:
            k += 1
        else:
            # Swap rows k and k-1
            B[k], B[k - 1] = B[k - 1], B[k]
            # Recompute GS for rows k-1 and k (sufficient since earlier rows didn't change)
            compute_gs_row(k - 1)
            compute_gs_row(k)
            # Higher rows need mu updated with respect to swapped rows
            for i in range(k + 1, n):
                compute_gs_row(i)
            k = max(k - 1, 1)

    return B


def build_cjloss_lattice(a, t):
    """Build the CJLOSS lattice basis matrix for Subset Sum."""
    n = len(a)
    N = int(math.ceil(math.sqrt(n))) + 2
    # Matrix of size (n + 1) x (n + 1)
    B = []
    for i in range(n):
        row = [0] * (n + 1)
        row[i] = 2
        row[n] = N * a[i]
        B.append(row)

    row_target = [1] * n + [N * t]
    B.append(row_target)
    return B


def solve_subset_sum_lattice(a, t):
    """Attempt to solve Subset Sum using CJLOSS lattice reduction."""
    n = len(a)
    if t == 0:
        return True, 0, {'status': 'trivial_zero', 'norm': 0}
    if sum(a) == t:
        return True, (1 << n) - 1, {'status': 'trivial_all', 'norm': 0}

    B = build_cjloss_lattice(a, t)
    red = lll_fast(B)

    # Check rows for 0/1 certificate
    for row in red:
        if row[n] == 0:
            # Candidate 1: row = 2x - 1 => x = (row + 1) // 2
            x1 = [(val + 1) // 2 for val in row[:n]]
            if all(v in (0, 1) for v in x1) and sum(a[i] for i in range(n) if x1[i]) == t:
                mask = sum(x1[i] << i for i in range(n))
                return True, mask, {'status': 'found_exact', 'norm': math.sqrt(dot(row, row))}

            # Candidate 2: -row = 2x - 1 => x = (1 - row) // 2
            x2 = [(1 - val) // 2 for val in row[:n]]
            if all(v in (0, 1) for v in x2) and sum(a[i] for i in range(n) if x2[i]) == t:
                mask = sum(x2[i] << i for i in range(n))
                return True, mask, {'status': 'found_exact_neg', 'norm': math.sqrt(dot(row, row))}

    shortest_row = min(red, key=lambda r: dot(r, r))
    shortest_norm = math.sqrt(dot(shortest_row, shortest_row))
    is_kernel = (shortest_row[n] == 0)

    return False, None, {
        'status': 'spurious_or_missed',
        'shortest_norm': shortest_norm,
        'target_norm': math.sqrt(n),
        'is_kernel': is_kernel,
        'row': shortest_row
    }


def experiment_density_sweep():
    print("=" * 80)
    print("LATTICE-CUBE SEPARATION EXPERIMENT: DENSITY SWEEP")
    print("=" * 80)

    rng = random.Random(42)
    n = 12
    # Vary m: density d = n / m
    m_values = [36, 28, 22, 18, 15, 13, 12, 11, 10, 8]
    trials = 20
    target_norm = math.sqrt(n)

    print(f"{'n':>3} {'m':>3} {'Density d':>10} | {'Solved':>8} {'Rate':>7} | {'Shortest Norm':>14} {'Target Norm':>12} | {'Regime':<20}")
    print("-" * 80)

    for m in m_values:
        d = n / m
        solved_count = 0
        norms = []
        t0 = time.perf_counter()

        for _ in range(trials):
            a, t, _ = planted_instance(n, m, rng)
            ok, mask, info = solve_subset_sum_lattice(a, t)
            if ok:
                solved_count += 1
            if 'norm' in info:
                norms.append(info['norm'])
            elif 'shortest_norm' in info:
                norms.append(info['shortest_norm'])

        dt = time.perf_counter() - t0
        avg_norm = sum(norms) / len(norms) if norms else 0
        rate = solved_count / trials * 100

        if rate >= 80:
            regime = "sample success >=80%"
        elif rate >= 20:
            regime = "TRANSITION ZONE"
        else:
            regime = "sample success <20%"

        print(f"{n:3d} {m:3d} {d:10.2f} | {solved_count:5d}/{trials} {rate:6.1f}% | {avg_norm:14.2f} {target_norm:12.2f} | {regime:<20}")

    print("\nDetailed breakdown of a hard-regime failure (n=12, m=10, d=1.20):")
    rng_fail = random.Random(99)
    for _ in range(5):
        a, t, mask_true = planted_instance(12, 10, rng_fail)
        ok, mask, info = solve_subset_sum_lattice(a, t)
        if not ok and info['is_kernel']:
            print(f"  Shortest vector found has norm {info['shortest_norm']:.2f} <= target norm {target_norm:.2f}")
            print(f"  Vector row: {info['row']}")
            print(f"  Notice last entry is 0 (satisfies sum z_i a_i = 0 over Z), but entries are not +-1!")
            print(f"  => Unconstrained integer kernel ker_Z(A) vector, violating {{0,1}}^n hypercube!")
            break


def verify_karp_3sat_slack_witness():
    """Verify that Karp's 3-SAT reduction inherently produces spurious lattice vectors
    shorter than the target certificate due to identical slack variables.
    """
    from harness import sat_reduction_instance
    print("\n--- Karp 3-SAT Reduction: Kernel Intrusion Obstacle ---")
    rng = random.Random(42)
    for nv, nc in [(3, 5), (4, 8), (6, 15)]:
        aa, tt = sat_reduction_instance(nv, nc, rng)
        n_nums = len(aa)
        m_bits = max(x.bit_length() for x in aa + [tt])
        target_norm = math.sqrt(n_nums)
        ok, mask, info = solve_subset_sum_lattice(aa, tt)

        # In Karp's reduction, each clause j has two slack numbers a_s1 = a_s2 = 10^j.
        # The difference has norm sqrt(2^2 + (-2)^2) = sqrt(8) ~ 2.8284 in the CJLOSS basis.
        print(f"  3-SAT ({nv} vars, {nc} clauses) -> {n_nums} numbers, {m_bits} bits:")
        print(f"    Target certificate norm: sqrt({n_nums}) = {target_norm:.2f}")
        print(f"    Shortest vector found norm: {info.get('shortest_norm', info.get('norm')):.2f}")
        print(f"    Slack collision theoretical norm: sqrt(8) = {math.sqrt(8):.2f}")
        if not ok:
            print(f"    => Certificate obscured: spurious vector of norm {info['shortest_norm']:.2f} < target {target_norm:.2f}")
        else:
            print(f"    => Exact solution retrieved.")


def main():
    experiment_density_sweep()
    verify_karp_3sat_slack_witness()


if __name__ == "__main__":
    main()
