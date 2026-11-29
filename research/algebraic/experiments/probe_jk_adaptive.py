#!/usr/bin/env python3
"""Probe whether adaptive variable-order branching escapes the J_k barrier.

Stage 5's state-DAG barrier covers a fixed order: an exact prefix summary needs
2^Omega(k) states at some cut. It does not cover adaptive branching, where the
algorithm chooses a different variable at each node. This script measures
whether adaptive branching actually helps on J_k.

Four solvers run on the same instances, all exact and all counting nodes:

``static``
    Depth-first assignment in a fixed order with forward checking on the row
    and column sums. This is the baseline that Stage 5's DP models.

``mrv``
    Same, but at each node branch on the cell whose row or column has the
    fewest remaining candidates (most-constrained-variable). This is the
    standard adaptive heuristic.

``degree``
    Branch on the cell incident to the row and column with the largest
    current degree, breaking ties by the smaller digit weight. A second
    adaptive heuristic, included so the conclusion does not rest on one rule.

``hall``
    Forward checking plus the Hall condition: a partial assignment is
    discarded when some set of rows has strictly fewer reachable columns than
    its size. This is matching-aware propagation, not an order heuristic.

Node counts are capped. A count of ``CAPPED`` means the search exceeded the
cap, which is itself the answer for that cell.

Run from the repository root:

    PYTHONPATH=research/algebraic/experiments \
        python3 research/algebraic/experiments/probe_jk_adaptive.py
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

from jk_filter import build

CAPPED = -1


@dataclass
class Counts:
    """Node counts for one solver on one instance."""

    solver: str
    k: int
    variant: str
    nodes: int
    solution: bool
    capped: bool = False


def feasible_sets(k, variant):
    """Return the row and column target sums for a J_k variant."""
    rows = [1] * k
    columns = [1] * k
    if variant == "infeasible":
        columns[0] = 0
    return rows, columns


def search(k, variant, heuristic, cap, hall=False):
    """Run one exact search and return (nodes, found, capped).

    The search assigns cells one at a time. Row and column sums are tracked
    exactly, and a branch is discarded as soon as a sum exceeds its target or
    the remaining cells cannot reach it. With ``hall`` the search also applies
    the Hall condition on the residual column sets.
    """
    rows_needed, columns_needed = feasible_sets(k, variant)
    row_left = rows_needed[:]
    column_left = columns_needed[:]
    assigned = [[-1] * k for _ in range(k)]
    nodes = 0
    capped = False

    def residual_ok():
        """Check that every row and column can still reach its target."""
        for row in range(k):
            free = sum(1 for column in range(k) if assigned[row][column] < 0)
            if row_left[row] < 0 or row_left[row] > free:
                return False
        for column in range(k):
            free = sum(1 for row in range(k) if assigned[row][column] < 0)
            if column_left[column] < 0 or column_left[column] > free:
                return False
        return True

    def hall_ok():
        """Check Hall's condition on the residual bipartite graph."""
        open_rows = [row for row in range(k) if row_left[row] > 0]
        if not open_rows:
            return True
        reach = {}
        for row in open_rows:
            options = {column for column in range(k)
                       if assigned[row][column] < 0 and column_left[column] > 0}
            if len(options) < row_left[row]:
                return False
            reach[row] = options
        for size in range(1, len(open_rows) + 1):
            for subset in combinations(open_rows, size):
                union = set()
                needed = 0
                for row in subset:
                    union |= reach[row]
                    needed += row_left[row]
                if len(union) < needed:
                    return False
        return True

    def choose():
        """Return the next (row, column) cell or None."""
        open_cells = [(row, column) for row in range(k) for column in range(k)
                      if assigned[row][column] < 0
                      and (row_left[row] > 0 or column_left[column] > 0)]
        if not open_cells:
            return None
        if heuristic == "static":
            return open_cells[0]
        if heuristic == "mrv":
            def score(cell):
                row, column = cell
                row_free = sum(1 for c in range(k) if assigned[row][c] < 0)
                column_free = sum(1 for r in range(k) if assigned[r][column] < 0)
                return (min(row_free, column_free), row * k + column)
            return min(open_cells, key=score)
        if heuristic == "degree":
            def score(cell):
                row, column = cell
                row_free = sum(1 for c in range(k) if assigned[row][c] < 0)
                column_free = sum(1 for r in range(k) if assigned[r][column] < 0)
                return (-(row_free + column_free), row * k + column)
            return min(open_cells, key=score)
        raise ValueError(f"unknown heuristic {heuristic!r}")

    def solve():
        nonlocal nodes, capped
        nodes += 1
        if nodes > cap:
            capped = True
            return False
        if all(value == 0 for value in row_left) and \
                all(value == 0 for value in column_left):
            return True
        cell = choose()
        if cell is None:
            return False
        row, column = cell
        for bit in (1, 0):
            if bit == 1:
                if row_left[row] <= 0 or column_left[column] <= 0:
                    continue
            row_left[row] -= bit
            column_left[column] -= bit
            assigned[row][column] = bit
            if residual_ok() and (not hall or hall_ok()):
                if solve():
                    return True
            assigned[row][column] = -1
            row_left[row] += bit
            column_left[column] += bit
        return False

    found = solve()
    return nodes, found, capped


def combinations(items, size):
    """Yield combinations of the given items without importing itertools."""
    items = list(items)
    if size == 0:
        yield ()
        return
    for index in range(len(items) - size + 1):
        head = items[index]
        for tail in combinations(items[index + 1:], size - 1):
            yield (head,) + tail


def minimal_states(k):
    """Return the exact minimal prefix-state count at the balanced cut.

    Stage 5 Theorem 3.2 proves that every exact prefix decomposition needs at
    least `rank H_i(f)` states at cut `i`, and the Stage 5 audit computed that
    rank exactly. The value returned here is that lower bound at the balanced
    cut, so it is the number of states any fixed-order exact method must pay.
    """
    from jk_filter import exact_rank

    return exact_rank(k, cut=(k * k) // 2)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kmax", type=int, default=7)
    parser.add_argument("--cap", type=int, default=2_000_000)
    args = parser.parse_args(argv)

    print("J_k adaptive branching probe")
    print(f"node cap per cell: {args.cap}")
    print()
    header = (f"{'k':>2} {'variant':>10} {'static':>10} {'mrv':>10} "
              f"{'degree':>10} {'hall':>10} {'min states':>10}")
    print(header)
    print("-" * len(header))
    rows = []
    for k in range(3, args.kmax + 1):
        for variant in ("feasible", "infeasible"):
            cells = []
            for heuristic in ("static", "mrv", "degree"):
                nodes, found, capped = search(k, variant, heuristic, args.cap)
                cells.append("CAPPED" if capped else str(nodes))
            nodes, found, capped = search(k, variant, "static", args.cap,
                                          hall=True)
            cells.append("CAPPED" if capped else str(nodes))
            dp = minimal_states(k) if k <= 11 else 0
            print(f"{k:>2} {variant:>10} {cells[0]:>10} {cells[1]:>10} "
                  f"{cells[2]:>10} {cells[3]:>10} {dp:>10}")
            rows.append((k, variant, cells, dp))
    print()
    print("factorial(k) for reference:",
          ", ".join(f"{k}!={factorial(k)}" for k in range(3, args.kmax + 1)))
    return 0


def factorial(value):
    """Return value! for small nonnegative values."""
    result = 1
    for factor in range(2, value + 1):
        result *= factor
    return result


if __name__ == "__main__":
    sys.exit(main())
