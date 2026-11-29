import sys

def main():
    with open('carry_dag_demo.py', 'r') as f:
        content = f.read()

    new_code = """
def check_equivalence_divergence(a, t, eq_func):
    \"\"\"Run backward reachability to find if states with the same equivalence class diverge in future feasibility.\"\"\"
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
"""

    # insert before demo_new_attacks
    content = content.replace("def demo_new_attacks():", new_code + "\ndef demo_new_attacks():")

    demo_new_attacks_replacement = """def demo_new_attacks():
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

    print("\\n2. Hash Sufficiency Relaxation Divergence")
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

    print("\\n3. Future-Sum Sufficiency Theorem")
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
"""

    content_parts = content.split("def demo_new_attacks():")
    if len(content_parts) == 2:
        new_content = content_parts[0] + demo_new_attacks_replacement + content_parts[1].split('if __name__ == "__main__":')[1]
        with open('carry_dag_demo.py', 'w') as f:
            f.write(new_content + 'if __name__ == "__main__":\n    demo_new_attacks()\n')

main()
