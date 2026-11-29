"""Demonstrate fixed-target state collisions with adversarial one-item suffixes.

For nonnegative items and a fixed target t, exact future-feasibility states
must distinguish every distinct reachable prefix sum in [0, t]. Sums above t
are all dead and may share one state. This is a family statement over suffixes,
not a lower bound for an instance-adaptive algorithm on one fixed suffix.
"""

from itertools import combinations


def construct_separating_witness(a, t, phi):
    """Given an instance (a, t) and a filter phi(X), find two partial subsets
    X1, X2 with phi(X1) == phi(X2) but sum(X1) != sum(X2), and construct a
    one-item extension R = {a_new} for the same target t where X1 is feasible
    but X2 is infeasible. Pairs whose sums are both above t are skipped because
    they are equivalent dead states for nonnegative suffix values.
    """
    n = len(a)
    # Group subsets by filter value
    phi_groups = {}
    for mask in range(1 << n):
        X = frozenset(i for i in range(n) if (mask >> i) & 1)
        sX = sum(a[i] for i in X)
        h = phi(X, sX)
        phi_groups.setdefault(h, []).append((X, sX))

    for h, group in phi_groups.items():
        # Look for two subsets with different sums in the same filter bucket
        for (X1, S1), (X2, S2) in combinations(group, 2):
            if S1 == S2:
                continue

            # Order by sum so the construction covers either pair ordering.
            (X_lo, S_lo), (X_hi, S_hi) = ((X1, S1), (X2, S2)) if S1 < S2 else ((X2, S2), (X1, S1))
            if S_lo > t:
                continue  # both prefixes are dead
            if S_hi == t:
                # The high prefix succeeds without the suffix. Make both
                # choices from the low prefix miss the target.
                a_new = t - S_lo + 1
            elif S_lo == t:
                # The low prefix succeeds without the suffix; the high one is
                # already over target.
                a_new = 1
            else:
                # S_lo < t and S_hi != t. The low prefix reaches t by taking
                # a_new, while the high prefix cannot reach t.
                a_new = t - S_lo

            if S_hi == t:
                X_yes, S_yes = X_hi, S_hi
                X_no, S_no = X_lo, S_lo
            else:
                X_yes, S_yes = X_lo, S_lo
                X_no, S_no = X_hi, S_hi

            return {
                'filter_val': h,
                'X1': list(X_yes), 'S1': S_yes,
                'X2': list(X_no), 'S2': S_no,
                'a_new': a_new,
                'T_ext': t,
                'low_without_suffix': S_lo,
                'low_with_suffix': S_lo + a_new,
                'high_without_suffix': S_hi,
                'high_with_suffix': S_hi + a_new,
                'X1_feasible': True,
                'X2_feasible': False,
            }
    return None


def test_filter_tradeoff():
    print("=" * 70)
    print("FIXED-TARGET STATE-SEPARATION WITNESSES")
    print("=" * 70)

    # 1. Test Modulo-q Filters: phi(X) = sum(X) % q
    print("\n--- 1. Modulo-q Filter Collapse ---")
    for q in [17, 31, 101, 257]:
        # The empty subset and {q} collide modulo q at the fixed target q.
        a = [q]
        t = q
        witness = construct_separating_witness(a, t, lambda X, s: s % q)
        assert witness is not None, f"Failed to find collision for q={q}"
        print(f"Mod {q:3d} filter collision: S1={witness['S1']}, S2={witness['S2']} both = {witness['filter_val']} (mod {q})")
        print(f"  Separating extension element a_new = {witness['a_new']}, Target = {witness['T_ext']}")
        print(f"  Low prefix totals: {witness['low_without_suffix']} or {witness['low_with_suffix']}; high prefix totals: {witness['high_without_suffix']} or {witness['high_with_suffix']}")

    # 2. Test Interval / Rounding Filters: phi(X) = round(sum(X) / B)
    print("\n--- 2. Float/Interval Rounding Filter Collapse ---")
    B = 10  # bucket size
    a, t = [1], 1
    witness = construct_separating_witness(a, t, lambda X, s: s // B)
    assert witness is not None
    print(f"Bucket {B} filter collision: S1={witness['S1']}, S2={witness['S2']} both bucket {witness['filter_val']}")
    print(f"  Separating extension element a_new = {witness['a_new']}, Target = {witness['T_ext']}")
    print(f"  Low prefix totals: {witness['low_without_suffix']} or {witness['low_with_suffix']}; high prefix totals: {witness['high_without_suffix']} or {witness['high_with_suffix']}")

    # 3. State Count Scaling on Paired-Tag Construction
    print("\n--- 3. Sound Filter State Bound on Paired-Tag ---")
    print(f"  {'n':>3} | {'Sound Filter States (distinct sums)':>35} | {'Theoretical 2^(n/2)':>20}")
    for n in (6, 8, 10, 12, 14, 16):
        aa = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]
        # Midpoint k = n // 2 prefix
        prefix_sums = {0}
        for i in range(n // 2):
            prefix_sums |= {s + aa[i] for s in list(prefix_sums)}
        print(f"  {n:3d} | {len(prefix_sums):35d} | {2**(n//2):20d}")
        assert len(prefix_sums) == 2**(n//2), f"State count mismatch at n={n}"

    print("\nWitness construction checks complete.")
    print("=" * 70)


if __name__ == "__main__":
    test_filter_tradeoff()
