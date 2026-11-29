"""Extended harness for Subset Sum analysis.

Imports base functions from carry_dag_demo.py and adds:
- Backward-reachability divergence detector (replaces hardcoded print)
- Planted instance generator
- 3-SAT reduction instance generator
- Phase transition measurement
- Gauntlet runner for solver validation
- Sum-carry DAG (optimal column DP from the Future-Sum Sufficiency Theorem)
"""

import random
import time
from itertools import combinations
from carry_dag_demo import (
    lowest_set_bit, naive_carry_dag, sound_carry_dag,
    value_dp, type_carry_dag, brute
)


# ---------------------------------------------------------------------------
# Task 1: Backward-Reachability Divergence Detector
# ---------------------------------------------------------------------------

def hash_divergence_detector(a, t, q=17):
    """Real backward-reachability divergence detector for hash sufficiency.

    Builds the sound DAG forward, computes backward reachability from terminal
    states, then finds hash collisions (carry, |X|, sum mod q) where states
    diverge on reachability.

    Returns a list of divergence records.
    """
    n = len(a)
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]

    # Forward pass: build states at each column and record predecessors
    states_at_col = [set() for _ in range(m + 1)]
    states_at_col[0].add((0, frozenset()))
    # predecessors: maps (col, state) -> set of (col-1, state)
    predecessors = {}

    for j in range(m):
        col = cols[j]
        fresh = [i for i in range(n) if low[i] == j and i in col]

        for c, X in states_at_col[j]:
            sX = sum(1 for i in X if i in col)
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        next_c = v // 2
                        next_X = X | frozenset(Y)
                        next_state = (next_c, next_X)
                        states_at_col[j + 1].add(next_state)
                        key = (j + 1, next_state)
                        predecessors.setdefault(key, set()).add((j, (c, X)))

    # Backward pass: mark states that can reach a terminal (c_m = 0)
    reaches_terminal = set()
    queue = []
    for state in states_at_col[m]:
        if state[0] == 0:
            reaches_terminal.add((m, state))
            queue.append((m, state))

    while queue:
        j, state = queue.pop(0)
        for pred in predecessors.get((j, state), []):
            if pred not in reaches_terminal:
                reaches_terminal.add(pred)
                queue.append(pred)

    # Find hash divergences
    def state_hash(state):
        c, X = state
        return (c, len(X), sum(a[i] for i in X) % q)

    divergences = []
    for j in range(m + 1):
        hash_groups = {}
        for state in states_at_col[j]:
            h = state_hash(state)
            hash_groups.setdefault(h, []).append(state)

        for h, group in hash_groups.items():
            if len(group) > 1:
                reachability = [(j, s) in reaches_terminal for s in group]
                if any(reachability) and not all(reachability):
                    divergences.append({
                        'column': j,
                        'hash': h,
                        'num_states': len(group),
                        'num_reachable': sum(reachability),
                        'num_unreachable': len(group) - sum(reachability),
                        'example_reachable': group[reachability.index(True)],
                        'example_unreachable': group[
                            next(i for i, r in enumerate(reachability) if not r)
                        ],
                    })
    return divergences


# ---------------------------------------------------------------------------
# Task 2: Planted Instance Generator
# ---------------------------------------------------------------------------

