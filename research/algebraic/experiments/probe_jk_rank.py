#!/usr/bin/env python3
"""Exact cut-rank probe for the permutation-matrix family J_k.

The rank of the cut matrix equals the number of distinct live prefix sums.
For J_k the target has all base-B digits equal to one and prefix digits are
nonnegative counts, so every live prefix has row and column digits in
{0,1}. The probe enumerates those digit vectors and checks two 0/1 bipartite
matchings per vector. This is exact and avoids enumerating prefix subsets,
which is what allowed the Stage 5 probe to stop at k = 6.

Run from the repository root:

    PYTHONPATH=research/algebraic/experiments \
        python3 research/algebraic/experiments/probe_jk_rank.py

The script prints a table for k = 3..11 at the balanced cut and at the
ceil(k^2/3) cut used by the Stage 5 barrier proof.
"""

from __future__ import annotations

import argparse
import sys
from math import comb

from jk_filter import (build, exact_rank, order_cells, rowmajor_rank)


def catalan(n):
    """Return the n-th Catalan number."""
    return comb(2 * n, n) // (n + 1)


def upper_bound(k):
    """Return C(2k, k), the number of 0/1 row/column digit vector pairs."""
    return comb(2 * k, k)


def collect(kmax):
    """Collect exact ranks for several orders and both cuts."""
    rows = []
    for k in range(3, kmax + 1):
        cuts = {
            "balanced": (k * k) // 2,
            "third": -(-(k * k) // 3),
        }
        for cut_name, cut in cuts.items():
            orders = {
                "rowmajor": order_cells(k, "rowmajor"),
                "colmajor": order_cells(k, "colmajor"),
                "diagonal": order_cells(k, "diagonal"),
                "random0": order_cells(k, "random", seed=k),
                "random1": order_cells(k, "random", seed=k + 1000),
            }
            for order_name, cells in orders.items():
                rank = exact_rank(k, cut=cut, order_list=cells)
                rows.append({
                    "k": k,
                    "cut": cut_name,
                    "cut_size": cut,
                    "order": order_name,
                    "rank": rank,
                    "length": build(k).length(),
                })
    return rows


def print_table(rows):
    """Print a plain-text table and growth comparisons."""
    header = f"{'k':>3} {'cut':>9} {'size':>5} {'order':>9} {'rank':>10}"
    print(header)
    print("-" * len(header))
    for row in rows:
        print(f"{row['k']:>3} {row['cut']:>9} {row['cut_size']:>5} "
              f"{row['order']:>9} {row['rank']:>10}")
    print()
    print("growth checks")
    for k in sorted({row["k"] for row in rows}):
        balanced = [row for row in rows
                    if row["k"] == k and row["cut"] == "balanced"]
        by_order = {row["order"]: row["rank"] for row in balanced}
        print(f"k={k:2d} L={balanced[0]['length']:6d} "
              f"C(2k,k)={upper_bound(k):9d} "
              f"C(k,k//2)={comb(k, k // 2):6d} "
              f"Catalan={catalan(k):6d} "
              f"rowmajor={by_order['rowmajor']:6d} "
              f"diagonal={by_order['diagonal']:6d} "
              f"random={by_order['random0']:6d}")


def check_identities(rows):
    """Check the row-major closed form and the Catalan diagonal pattern."""
    failures = []
    for row in rows:
        if row["order"] == "rowmajor":
            expected = rowmajor_rank(row["k"], row["cut_size"])
            if row["rank"] != expected:
                failures.append(
                    f"rowmajor k={row['k']} cut={row['cut']} "
                    f"rank={row['rank']} formula={expected}"
                )
    for k in (3, 4, 5, 6, 7, 8, 9, 10, 11):
        diag = [row for row in rows if row["k"] == k
                and row["order"] == "diagonal"
                and row["cut"] == "balanced"]
        if diag and diag[0]["rank"] != catalan(k):
            failures.append(f"diagonal k={k} rank={diag[0]['rank']} "
                            f"catalan={catalan(k)}")
    return failures


def check_bounds(rows):
    """Check 2^(k/12) <= rank <= C(2k,k) for every measured cell."""
    failures = []
    for row in rows:
        lower = 1 << (row["k"] // 12)
        upper = upper_bound(row["k"])
        if row["rank"] < lower:
            failures.append(f"lower bound k={row['k']} "
                            f"rank={row['rank']} < {lower}")
        if row["rank"] > upper:
            failures.append(f"upper bound k={row['k']} "
                            f"rank={row['rank']} > {upper}")
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kmax", type=int, default=11)
    parser.add_argument("--check", action="store_true",
                        help="run identity and bound checks")
    args = parser.parse_args(argv)
    rows = collect(args.kmax)
    print_table(rows)
    if args.check:
        failures = check_identities(rows) + check_bounds(rows)
        if failures:
            print("FAILURES")
            for failure in failures:
                print(" ", failure)
            return 1
        print("identity and bound checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
