import random
import time
from itertools import combinations

def lowest_set_bit(x):
    return (x & -x).bit_length() - 1 if x > 0 else 0

def sound_carry_dag_custom(a, t):
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]
    states = {(0, frozenset())}
    counts = [1]
    for j in range(m):
        col = cols[j]
        nxt = set()
        fresh = [i for i in col if low[i] == j]
        for c, X in states:
            sX = sum(1 for i in X if i in col)
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        nxt.add((v // 2, X | frozenset(Y)))
        states = nxt
        counts.append(len(states))
    return counts, any(c == 0 for c, _ in states)

def sum_carry_dag(a, t):
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    low = [lowest_set_bit(x) for x in a]

    states = {0}
    counts = [1]

    for j in range(m):
        nxt = set()
        fresh = [i for i, x in enumerate(a) if low[i] == j]

        for S_X in states:
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    S_X_new = S_X + sum(a[i] for i in Y)
                    if (S_X_new % (1 << (j + 1))) == (t % (1 << (j + 1))):
                        nxt.add(S_X_new)
        states = nxt
        counts.append(len(states))

    return counts, (t in states)

def verify_future_sum_sufficiency(a, t):
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]

    states = {(0, frozenset())}
    diff_feasibility_found = False

    for j in range(m + 1):
        valid_X = {X for c, X in states}
        remaining_indices = [i for i, x in enumerate(a) if low[i] >= j]

        possible_Y_sums = set()
        n_rem = len(remaining_indices)
        for idx in range(1 << n_rem):
            s = sum(a[remaining_indices[k]] for k in range(n_rem) if (idx >> k) & 1)
            possible_Y_sums.add(s)

        sum_to_feasibility = {}
        for X in valid_X:
            S_X = sum(a[i] for i in X)
            feasible = (t - S_X) in possible_Y_sums

            if S_X not in sum_to_feasibility:
                sum_to_feasibility[S_X] = feasible
            elif sum_to_feasibility[S_X] != feasible:
                return False, diff_feasibility_found

        feasibility_values = set(sum_to_feasibility.values())
        if len(feasibility_values) > 1:
            diff_feasibility_found = True

        if j < m:
            nxt = set()
            col = cols[j]
            fresh = [i for i, x in enumerate(a) if low[i] == j]
            for c, X in states:
                sX = sum(1 for i in X if i in col)
                for r in range(len(fresh) + 1):
                    for Y in combinations(fresh, r):
                        v = sX + r + c - t_bits[j]
                        if v >= 0 and v % 2 == 0:
                            nxt.add((v // 2, X | frozenset(Y)))
            states = nxt

    return True, diff_feasibility_found

def verify_column_state_equivalence(a, t):
    """Compare decisions separately from representation-specific state counts.

    Returns (acceptance_matches, state_profiles_equal, sound_profile,
    exact_sum_profile).
    """
    sc, sacc = sound_carry_dag_custom(a, t)
    sum_c, sum_acc = sum_carry_dag(a, t)
    # Acceptance is the semantic check. Equal per-layer state counts are a
    # stronger, representation-specific property and are not expected in
    # general: identity/carry states can refine exact-sum states.
    return sacc == sum_acc, sc == sum_c, sc, sum_c

def verify_carry_from_sum(a, t):
    m = max(max(a, default=0).bit_length(), (t.bit_length() if t > 0 else 1))
    cols = [frozenset(i for i, x in enumerate(a) if (x >> j) & 1) for j in range(m)]
    low = [lowest_set_bit(x) for x in a]
    t_bits = [(t >> j) & 1 for j in range(m)]

    states = {(0, frozenset())}

    for j in range(m):
        for c, X in states:
            sum_mod = sum(a[i] % (1 << j) for i in X)
            expected_c = (sum_mod - (t % (1 << j))) // (1 << j)
            if c != expected_c:
                return False

        nxt = set()
        col = cols[j]
        fresh = [i for i, x in enumerate(a) if low[i] == j]
        for c, X in states:
            sX = sum(1 for i in X if i in col)
            for r in range(len(fresh) + 1):
                for Y in combinations(fresh, r):
                    v = sX + r + c - t_bits[j]
                    if v >= 0 and v % 2 == 0:
                        nxt.add((v // 2, X | frozenset(Y)))
        states = nxt
    return True

def run_tests():
    print("Running verifications...")

    rng = random.Random(42)

    # 5000 random instances with n <= 14
    trials = 5000
    sufficiency_failures = 0
    decision_mismatches = 0
    state_profile_differences = 0
    carry_formula_failures = 0
    diff_feasibility_count = 0
    for _ in range(trials):
        n = rng.randint(2, 14)
        m = rng.randint(4, 16)
        a = [rng.randint(1, (1 << m) - 1) for _ in range(n)]
        t = rng.randint(0, sum(a))

        ok1, diff1 = verify_future_sum_sufficiency(a, t)
        decision_match, profiles_equal, _, _ = verify_column_state_equivalence(a, t)
        ok3 = verify_carry_from_sum(a, t)

        if diff1:
            diff_feasibility_count += 1
        if not ok1:
            sufficiency_failures += 1
            print(f"Same-sum sufficiency failure: a={a}, t={t}")
        if not decision_match:
            decision_mismatches += 1
            print(f"Carry-DAG vs sum-DP decision mismatch: a={a}, t={t}")
        if not profiles_equal:
            state_profile_differences += 1
        if not ok3:
            carry_formula_failures += 1
            print(f"Carry reconstruction failure: a={a}, t={t}")

    print(f"Random instances ({trials} trials): same-sum sufficiency failures={sufficiency_failures}")
    print(f"Random instances ({trials} trials): decision mismatches={decision_mismatches}")
    print(f"Random instances ({trials} trials): carry reconstruction failures={carry_formula_failures}")
    print(f"Random instances ({trials} trials): different state-count profiles={state_profile_differences}")
    print(f"Random instances showing different feasibility for different sums={diff_feasibility_count}/{trials}")

    # Trap instances
    for a, t in [([5], 4), ([3,3,3,1], 8)]:
        ok1, _ = verify_future_sum_sufficiency(a, t)
        decision_match, profiles_equal, sc, sum_c = verify_column_state_equivalence(a, t)
        ok3 = verify_carry_from_sum(a, t)
        print(f"Trap instance a={a}, t={t}: same-sum={ok1}, decision-match={decision_match}, "
              f"profiles-equal={profiles_equal}, carry={ok3}")

    # Paired-tag instances
    for n in [8, 10, 12]:
        a = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        t = 0
        ok1, _ = verify_future_sum_sufficiency(a, t)
        decision_match, profiles_equal, sc, sum_c = verify_column_state_equivalence(a, t)
        ok3 = verify_carry_from_sum(a, t)
        print(f"Paired-tag n={n}: same-sum={ok1}, decision-match={decision_match}, "
              f"profiles-equal={profiles_equal}, carry={ok3}")
        print(f"  Sound DAG counts: {sc}")
        print(f"  Sum DAG counts:   {sum_c}")

if __name__ == "__main__":
    run_tests()
