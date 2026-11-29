"""Investigation of Candidate Solvers for Subset Sum.

Candidate 1: Carry-Guided Local Search / Coordinate Descent (Attack Line 4: Certificate Geometry)
Candidate 2: Carry-Interval Branch and Bound (Pruning via mixed radix bounds)
Candidate 3: Modular Sieve / Filter-and-Verify (Attack Line 3: Filter-vs-Magnitude)

We test each candidate against the mandatory gauntlet from harness.py.
"""

import random
import time
from itertools import combinations
from carry_dag_demo import lowest_set_bit, brute
from harness import planted_instance, sat_reduction_instance


# ===========================================================================
# CANDIDATE 1: Carry-Guided / Gradient Local Search on Hypercube
# ===========================================================================

def carry_guided_local_search(a, t, max_flips=1000, restarts=10, rng=None):
    """Attempt to find x in {0,1}^n such that sum(x_i * a_i) == t using local search.

    Objective: E(x) = |sum(x_i * a_i) - t|.
    Uses greedy 1-flip and 2-flip improvements, guided by residual sign.
    """
    if rng is None:
        rng = random.Random()
    n = len(a)
    if t == 0:
        return True, [0] * n
    if sum(a) < t or min(a) > t:
        # Trivial bound checks
        if sum(a) == t:
            return True, [1] * n
        return False, None

    for restart in range(restarts):
        # Initialize randomly or with greedy prefix
        x = [rng.randint(0, 1) for _ in range(n)]
        curr_sum = sum(a[i] for i in range(n) if x[i])

        for step in range(max_flips):
            diff = t - curr_sum
            if diff == 0:
                return True, x

            # Find best 1-flip
            best_delta = 0
            best_idx = -1
            curr_err = abs(diff)

            # Prioritize flips that move in the right direction
            candidates = []
            for i in range(n):
                if x[i] == 0 and diff > 0:
                    candidates.append(i)
                elif x[i] == 1 and diff < 0:
                    candidates.append(i)
            if not candidates:
                candidates = list(range(n))

            for i in candidates:
                new_sum = curr_sum + a[i] if x[i] == 0 else curr_sum - a[i]
                new_err = abs(t - new_sum)
                improvement = curr_err - new_err
                if improvement > best_delta:
                    best_delta = improvement
                    best_idx = i

            if best_idx != -1 and best_delta > 0:
                x[best_idx] ^= 1
                curr_sum += a[best_idx] if x[best_idx] == 1 else -a[best_idx]
                continue

            # If 1-flip is stuck in local minimum, try best 2-flip (swap an included and excluded item)
            best_swap = None
            best_swap_delta = 0
            ones = [i for i in range(n) if x[i] == 1]
            zeros = [i for i in range(n) if x[i] == 0]

            for i in ones:
                for j in zeros:
                    new_sum = curr_sum - a[i] + a[j]
                    new_err = abs(t - new_sum)
                    imp = curr_err - new_err
                    if imp > best_swap_delta:
                        best_swap_delta = imp
                        best_swap = (i, j)

            if best_swap is not None and best_swap_delta > 0:
                i, j = best_swap
                x[i] = 0
                x[j] = 1
                curr_sum = curr_sum - a[i] + a[j]
                continue

            # Stuck in strict local minimum
            break

    return False, None


# ===========================================================================
# CANDIDATE 2: Carry-Interval Branch and Bound
# ===========================================================================

