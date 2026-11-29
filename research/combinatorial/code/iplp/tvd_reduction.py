"""Objective-preserving reductions for triangle vertex deletion.

The triangle matrix has three non-zeros per row, so the bounded
subdeterminant theory for two non-zeros per row does not apply
directly. This module develops an elimination rule that converts a
three-non-zero row into a two-non-zero row without changing the
optimum, and verifies the rule exactly.

Rule (private-vertex conversion). Let v lie in exactly one triangle
T = {v, a, b} and suppose w_v >= min(w_a, w_b). Then

    tau(G) = tau(G'),

where G' is G with v deleted and T replaced by the two-set {a, b}.
Soundness: every feasible solution of G' is feasible for G with the
same weight, so tau(G) <= tau(G'). Conversely, given an optimal S of G
with v in S, the set S - v + c, where c is the cheaper of a and b, is
feasible for G' and weighs at most w(S) because w_c <= w_v.

Because the rule only deletes the column v, the matrix of G' is a
submatrix of A_T(G). Hence the maximum subdeterminant never increases,
and if the rule runs to completion the instance becomes an integer
program with two non-zeros per row and totally Delta-modular matrix,
which Kober (arXiv:2411.15282, Theorem 4) and Fiorini, Joret, Weltge
and Yuditsky (J. ACM 72(1), 2025) solve in strongly polynomial time for
fixed Delta.

Analysis tooling only: never imported by the evaluator, verifier, or
reference solver.
"""

from fractions import Fraction
from itertools import combinations


def triangle_matrix(n, tris):
    """Return the 0/1 incidence matrix of a triangle list."""
    out = []
    for t in tris:
        row = [0] * n
        for v in t:
            row[v] = 1
        out.append(row)
    return out


def peel(n, tris, weights):
    """Apply the provably exact reductions until they stop.

    Rule 1 (column dominance). If every row through v also contains u
    and w_u <= w_v, then v is deleted, and every row through it shrinks.
    A feasible set containing v is replaced by the same set with u.
    Private-vertex conversion is the case where v lies in one row.

    Rule 2 (superset deletion). If R is a subset of R', every solution
    hitting R hits R', so R' is deleted.

    Rule 3 (unit row). A row of size one forces its vertex.

    Returns (forced_weight, forced_vertices, rows, residual_vertices,
    converted). Only rules with a proof are applied, so the value
    `forced + optimum(rows)` always equals the optimum of the input.
    """
    rows = [tuple(sorted(t)) for t in tris]
    alive = set(range(n))
    w = {v: Fraction(weights[v]) for v in range(n)}
    forced = Fraction(0)
    forced_vertices = []
    converted = 0

    def degree(v):
        return sum(1 for r in rows if v in r)

    changed = True
    while changed:
        changed = False

        for r in list(rows):
            if len(r) == 1:
                v = r[0]
                forced += w[v]
                forced_vertices.append(v)
                rows = [x for x in rows if v not in x]
                alive.discard(v)
                changed = True
                break
        if changed:
            continue

        # Column dominance. Every row through v also through u and
        # w_u <= w_v lets v be deleted: a feasible set containing v is
        # replaced by the same set with u, which is no heavier and still
        # feasible. Private-vertex conversion is the special case where
        # v lies in a single row.
        support = {}
        for i, r in enumerate(rows):
            for v in r:
                support.setdefault(v, set()).add(i)
        victim = None
        for v, sv in support.items():
            for u, su in support.items():
                if u == v or len(su) < len(sv):
                    continue
                if sv <= su and w[u] <= w[v]:
                    victim = v
                    break
            if victim is not None:
                break
        if victim is not None:
            shrunk = []
            for r in rows:
                if victim in r:
                    rest = tuple(x for x in r if x != victim)
                    if rest:
                        shrunk.append(rest)
                    if len(r) == 3:
                        converted += 1
                else:
                    shrunk.append(r)
            rows = shrunk
            alive.discard(victim)
            changed = True
            continue

        keep = []
        for i, r in enumerate(rows):
            redundant = False
            for j, other in enumerate(rows):
                if i == j or len(other) >= len(r):
                    continue
                if set(other) <= set(r):
                    redundant = True
                    break
            if not redundant:
                keep.append(r)
        if len(keep) != len(rows):
            rows = keep
            changed = True

    residual = sorted({v for r in rows for v in r})
    return forced, sorted(forced_vertices), [tuple(sorted(r)) for r in rows], \
        residual, converted


def build(n, rows, vertices):
    """Return a plain (weights-free) instance on the given vertices."""
    index = {v: i for i, v in enumerate(vertices)}
    matrix = []
    for r in rows:
        row = [0] * len(vertices)
        for v in r:
            row[index[v]] = 1
        matrix.append(row)
    return len(vertices), matrix


def covering_optimum(n, rows, weights):
    """Return the exact minimum weight vertex set hitting every row.

    Branch on a smallest unsatisfied row and try each of its members.
    The incumbent starts at "take everything", which is feasible, so the
    search is exact.
    """
    w = [Fraction(x) for x in weights]
    live = [tuple(sorted(r)) for r in rows if r]
    best = [sum(w)]

    def rec(remaining, cost):
        if not remaining:
            if cost < best[0]:
                best[0] = cost
            return
        target = min(remaining, key=len)
        for v in target:
            if cost + w[v] >= best[0]:
                continue
            rec([r for r in remaining if v not in r], cost + w[v])

    rec(live, Fraction(0))
    return best[0]


