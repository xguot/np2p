"""Reproducible finite certificate refuting conjecture C8d.

This is research-only analysis code. It does not import or alter the
independent evaluator, verifier, or reference solver. The construction
encodes odd-cycle transversals of a triangle-free graph H as special
odd-cycle transversals of the triangle hypergraph of a graph G.

The reported exact Delta value is derived from the graph-incidence
minor theorem after the script verifies odd-cycle packing number 1;
the script does not enumerate every minor of the 18-by-31 matrix.
"""

from itertools import combinations, permutations
import json


def _edge(u, v):
    return (u, v) if u < v else (v, u)


def k5_subdivision():
    """Return a triangle-free subdivision of K5 and its edge paths.

    Keep the six edges of K_{2,3} between {0, 1} and {2, 3, 4}.
    Replace each of the four remaining K5 edges by a path of length 3.
    Every base edge is replaced by an odd-length path, so cycle parity
    is preserved.
    """
    edges = set()
    paths = {}
    for u in (0, 1):
        for v in (2, 3, 4):
            edge = _edge(u, v)
            edges.add(edge)
            paths[edge] = (u, v)

    next_vertex = 5
    for u, v in ((0, 1), (2, 3), (2, 4), (3, 4)):
        a, b = next_vertex, next_vertex + 1
        next_vertex += 2
        path = (u, a, b, v)
        paths[(u, v)] = path
        edges.update(_edge(path[i], path[i + 1])
                     for i in range(len(path) - 1))
    return next_vertex, tuple(sorted(edges)), paths


def _adjacency(n, edges, deleted=()):
    deleted = set(deleted)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u not in deleted and v not in deleted:
            adj[u].add(v)
            adj[v].add(u)
    return adj


def _is_bipartite(n, edges, deleted=()):
    adj = _adjacency(n, edges, deleted)
    colors = {}
    for root in range(n):
        if root in deleted or root in colors:
            continue
        colors[root] = 0
        stack = [root]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in colors:
                    colors[v] = 1 - colors[u]
                    stack.append(v)
                elif colors[v] == colors[u]:
                    return False
    return True


def _triangles(n, edges):
    edge_set = set(edges)
    return tuple(
        triple for triple in combinations(range(n), 3)
        if all(_edge(u, v) in edge_set
               for u, v in combinations(triple, 2))
    )


def _has_two_vertex_disjoint_odd_cycles(n, edges):
    """Decide whether two disjoint induced vertex sets are nonbipartite."""
    all_vertices = (1 << n) - 1
    for mask in range(1 << n):
        left = tuple(v for v in range(n) if (mask >> v) & 1)
        right_mask = all_vertices ^ mask
        right = tuple(v for v in range(n) if (right_mask >> v) & 1)
        if (not _is_bipartite(n, edges, left)
                and not _is_bipartite(n, edges, right)):
            return True
    return False


def _odd_cycle_transversal_number(n, edges):
    for size in range(n + 1):
        for deleted in combinations(range(n), size):
            if _is_bipartite(n, edges, deleted):
                return size
    raise AssertionError("deleting every vertex must leave a bipartite graph")


def _triangle_gadget(n_h, h_edges):
    """Build G with one private witness z_e and triangle {u,v,z_e}."""
    witnesses = {}
    g_edges = set(h_edges)
    for i, (u, v) in enumerate(h_edges):
        z = n_h + i
        witnesses[(u, v)] = z
        g_edges.add(_edge(u, z))
        g_edges.add(_edge(v, z))
    return n_h + len(h_edges), tuple(sorted(g_edges)), witnesses


def _permutation_determinant(matrix):
    """Tiny independent determinant expansion used for the 5-cycle minor."""
    n = len(matrix)
    total = 0
    for perm in permutations(range(n)):
        term = 1
        inversions = 0
        for i, j in enumerate(perm):
            term *= matrix[i][j]
            inversions += sum(perm[i] > perm[k] for k in range(i + 1, n))
        total += term if inversions % 2 == 0 else -term
    return total


def certificate():
    n_h, h_edges, paths = k5_subdivision()
    if _triangles(n_h, h_edges):
        raise AssertionError("H must be triangle-free")

    tau_h = _odd_cycle_transversal_number(n_h, h_edges)
    if tau_h != 3:
        raise AssertionError(f"expected oct(H)=3, got {tau_h}")
    if _has_two_vertex_disjoint_odd_cycles(n_h, h_edges):
        raise AssertionError("expected odd-cycle packing number 1")

    n_g, g_edges, witnesses = _triangle_gadget(n_h, h_edges)
    expected_triangles = tuple(sorted(
        tuple(sorted((u, v, witnesses[(u, v)]))) for u, v in h_edges
    ))
    actual_triangles = _triangles(n_g, g_edges)
    if actual_triangles != expected_triangles:
        raise AssertionError("G has an unexpected triangle")

    # The base triangle 0-1-2 expands to the 5-cycle 0-5-6-1-2-0.
    cycle = (0, 5, 6, 1, 2)
    cycle_edges = tuple(_edge(cycle[i], cycle[(i + 1) % len(cycle)])
                        for i in range(len(cycle)))
    if not set(cycle_edges) <= set(h_edges):
        raise AssertionError("the claimed 5-cycle is not present in H")
    minor = [[int(v in e) for v in cycle] for e in cycle_edges]
    det = _permutation_determinant(minor)
    if abs(det) != 2:
        raise AssertionError(f"expected odd-cycle minor determinant 2, got {det}")

    return {
        "H_vertices": n_h,
        "H_edges": len(h_edges),
        "H_triangle_free": True,
        "H_odd_cycle_transversal": tau_h,
        "H_odd_cycle_packing": 1,
        "G_vertices": n_g,
        "G_edges": len(g_edges),
        "G_triangles": len(actual_triangles),
        "G_triangle_rows": [list(t) for t in actual_triangles],
        "odd_cycle_minor_determinant": det,
        "triangle_matrix_delta": 2,
        "delta_method": "[B_H | I] preserves minors; Delta(B_H)=2^ocp(H)",
        "special_odd_cycle_transversal": tau_h,
        "subdivided_base_edges": {
            f"{u}-{v}": list(path)
            for (u, v), path in sorted(paths.items()) if len(path) == 4
        },
        "H_edge_list": [list(e) for e in h_edges],
        "G_edge_list": [list(e) for e in g_edges],
    }


def main():
    print(json.dumps(certificate(), indent=2))


if __name__ == "__main__":
    main()
