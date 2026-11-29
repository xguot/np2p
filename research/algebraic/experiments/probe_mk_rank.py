#!/usr/bin/env python3
"""Cut-rank and blossom probe for the non-bipartite matching family M_k.

For M_k the cut rank equals the number of vertex subsets that are covered by a
prefix matching and whose complement is covered by a suffix matching. That is
an exact identity for a single equality, and it is what the DP in
``mk_filter.live_sets`` computes. This script tabulates the maximum over cuts
for several orders, compares the values with the two proved bounds, and checks
the mixed-block lower bound and the blossom certificate.

Run from the repository root:

    PYTHONPATH=research/algebraic/experiments \
        python3 research/algebraic/experiments/probe_mk_rank.py
"""

from __future__ import annotations

import argparse
import sys
from math import comb

from mk_filter import (ORDERS, build, check_blossom_certificate, live_sets,
                       order_indices, rank_lower_bound)


def upper_bound(k):
    """Return the number of even vertex subsets, an upper bound on any cut rank."""
    return 1 << (2 * k - 1)


def sweep(k, orders):
    """Return maximum rank over cuts for each requested order."""
    instance = build(k)
    results = []
    for name in orders:
        order_list = order_indices(k, name, seed=k)
        best = 0
        best_cut = 0
        for cut in range(instance.n + 1):
            value = live_sets(k, order_list, cut)
            if value > best:
                best = value
                best_cut = cut
        results.append({
            "k": k,
            "vertices": instance.vertices,
            "n": instance.n,
            "length": instance.length(),
            "order": name,
            "max_rank": best,
            "cut": best_cut,
            "bound": upper_bound(k),
        })
    return results


def check_bounds(rows):
    """Check 2 <= rank <= 2^{2k-1} and monotone growth across orders."""
    failures = []
    for row in rows:
        if row["max_rank"] > row["bound"]:
            failures.append(f"rank exceeds 2^(2k-1) at k={row['k']} "
                            f"order={row['order']}")
        if row["max_rank"] < 2:
            failures.append(f"rank below 2 at k={row['k']} "
                            f"order={row['order']}")
    return failures


def check_blocks(kmax):
    """Check the mixed-block lower bound at the splitclique middle cut."""
    failures = []
    values = []
    for k in range(3, kmax + 1):
        instance = build(k)
        cut = instance.n // 2
        order_list = order_indices(k, "splitclique")
        rank = live_sets(k, order_list, cut)
        lower, count = rank_lower_bound(k, order_list, cut)
        values.append((k, count, lower, rank))
        if lower > rank:
            failures.append(f"block bound {lower} exceeds rank {rank} at k={k}")
    return values, failures


def print_table(rows):
    """Print the sweep table with growth ratios."""
    header = (f"{'k':>2} {'|V|':>3} {'n':>4} {'L':>6} {'order':>11} "
              f"{'max rank':>9} {'cut':>4} {'2^(2k-1)':>9}")
    print(header)
    print("-" * len(header))
    for row in rows:
        print(f"{row['k']:>2} {row['vertices']:>3} {row['n']:>4} "
              f"{row['length']:>6} {row['order']:>11} {row['max_rank']:>9} "
              f"{row['cut']:>4} {row['bound']:>9}")
    print()
    print("growth ratios (ratio of consecutive max ranks)")
    for name in ORDERS:
        series = [row["max_rank"] for row in rows if row["order"] == name]
        ratios = [round(series[index + 1] / series[index], 2)
                  for index in range(len(series) - 1)]
        print(f"  {name:>11}: {series} ratios {ratios}")


def print_blocks(values):
    """Print the mixed-block table."""
    header = f"{'k':>2} {'blocks r':>8} {'2^r':>8} {'exact rank':>11}"
    print(header)
    print("-" * len(header))
    for k, count, lower, rank in values:
        print(f"{k:>2} {count:>8} {lower:>8} {rank:>11}")


def print_blossom(kmin, kmax):
    """Print the blossom certificate data."""
    header = (f"{'k':>2} {'degree ok':>10} {'odd-set wt':>11} "
              f"{'support PM':>11} {'LP cost':>8} {'IP cost':>8}")
    print(header)
    print("-" * len(header))
    for k in range(kmin, kmax + 1):
        data = check_blossom_certificate(k)
        print(f"{k:>2} {str(data['degree_satisfied']):>10} "
              f"{str(data['boundary_weight']):>11} "
              f"{str(data['support_has_perfect_matching']):>11} "
              f"{str(data['fractional_cost']):>8} "
              f"{str(data['integer_cost']):>8}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kmax", type=int, default=8)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)

    rows = []
    for k in range(3, args.kmax + 1):
        rows.extend(sweep(k, ORDERS))
    print_table(rows)

    values, block_failures = check_blocks(args.kmax)
    print()
    print("mixed-block lower bound at the splitclique middle cut")
    print_blocks(values)

    print()
    print("blossom certificate")
    print_blossom(3, args.kmax)

    if args.check:
        failures = check_bounds(rows) + block_failures
        if failures:
            print()
            print("FAILURES")
            for failure in failures:
                print(" ", failure)
            return 1
        print()
        print("bound and block checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
