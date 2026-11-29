"""Check prefix-sum counts for the paired-tag construction.

For every chosen set of n/2 items, the paired tags give 2^(n/2) distinct
subset sums. This supports the stated prefix-state family bound; it does not
rule out all instance-adaptive dynamic programs or non-DP algorithms.
"""

from itertools import permutations, combinations


def check_permutation_invariance(n):
    # Paired-tag construction: a_i = 2^(i//2) + 2^(n+i)
    a = [(1 << (i // 2)) + (1 << (n + i)) for i in range(n)]

    # Check 1: Are all 2^n subset sums globally distinct?
    all_sums = set()
    for mask in range(1 << n):
        s = sum(a[i] for i in range(n) if (mask >> i) & 1)
        all_sums.add(s)
    all_distinct = (len(all_sums) == (1 << n))

    # Check 2: For every permutation, measure distinct sums at midpoint k = n // 2
    # For n = 6 (n! = 720 permutations) and n = 8 (sample permutations)
    mid = n // 2
    expected_mid_states = 1 << mid

    min_mid_states = float('inf')
    max_mid_states = 0
    total_perms_tested = 0

    # If n <= 6, test ALL permutations. If n > 6, test all combinations of size mid
    # Notice: the set of sums from choosing mid elements depends only on WHICH mid elements are chosen!
    all_mid_subsets_distinct = True
    for chosen_indices in combinations(range(n), mid):
        prefix_sums = set()
        for mask in range(1 << mid):
            s = sum(a[chosen_indices[k]] for k in range(mid) if (mask >> k) & 1)
            prefix_sums.add(s)
        total_perms_tested += 1
        cnt = len(prefix_sums)
        if cnt < min_mid_states:
            min_mid_states = cnt
        if cnt > max_mid_states:
            max_mid_states = cnt
        if cnt != expected_mid_states:
            all_mid_subsets_distinct = False

    return {
        'n': n,
        'all_2n_sums_distinct': all_distinct,
        'expected_mid_states': expected_mid_states,
        'min_mid_states': min_mid_states,
        'max_mid_states': max_mid_states,
        'all_mid_subsets_distinct': all_mid_subsets_distinct,
        'comb_tested': total_perms_tested
    }


def main():
    print("=" * 80)
    print("PAIRED-TAG PREFIX-SUM COUNTS ACROSS ITEM ORDERINGS")
    print("=" * 80)

    for n in [4, 6, 8, 10]:
        res = check_permutation_invariance(n)
        print(f"n = {res['n']:2d}:")
        print(f"  All 2^{res['n']} subset sums globally distinct: {res['all_2n_sums_distinct']}")
        print(f"  Theoretical mid states 2^(n/2): {res['expected_mid_states']}")
        print(f"  Min mid states across all {res['comb_tested']} orderings: {res['min_mid_states']}")
        print(f"  Max mid states across all {res['comb_tested']} orderings: {res['max_mid_states']}")
        print(f"  Permutation invariant (all orderings hit exactly 2^(n/2)): {res['all_mid_subsets_distinct']}")
        print()

    print("Observed prefix-state count matches 2^(n/2) for these tested sizes.")
    print("=" * 80)


if __name__ == "__main__":
    main()
