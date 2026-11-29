"""Bounded odd cycle packing and vertex cover: the corrected record.

The transversal identity: for any odd cycle transversal X of H,

    mvc(H) = min over T subset of X with X - T independent:
        |T| + |N(X - T) outside X| + mvc(H - X - N(X - T)),

where the last term is a bipartite vertex cover, equal to a maximum
matching by Konig. The identity is exact and self-contained, and it
mirrors the small-oct case of Fiorini, Joret, Weltge and Yuditsky,
arXiv:2106.05947, who obtain X by the Kawarabayashi-Reed odd cycle
transversal algorithm.

The premise that bounded odd cycle packing implies a bounded odd
cycle transversal is FALSE. Lovasz and Schrijver observed that there
are n-vertex graphs with ocp = 1 and oct = Omega(sqrt n), the Escher
walls; Reed's theorem is the correct dichotomy, namely that graphs
with ocp <= k and oct >= f(k, h) contain an Escher wall of height h.
The correct tractability theorem is FJWH, arXiv:2106.05947: the
weighted stable set problem, and hence minimum vertex cover, on
graphs with at most k vertex-disjoint odd cycles is solvable in
polynomial time for every constant k (previously known only for
k <= 1). Consequently the penalty family of triangle vertex
deletion is polynomial at every fixed Delta, but through FJWH's
algorithm, not through a bounded transversal.

Verified here: the identity against brute force on all 33,861 graphs
with at most six vertices, zero failures, and the census that ocp = 1
implies oct <= 3 at n <= 6; the census constant does not extend,
because Escher walls are large.

This module is analysis tooling only; it is never imported by the
evaluator, verifier, or reference solver.
"""

from itertools import combinations

from .c8d_audit import (
    min_vertex_cover,
    odd_cycle_packing,
    penalty_graph,
    triangle_vertex_deletion,
    triangles_of,
)
from .subdet import enumerate_graph_masks


