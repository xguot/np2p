"""Measure the size and soundness of two carry-DAG formulations
for subset sum, as discussed in theory.org.

Naive DAG: nodes are (column, carry value); an edge at column j
adds any count s of the column's one-bits. Carry values live in
[0, n], so the graph is small. It is unsound because it forgets
which numbers were selected.

Sound DAG: nodes are (column, carry, set of selected numbers).
It is exact, but the state space branches exponentially.
"""

from itertools import combinations


def lowest_set_bit(x):
    return (x & -x).bit_length() - 1


def naive_carry_dag(a, t):
    """Build the carry-value DAG; return per-column node counts and acceptance."""
    m = max(max(a, default=0).bit_length(), t.bit_length())
    col_ones = [sum((x >> j) & 1 for x in a) for j in range(m)]
    t_bits = [(t >> j) & 1 for j in range(m)]
    states = [{0}]
    for j in range(m):
        nxt = set()
        for c in states[-1]:
            for s in range(col_ones[j] + 1):
                v = s + c - t_bits[j]
                if v >= 0 and v % 2 == 0:
                    nxt.add(v // 2)
        states.append(nxt)
    return [len(s) for s in states], (0 in states[-1])


def sound_carry_dag(a, t):
    """Build the identity-aware DAG; return per-column node counts and acceptance."""
    m = max(max(a, default=0).bit_length(), t.bit_length())
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]
    states = {(0, frozenset())}
    counts = [1]
    for j in range(m):
        col = cols[j]
        nxt = set()
        for c, X in states:
            sX = sum(1 for i in X if i in col)
            fresh = [i for i in col if low[i] == j]
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        nxt.add((v // 2, X | frozenset(Y)))
        states = nxt
        counts.append(len(states))
    return counts, any(c == 0 for c, _ in states)


def brute(a, t):
    n = len(a)
    return any(
        sum(a[i] for i in range(n) if mask >> i & 1) == t
        for mask in range(1 << n)
    )


def value_dp(a, t):
    """Track reachable partial sums as a bitset; return state count and feasibility."""
    reachable = 1
    mask = (1 << (t + 1)) - 1
    for x in a:
        reachable |= reachable << x
        reachable &= mask
    return reachable.bit_count(), (reachable >> t) & 1


def main():
    a, t = [5], 4
    counts, acc = naive_carry_dag(a, t)
    print("Counterexample a = [5], t = 4")
    print("  naive carry DAG accepts:", acc, "| nodes per column:", counts)
    print("  brute-force feasible:", brute(a, t))
    print("  reason: s_2 = 1 forces x = 1, which forces s_0 = 1,")
    print("  but the accepted path used s_0 = 0")
    sc, sacc = sound_carry_dag(a, t)
    print("  sound DAG accepts:", sacc, "| nodes per column:", sc)
    print()

    import random
    rng = random.Random(7)
    trials = 400
    fp = fn = 0
    sound_mismatch = 0
    for _ in range(trials):
        n = 6
        aa = [rng.randint(1, 63) for _ in range(n)]
        tt = rng.randint(0, sum(aa))
        _, naive_acc = naive_carry_dag(aa, tt)
        _, sound_acc = sound_carry_dag(aa, tt)
        true = brute(aa, tt)
        if naive_acc and not true:
            fp += 1
        if not naive_acc and true:
            fn += 1
        if sound_acc != true:
            sound_mismatch += 1
    print(f"Random instances n = 6, m = 6, {trials} trials")
    print(f"  naive false positives: {fp}, false negatives: {fn}")
    print(f"  sound DAG mismatches vs brute force: {sound_mismatch}")
    print()

    print("Paired-tag construction a_i = 2^(i//2) + 2^(n+i), t = 0")
    print("  n | naive total nodes | sound total nodes | sound states at mid column")
    for n in (8, 12, 16, 20, 24):
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        nc, _ = naive_carry_dag(aa, 0)
        sc2, _ = sound_carry_dag(aa, 0)
        print(f"  {n:2d} | {sum(nc):18d} | {sum(sc2):17d} | {sc2[n // 2]:28d}")

    print("Who pays what: value-DP states vs sound-DAG nodes, n = 16, t = sum/2")
    print("  value-DP states = reachable sums <= t, capped at 2^n")
    print("  sound-DAG nodes = identity states, pay ~2^n once all numbers are decided")
    rng2 = random.Random(11)
    for m in (8, 10, 12, 14, 16, 18, 20, 22):
        aa = [rng2.randint(1, (1 << m) - 1) for _ in range(16)]
        tt = sum(aa) // 2
        vstates, _ = value_dp(aa, tt)
        sc2, _ = sound_carry_dag(aa, tt)
        print(f"  m={m:2d} | {vstates:15d} | {sum(sc2):21d}")
    print()

    print("Controlled situation n = 100, m = 12 (values <= 4095)")
    import time
    rng3 = random.Random(3)
    t0 = time.perf_counter()
    for _ in range(20):
        aa = [rng3.randint(1, 4095) for _ in range(100)]
        tt = rng3.randint(0, sum(aa))
        vstates, ok = value_dp(aa, tt)
    dt = (time.perf_counter() - t0) / 20
    print(f"  value-DP states ~ {vstates} per instance, mean time {dt * 1000:.2f} ms")
    print("  sound DAG for the same instance would need ~2^100 identity states")
    print("  n = 100, m = 100 instead: value-DP needs ~100 * 2^100 states, infeasible")
    print()


if __name__ == "__main__":
    main()

def type_carry_dag(a, t):
    """Count-per-type compression DAG.
    Groups chosen numbers by their remaining bit patterns to compress the state.
    Returns per-column node counts and acceptance.
    """
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t>0 else 1))

    fresh_by_col = [[] for _ in range(m)]
    for x in a:
        l = lowest_set_bit(x)
        if l >= 0 and l < m:
            fresh_by_col[l].append(x)

    t_bits = [(t >> j) & 1 for j in range(m)]

    # State: (carry, sorted_tuple_of_remaining_values)
    states = {(0, ())}
    counts = [1]

    for j in range(m):
        nxt = set()
        fresh = fresh_by_col[j]

        fresh_choices = []
        for r in range(len(fresh) + 1):
            for Y in combinations(fresh, r):
                fresh_choices.append(Y)

        for c, M in states:
            sM = sum(v & 1 for v in M)
            for Y in fresh_choices:
                sY = sum((x >> j) & 1 for x in Y)

                v = sM + sY + c - t_bits[j]
                if v >= 0 and v % 2 == 0:
                    next_c = v // 2

                    next_M = []
                    for val in M:
                        if val >> 1 > 0:
                            next_M.append(val >> 1)
                    for x in Y:
                        val = x >> j
                        if val >> 1 > 0:
                            next_M.append(val >> 1)

                    next_M.sort()
                    nxt.add((next_c, tuple(next_M)))
        states = nxt
        counts.append(len(states))
    return counts, any(c == 0 and len(M) == 0 for c, M in states)