def planted_instance(n, m, rng=None):
    """Generate a random Subset Sum instance with a known solution.

    Picks n random m-bit numbers, chooses a random subset of size ~n//2,
    sets t = sum of that subset.

    Returns (a, t, solution_mask) where solution_mask is the bitmask of the
    known solution.
    """
    if rng is None:
        rng = random.Random()
    a = [rng.randint(1, (1 << m) - 1) for _ in range(n)]
    subset_size = max(1, n // 2)
    chosen_indices = rng.sample(range(n), subset_size)
    t = sum(a[i] for i in chosen_indices)
    mask = 0
    for i in chosen_indices:
        mask |= (1 << i)
    return a, t, mask


# ---------------------------------------------------------------------------
# Task 3: 3-SAT Reduction Instance Generator
# ---------------------------------------------------------------------------

def sat_reduction_instance(num_vars, num_clauses, rng=None):
    """Standard Karp reduction from random 3-SAT to Subset Sum.

    Uses base-10 encoding. Each variable gets two numbers (true/false literal).
    Each clause gets two slack numbers. Target encodes: exactly one literal per
    variable, at least one true literal per clause (with slacks absorbing excess).

    Returns (a, t).
    """
    if rng is None:
        rng = random.Random()

    # Generate random 3-SAT clauses
    clauses = []
    for _ in range(num_clauses):
        var_indices = rng.sample(range(num_vars), min(3, num_vars))
        clause = [(v, rng.choice([True, False])) for v in var_indices]
        clauses.append(clause)

    base = 10
    a = []

    # Two numbers per variable: one for x_i=True, one for x_i=False
    for i in range(num_vars):
        # True literal number
        t_val = base ** (num_clauses + i)  # variable digit
        # False literal number
        f_val = base ** (num_clauses + i)  # variable digit

        for j, clause in enumerate(clauses):
            for var, is_positive in clause:
                if var == i:
                    if is_positive:
                        t_val += base ** j
                    else:
                        f_val += base ** j
        a.append(t_val)  # x_i = True
        a.append(f_val)  # x_i = False

    # Two slack numbers per clause
    for j in range(num_clauses):
        a.append(base ** j)
        a.append(base ** j)

    # Target: 1 in each variable digit, 3 in each clause digit
    t = 0
    for i in range(num_vars):
        t += base ** (num_clauses + i)
    for j in range(num_clauses):
        t += 3 * (base ** j)

    return a, t


# ---------------------------------------------------------------------------
# Task 4: Exact Sum-State DP
# ---------------------------------------------------------------------------

def sum_dp(a, t):
    """Exact pseudo-polynomial DP for Subset Sum: state = partial sum.

    Equal partial sums are sufficient for equal future feasibility at a fixed
    stage with a common suffix. A converse state lower bound requires a
    uniform-over-suffix model; it is not asserted for a fixed instance.

    NOTE: This is functionally identical to the value DP. The carry column
    structure is NOT compatible with sum-only tracking because carry_j depends
    on element identity, not just the partial sum. The column DP with
    (carry, identity) states can actually have FEWER states than the flat sum DP
    at intermediate columns, because the column structure limits how many
    elements have been decided. However, both are exponential in the worst case.

    Processes elements one at a time. Returns (per_element_counts, acceptance).
    """
    n = len(a)
    if n == 0:
        return [1], t == 0

    reachable = {0}
    counts = [1]

    for i in range(n):
        new_reachable = set()
        for s in reachable:
            new_reachable.add(s)
            if s + a[i] <= t:
                new_reachable.add(s + a[i])
        reachable = new_reachable
        counts.append(len(reachable))

    return counts, t in reachable


# ---------------------------------------------------------------------------
# Task 5: Phase Transition Measurement
# ---------------------------------------------------------------------------

def phase_transition_data(n_range, m_range, trials=20, rng=None):
    """Measure node counts across (n, m) parameter space.

    For each (n, m), generates planted instances and measures:
    - naive_carry_dag total nodes
    - sum_dp peak states
    - value_dp states
    - sound_carry_dag total nodes (n <= 16 only)
    - type_carry_dag total nodes (n <= 16 only)
    """
    if rng is None:
        rng = random.Random(99)

    results = []
    for n in n_range:
        for m in m_range:
            naive_nodes = []
            sum_peaks = []
            value_states = []
            sound_nodes = []
            type_nodes = []

            for _ in range(trials):
                aa, tt, _ = planted_instance(n, m, rng)

                nc, _ = naive_carry_dag(aa, tt)
                naive_nodes.append(sum(nc))

                sc_sum, _ = sum_dp(aa, tt)
                sum_peaks.append(max(sc_sum))

                vc, _ = value_dp(aa, tt)
                value_states.append(vc)

                if n <= 16:
                    sc, _ = sound_carry_dag(aa, tt)
                    sound_nodes.append(max(sc))
                    tc, _ = type_carry_dag(aa, tt)
                    type_nodes.append(max(tc))

            row = {
                'n': n, 'm': m,
                'naive_avg': sum(naive_nodes) / len(naive_nodes),
                'naive_max': max(naive_nodes),
                'sum_avg': sum(sum_peaks) / len(sum_peaks),
                'sum_max': max(sum_peaks),
                'value_avg': sum(value_states) / len(value_states),
                'value_max': max(value_states),
            }
            if n <= 16:
                row['sound_avg'] = sum(sound_nodes) / len(sound_nodes)
                row['sound_max'] = max(sound_nodes)
                row['type_avg'] = sum(type_nodes) / len(type_nodes)
                row['type_max'] = max(type_nodes)
            else:
                row['sound_avg'] = row['sound_max'] = None
                row['type_avg'] = row['type_max'] = None

            results.append(row)
    return results


# ---------------------------------------------------------------------------
# Task 6: Gauntlet Runner
# ---------------------------------------------------------------------------

def run_gauntlet(solver_fn, n_max=22, trials=10000):
    """Run the mandatory falsification gauntlet on a solver.

    Solver signature: solver(a, t) -> bool

    Tests:
    1. Brute-force agreement on random instances
    2. Relaxation traps: a=[5],t=4 and a=[3,3,3,1],t=8
    3. Planted instances at various (n, m)

    Returns structured report.
    """
    rng = random.Random(42)
    report = {
        'brute_force_agreement': True,
        'relaxation_traps': True,
        'planted_instances': True,
        'brute_trials': 0,
        'planted_trials': 0,
        'errors': [],
    }

    # 1. Brute-force agreement
    bf_trials = min(trials, 5000)
    for i in range(bf_trials):
        n = rng.randint(4, min(n_max, 18))
        m = rng.randint(4, max(5, n))
        aa = [rng.randint(1, (1 << m) - 1) for _ in range(n)]
        tt = rng.randint(0, sum(aa))
        expected = brute(aa, tt)
        got = solver_fn(aa, tt)
        if got != expected:
            report['brute_force_agreement'] = False
            report['errors'].append(
                f"Brute mismatch trial {i}: a={aa}, t={tt}, expected={expected}, got={got}"
            )
            break
    report['brute_trials'] = bf_trials

    # 2. Relaxation traps
    traps = [([5], 4, False), ([3, 3, 3, 1], 8, False)]
    for aa, tt, expected in traps:
        got = solver_fn(aa, tt)
        if got != expected:
            report['relaxation_traps'] = False
            report['errors'].append(
                f"Trap failed: a={aa}, t={tt}, expected={expected}, got={got}"
            )

    # 3. Planted instances
    planted_count = 0
    for n in range(4, min(n_max, 20) + 1, 2):
        m = n
        for _ in range(50):
            aa, tt, _ = planted_instance(n, m, rng)
            planted_count += 1
            got = solver_fn(aa, tt)
            if not got:
                # Planted instance should always be feasible
                report['planted_instances'] = False
                report['errors'].append(
                    f"Planted instance rejected: n={n}, m={m}"
                )
                break
        if not report['planted_instances']:
            break
    report['planted_trials'] = planted_count

    return report


# ---------------------------------------------------------------------------
# Verification: Future-Sum Sufficiency Theorem
# ---------------------------------------------------------------------------

def verify_future_sum_sufficiency(a, t):
    """Verify that partial sums determine future feasibility.

    For every column j, enumerate reachable partial choices X, group by
    sum(a[i] for i in X), and verify all states with the same sum have
    identical future feasibility.

    Returns (passed, counterexample_or_None).
    """
    n = len(a)
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    low = [lowest_set_bit(x) for x in a]
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    t_bits = [(t >> j) & 1 for j in range(m)]

    # Build full sound DAG with backward reachability
    states_at_col = [set() for _ in range(m + 1)]
    states_at_col[0].add((0, frozenset()))
    successors = {}

    for j in range(m):
        col = cols[j]
        fresh = [i for i in range(n) if low[i] == j]
        for c, X in states_at_col[j]:
            sX = sum(1 for i in X if i in col)
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        next_state = (v // 2, X | frozenset(Y))
                        states_at_col[j + 1].add(next_state)
                        successors.setdefault((j, (c, X)), set()).add((j + 1, next_state))

    # Backward reachability from terminal states
    reaches = set()
    queue = []
    for state in states_at_col[m]:
        if state[0] == 0:
            reaches.add((m, state))
            queue.append((m, state))

    # Build reverse map
    predecessors = {}
    for (j, s), nexts in successors.items():
        for nxt in nexts:
            predecessors.setdefault(nxt, set()).add((j, s))

    while queue:
        node = queue.pop(0)
        for pred in predecessors.get(node, []):
            if pred not in reaches:
                reaches.add(pred)
                queue.append(pred)

    # For each column, group states by sum and check consistency
    for j in range(m + 1):
        sum_groups = {}
        for state in states_at_col[j]:
            c, X = state
            s = sum(a[i] for i in X)
            feasible = (j, state) in reaches
            sum_groups.setdefault(s, []).append((state, feasible))

        for s, group in sum_groups.items():
            feasibilities = [f for _, f in group]
            if len(set(feasibilities)) > 1:
                # COUNTEREXAMPLE FOUND — this would be extraordinary
                return False, {
                    'column': j,
                    'sum': s,
                    'states': group,
                }

    return True, None


# ---------------------------------------------------------------------------
# Main: Run all measurements
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("SUBSET SUM EXTENDED HARNESS")
    print("=" * 70)

    # --- Hash Divergence Detector ---
    print("\n--- 1. Hash Divergence Detector ---")
    rng = random.Random(7)
    total_divs = 0
    div_instances = 0
    for trial in range(200):
        n = 10
        m = 10
        aa = [rng.randint(1, (1 << m) - 1) for _ in range(n)]
        tt = rng.randint(0, sum(aa))
        divs = hash_divergence_detector(aa, tt, q=17)
        if divs:
            div_instances += 1
            total_divs += len(divs)
            if trial < 3 and divs:
                d = divs[0]
                print(f"  Trial {trial}: col={d['column']}, hash={d['hash']}, "
                      f"states={d['num_states']}, reach={d['num_reachable']}/{d['num_states']}")

    print(f"  200 random n=10, m=10 instances (q=17):")
    print(f"  Instances with divergences: {div_instances}/200")
    print(f"  Total divergences found: {total_divs}")

    # --- Future-Sum Sufficiency Verification ---
    print("\n--- 2. Future-Sum Sufficiency Theorem Verification ---")
    rng2 = random.Random(42)
    verified = 0
    failed = 0
    for trial in range(2000):
        n = rng2.randint(4, 12)
        m = rng2.randint(4, max(5, n))
        aa = [rng2.randint(1, (1 << m) - 1) for _ in range(n)]
        tt = rng2.randint(0, sum(aa))
        passed, cx = verify_future_sum_sufficiency(aa, tt)
        if passed:
            verified += 1
        else:
            failed += 1
            print(f"  COUNTEREXAMPLE at trial {trial}: {cx}")
            break

    # Trap instances
    for aa, tt, label in [([5], 4, "a=[5],t=4"), ([3,3,3,1], 8, "a=[3,3,3,1],t=8")]:
        passed, _ = verify_future_sum_sufficiency(aa, tt)
        if passed:
            verified += 1
        else:
            failed += 1
            print(f"  COUNTEREXAMPLE on trap {label}")

    # Paired-tag
    for n in (8, 10, 12):
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        passed, _ = verify_future_sum_sufficiency(aa, 0)
        if passed:
            verified += 1
        else:
            failed += 1
            print(f"  COUNTEREXAMPLE on paired-tag n={n}")

    print(f"  Verified: {verified}, Failed: {failed}")
    if failed == 0:
        print("  THEOREM HOLDS: running sum determines future feasibility on all tested instances.")

    # --- Sum DAG vs Sound DAG Comparison ---
    print("\n--- 3. Exact sum-state DAG vs sound identity DAG ---")
    print(f"  {'Instance':<25} | {'Sound peak':>11} {'Sum peak':>11} {'Ratio':>7}")
    rng3 = random.Random(11)

    for label_fn in [
        ("Trap [5],4", lambda: ([5], 4)),
        ("Trap [3,3,3,1],8", lambda: ([3,3,3,1], 8)),
    ]:
        label, fn = label_fn
        aa, tt = fn()
        sc, sa = sound_carry_dag(aa, tt)
        sumc, suma = sum_dp(aa, tt)
        assert sa == suma, f"Acceptance mismatch on {label}"
        print(f"  {label:<25} | {max(sc):11d} {max(sumc):11d} {max(sc)/max(max(sumc),1):7.2f}x")

    for n in (8, 10, 12, 14, 16):
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        sc, sa = sound_carry_dag(aa, 0)
        sumc, suma = sum_dp(aa, 0)
        assert sa == suma
        label = f"Paired-tag n={n}"
        print(f"  {label:<25} | {max(sc):11d} {max(sumc):11d} {max(sc)/max(max(sumc),1):7.2f}x")

    for trial in range(5):
        n = 12
        m = 12
        aa, tt, _ = planted_instance(n, m, rng3)
        sc, sa = sound_carry_dag(aa, tt)
        sumc, suma = sum_dp(aa, tt)
        assert sa == suma
        label = f"Planted n=m=12 #{trial}"
        print(f"  {label:<25} | {max(sc):11d} {max(sumc):11d} {max(sc)/max(max(sumc),1):7.2f}x")

    # --- Type DAG on Planted n=m=16 ---
    print("\n--- 4. Type DAG vs Sound DAG on Planted n=m=16 ---")
    rng4 = random.Random(77)
    type_peaks = []
    sound_peaks = []
    sum_peaks = []
    for trial in range(10):  # 10 instead of 20 for speed
        aa, tt, _ = planted_instance(16, 16, rng4)
        t0 = time.perf_counter()
        sc, sa = sound_carry_dag(aa, tt)
        dt_sound = time.perf_counter() - t0

        t0 = time.perf_counter()
        tc, ta = type_carry_dag(aa, tt)
        dt_type = time.perf_counter() - t0

        sumc, suma = sum_dp(aa, tt)

        assert sa == ta == suma
        sound_peaks.append(max(sc))
        type_peaks.append(max(tc))
        sum_peaks.append(max(sumc))
        print(f"  Trial {trial:2d}: sound_peak={max(sc):6d} type_peak={max(tc):6d} "
              f"sum_peak={max(sumc):6d} sound_time={dt_sound:.2f}s type_time={dt_type:.2f}s")

    print(f"  Avg peaks: sound={sum(sound_peaks)/len(sound_peaks):.0f} "
          f"type={sum(type_peaks)/len(type_peaks):.0f} "
          f"sum={sum(sum_peaks)/len(sum_peaks):.0f}")
    if sound_peaks and type_peaks:
        identity = sum(1 for s, t in zip(sound_peaks, type_peaks) if abs(s - t) / max(s, 1) < 0.01)
        print(f"  Type vs Sound within 1%: {identity}/{len(sound_peaks)} trials")

    # --- Gauntlet on value_dp ---
    print("\n--- 5. Gauntlet on value_dp ---")
    def vdp_solver(a, t):
        _, ok = value_dp(a, t)
        return bool(ok)
    report = run_gauntlet(vdp_solver, n_max=20, trials=5000)
    print(f"  Brute-force agreement: {report['brute_force_agreement']} ({report['brute_trials']} trials)")
    print(f"  Relaxation traps: {report['relaxation_traps']}")
    print(f"  Planted instances: {report['planted_instances']} ({report['planted_trials']} trials)")
    if report['errors']:
        for e in report['errors']:
            print(f"  ERROR: {e}")

    # --- Phase Transition ---
    print("\n--- 6. Phase Transition Data ---")
    rng5 = random.Random(55)
    pt = phase_transition_data(
        n_range=[8, 10, 12, 14],
        m_range=[6, 8, 10, 12, 14, 16],
        trials=10,
        rng=rng5
    )
    print(f"  {'n':>3} {'m':>3} | {'Naive avg':>10} {'Sum avg':>10} {'Value avg':>10} "
          f"{'Sound avg':>10} {'Type avg':>10}")
    for row in pt:
        sound_str = f"{row['sound_avg']:10.0f}" if row['sound_avg'] is not None else "       N/A"
        type_str = f"{row['type_avg']:10.0f}" if row['type_avg'] is not None else "       N/A"
        print(f"  {row['n']:3d} {row['m']:3d} | {row['naive_avg']:10.0f} "
              f"{row['sum_avg']:10.0f} {row['value_avg']:10.0f} "
              f"{sound_str} {type_str}")

    # --- Uniform-prefix state bound witness ---
    print("\n--- 7. Paired-tag midpoint states for a uniform prefix policy ---")
    print(f"  {'n':>3} | {'Midpoint states':>16} {'2^(n/2)':>12} {'Target':>12}")
    for n in (8, 10, 12, 14, 16, 18, 20):
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        target = 1 + sum(aa)
        prefix_sums = {0}
        for value in aa[:n // 2]:
            prefix_sums |= {s + value for s in tuple(prefix_sums)}
        expected = 2 ** (n // 2)
        assert len(prefix_sums) == expected and max(prefix_sums) < target
        print(f"  {n:3d} | {len(prefix_sums):16d} {expected:12d} {target:12d}")

    # --- 3-SAT Reduction Instances ---
    print("\n--- 8. 3-SAT Reduction Instances ---")
    rng6 = random.Random(33)
    for nv, nc in [(5, 10), (8, 20), (10, 30)]:
        aa, tt = sat_reduction_instance(nv, nc, rng6)
        n_nums = len(aa)
        m_bits = max(x.bit_length() for x in aa + [tt])
        if tt <= 2_000_000:
            vc, va = value_dp(aa, tt)
            result = f"value_dp_states={vc}, feasible={bool(va)}"
        else:
            result = f"value DP skipped (target {tt.bit_length()} bits; pseudo-polynomial range exceeds safety cap)"
        print(f"  {nv} vars, {nc} clauses -> {n_nums} numbers, {m_bits} bits, {result}")

    print("\n" + "=" * 70)
    print("HARNESS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
