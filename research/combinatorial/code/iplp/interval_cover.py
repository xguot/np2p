"""Span representation of covering binary programs.

A covering binary program

    min c^T x  subject to  A x >= 1,  x in {0,1}^n          (CIP)

is a hypergraph covering problem: every row of A is a set of
variables that must be met by the chosen set. When the rows admit a
cyclic order in which every row is contained in w + 1 cyclically
consecutive positions, the window DP (tvd_reduction.bandwidth_tvd)
solves the program exactly in O(2^(2w) m n). Rows need not be
consecutive intervals: any subset of a span-w window qualifies, and
rows meeting only the two boundary windows are validated at the end.

If the underlying graph of the instance has bandwidth b in some
order, every row has linear span at most 2b, so the window DP applies
with w = 2b.

The guessed-deletion form carries over identically: when deleting a
set X leaves every row within the window condition, guessed_chord_tvd
solves the program in O(2^|X| 2^(2w) m n).

This module is analysis tooling only; it is never imported by the
evaluator, verifier, or reference solver.
"""

import random

from .tvd_reduction import bandwidth_tvd, guessed_chord_tvd, within_span


def random_span_instance(n, w, m, seed):
    """Return rows and weights of a random covering instance whose
    rows are arbitrary subsets of random cyclic windows of w + 1
    consecutive positions in the natural order. The rows therefore
    satisfy the window condition with width w, and they are usually
    not consecutive intervals."""
    rng = random.Random(seed)
    rows = set()
    for _ in range(m):
        start = rng.randrange(n)
        window = sorted({(start + j) % n for j in range(w + 1)})
        if len(window) == n and n > w:
            size = rng.randint(1, n - 1)
        else:
            size = rng.randint(1, len(window))
        rows.add(tuple(sorted(rng.sample(window, size))))
    weights = [rng.randint(1, 7) for _ in range(n)]
    return sorted(rows), weights


def exact_cover_value(n, rows, weights):
    """Return the exact optimum by brute force, the reference."""
    best = None
    for mask in range(1 << n):
        chosen = {i for i in range(n) if (mask >> i) & 1}
        if all(chosen & set(row) for row in rows):
            cost = sum(weights[i] for i in chosen)
            if best is None or cost < best:
                best = cost
    return best


def check_window_dp_general(trials=300, seed=0):
    """Verify the window DP on random span instances against brute
    force. Rows are arbitrary subsets of windows, so most of them are
    not intervals; n may be smaller than the window."""
    rng = random.Random(seed)
    stats = {"trials": 0, "failures": 0, "declined": 0}
    for t in range(trials):
        n = rng.randint(1, 11)
        w = rng.randint(1, 6)
        rows, weights = random_span_instance(
            n, w, rng.randint(1, 2 * n + 1), seed + t)
        got = bandwidth_tvd(n, rows, weights, list(range(n)), w)
        if got is None:
            stats["declined"] += 1
            continue
        stats["trials"] += 1
        if got != exact_cover_value(n, rows, weights):
            stats["failures"] += 1
    return stats


def check_guessed_window_general(trials=200, seed=0):
    """Verify the guessed-deletion form on random instances whose
    rows become span windows after deleting a random set X."""
    rng = random.Random(seed)
    stats = {"trials": 0, "failures": 0}
    for t in range(trials):
        n = rng.randint(5, 12)
        w = rng.randint(2, 5)
        perm = list(range(n))
        rng.shuffle(perm)
        x_vertices = perm[:rng.randint(1, 3)]
        rest = sorted(perm[len(x_vertices):])
        rows = set()
        for _ in range(rng.randint(1, 2 * len(rest) + 1)):
            start = rng.randrange(len(rest))
            size = rng.randint(1, min(w + 1, len(rest)))
            row = {rest[(start + j) % len(rest)]
                   for j in range(size)}
            if rng.random() < 0.5:
                row.add(x_vertices[rng.randrange(len(x_vertices))])
            rows.add(tuple(sorted(row)))
        rows = sorted(rows)
        weights = [rng.randint(1, 7) for _ in range(n)]
        got = guessed_chord_tvd(n, rows, weights, x_vertices, rest, w)
        if got is None:
            continue
        stats["trials"] += 1
        if got != exact_cover_value(n, rows, weights):
            stats["failures"] += 1
    return stats