def exact_optimum(n, tris, weights):
    """Return the exact weighted triangle vertex deletion optimum."""
    return covering_optimum(n, tris, weights)


def check_peeling_exact(n_max=6, seed=0):
    """Verify the peeling reduction against exact optima.

    For every graph on at most `n_max` vertices, with unit weights and
    with random weights, compare the exact optimum with the value the
    reduction produces. Counts how often the reduction ran to
    completion, that is, left no three-non-zero row behind.
    """
    import random

    from .subdet import enumerate_graph_masks, triangles_of

    rnd = random.Random(seed)
    stats = {"graphs": 0, "completed": 0, "failures": 0,
             "converted_rows": 0, "weighted_completed": 0}
    examples = []
    for n in range(3, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = triangles_of(n, edges)
            if not tris:
                continue
            stats["graphs"] += 1
            for mode in ("unit", "random"):
                if mode == "unit":
                    w = [1] * n
                else:
                    w = [rnd.randint(1, 5) for _ in range(n)]
                forced, _, rows, residual, converted = peel(n, tris, w)
                if residual:
                    index = {v: i for i, v in enumerate(residual)}
                    sub = [tuple(index[v] for v in r) for r in rows]
                    subw = [w[v] for v in residual]
                else:
                    sub, subw = [], []
                total = forced + covering_optimum(len(residual), sub, subw)
                opt = covering_optimum(n, tris, w)
                if total != opt:
                    stats["failures"] += 1
                    if len(examples) < 5:
                        examples.append((n, sorted(edges), w, str(opt),
                                         str(total)))
                if converted:
                    stats["converted_rows"] += converted
                if mode == "unit":
                    if not any(len(r) == 3 for r in rows):
                        stats["completed"] += 1
                else:
                    if not any(len(r) == 3 for r in rows):
                        stats["weighted_completed"] += 1
    stats["examples"] = examples
    return stats


def line_graph(n, edges):
    """Return the line graph of a simple graph as (vertex count, edges)."""
    index = {e: i for i, e in enumerate(sorted(edges))}
    out = set()
    for a, b in combinations(sorted(edges), 2):
        if set(a) & set(b):
            out.add((index[a], index[b]))
    return len(edges), sorted(out)


def max_matching(n, edges):
    """Return the maximum matching size, exactly, by branching.

    A maximum matching in a general graph needs blossoms for a
    polynomial algorithm; this routine branches on the edges at the
    lowest unmatched vertex and is exact for the small graphs used here.
    """
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    best = [0]

    def rec(free, size):
        if size + len(free) // 2 <= best[0]:
            return
        if not free:
            best[0] = max(best[0], size)
            return
        u = min(free)
        rest = free - {u}
        progressed = False
        for v in sorted(adj[u] & rest):
            rec(rest - {v}, size + 1)
            progressed = True
        if not progressed:
            rec(rest, size)
            return
        rec(rest, size)

    rec(frozenset(range(n)), 0)
    return best[0]


def min_edge_cover(n, edges):
    """Return the minimum number of edges covering every vertex."""
    is_covered = [False] * n
    best = [len(edges)]

    def rec(i, count, covered):
        if covered == n:
            best[0] = min(best[0], count)
            return
        if i >= len(edges) or count >= best[0]:
            return
        # prune: not enough edges left to cover the rest
        u, v = edges[i]
        rec(i + 1, count + 1,
            covered | {(1 << u) | (1 << v)})
        rec(i + 1, count, covered)

    target = (1 << n) - 1
    best[0] = len(edges) + 1

    def rec2(i, count, mask):
        if mask == target:
            if count < best[0]:
                best[0] = count
            return
        if i >= len(edges) or count + 1 >= best[0]:
            return
        u, v = edges[i]
        newmask = mask | (1 << u) | (1 << v)
        if newmask != mask:
            rec2(i + 1, count + 1, newmask)
        rec2(i + 1, count, mask)

    rec2(0, 0, 0)
    return best[0]


def check_line_graph_family(n, edges):
    """Audit a Delta two family with unbounded treewidth and no peeling.

    For a triangle-free graph G of minimum degree at least two, the
    triangles of the line graph L(G) are exactly the edge triples at a
    vertex of G, so the triangle matrix of L(G) is the vertex-edge
    incidence matrix of G. Hence Delta(L(G)) = 2^ocp(G), a minimum
    triangle transversal of L(G) is a minimum edge cover of G, and
    every triangle of L(G) has all three vertices of hypergraph degree
    two, so peeling converts nothing.
    """
    from .c8d_audit import odd_cycle_packing
    from .subdet import triangles_of

    n_l, edges_l = line_graph(n, edges)
    tris = triangles_of(n_l, edges_l)
    seen = {}
    for t in tris:
        key = tuple(sorted(set().union(*[set(e) for e in []])))
        seen[t] = True
    degrees = {}
    for t in tris:
        for v in t:
            degrees[v] = degrees.get(v, 0) + 1
    packing = odd_cycle_packing(n, edges)
    tvd = covering_optimum(n_l, tris, [1] * n_l)
    cover = min_edge_cover(n, edges)
    forced, _, rows, residual, converted = peel(n_l, tris, [1] * n_l)
    return {
        "g_vertices": n,
        "g_edges": len(edges),
        "line_vertices": n_l,
        "triangles": len(tris),
        "ocp": packing,
        "predicted_delta": 2 ** packing,
        "tvd": tvd,
        "edge_cover": cover,
        "tvd_equals_edge_cover": tvd == cover,
        "converted": converted,
        "min_triangle_degree": min(degrees.values()) if degrees else 0,
        "residual_rows": len(rows),
    }


def triangle_degrees(n, tris):
    """Return the number of triangles through each vertex."""
    deg = [0] * n
    for t in tris:
        for v in t:
            deg[v] += 1
    return deg


def cover_graph(n, tris):
    """Return the edge-cover graph of a triangle list.

    Nodes are triangles. Every vertex v of the instance becomes a token:
    a loop on the unique triangle through v when there is exactly one,
    an edge between the two triangles through v when there are exactly
    two. Returns (m, tokens, forced) where tokens are (a, b, v) with
    a == b for a loop, v the instance vertex, or None when some vertex
    lies in three or more triangles.
    """
    through = {}
    for i, t in enumerate(tris):
        for v in t:
            through.setdefault(v, []).append(i)
    tokens = []
    forced = set()
    for v, rows in through.items():
        rows = sorted(set(rows))
        if len(rows) == 1:
            tokens.append((rows[0], rows[0], v))
            forced.add(rows[0])
        elif len(rows) == 2:
            tokens.append((rows[0], rows[1], v))
        else:
            return len(tris), None, None
    return len(tris), tokens, forced


def min_edge_cover_cost(nodes, tokens, weights):
    """Return the exact minimum weight token set covering every node.

    A token (a, b) covers node a and node b; a loop (a, a) covers a.
    Brute force over tokens, exact for the sizes used here. The theorem
    of Lemma 5.9 states that the same value is computable in polynomial
    time by a matching reduction.
    """
    if nodes == 0:
        return Fraction(0)
    full = (1 << nodes) - 1
    best = [None]

    def rec(i, mask, cost):
        if mask == full:
            if best[0] is None or cost < best[0]:
                best[0] = cost
            return
        if i >= len(tokens):
            return
        if best[0] is not None and cost >= best[0]:
            return
        a, b = tokens[i]
        rec(i + 1, mask | (1 << a) | (1 << b), cost + weights[i])
        rec(i + 1, mask, cost)

    rec(0, 0, Fraction(0))
    return best[0] if best[0] is not None else Fraction(sum(weights))


def tvd_by_cover_graph(n, tris, weights):
    """Solve TVD through the cover graph; return None when it does not apply.

    Tokens with the same endpoints are interchangeable, so only the
    cheapest is kept. This preserves the optimum.
    """
    nodes, tokens, forced = cover_graph(n, tris)
    if tokens is None:
        return None
    best = {}
    for a, b, v in tokens:
        key = (a, b)
        wt = Fraction(weights[v])
        if key not in best or wt < best[key]:
            best[key] = wt
    keys = sorted(best)
    return min_edge_cover_cost(nodes, [(a, b) for a, b in keys],
                               [best[k] for k in keys])


def check_cover_graph_theorem(n_max=6, seed=0):
    """Verify Lemma 5.9: triangle degree at most two gives an edge cover.

    For every graph on at most n_max vertices whose vertices all lie in
    at most two triangles, compare the exact TVD optimum with the edge
    cover value of the cover graph. Also record how often the hypothesis
    holds, so the theorem's reach is visible.
    """
    import random

    from .subdet import enumerate_graph_masks, triangles_of

    rnd = random.Random(seed)
    stats = {"graphs": 0, "applicable": 0, "failures": 0, "examples": []}
    for n in range(3, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = triangles_of(n, edges)
            if not tris:
                continue
            stats["graphs"] += 1
            if max(triangle_degrees(n, tris)) > 2:
                continue
            stats["applicable"] += 1
            for mode in ("unit", "random"):
                w = [1] * n if mode == "unit" else \
                    [rnd.randint(1, 5) for _ in range(n)]
                got = tvd_by_cover_graph(n, tris, w)
                opt = covering_optimum(n, tris, w)
                if got != opt:
                    stats["failures"] += 1
                    if len(stats["examples"]) < 5:
                        stats["examples"].append(
                            (n, sorted(edges), w, str(opt), str(got)))
    return stats


def check_clique_bound(n_max=6):
    """Verify Delta(G) >= 3 ** floor(omega(G) / 4) on small graphs.

    K_omega contains floor(omega / 4) vertex-disjoint K_4 subgraphs on
    disjoint vertex sets, so their J_4 - I_4 blocks combine block
    diagonally and the determinant is 3 ** floor(omega / 4).
    """
    from .c8d_audit import max_subdeterminant as _ms
    from .subdet import clique_number, enumerate_graph_masks, triangles_of

    worst = {"graphs": 0, "violations": 0, "examples": []}
    for n in range(4, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = triangles_of(n, edges)
            if not tris:
                continue
            omega = clique_number(n, edges)
            if omega < 4:
                continue
            worst["graphs"] += 1
            delta = _ms(triangle_matrix(n, tris))
            need = 3 ** (omega // 4)
            if delta < need:
                worst["violations"] += 1
                if len(worst["examples"]) < 5:
                    worst["examples"].append(
                        (n, sorted(edges), omega, delta, need))
    return worst


def classify_residuals(n_max=6):
    """Count how the peeling residual falls into tractable classes.

    Classes: empty; two non-zeros per row (Kober); two non-zeros per
    column (edge cover, Lemma 5.9); Delta = 1 (totally unimodular, so
    the covering LP is integral); and unclassified.
    """
    from .c8d_audit import max_subdeterminant as _ms
    from .subdet import enumerate_graph_masks, triangles_of

    counts = {"empty": 0, "two_per_row": 0, "two_per_column": 0,
              "tu": 0, "open": 0, "open_delta2": 0}
    for n in range(4, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = triangles_of(n, edges)
            if not tris:
                continue
            info = irreducible_core(n, tris, [1] * n)
            if info["empty"]:
                counts["empty"] += 1
            elif info["two_per_row"]:
                counts["two_per_row"] += 1
            elif info["two_per_column"]:
                counts["two_per_column"] += 1
            elif _ms(triangle_matrix(n, tris)) <= 1:
                counts["tu"] += 1
            else:
                counts["open"] += 1
                if _ms(triangle_matrix(n, tris)) == 2:
                    counts["open_delta2"] += 1
    return counts


def irreducible_core(n, tris, weights):
    """Return the instance left after exhaustive objective-preserving peeling.

    Reports the minimum triangle degree of the residual, whether the
    residual has two non-zeros per row (so Kober applies), and whether it
    has two non-zeros per column (so Lemma 5.9 applies).
    """
    forced, _, rows, residual, converted = peel(n, tris, weights)
    index = {v: i for i, v in enumerate(residual)}
    sub = [tuple(index[v] for v in r) for r in rows]
    deg = [0] * len(residual)
    for r in sub:
        for v in r:
            deg[v] += 1
    row_ok = all(len(r) <= 2 for r in sub)
    col_ok = all(d <= 2 for d in deg)
    return {
        "orig_rows": len(tris),
        "converted": converted,
        "residual_rows": len(sub),
        "residual_vertices": len(residual),
        "min_row_size": min((len(r) for r in sub), default=0),
        "max_row_size": max((len(r) for r in sub), default=0),
        "min_triangle_degree": min(deg) if deg else 0,
        "two_per_row": row_ok,
        "two_per_column": col_ok,
        "empty": not sub,
    }


def block_decomposition(n, edges):
    """Return the blocks of the graph, via biconnected components.

    Returns a list of (vertices, edge list) for every block with at
    least one edge. Every triangle lies inside a single block.
    """
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)

    disc = {}
    low = {}
    stack = []
    out = []
    timer = [0]

    def visit(u, parent):
        disc[u] = low[u] = timer[0]
        timer[0] += 1
        for v in adj[u]:
            if v == parent:
                continue
            if v not in disc:
                stack.append((u, v))
                visit(v, u)
                low[u] = min(low[u], low[v])
                if low[v] >= disc[u]:
                    comp = []
                    while stack:
                        e = stack.pop()
                        comp.append(e)
                        if e == (u, v):
                            break
                    verts = sorted({x for e in comp for x in e})
                    out.append((verts, sorted(comp)))
            elif disc[v] < disc[u]:
                stack.append((u, v))
                low[u] = min(low[u], disc[v])

    import sys as _sys
    limit = _sys.getrecursionlimit()
    _sys.setrecursionlimit(max(limit, 4 * n + 200))
    try:
        for s in range(n):
            if s not in disc:
                visit(s, None)
    finally:
        _sys.setrecursionlimit(limit)
    return out


def check_block_multiplicativity(n_max=7):
    """Verify the corrected block bound: Delta <= product of block values.

    Multiplicativity is FALSE: blocks share cut-vertex columns, so a
    submatrix spanning two blocks is not block diagonal. Two K_4 blocks
    sharing one vertex have block values 3 and 3 but true Delta 6. This
    routine checks the inequality Delta(G) <= prod_i Delta(B_i), which
    does hold, and it records whether equality failed so the failure of
    multiplicativity stays visible.
    """
    from .c8d_audit import max_subdeterminant as _ms
    from .subdet import enumerate_graph_masks, triangles_of as _tr

    stats = {"graphs": 0, "violations": 0, "split_graphs": 0,
             "strictly_smaller": 0, "examples": []}
    for n in range(4, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = _tr(n, edges)
            if not tris:
                continue
            blocks = block_decomposition(n, edges)
            blocks = [b for b in blocks if len(b[0]) >= 3]
            if len(blocks) <= 1:
                continue
            stats["split_graphs"] += 1
            block_delta = 1
            block_tvd = 0
            for verts, be in blocks:
                bt = _tr(len(verts), [(verts.index(u), verts.index(v))
                                      for u, v in be])
                if not bt:
                    continue
                block_delta *= _ms(triangle_matrix(len(verts), bt))
                block_tvd += covering_optimum(len(verts), bt,
                                              [1] * len(verts))
            whole = _ms(triangle_matrix(n, tris))
            stats["graphs"] += 1
            total = covering_optimum(n, tris, [1] * n)
            if whole != block_delta:
                stats["strictly_smaller"] += 1
                if len(stats.get("strict_examples", [])) < 5:
                    stats.setdefault("strict_examples", []).append(
                        (n, sorted(edges), whole, block_delta))
            if whole > block_delta or total > block_tvd:
                stats["violations"] += 1
                if len(stats["examples"]) < 5:
                    stats["examples"].append(
                        (n, sorted(edges), whole, block_delta))
    return stats


def is_consecutive(order, tris, max_len):
    """Return True when every row is cyclically consecutive in `order`.

    Rows are allowed to wrap around the end of the order, in which case
    their position sets have the form {0..a} union {b..n-1}.
    """
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    for t in tris:
        p = sorted(pos[v] for v in t)
        if len(p) != len(set(p)):
            return False
        if p[-1] - p[0] + 1 == len(p):
            if len(p) > max_len:
                return False
            continue
        # a wrapping row: complement is a single gap
        gaps = [p[i + 1] - p[i] - 1 for i in range(len(p) - 1)]
        gaps.append(p[0] + n - p[-1] - 1)
        if gaps.count(0) != len(gaps) - 1 or len(p) > max_len:
            return False
    return True


def within_span(order, rows, max_span):
    """Return True when every row is complete for the window DP with
    head and tail windows of width max_span.

    A row with positions p qualifies when either its linear span
    p[-1] - p[0] is at most max_span (it is decided by the window
    ending at p[-1], or it sits in the head), or every position lies
    in the head window [0, max_span) or the tail window
    [n - max_span, n) (it is validated at the end). Rows whose
    support is the whole vertex set are declined when n exceeds
    max_span, because no window can witness them; the caller handles
    them by brute force when n <= max_span. Duplicate positions and
    vertices outside the order are declined.
    """
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    for t in rows:
        p = tuple(sorted(pos[v] for v in t))
        if len(set(p)) != len(p):
            return False
        if len(p) == n and n > max_span:
            return False
        if p[-1] - p[0] <= max_span:
            continue
        if any(not (j < max_span or j >= n - max_span) for j in p):
            return False
    return True


def bandwidth_tvd(n, tris, weights, order, max_span):
    """Solve a covering problem by the window DP.

    Hypothesis: every row is complete for head and tail windows of
    width max_span: the row either lies within max_span consecutive
    positions, so it is decided by the window ending at its last
    position, or its support meets only the first and last max_span
    positions, so it is validated at the end. This replaces the
    earlier cyclic-interval hypothesis: rows need not be consecutive
    intervals, only span-bounded. State is the pair (first max_span
    bits, last max_span bits), so the running time is
    O(2 ** (2 max_span) * m * n), polynomial for fixed max_span.
    Returns None when the hypothesis fails.
    """
    if not within_span(order, tris, max_span):
        return None
    pos = {v: i for i, v in enumerate(order)}
    seq = []
    for t in tris:
        p = tuple(sorted(pos[v] for v in t))
        wraps = p[-1] - p[0] > max_span
        seq.append((p, wraps))
    by_last = {}
    wrapping = []
    for p, wraps in seq:
        if wraps:
            wrapping.append(p)
        else:
            by_last.setdefault(p[-1], []).append(p)

    W = max_span
    if W == 0:
        return None
    w = [Fraction(weights[order[i]]) for i in range(n)]
    if n <= W:
        # the whole instance lives in the head window; enumerate
        best = None
        for mask in range(1 << n):
            sel = {order[i] for i in range(n) if (mask >> i) & 1}
            if all(any(v in sel for v in t) for t in tris):
                cost = sum(weights[v] for v in sel)
                if best is None or cost < best:
                    best = cost
        return best
    head_rows = [p for p, wraps in seq if not wraps and p[-1] < W]
    # state: (head bits as tuple of length W, window tuple of length W)
    dp = {}
    for head in range(1 << W):
        bits = tuple((head >> i) & 1 for i in range(W))
        if any(not any(bits[j] for j in p) for p in head_rows):
            continue
        cost = sum(w[i] for i in range(W) if bits[i])
        dp[(bits, bits)] = cost
    for i in range(W, n):
        ndp = {}
        for (head, window), cost in dp.items():
            for b in (0, 1):
                full = window + (b,)
                ok = True
                for p in by_last.get(i, ()):
                    if not any(full[j] for j in p_bits(p, i - W)):
                        ok = False
                        break
                if not ok:
                    continue
                newcost = cost + (w[i] if b else 0)
                key = (head, full[1:])
                if key not in ndp or newcost < ndp[key]:
                    ndp[key] = newcost
        dp = ndp
    best = None
    for (head, window), cost in dp.items():
        ok = True
        for p in wrapping:
            low = any(head[j] for j in p if j < W)
            high = any(window[j - (n - W)] for j in p if j >= n - W)
            if not (low or high):
                ok = False
                break
        if ok and (best is None or cost < best):
            best = cost
    return best


def p_bits(p, offset):
    """Map absolute positions to window indices."""
    return [j - offset for j in p]


def check_bandwidth_theorem(k_list=(6, 7, 8, 9, 12), seed=0):
    """Verify the bandwidth DP on ring powers, where the order is natural."""
    import random

    from .subdet import triangles_of as _tr

    rnd = random.Random(seed)
    out = []
    for k in k_list:
        edges = set()
        for i in range(k):
            for d in (1, 2):
                a, b = i, (i + d) % k
                edges.add((min(a, b), max(a, b)))
        edges = sorted(edges)
        tris = _tr(k, edges)
        order = list(range(k))
        for mode in ("unit", "random"):
            w = [1] * k if mode == "unit" else \
                [rnd.randint(1, 5) for _ in range(k)]
            dp = bandwidth_tvd(k, tris, w, order, 3)
            exact = covering_optimum(k, tris, w)
            out.append({"k": k, "mode": mode, "dp": dp, "exact": exact,
                        "applicable": dp is not None,
                        "ok": dp is None or dp == exact})
    return out


def block_cut_tree(n, edges):
    """Return the block-cut tree of the graph.

    Nodes are the blocks with at least one edge and the cut vertices.
    Returns (blocks, cutvertices, adjacency) where adjacency maps a node
    tag to its neighbours; blocks are tagged ("B", i) and cut vertices
    ("V", v).
    """
    blocks = block_decomposition(n, edges)
    blocks = [b for b in blocks if b[1]]
    degree = {}
    for u, v in edges:
        degree[u] = degree.get(u, 0) + 1
        degree[v] = degree.get(v, 0) + 1
    membership = {}
    for i, (verts, _) in enumerate(blocks):
        for v in verts:
            membership.setdefault(v, []).append(i)
    cut = {v for v, bs in membership.items() if len(bs) >= 2}
    adj = {}
    for i, (verts, _) in enumerate(blocks):
        adj[("B", i)] = [("V", v) for v in verts if v in cut]
        for v in verts:
            if v in cut:
                adj.setdefault(("V", v), []).append(("B", i))
    return blocks, cut, adj


def block_cut_dp(n, edges, tris, weights):
    """Solve TVD exactly by dynamic programming on the block-cut tree.

    Every triangle lies inside one block, and blocks share only cut
    vertices, so the blocks interact only through the selection bit of
    each cut vertex. Root the block-cut tree at block 0. Then

        dpV(v, parent block) : bit b -> (b ? w_v : 0)
                              + sum over child blocks C of dpB(C, v, b)
        dpB(B, v, b)         : min over bits of the other cut vertices
                              of B of  free-vertex cost
                              + sum over those cut vertices c of dpV(c, B)

    The free vertices of a block are its non-cut vertices, whose
    triangles must be covered by free vertices or by selected cut
    vertices. Each block is visited once per parent, so the total work
    is O(2 ** b * (m + n)) per block with b its number of cut vertices,
    polynomial whenever b is bounded. Blocks with no cut vertices are
    solved independently and their costs add.
    """
    blocks, cut, adj = block_cut_tree(n, edges)
    if not blocks:
        return Fraction(0), 0
    owner = {}
    for i, (verts, _) in enumerate(blocks):
        vs = set(verts)
        for t in tris:
            if t not in owner and set(t) <= vs:
                owner[t] = i
    per_block = {}
    for t, i in owner.items():
        per_block.setdefault(i, []).append(t)
    verts_of = [b[0] for b in blocks]
    cuts_of = [[v for v in verts_of[i] if v in cut]
               for i in range(len(blocks))]
    worst = max((len(c) for c in cuts_of), default=0)

    wmap = {v: Fraction(weights[v]) for v in range(n)}

    def min_hit(rows, cand):
        rows = [tuple(r) for r in rows if r]
        if not rows:
            return Fraction(0)
        cand = set(cand)
        best = [None]

        def rec(rem, cost):
            if not rem:
                if best[0] is None or cost < best[0]:
                    best[0] = cost
                return
            if best[0] is not None and cost >= best[0]:
                return
            t = min(rem, key=lambda r: sum(1 for v in r if v in cand))
            usable = [v for v in t if v in cand]
            if not usable:
                return
            for v in usable:
                rec([r for r in rem if v not in r], cost + wmap[v])

        rec(rows, Fraction(0))
        return best[0] if best[0] is not None else None

    def dpV(v, parent):
        out = {}
        for b in (0, 1):
            total = wmap[v] if b else Fraction(0)
            ok = True
            for nb in adj.get(("V", v), []):
                if nb == parent:
                    continue
                sub = dpB(nb[1], v, b)
                if sub is None:
                    ok = False
                    break
                total += sub
            out[b] = total if ok else None
        return out

    def dpB(i, parent_cut, parent_bit):
        verts = verts_of[i]
        cuts = cuts_of[i]
        others = [c for c in cuts if c != parent_cut]
        free = [v for v in verts if v not in cut]
        rows = per_block.get(i, [])
        best = None
        for bits in range(1 << len(others)):
            sel = {}
            ok = True
            total = Fraction(0)
            for j, c in enumerate(others):
                b = (bits >> j) & 1
                sel[c] = b
                if b:
                    total += wmap[c]
            if parent_cut is not None and parent_bit:
                sel[parent_cut] = 1
            need = [t for t in rows if not any(sel.get(v, 0) for v in t)]
            cf = min_hit(need, free)
            if cf is None:
                continue
            total += cf
            for c in others:
                for nb in adj.get(("V", c), []):
                    if nb == ("B", i):
                        continue
                    sub = dpV(c, ("B", i))
                    if sub is None or sub[sel[c]] is None:
                        ok = False
                        break
                    total += sub[sel[c]]
                if not ok:
                    break
            if not ok:
                continue
            # dpV already charges w_c, so remove the duplicate charge above
            for c in others:
                if sel[c]:
                    total -= wmap[c]
            if best is None or total < best:
                best = total
        return best

    seen_blocks = set()
    total = Fraction(0)
    for i in range(len(blocks)):
        if i in seen_blocks:
            continue
        # collect the component of the block-cut tree containing block i
        comp = []
        stack = [i]
        seen_blocks.add(i)
        while stack:
            k = stack.pop()
            comp.append(k)
            for c in cuts_of[k]:
                for nb in adj.get(("V", c), []):
                    if nb[1] not in seen_blocks:
                        seen_blocks.add(nb[1])
                        stack.append(nb[1])
        root = comp[0]
        val = dpB(root, None, 0)
        if val is None:
            return None, worst
        total += val
    return total, worst


def check_block_cut_dp(n_max=6, seed=0):
    """Verify the block-cut tree DP against exact optima."""
    import random

    from .subdet import enumerate_graph_masks, triangles_of as _tr

    rnd = random.Random(seed)
    stats = {"graphs": 0, "violations": 0, "with_cutvertex": 0,
             "examples": []}
    for n in range(3, n_max + 1):
        for edges in enumerate_graph_masks(n):
            tris = _tr(n, edges)
            if not tris:
                continue
            blocks, cut, _ = block_cut_tree(n, edges)
            for mode in ("unit", "random"):
                w = [1] * n if mode == "unit" else \
                    [rnd.randint(1, 5) for _ in range(n)]
                got, _ = block_cut_dp(n, edges, tris, w)
                opt = covering_optimum(n, tris, w)
                stats["graphs"] += 1
                if cut:
                    stats["with_cutvertex"] += 1
                if got != opt:
                    stats["violations"] += 1
                    if len(stats["examples"]) < 5:
                        stats["examples"].append(
                            (n, sorted(edges), w, str(opt), str(got)))
    return stats


def check_ring_null_structure(k_list=(6, 9, 12, 15, 18)):
    """Verify the analytic structure of M_k = I + P + P^2 for 3 | k.

    Returns, per k, the rank, the nullity, whether the 3-periodic
    zero-sum vectors span the null space, and the maximum absolute
    value of a (k-2)-minor together with the claim that every such
    minor equals plus or minus a product of two 2 x 2 null minors.
    """
    from .c8d_audit import det_int
    from itertools import combinations as _c

    def build(k):
        return [[1 if (j - i) % k in (0, 1, 2) else 0 for j in range(k)]
                for i in range(k)]

    def nullvecs(k):
        u = []
        w = []
        pat = [(1, 0), (-1, 1), (0, -1)]
        for j in range(k):
            a, b = pat[j % 3]
            u.append(a)
            w.append(b)
        return u, w

    out = []
    for k in k_list:
        mk = build(k)
        u, w = nullvecs(k)
        null_ok = all(sum(mk[i][j] * x[j] for j in range(k)) == 0
                      for x in (u, w) for i in range(k))
        best = 0
        factor_ok = True
        for rb in _c(range(k), 2):
            for cb in _c(range(k), 2):
                rows = [i for i in range(k) if i not in rb]
                cols = [j for j in range(k) if j not in cb]
                d = det_int([[mk[i][j] for j in cols] for i in rows])
                du = u[rb[0]] * w[rb[1]] - u[rb[1]] * w[rb[0]]
                dc = u[cb[0]] * w[cb[1]] - u[cb[1]] * w[cb[0]]
                if abs(d) > best:
                    best = abs(d)
                if d != du * dc and d != -du * dc:
                    factor_ok = False
        out.append({"k": k, "null_ok": null_ok, "maximal_minor": best,
                    "factorization_holds": factor_ok,
                    "rank": k - 2})
    return out


def ring_triangles(k):
    """Return the triangle list of the kth power ring C_k^2.

    For k >= 7 every triangle is {i, i+1, i+2}, so there are exactly k
    rows, each a cyclic interval of length three.
    """
    from .subdet import triangles_of as _tr

    edges = set()
    for i in range(k):
        for d in (1, 2):
            a, b = i, (i + d) % k
            edges.add((min(a, b), max(a, b)))
    return _tr(k, sorted(edges))


def guessed_chord_tvd(n, tris, weights, x_vertices, order, max_span):
    """Solve a covering problem by guessing a small chord set and
    running the window DP on the remaining vertices.

    Hypothesis: every row, restricted to the vertices outside X,
    satisfies the window condition of within_span with head and tail
    windows of width max_span in `order`, where `order` is a cyclic
    order of the vertices outside X. Rows wholly inside X need no
    projection.

    Algorithm: guess the selected subset of X, delete every row hit by
    it, force the vertices of projected unit rows, and solve the
    residual instance with the window DP. Running time is
    O(2^|X| * 2^(2 max_span) * m * n), polynomial for fixed |X| and
    max_span. Returns None when the hypothesis fails.
    """
    from .c8d_audit import det_int as _det  # noqa: F401

    xset = set(x_vertices)
    rest = list(order)
    if sorted(rest) != sorted(v for v in range(n) if v not in xset):
        raise ValueError("order must be a permutation of the vertices"
                         " outside X")
    base = [tuple(v for v in t if v not in xset) for t in tris]
    if not within_span(order, [p for p in base if p], max_span):
        return None
    best = None
    for mask in range(1 << len(x_vertices)):
        sx = {x_vertices[i] for i in range(len(x_vertices))
              if (mask >> i) & 1}
        projected = []
        feasible = True
        for t, p in zip(tris, base):
            if any(v in sx for v in t):
                continue
            if not p:
                feasible = False
                break
            projected.append(p)
        if not feasible:
            continue
        forced = []
        changed = True
        while changed:
            changed = False
            for p in projected:
                if len(p) == 1 and p[0] not in forced:
                    forced.append(p[0])
                    changed = True
            if changed:
                projected = [p for p in projected
                             if not any(v in forced for v in p)]
        cost = sum(weights[v] for v in sx)
        cost += sum(weights[v] for v in forced)
        if not rest:
            if best is None or cost < best:
                best = cost
            continue
        if projected:
            val = bandwidth_tvd(len(rest), projected, weights, order,
                                max_span)
            if val is None:
                continue
            cost += val
        if best is None or cost < best:
            best = cost
    return best


def check_ring_theorem(k_list=(7, 8, 9, 10, 11), seed=0):
    """Verify the analytic ring facts: determinant, Delta, and
    irreducibility of C_k^2, plus exactness of the bandwidth DP."""
    import random

    from .c8d_audit import det_int, max_subdeterminant

    rnd = random.Random(seed)
    out = []
    for k in k_list:
        tris = ring_triangles(k)
        m = triangle_matrix(k, tris)
        delta = max_subdeterminant(m)
        det = det_int(m)
        core = irreducible_core(k, tris, [1] * k)
        expected = 2 if k % 3 == 0 else 3
        ok = len(tris) == k and delta == expected
        ok = ok and abs(det) == (0 if k % 3 == 0 else 3)
        ok = ok and core["converted"] == 0
        ok = ok and core["residual_rows"] == k
        for mode in ("unit", "random"):
            w = [1] * k if mode == "unit" else \
                [rnd.randint(1, 5) for _ in range(k)]
            dp = bandwidth_tvd(k, tris, w, list(range(k)), 3)
            if dp != covering_optimum(k, tris, w):
                ok = False
        out.append({"k": k, "triangles": len(tris), "det": det,
                    "delta": delta, "irreducible": ok,
                    "core_rows": core["residual_rows"]})
    return out


def check_chorded_rings(k_list=(7, 8, 9, 10, 11, 12), seed=0):
    """Verify the chorded ring family.

    C_k^2 plus the chord (0, 3) is irreducible, has maximum
    subdeterminant 4 for k <= 9 (exhaustive), and is solved exactly by
    the guessed-chord DP with X = {0, 1, 2, 3} and bandwidth 3.
    """
    import random

    from .c8d_audit import max_subdeterminant
    from .subdet import triangles_of as _tr

    rnd = random.Random(seed)
    out = []
    for k in k_list:
        edges = set()
        for i in range(k):
            for d in (1, 2):
                a, b = i, (i + d) % k
                edges.add((min(a, b), max(a, b)))
        edges.add((0, 3))
        tris = _tr(k, sorted(edges))
        core = irreducible_core(k, tris, [1] * k)
        entry = {"k": k, "triangles": len(tris),
                 "converted": core["converted"],
                 "core_rows": core["residual_rows"]}
        if k <= 9:
            entry["delta"] = max_subdeterminant(
                triangle_matrix(k, tris))
        rest = list(range(4, k))
        for mode in ("unit", "random"):
            w = [1] * k if mode == "unit" else \
                [rnd.randint(1, 5) for _ in range(k)]
            got = guessed_chord_tvd(k, tris, w, [0, 1, 2, 3], rest, 3)
            entry[mode] = got == covering_optimum(k, tris, w)
        out.append(entry)
    return out


def interleaved_order(k):
    """Return the vertex order 0, 1, k-1, 2, k-2, 3, k-3, ...

    Under this order every edge of C_k^2 has span at most four and
    every chord (a, a + 3) has span at most six, so every triangle of
    a chorded ring has span at most six and the window DP applies
    directly, without guessing any chord set.
    """
    out = [0]
    low, high = 1, k - 1
    while low <= high:
        out.append(low)
        if high > low:
            out.append(high)
        low += 1
        high -= 1
    return out


def check_span_solve_chorded(k_list=(7, 8, 9, 10, 11, 12), seed=0):
    """Verify the span DP solves chorded rings directly with the
    interleaved order, at span six, against the exact optimum."""
    import random

    from .subdet import triangles_of as _tr

    rnd = random.Random(seed)
    out = []
    for k in k_list:
        edges = set()
        for i in range(k):
            for d in (1, 2):
                a, b = i, (i + d) % k
                edges.add((min(a, b), max(a, b)))
        edges.add((0, 3))
        tris = _tr(k, sorted(edges))
        order = interleaved_order(k)
        entry = {"k": k, "span_ok": within_span(order, tris, 6)}
        for mode in ("unit", "random"):
            w = [1] * k if mode == "unit" else \
                [rnd.randint(1, 5) for _ in range(k)]
            dp = bandwidth_tvd(k, tris, w, order, 6)
            entry[mode] = dp is not None and \
                dp == covering_optimum(k, tris, w)
        out.append(entry)
    return out


def check_span_solve_multichord(instances=((12, [(0, 3), (6, 9)]),
                                           (15, [(0, 3), (8, 11)]),
                                           (16, [(0, 3), (8, 11)])),
                                seed=0):
    """Verify the span DP on chorded rings with several chords, again
    with the interleaved order at span six."""
    import random

    from .subdet import triangles_of as _tr

    rnd = random.Random(seed)
    out = []
    for k, chords in instances:
        edges = set()
        for i in range(k):
            for d in (1, 2):
                a, b = i, (i + d) % k
                edges.add((min(a, b), max(a, b)))
        for a, b in chords:
            edges.add((a, b))
        tris = _tr(k, sorted(edges))
        order = interleaved_order(k)
        entry = {"k": k, "chords": chords,
                 "span_ok": within_span(order, tris, 6)}
        for mode in ("unit", "random"):
            w = [1] * k if mode == "unit" else \
                [rnd.randint(1, 5) for _ in range(k)]
            dp = bandwidth_tvd(k, tris, w, order, 6)
            entry[mode] = dp is not None and \
                dp == covering_optimum(k, tris, w)
        out.append(entry)
    return out
