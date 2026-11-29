"""Demonstrate what sorting buys for subset sum after sign split.

Part 1: greedy on a sorted list is simply wrong.
Part 2: sorted-descending order helps DFS pruning on a typical instance.
Part 3: adversarial instance where sorting is a no-op and B&B stays exponential.
"""

import sys

sys.setrecursionlimit(10**6)


def dfs_count(a, T, order):
    """Count nodes of a standard prune-on-exceed branch and bound."""
    a = sorted(a, reverse=True) if order == "desc" else list(a)
    suffix = [0] * (len(a) + 1)
    for i in range(len(a) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + a[i]
    nodes = 0

    def rec(i, s):
        nonlocal nodes
        nodes += 1
        if s == T:
            return True
        if s > T or i == len(a) or s + suffix[i] < T:
            return False
        if rec(i + 1, s + a[i]):
            return True
        return rec(i + 1, s)

    found = rec(0, 0)
    return nodes, found


# Part 1: greedy largest-first fails even though a solution exists
a = [3, 4, 5, 6]
T = 7
s = 0
picked = []
for x in sorted(a, reverse=True):
    if s + x <= T:
        s += x
        picked.append(x)
print("greedy descending:", picked, "sum", s, "but 3+4=7 exists")

# Part 2: unsat random instances (even numbers, odd target),
# given order vs sorted descending across several seeds
import random

for seed in range(5):
    random.seed(seed)
    a = [2 * random.randint(1, 50) for _ in range(26)]
    half = sum(a) // 2
    T = half if half % 2 == 1 else half - 1  # odd -> unsat
    counts = []
    for order in ["given", "desc"]:
        nodes, found = dfs_count(a, T, order)
        counts.append(nodes)
        assert not found
    print(f"seed={seed}: given={counts[0]:7d}  desc={counts[1]:7d}")

# Part 3: all elements equal, odd target -> unsat, and sorted ==
# unsorted identically, yet B&B still visits exponentially many nodes
for n in (19, 21, 23):
    a = [2] * n
    T = n  # odd target, all subset sums even -> unsat
    nodes, found = dfs_count(a, T, "desc")
    print(f"n={n} all-twos, T={T}: nodes={nodes} (found={found})")