def check_equivalence_divergence(a, t, eq_func):
    """Run backward reachability to find if states with the same equivalence class diverge in future feasibility."""
    n = len(a)
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t>0 else 1))
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]
    states = {(0, frozenset())}

    valid_subsets = set()
    for mask in range(1 << n):
        if sum(a[i] for i in range(n) if (mask >> i) & 1) == t:
            valid_subsets.add(frozenset(i for i in range(n) if (mask >> i) & 1))

    divergences = []

    for j in range(m):
        col = cols[j]
        nxt = set()
        for c, X in states:
            sX = sum(1 for i in X if i in col)
            fresh = [i for i in col if low[i] == j]
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        nxt.add((v // 2, X | frozenset(Y)))
        states = nxt

        eq_groups = {}
        decided = frozenset(i for i in range(n) if low[i] <= j)
        for c, X in states:
            eq_class = eq_func(c, X)
            feasible = any((V & decided) == X for V in valid_subsets)
            if eq_class not in eq_groups:
                eq_groups[eq_class] = []
            eq_groups[eq_class].append((X, feasible))

        for eq_class, lst in eq_groups.items():
            feasibles = [x[1] for x in lst]
            if any(feasibles) and not all(feasibles):
                divergences.append((j, eq_class, lst))

    return divergences

def demo_new_attacks():
    print("--- New Attack Measurements ---")
    import random
    rng = random.Random(42)

    print("1. Count-per-Type Compression on Planted n=m=16")
    n = 16
    m = 16
    aa = [rng.randint(1, (1<<m)-1) for _ in range(n)]
    mask = rng.randint(1, (1<<n)-1)
    tt = sum(aa[i] for i in range(n) if (mask >> i) & 1)
    sc2, _ = sound_carry_dag(aa, tt)
    tc, _ = type_carry_dag(aa, tt)
    print(f"  Planted n=m=16 peak states - sound: {max(sc2)}, type-compressed: {max(tc)}")
    print(f"  Are state counts >99.9% identical? {'Yes' if max(tc) >= 0.999 * max(sc2) else 'No'}")

    print("\n2. Hash Sufficiency Relaxation Divergence")
    found_div = False
    for seed in range(200):
        rng_local = random.Random(seed)
        n_test = 10
        aa_test = [rng_local.randint(1, 1023) for _ in range(n_test)]
        tt_test = rng_local.randint(0, sum(aa_test))
        q = 17
        divs = check_equivalence_divergence(aa_test, tt_test, lambda c, X: (c, len(X), sum(aa_test[i] for i in X) % q))
        if divs:
            j, eq_class, lst = divs[0]
            print(f"  Divergence found! seed={seed}, n={n_test}, col={j}")
            print(f"  Hash (c, |X|, sum%{q}) = {eq_class}")
            print(f"  Conflicting states (X, feasible): {lst[:2]}...")
            found_div = True
            break

    if not found_div:
        print("  No divergence found (unexpected).")

    print("\n3. Future-Sum Sufficiency Theorem")
    print("  Testing that running sum equivalence never diverges on 1000 instances (n=12)")
    div_count = 0
    for seed in range(1000):
        rng_local = random.Random(seed + 1000)
        n_test = 12
        aa_test = [rng_local.randint(1, 4095) for _ in range(n_test)]
        tt_test = rng_local.randint(0, sum(aa_test))
        divs = check_equivalence_divergence(aa_test, tt_test, lambda c, X: sum(aa_test[i] for i in X))
        if divs:
            div_count += 1
    print(f"  Instances with divergences using exact sum: {div_count} / 1000")
    print("-------------------------------")

if __name__ == "__main__":
    demo_new_attacks()
