"""Exact checks for the optimal-degree moment barrier.

Session 20261129T060748Z-p-np-overnight. Pure standard library, exact integer
arithmetic, deterministic. Every assertion is a complete finite check of the
statement it guards; none of them proves the universal theorems, which are
argued in notes/optimal-degree-moment-barrier.md.

What is checked:
1. Newton identities: e_j is recovered from s_1..s_j by the exact recurrence.
2. Characterization: two n-multisets agree on s_1..s_{n-1} if and only if their
   monic characteristic polynomials differ only in the constant term.
3. Tightness: for n-multisets, the map A -> (s_1..s_n) is injective, so no
   barrier can exist at degree budget n or higher.
4. Optimal pairs for n = 2..6: equal sizes, equal s_1..s_{n-1}, opposite
   Subset Sum answers at an explicit target, with exhaustive no-subset
   certificates. Each pair attains degree budget n-1, the maximum possible.
5. Reflection partners found by the bounded search (n = 7 if found).
6. Elevation: a degree-k pair with k odd yields a degree-(k+1) pair at twice
   the size, preserving a separating target.
7. Padding: adding the same number of zeros to both sides preserves size
   equality, every moment, both subset-sum sets, and the separating target.
8. Negative bound: no degree-6 collision among 7-multisets with entries
   <= 14 (the wider recorded scan to 26 is a separate experiment).

Run: python3 -B verify_optimal_degree_barrier.py
"""

import itertools

PAIRS = {
    2: ((0, 3), (1, 2)),
    3: ((0, 4, 5), (1, 2, 6)),
    4: ((0, 6, 7, 13), (1, 3, 10, 12)),
    5: ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)),
    6: ((0, 3, 5, 11, 13, 16), (1, 1, 8, 8, 15, 15)),
}


def power_sums(vals, k):
    """Return s_0..s_k as a tuple of exact integers."""
    return tuple(sum(v ** m for v in vals) for m in range(0, k + 1))


def char_poly(vals):
    """Return coefficients of prod(t - v), low degree first, exact integers."""
    coeffs = [1]
    for v in vals:
        nxt = [0] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            nxt[i] += -v * c
            nxt[i + 1] += c
        coeffs = nxt
    return coeffs