def is_bipartite(n, edges):
    """Return a two-colouring when the graph is bipartite, else None."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color = [None] * n
    for start in range(n):
        if color[start] is not None:
            continue
        color[start] = 0
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if color[v] is None:
                    color[v] = 1 - color[u]
                    stack.append(v)
                elif color[v] == color[u]:
                    return None
    return color


def odd_cycle_transversal_exists(n, edges, size):
    """Return a hitting set of at most `size` vertices for all odd
    cycles, or None. Enumerate subsets of exactly the given size."""
    for pick in combinations(range(n), size):
        x = set(pick)
        residual = [(u, v) for u, v in edges
                    if u not in x and v not in x]
        if is_bipartite(n, residual) is not None:
            return tuple(sorted(pick))
    return None


def minimum_oct(n, edges):
    """Return a minimum-size odd cycle transversal, by brute force."""
    for size in range(0, n + 1):
        found = odd_cycle_transversal_exists(n, edges, size)
        if found is not None:
            return found
    return ()


def max_matching_bipartite(n, edges, color):
    """Return the size of a maximum matching in a bipartite graph."""
    left = [i for i in range(n) if color[i] == 0]
    mate = {v: None for v in range(n)}

    def augment(u, seen):
        for v in adj[u]:
            if v in seen:
                continue
            seen.add(v)
            if mate[v] is None or augment(mate[v], seen):
                mate[v] = u
                return True
        return False

    adj = {u: [] for u in left}
    for u, v in edges:
        if color[u] == 0:
            adj[u].append(v)
        elif color[v] == 0:
            adj[v].append(u)
    total = 0
    for u in left:
        if augment(u, set()):
            total += 1
    return total


def min_vertex_cover_bipartite(n, edges):
    """Return the minimum vertex cover of a bipartite graph, by Konig."""
    color = is_bipartite(n, edges)
    if color is None:
        raise ValueError("graph is not bipartite")
    return max_matching_bipartite(n, edges, color)


def mvc_via_oct(n, edges, oct_set):
    """Return the exact minimum vertex cover given an odd cycle
    transversal. Enumerate the subset T of the transversal taken into
    the cover; the rest of the transversal stays out, which forces all
    its neighbours in; the residual graph is bipartite."""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    best = n + 1
    oct_list = list(oct_set)
    xset = set(oct_set)
    for mask in range(1 << len(oct_list)):
        taken = {oct_list[i] for i in range(len(oct_list))
                 if (mask >> i) & 1}
        outside = xset - taken
        if any(u in outside and v in outside for u, v in edges):
            continue
        forced = {v for u in outside for v in adj[u] if v not in xset}
        residual = [(u, v) for u, v in edges
                    if u not in xset and v not in xset
                    and u not in forced and v not in forced]
        rest = min_vertex_cover_bipartite(n, residual)
        value = len(taken) + len(forced) + rest
        if value < best:
            best = value
    return best


def mvc_bounded_ocp(n, edges, cap):
    """Return the minimum vertex cover via odd cycle transversals of
    size at most `cap`, or None when none exists that small."""
    for size in range(0, cap + 1):
        x = odd_cycle_transversal_exists(n, edges, size)
        if x is not None:
            return mvc_via_oct(n, edges, set(x))
    return None


def census_ocp_oct(n_max=6):
    """Enumerate all graphs on at most n_max vertices and compare the
    odd cycle packing with the minimum odd cycle transversal. Return
    the largest minimum transversal observed among the graphs with
    packing exactly one, together with the graph count."""
    worst = 0
    worst_graph = None
    total = 0
    ocp1 = 0
    for n in range(1, n_max + 1):
        for edges in enumerate_graph_masks(n):
            if not edges:
                continue
            if odd_cycle_packing(n, edges) != 1:
                continue
            ocp1 += 1
            oct_size = len(minimum_oct(n, edges))
            total += 1
            if oct_size > worst:
                worst = oct_size
                worst_graph = (n, sorted(edges))
    return {"ocp1_graphs": ocp1, "worst_oct": worst,
            "worst_graph": worst_graph}


def check_mvc_via_oct(n_max=6):
    """Verify the transversal identity against brute force on every
    graph with at most n_max vertices."""
    stats = {"graphs": 0, "failures": 0, "examples": []}
    for n in range(1, n_max + 1):
        for edges in enumerate_graph_masks(n):
            if not edges:
                continue
            x = minimum_oct(n, edges)
            got = mvc_via_oct(n, edges, set(x))
            want = min_vertex_cover(n, edges)
            stats["graphs"] += 1
            if got != want:
                stats["failures"] += 1
                if len(stats["examples"]) < 5:
                    stats["examples"].append((n, sorted(edges), got,
                                              want))
    return stats


def check_penalty_tractability(n_max=5, seed=0):
    """Verify the penalty link: for triangle-free H the triangle
    vertex deletion value of G_H equals the vertex cover of H, which
    equals the transversal-identity value. Exhaustive through n_max,
    plus a random sample at the next size."""
    import random
    from .c8d_audit import max_subdeterminant
    from .tvd_reduction import triangle_matrix

    stats = {"graphs": 0, "failures": 0, "examples": []}
    for n in range(1, n_max + 1):
        for edges in enumerate_graph_masks(n):
            if triangles_of(n, edges):
                continue
            n_g, edges_g, _ = penalty_graph(n, edges)
            tris = triangles_of(n_g, edges_g)
            tvd = triangle_vertex_deletion(n_g, tris)
            mvc = min_vertex_cover(n, edges)
            x = minimum_oct(n, edges)
            via_oct = mvc_via_oct(n, edges, set(x))
            stats["graphs"] += 1
            if not (tvd == mvc == via_oct):
                stats["failures"] += 1
                if len(stats["examples"]) < 5:
                    stats["examples"].append((n, sorted(edges), tvd,
                                              mvc, via_oct))
        if n <= 4:
            for edges in enumerate_graph_masks(n):
                if triangles_of(n, edges) or not edges:
                    continue
                n_g, edges_g, _ = penalty_graph(n, edges)
                tris = triangles_of(n_g, edges_g)
                delta = max_subdeterminant(
                    triangle_matrix(n_g, tris))
                if delta != 2 ** odd_cycle_packing(n, edges):
                    stats["failures"] += 1
                    stats["examples"].append(
                        (n, sorted(edges), "delta", delta))
    rng = random.Random(seed)
    n = n_max + 1
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    for _ in range(40):
        edges = [e for e in pairs if rng.random() < 0.5]
        if triangles_of(n, edges):
            continue
        n_g, edges_g, _ = penalty_graph(n, edges)
        tris = triangles_of(n_g, edges_g)
        tvd = triangle_vertex_deletion(n_g, tris)
        mvc = min_vertex_cover(n, edges)
        x = minimum_oct(n, edges)
        via_oct = mvc_via_oct(n, edges, set(x))
        stats["graphs"] += 1
        if not (tvd == mvc == via_oct):
            stats["failures"] += 1
    return stats
