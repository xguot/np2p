#!/usr/bin/env python3
"""Exact checks for the overlap recursion without divisibility."""

import sys
from itertools import combinations_with_replacement

sys.path.insert(0, "research/combinatorial/code")

from iplp.compose import build_levels
from iplp.overlap import (BudgetExceeded, block_data, branching_bound,
                          certificate_bound, certificate_depth,
                          certificate_size, constant_branching, decide,
                          delta_condition, greedy_split, is_value_separated,
                          suffix_coverage, verify, witness)


def brute(values):
    """Return the set of subset sums."""
    sums = {0}
    for v in values:
        if v > 0:
            sums |= {s + v for s in sums}
    return sums


def main():
    families = decisions = certificates = 0
    largest = 0
    for n in range(1, 8):
        for values in combinations_with_replacement(range(0, 14), n):
            positive = [v for v in values if v > 0]
            if not positive:
                continue
            parts = greedy_split(positive, 2)
            if not is_value_separated(parts):
                raise AssertionError(f"split not separated {values}")
            blocks = block_data(parts)
            flat = [u for p in parts for u in p]
            if sorted(flat) != sorted(positive):
                raise AssertionError(f"split lost values {values}")
            families += 1
            sums = brute(values)
            bound = max(1, certificate_bound(blocks))
            for target in range(0, max(sums) + 2):
                decisions += 1
                feasible, proof, _ = decide(blocks, target)
                if feasible != (target in sums):
                    raise AssertionError(f"decision {values} {target}")
                if feasible:
                    continue
                verify(blocks, target, proof)
                certificates += 1
                size = certificate_size(proof)
                largest = max(largest, size)
                if size > bound:
                    raise AssertionError(f"certificate bound {values} {target}")
                if certificate_depth(proof) > len(blocks):
                    raise AssertionError(f"certificate depth {values} {target}")
            for target in sorted(sums):
                pick = witness(blocks, target)
                if pick is None:
                    raise AssertionError(f"witness missing {values} {target}")
                if sum(u * p for u, p in zip(flat, pick)) != target:
                    raise AssertionError(f"witness wrong {values} {target}")

    no_chain = 0
    for values in ([2, 3, 5, 7, 11], [2, 3, 5, 7, 13], [3, 5, 7, 11, 13]):
        if build_levels(list(values), 1, 1) is not None:
            raise AssertionError(f"unexpected divisibility chain {values}")
        blocks = block_data(greedy_split(list(values), 2))
        sums = brute(values)
        for target in range(0, max(sums) + 1):
            if decide(blocks, target)[0] != (target in sums):
                raise AssertionError(f"no-chain decision {values} {target}")
        no_chain += 1

    gap_families = []
    for values in ([3, 5, 1000, 1000000], [3, 5, 11, 23, 47],
                   [4, 7, 13, 1009, 1048573]):
        blocks = block_data(greedy_split(list(values), 2))
        if not constant_branching(blocks):
            raise AssertionError(f"gap condition should hold {values}")
        sums = brute(values)
        worst = 0
        for target in range(0, max(sums) + 1):
            feasible, proof, _ = decide(blocks, target)
            if feasible:
                continue
            worst = max(worst, certificate_size(proof))
        if worst > len(blocks):
            raise AssertionError(f"gap family certificate too large {values}")
        gap_families.append((list(values), len(blocks), worst))

    print({"families": families, "decisions": decisions,
           "certificates": certificates, "largest_certificate": largest,
           "no_chain_families": no_chain, "gap_families": gap_families})
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