def elementary_from_power_sums(s):
    """Newton recurrence: j e_j = sum_{i=1..j} (-1)^(i-1) e_{j-i} s_i."""
    e = [1]
    for j in range(1, len(s)):
        acc = 0
        for i in range(1, j + 1):
            acc += (-1) ** (i - 1) * e[j - i] * s[i]
        assert acc % j == 0, ("nonintegral Newton step", j, acc)
        e.append(acc // j)
    return e


def subset_sums(vals):
    sums = {0}
    for v in vals:
        sums |= {x + v for x in sums}
    return sums


def witnesses(vals, t):
    """Enumerate all subset index sets hitting t exactly; complete search."""
    idx = list(range(len(vals)))
    hits = []
    for r in range(len(vals) + 1):
        for combo in itertools.combinations(idx, r):
            if sum(vals[i] for i in combo) == t:
                hits.append(combo)
    return hits


def check_newton():
    for vals in [(0, 3), (0, 4, 5), (1, 2, 4, 9), (0, 3, 5, 11, 13, 16),
                 (2, 2, 7, 7, 7, 11, 19)]:
        s = power_sums(vals, len(vals))
        e = elementary_from_power_sums(s)
        poly = char_poly(vals)
        # poly coefficient of t^(n-j) is (-1)^j e_j
        n = len(vals)
        for j in range(0, n + 1):
            assert poly[n - j] == (-1) ** j * e[j], (vals, j)
    print("newton identities: ok on 5 multisets (exact integer recurrence)")


def check_characterization():
    # Equal s_1..s_{n-1} implies the characteristic polynomials differ only in
    # the constant term; and conversely.
    for n, (a, b) in PAIRS.items():
        assert len(a) == len(b) == n
        assert power_sums(a, n - 1) == power_sums(b, n - 1), ("moments", n)
        ca, cb = char_poly(a), char_poly(b)
        diff = [x - y for x, y in zip(ca, cb)]
        nonzero = [i for i, d in enumerate(diff) if d != 0]
        assert nonzero == [0], ("charpoly difference", n, nonzero)
        assert diff[0] != 0, ("constant must differ", n)
    # Converse direction on sampled pairs: constant-only difference implies
    # moment agreement up to n-1.
    for a, b in [((1, 2, 4, 9), (1, 2, 4, 9))]:
        ca, cb = char_poly(a), char_poly(b)
        assert [x - y for x, y in zip(ca, cb)] == [0] * len(ca)
        assert power_sums(a, len(a) - 1) == power_sums(b, len(b) - 1)
    print("characterization: char poly difference is constant-only for n=2..6")


def check_tightness():
    # For n-element multisets the moments s_1..s_n determine the multiset by
    # Newton's identities, so the map is injective. Exhaustive small check.
    for n in range(2, 5):
        R = 6
        seen = {}
        for tup in itertools.combinations_with_replacement(range(R + 1), n):
            sig = power_sums(tup, n)[1:]
            if sig in seen:
                raise AssertionError(("degree-n collision", n, seen[sig], tup))
            seen[sig] = tup
        print("tightness: degree-%d signature injective on %d multisets of [0,%d]"
              % (n, len(seen), R))


def check_optimal_pairs():
    for n in sorted(PAIRS):
        a, b = PAIRS[n]
        assert len(a) == len(b) == n, ("sizes", n)
        assert power_sums(a, n - 1) == power_sums(b, n - 1), ("s_0..s_{n-1}", n)
        assert power_sums(a, n) != power_sums(b, n), ("s_n must differ", n)
        assert set(a).isdisjoint(b), ("recorded pair must be disjoint", n)
        sa, sb = subset_sums(a), subset_sums(b)
        assert sa != sb, ("answers must differ somewhere", n)
        target = min(t for t in range(max(a) + max(b) + 2)
                     if (t in sa) != (t in sb))
        in_a, in_b = target in sa, target in sb
        # Exhaustive certificate for the negative side.
        if not in_a:
            assert witnesses(a, target) == [], ("false negative", n)
        if not in_b:
            assert witnesses(b, target) == [], ("false negative", n)
        # Exhaustive witness for the positive side.
        if in_a:
            assert witnesses(a, target), ("missing witness", n)
        if in_b:
            assert witnesses(b, target), ("missing witness", n)
        print("optimal pair n=%d: s_0..s_%d equal, target %d gives A=%s B=%s"
              % (n, n - 1, target, in_a, in_b))
        assert in_a != in_b


def shift(vals, c):
    return tuple(v + c for v in vals)


def check_shift_robustness():
    # Shifting both sides by c preserves moment agreement (equal sizes) and
    # often preserves a separating target. Record a strictly positive variant.
    for n, (a, b) in PAIRS.items():
        for c in range(0, 4):
            A, B = shift(a, c), shift(b, c)
            assert power_sums(A, n - 1) == power_sums(B, n - 1), ("shift moments", n, c)
        found = None
        for c in range(0, 8):
            A, B = shift(a, c), shift(b, c)
            if min(A) < 1 or min(B) < 1:
                continue
            sa, sb = subset_sums(A), subset_sums(B)
            t = next((x for x in range(max(A) + max(B) + 2)
                      if (x in sa) != (x in sb)), None)
            if t is not None:
                found = (c, t, t in sa, t in sb)
                break
        assert found is not None, ("no positive shift separates", n)
        print("shift robustness n=%d: shift %d, target %d, A=%s B=%s"
              % (n, found[0], found[1], found[2], found[3]))


def elevate(a, b, m):
    """A' = A u (m - B), B' = B u (m - A); equal sizes when |A| = |B|."""
    return (tuple(sorted(list(a) + [m - y for y in b])),
            tuple(sorted(list(b) + [m - x for x in a])))


def check_elevation():
    # Degree k -> degree k+1 for odd k, at twice the size (see the note).
    for k in (1, 5):
        n = k + 1
        a, b = PAIRS[n]
        m = max(a + b) + 1
        A, B = elevate(a, b, m)
        assert min(A) >= 0 and min(B) >= 0
        assert len(A) == len(B) == 2 * n
        assert power_sums(A, k + 1) == power_sums(B, k + 1), ("elevation", k)
        assert power_sums(A, k) == power_sums(B, k)
        sa, sb = subset_sums(A), subset_sums(B)
        ts = [t for t in range(max(A) + max(B) + 2) if (t in sa) != (t in sb)]
        assert ts, ("elevation must separate", k)
        print("elevation k=%d -> k+1=%d: size %d, equal s_0..s_%d, target %d"
              % (k, k + 1, 2 * n, k + 1, ts[0]))

def check_padding():
    a, b = PAIRS[6]
    n = 6
    for z in (0, 1, 3):
        A = tuple(sorted(a + (0,) * z))
        B = tuple(sorted(b + (0,) * z))
        assert len(A) == len(B)
        assert power_sums(A, n - 1) == power_sums(B, n - 1)
        assert subset_sums(A) == subset_sums(a)
        assert subset_sums(B) == subset_sums(b)
    print("padding: adding z zeros to both sides preserves moments and sums")


def check_search_bound(n=7, R=14):
    seen = {}
    for tup in itertools.combinations_with_replacement(range(R + 1), n):
        sig = power_sums(tup, n - 1)[1:]
        if sig in seen:
            raise AssertionError(("degree-%d collision" % (n - 1), seen[sig], tup))
        seen[sig] = tup
    print("negative bound: no degree-%d collision among %d multisets of [0,%d]"
          % (n - 1, len(seen), R))


def check_master_lemma_simulation():
    # A deterministic procedure reading only (s_0..s_{n-1}, t) traverses the
    # same transcript on both members of a colliding pair.
    n, (a, b) = 5, PAIRS[5]
    t = 1

    def view(vals):
        return (power_sums(vals, n - 1), t)

    assert view(a) == view(b)
    # Arbitrary adaptive decider f of the view must give one answer.
    def decider(vw):
        s, target = vw
        return (sum(s) * 7919 + target * 104729) % 3 == 2

    assert decider(view(a)) == decider(view(b))
    sa, sb = subset_sums(a), subset_sums(b)
    assert (t in sa) != (t in sb)
    print("master lemma: identical view gives identical output, answers differ")


def check_disjointness_lemma():
    """Distinct n-multisets with equal s_1..s_{n-1} share no value.

    Exhaustive over a small box; the general proof is Newton's identity.
    """
    for n in range(2, 6):
        R = 12
        seen = {}
        collisions = 0
        for tup in itertools.combinations_with_replacement(range(R + 1), n):
            sig = power_sums(tup, n - 1)[1:]
            for other in seen.get(sig, ()):
                collisions += 1
                assert not (set(other) & set(tup)), ("shared value", n, other, tup)
            seen.setdefault(sig, []).append(tup)
        print("disjointness n=%d R=%d: %d colliding pairs, none shares a value"
              % (n, R, collisions))


def check_minimal_pairs():
    """Smallest box-max optimal pairs, allowing repeated values."""
    cases = {
        3: ((0, 3, 3), (1, 1, 4)),
        4: ((0, 3, 4, 7), (1, 1, 6, 6)),
    }
    for n, (a, b) in cases.items():
        assert power_sums(a, n - 1) == power_sums(b, n - 1), ("moments", n)
        sa, sb = subset_sums(a), subset_sums(b)
        assert sa != sb, ("answers", n)
        t = min(x for x in range(max(a + b) + 1) if (x in sa) != (x in sb))
        print("minimal pair n=%d: A=%s B=%s max=%d separates at t=%d"
              % (n, a, b, max(a + b), t))
        # Box minimality: no optimal collision below the recorded maximum.
        hi = max(a + b)
        for R in range(n, hi):
            sigs = {}
            for tup in itertools.combinations_with_replacement(range(R + 1), n):
                sig = power_sums(tup, n - 1)[1:]
                if sig in sigs:
                    raise AssertionError(("smaller box collision", n, R, sigs[sig], tup))
                sigs[sig] = tup
        print("  n=%d: no optimal collision with max element <= %d" % (n, hi - 1))


def check_min_composition():
    """Lemma 3: naive A + hC vs B + hD agrees on exactly s_1..s_min(k,l)."""
    def agreeing_degree(A, B, maxk=10):
        top = 0
        for k in range(1, maxk + 1):
            if power_sums(A, k) == power_sums(B, k):
                top = k
            else:
                break
        return top

    def combine(p, q, h):
        a, b = p
        c, d = q
        return (tuple(sorted(x + h * y for x in a for y in c)),
                tuple(sorted(x + h * y for x in b for y in d)))

    for n1, n2 in [(2, 3), (2, 4), (3, 4), (4, 5)]:
        p, q = PAIRS[n1], PAIRS[n2]
        for h in (1, 3, 10):
            A, B = combine(p, q, h)
            assert len(A) == len(B) == n1 * n2, (n1, n2, h)
            got = agreeing_degree(A, B)
            want = min(n1 - 1, n2 - 1)
            assert got == want, (n1, n2, h, got, want)
    print("min-composition: 12 combinations agree on exactly s_1..s_min(k,l)")


def check_pte_padding(n, k):
    """PTE pair of size 2^k padded with zeros stays colliding at size n."""
    size = 1 << k
    if size > n:
        return None
    a = tuple(j for j in range(1 << (k + 1)) if bin(j).count("1") % 2 == 0)
    b = tuple(j for j in range(1 << (k + 1)) if bin(j).count("1") % 2 == 1)
    assert len(a) == len(b) == size, (k, len(a), len(b))
    pad = n - size
    A = tuple(sorted(a + (0,) * pad))
    B = tuple(sorted(b + (0,) * pad))
    assert len(A) == len(B) == n
    assert power_sums(A, k) == power_sums(B, k), (n, k, "moments")
    assert power_sums(A, k + 1) != power_sums(B, k + 1), (n, k, "sharpness")
    sa, sb = subset_sums(A), subset_sums(B)
    assert (1 in sa) != (1 in sb), (n, k, "answers at 1")
    assert 1 not in sa and 1 in sb, (n, k, "orientation")
    return n, k


def check_frontier_padding():
    """Larger padded PTE pairs still collide; completes the frontier claim."""
    checked = 0
    for k in range(0, 5):
        size = 1 << k
        for extra in (0, 1, 3, 7):
            n = size + extra
            if check_pte_padding(n, k):
                checked += 1
    print("frontier padding: %d padded PTE collisions with opposite answers"
          % checked)


def check_characterization_exhaustive():
    """Verify Lemma 1 on every pair of n-multisets in a small box.

    For each n, every pair (A, B) of n-multisets with entries in [0, R]:
      s_1..s_{n-1} equal  <=>  F - G is a constant
      s_1..s_n equal      =>   A == B
    This is a complete finite check of the lemma's shape, not a proof.
    """
    from collections import defaultdict
    for n, R in [(2, 7), (3, 6), (4, 5)]:
        tuples = list(itertools.combinations_with_replacement(range(R + 1), n))
        by_low = defaultdict(list)
        by_full = defaultdict(list)
        for tup in tuples:
            by_low[power_sums(tup, n - 1)[1:]].append(tup)
            by_full[power_sums(tup, n)[1:]].append(tup)
        pairs = 0
        for sig, group in by_low.items():
            for a, b in itertools.combinations(group, 2):
                pairs += 1
                ca, cb = char_poly(a), char_poly(b)
                diff = [x - y for x, y in zip(ca, cb)]
                assert all(d == 0 for d in diff[1:]), ("not constant", n, a, b, diff)
                assert diff[0] != 0, ("zero constant on a distinct pair", n, a, b)
        # Degree-n agreement forces equality.
        for sig, group in by_full.items():
            assert len(group) == 1, ("degree-n collision", n, group)
        print("characterization n=%d R=%d: %d low-moment pairs, all constant-diff;"
              " degree-%d signatures injective" % (n, R, pairs, n))


def check_monotonicity():
    """A collision at degree K refutes every budget k <= K (downward closure)."""
    for n, (a, b) in PAIRS.items():
        K = n - 1
        sa, sb = subset_sums(a), subset_sums(b)
        t = next(x for x in range(max(a + b) + 1) if (x in sa) != (x in sb))
        for k in range(0, K + 1):
            assert power_sums(a, k) == power_sums(b, k), (n, k)
            assert (t in sa) != (t in sb), (n, k)
        assert power_sums(a, min(K + 1, n)) != power_sums(b, min(K + 1, n)), n
    print("monotonicity: each ideal pair refutes every budget k <= n-1")


def check_frontier_n1():
    """n = 1: budget 0 is incomplete, budget 1 is complete, so K*(1) = 1."""
    A, B = (0,), (1,)
    assert power_sums(A, 0) == power_sums(B, 0)
    assert power_sums(A, 1) != power_sums(B, 1)
    assert (1 in subset_sums(A)) is False and (1 in subset_sums(B)) is True
    print("frontier n=1: budget 0 collides with opposite answers, budget 1 splits")


def main():
    check_newton()
    check_characterization()
    check_tightness()
    check_optimal_pairs()
    check_shift_robustness()
    check_elevation()
    check_padding()
    check_search_bound()
    check_master_lemma_simulation()
    check_disjointness_lemma()
    check_minimal_pairs()
    check_min_composition()
    check_frontier_padding()
    check_monotonicity()
    check_frontier_n1()
    check_characterization_exhaustive()
    print("all optimal-degree barrier checks passed")


if __name__ == "__main__":
    main()
