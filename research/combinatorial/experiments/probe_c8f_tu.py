#!/usr/bin/env python3
"""Exact probe for C8f: does odd-hole-freeness imply total unimodularity?

C8f (research/combinatorial/notes/09-theorems-round-4.md) conjectures that a
triangle hypergraph with no special odd cycle has a totally unimodular
incidence matrix. Verified there through n = 7.

This script tests the stronger hypothesis. Let A be the triangle incidence
matrix of a graph G: rows are the triangles of G, columns are the vertices,
A[f, v] = 1 iff v is a vertex of triangle f. A is *balanced* (Berge) when it
has no square submatrix of odd order >= 3 with exactly two 1s in every row and
column. A special odd cycle yields exactly such a submatrix, so balanced
implies special-odd-cycle-free. Hence a balanced matrix that is not TU refutes
C8f a fortiori.

The TU test is exact: every square submatrix of every size is examined with a
fraction-free integer determinant, and any |det| >= 2 is reported with the
witnessing rows and columns.

Run from the repository root:

    python3 research/combinatorial/experiments/probe_c8f_tu.py --nmax 6
"""

from __future__ import annotations

import argparse
import itertools
import sys
from math import comb


def graph_triangles(n, edge_mask, edges):
    """Return the triangle list of the graph encoded by edge_mask."""
    adjacency = [set() for _ in range(n)]
    for index, (a, b) in enumerate(edges):
        if (edge_mask >> index) & 1:
            adjacency[a].add(b)
            adjacency[b].add(a)
    triangles = []
    for a in range(n):
        for b in range(a + 1, n):
            if b not in adjacency[a]:
                continue
            for c in range(b + 1, n):
                if c in adjacency[a] and c in adjacency[b]:
                    triangles.append((a, b, c))
    return triangles


def incidence(triangles, n):
    """Return the triangle incidence matrix as a tuple of row tuples."""
    if not triangles:
        return ()
    return tuple(tuple(1 if v in triangle else 0 for v in range(n))
                 for triangle in triangles)


def determinant(matrix):
    """Return the exact integer determinant by fraction-free elimination."""
    size = len(matrix)
    if size == 0:
        return 1
    work = [list(row) for row in matrix]
    sign = 1
    previous = 1
    for column in range(size):
        pivot = None
        for row in range(column, size):
            if work[row][column] != 0:
                pivot = row
                break
        if pivot is None:
            return 0
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            sign = -sign
        pivot_value = work[column][column]
        for row in range(column + 1, size):
            for inner in range(column + 1, size):
                work[row][inner] = (
                    work[row][inner] * pivot_value
                    - work[row][column] * work[column][inner]
                ) // previous
            work[row][column] = 0
        previous = pivot_value
    return sign * work[size - 1][size - 1]


def has_odd_hole(matrix, max_rows, max_columns):
    """Return an odd-hole witness or None.

    An odd hole is a square submatrix of odd order >= 3 with exactly two 1s in
    every row and every column. Only such submatrices matter, so the scan
    restricts to row and column subsets whose sums can equal two.
    """
    rows = len(matrix)
    columns = len(matrix[0]) if rows else 0
    for size in range(3, min(rows, columns) + 1, 2):
        row_candidates = [index for index in range(rows)
                          if sum(matrix[index]) >= 2]
        column_candidates = [index for index in range(columns)
                             if sum(matrix[r][index] for r in range(rows)) >= 2]
        if len(row_candidates) < size or len(column_candidates) < size:
            continue
        for row_set in itertools.combinations(row_candidates, size):
            for column_set in itertools.combinations(column_candidates, size):
                if all(sum(matrix[r][c] for c in column_set) == 2
                       for r in row_set) and \
                   all(sum(matrix[r][c] for r in row_set) == 2
                       for c in column_set):
                    return row_set, column_set
    return None


def tu_violation(matrix):
    """Return (size, rows, columns, det) for a |det| >= 2 submatrix, or None."""
    rows = len(matrix)
    columns = len(matrix[0]) if rows else 0
    limit = min(rows, columns)
    for size in range(2, limit + 1):
        for row_set in itertools.combinations(range(rows), size):
            for column_set in itertools.combinations(range(columns), size):
                submatrix = [[matrix[r][c] for c in column_set]
                             for r in row_set]
                value = determinant(submatrix)
                if abs(value) >= 2:
                    return size, row_set, column_set, value
    return None


def special_odd_cycle(matrix):
    """Return a special odd cycle witness or None.

    Correct definition: a set of k distinct rows (hyperedge) and k distinct
    columns with k odd, such that every chosen row has exactly two 1s among
    the chosen columns and every chosen column has exactly two 1s among the
    chosen rows. This is Berge's special cycle in matrix form and is exactly
    the odd-hole condition. Witness vertices outside the cycle are not
    required to be distinct, so K_4 does have one: cycle (1,2,3) through
    triangles {0,1,2}, {0,2,3}, {0,1,3}, all with witness 0.
    """
    rows = len(matrix)
    columns = len(matrix[0]) if rows else 0
    for size in range(3, min(rows, columns) + 1, 2):
        row_candidates = [index for index in range(rows)
                          if sum(matrix[index]) >= 2]
        column_candidates = [index for index in range(columns)
                             if sum(matrix[r][index] for r in range(rows)) >= 2]
        if len(row_candidates) < size or len(column_candidates) < size:
            continue
        for row_set in itertools.combinations(row_candidates, size):
            for column_set in itertools.combinations(column_candidates, size):
                if all(sum(matrix[r][c] for c in column_set) == 2
                       for r in row_set) and \
                   all(sum(matrix[r][c] for r in row_set) == 2
                       for c in column_set):
                    return row_set, column_set
    return None


def sweep(nmax, verbose=False):
    """Exhaustively test every graph on up to nmax vertices."""
    summary = []
    for n in range(3, nmax + 1):
        edges = [(a, b) for a in range(n) for b in range(a + 1, n)]
        total = 1 << len(edges)
        balanced_count = 0
        refutations = []
        for mask in range(total):
            triangles = graph_triangles(n, mask, edges)
            if not triangles:
                continue
            matrix = incidence(triangles, n)
            if special_odd_cycle(matrix) is not None:
                continue
            balanced_count += 1
            violation = tu_violation(matrix)
            if violation is not None:
                refutations.append((mask, triangles, violation))
                if not verbose:
                    break
        summary.append({
            "n": n,
            "graphs": total,
            "balanced": balanced_count,
            "refutations": len(refutations),
            "first": refutations[0] if refutations else None,
        })
        print(f"n={n} graphs={total} balanced={balanced_count} "
              f"c8f_refutations={len(refutations)}", flush=True)
        if refutations:
            mask, triangles, violation = refutations[0]
            size, row_set, column_set, value = violation
            print(f"  REFUTATION mask={mask}")
            print(f"  triangles={triangles}")
            print(f"  submatrix order={size} rows={row_set} "
                  f"columns={column_set} det={value}")
            for r in row_set:
                print(f"    {[matrix_row for matrix_row in matrix[r]]}")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nmax", type=int, default=6)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    summary = sweep(args.nmax, args.verbose)
    total = sum(entry["refutations"] for entry in summary)
    print()
    if total:
        print(f"RESULT: C8f refuted by {total} graph(s)")
        return 0
    print("RESULT: no refutation found in the scanned range")
    return 0


if __name__ == "__main__":
    sys.exit(main())