def carry_interval_bnb(a, t, max_nodes=50000):
    """Branch and bound with interval pruning + carry bit checks.

    Returns (feasible, nodes_visited). If the node limit is reached, the
    returned False means inconclusive, not a proof of infeasibility.
    """
    n = len(a)
    # Sort items descending for efficient interval bounding
    items = sorted(enumerate(a), key=lambda x: x[1], reverse=True)
    order = [idx for idx, val in items]
    vals = [val for idx, val in items]

    # Suffix sums for bounding
    suffix_sum = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_sum[i] = suffix_sum[i + 1] + vals[i]

    stack = [(0, 0)]  # (index, current_sum)
    nodes_visited = 0

    while stack:
        nodes_visited += 1
        if nodes_visited > max_nodes:
            # Budget exhausted -> return inconclusive/failed
            return False, nodes_visited

        k, s = stack.pop()
        if s == t:
            return True, nodes_visited
        if k == n:
            continue

        # Pruning 1: Even if we take all remaining items, cannot reach t
        if s + suffix_sum[k] < t:
            continue

        # Pruning 2: Current sum already exceeds t
        if s > t:
            continue

        # Branch: try including k (if s + vals[k] <= t) and excluding k
        # Excluding k:
        stack.append((k + 1, s))
        # Including k:
        if s + vals[k] <= t:
            stack.append((k + 1, s + vals[k]))

    return False, nodes_visited


# ===========================================================================
# CANDIDATE 3: Modular Filter-and-Verify
# ===========================================================================

def modular_filter_solver(a, t, primes=(17, 19, 23)):
    """Filter candidates using small primes, then verify.

    Computes reachable residue classes mod p for small primes.
    If t % p is not reachable for any p, rejects.
    If all primes accept, falls back to exact check (or accepts if relaxation).
    """
    for p in primes:
        reachable = {0}
        for x in a:
            reachable |= {(s + x) % p for s in reachable}
        if (t % p) not in reachable:
            return False
    # If it passes all residue filters, is it guaranteed feasible?
    # NO! It's a relaxation. If we return True here, it's unsound.
    # If we return brute(a, t), the filter didn't solve it.
    return True  # As a relaxation test


if __name__ == "__main__":
    print("Testing Candidate Solvers...")

    # Test 1: Trap tests
    traps = [([5], 4), ([3, 3, 3, 1], 8)]
    print("\n--- Trap Tests ---")
    for aa, tt in traps:
        ls_ok, _ = carry_guided_local_search(aa, tt, restarts=20)
        bnb_ok, bnb_nodes = carry_interval_bnb(aa, tt)
        mod_ok = modular_filter_solver(aa, tt)
        true_val = brute(aa, tt)
        print(f"Trap a={aa}, t={tt} (True={true_val}):")
        print(f"  Local search: {ls_ok}")
        print(f"  Interval BnB: {bnb_ok} (nodes={bnb_nodes})")
        print(f"  Modular filter (relaxation): {mod_ok}")

    # Test 2: Planted instances scaling for Local Search
    print("\n--- Local Search on Planted Instances (n = m) ---")
    rng = random.Random(42)
    for n in [8, 12, 16, 20, 24, 28]:
        m = n
        trials = 20
        success = 0
        t0 = time.perf_counter()
        for _ in range(trials):
            aa, tt, _ = planted_instance(n, m, rng)
            ok, _ = carry_guided_local_search(aa, tt, max_flips=500, restarts=10, rng=rng)
            if ok:
                success += 1
        dt = time.perf_counter() - t0
        print(f"  n=m={n:2d}: success rate = {success:2d}/{trials:2d} ({success/trials*100:5.1f}%), time = {dt:.2f}s")

    # Test 3: Branch and Bound scaling on Planted instances
    print("\n--- Interval BnB on Planted Instances (n = m) ---")
    for n in [12, 16, 20, 24, 28, 32]:
        m = n
        trials = 10
        nodes = []
        exhausted = 0
        t0 = time.perf_counter()
        for _ in range(trials):
            aa, tt, _ = planted_instance(n, m, rng)
            ok, node_cnt = carry_interval_bnb(aa, tt, max_nodes=100000)
            nodes.append(node_cnt)
            if not ok:
                exhausted += 1
        dt = time.perf_counter() - t0
        avg_nodes = sum(nodes) / len(nodes)
        print(f"  n=m={n:2d}: avg nodes = {avg_nodes:8.1f}, budget exhausted = {exhausted}/{trials}, time = {dt:.2f}s")
