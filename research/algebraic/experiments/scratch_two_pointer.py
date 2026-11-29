"""Why the O(N) two-pointer scan alone does not solve signed subset sum."""

from itertools import combinations


def two_sum_pair(P, N, T):
    """Two-pointer over the element lists: exactly one pick from each side."""
    i, j = 0, len(N) - 1
    while i < len(P) and j >= 0:
        s = P[i] + N[j]
        if s == T:
            return P[i], N[j]
        if s < T:
            i += 1
        else:
            j -= 1
    return None


# The scan only tests one-positive + one-negative combos.
# Here the solution uses TWO positives: 2 + 4 - 4 = 2.
P = [1, 2, 4]
N = [-4]
T = 2
print("pair scan over elements:", two_sum_pair(P, N, T), "(misses 2+4-4=2)")


def greedy_scan(P, N, T):
    """One-way merge: commit to each element as the pointer passes it."""
    i, j, s, picks = 0, 0, 0, []
    while i < len(P) or j < len(N):
        if s < T and i < len(P):
            s += P[i]; picks.append(P[i]); i += 1
        elif s > T and j < len(N):
            s += N[j]; picks.append(N[j]); j += 1
        else:
            break
        if s == T:
            return s, picks
    return s, picks


# The one-way scan commits to 1 forever and ends at sum 1,
# but the true solution is 5 + (-2) = 3.
P = [1, 5]
N = [-2, -3]
T = 3
s, picks = greedy_scan(P, N, T)
print(f"greedy scan: ends at {s} with {picks}, but 5 + (-2) = {T}")


def subset_sums(xs):
    return sorted({sum(c) for r in range(len(xs) + 1) for c in combinations(xs, r)})


# The two-pointer scan DOES work on the subset-sum lists (MITM pairing)...
P = [1, 2, 4]
N = [-4]
T = 2
sp, sn = subset_sums(P), subset_sums(N)
i, j = 0, len(sn) - 1
while i < len(sp) and j >= 0:
    s = sp[i] + sn[j]
    if s == T:
        print("scan over subset-sum lists finds:", sp[i], "+", sn[j], "=", T)
        break
    if s < T:
        i += 1
    else:
        j -= 1

# ...but those lists are exponentially long, not O(N)
print("sum lists for superincreasing positives:", [len(subset_sums([2**i for i in range(k)])) for k in range(1, 8)])
