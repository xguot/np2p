"""Exact determinant and structure analysis for 0/1 incidence matrices.

Tooling for the round 4 investigation of triangle vertex deletion
(TVD) with bounded subdeterminants. Everything here is exact integer
arithmetic: Bareiss elimination for determinants, bitmask graph
encodings, and exact enumeration of the special odd cycles that form
the determinant-2 obstructions. This module is analysis tooling only;
it is never imported by the evaluator, verifier, or reference solver.
"""

from itertools import combinations, permutations


def det_int(matrix):
    """Return the exact determinant of an integer matrix, Bareiss.

    Fraction-free one-step Bareiss elimination keeps every
    intermediate value an integer; the final diagonal value is the
    determinant up to the sign of the row swaps.
    """
    n = len(matrix)
    if n == 0:
        return 1
    a = [list(row) for row in matrix]
    if any(len(row) != n for row in a):
        raise ValueError("matrix must be square")
    sign = 1
    prev = 1
    for k in range(n - 1):
        pivot_row = None
        for i in range(k, n):
            if a[i][k] != 0:
                pivot_row = i
                break
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            aik = a[i][k]
            row_i = a[i]
            row_k = a[k]
            for j in range(k + 1, n):
                row_i[j] = (row_i[j] * pivot - aik * row_k[j]) // prev
            row_i[k] = 0
        prev = pivot
    return sign * a[n - 1][n - 1]


def det_by_permutation(matrix):
    """Return the determinant by permutation expansion (slow, exact).

    Independent reference for tests: enumerates all permutations, so
    it is exponential and used only on tiny matrices.
    """
    n = len(matrix)
    total = 0
    for perm in permutations(range(n)):
        term = 1
        inversions = 0
        for i in range(n):
            term *= matrix[i][perm[i]]
            for j in range(i + 1, n):
                if perm[i] > perm[j]:
                    inversions += 1
        total += term if inversions % 2 == 0 else -term
    return total


def max_subdeterminant(matrix, limit=None):
    """Return the max absolute determinant over square submatrices.

    With limit set, stop as soon as a submatrix with absolute
    determinant above limit is found and return (value, witness) with
    value > limit; otherwise return the exact maximum.
    """
    m = len(matrix)
    if m == 0:
        return 0, None
    n = len(matrix[0])
    best = 0
    witness = None
    max_k = min(m, n)
    for k in range(1, max_k + 1):
        for rows in combinations(range(m), k):
            for cols in combinations(range(n), k):
                sub = [[matrix[r][c] for c in cols] for r in rows]
                value = det_int(sub)
                if value < 0:
                    value = -value
                if value > best:
                    best = value
                    witness = (rows, cols)
                    if limit is not None and best > limit:
                        return best, witness
    return best, witness


def is_tu(matrix):
    """Return True when every square subdeterminant lies in {0, +-1}."""
    value, _ = max_subdeterminant(matrix, limit=1)
    return value <= 1


def adjacency_masks(n, edges):
    """Return bitmask adjacency lists for a graph on n vertices."""
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def triangles_of(n, edges):
    """Return the sorted vertex triples of every triangle of the graph."""
    adj = adjacency_masks(n, edges)
    triangles = set()
    for u in range(n):
        for v in range(u + 1, n):
            if not (adj[u] >> v) & 1:
                continue
            common = adj[u] & adj[v]
            while common:
                low = common & -common
                w = low.bit_length() - 1
                common ^= low
                if w > v:
                    triangles.add((u, v, w))
    return sorted(triangles)


def triangle_matrix(n, edges):
    """Return the 0/1 incidence matrix between triangles and vertices."""
    triangles = triangles_of(n, edges)
    matrix = []
    for t in triangles:
        row = [0] * n
        for v in t:
            row[v] = 1
        matrix.append(row)
    return matrix


_SUBSET_CACHE = {}


def _subsets(n, k):
    key = (n, k)
    if key not in _SUBSET_CACHE:
        _SUBSET_CACHE[key] = list(combinations(range(n), k))
    return _SUBSET_CACHE[key]


def special_odd_cycles(n, edges, max_k=None, tris=None):
    """Enumerate the special odd cycles of the triangle hypergraph.

    A special odd cycle is an odd sequence of distinct triangles
    T_1..T_k and distinct vertices x_1..x_k with the property that
    T_j contains exactly the two special vertices x_j, x_{j+1}, i.e.
    T_j = {x_j, x_{j+1}, z_j} for a witness z_j outside the x-set.
    Each such cycle yields an odd-cycle submatrix with determinant 2.

    Returns a list of (vertices, triangles) where vertices is the
    cyclic order x_1..x_k and triangles the matching T_1..T_k.
    """
    adj = adjacency_masks(n, edges)
    common = [[adj[u] & adj[v] for v in range(n)] for u in range(n)]
    if tris is None:
        tris = triangles_of(n, edges)
    m = len(tris)
    if m < 3:
        return []
    cycles = []
    kmax = n if max_k is None else min(max_k, n)
    all_mask = (1 << n) - 1
    for k in range(3, kmax + 1, 2):
        if m < k:
            continue
        for subset in _subsets(n, k):
            mask = 0
            for v in subset:
                mask |= 1 << v
            outside = all_mask ^ mask
            witness = {}
            for u in subset:
                for v in subset:
                    if u < v and (adj[u] >> v) & 1 \
                            and common[u][v] & outside:
                        witness[(u, v)] = True
            cycle = _hamiltonian_cycle(subset, witness)
            if cycle is None:
                continue
            x = cycle
            triangle_ids = []
            for j in range(k):
                u, v = x[j], x[(j + 1) % k]
                z = common[u][v] & outside
                z &= -z
                z = z.bit_length() - 1
                t = tuple(sorted((u, v, z)))
                triangle_ids.append(t)
            cycles.append((tuple(x), tuple(triangle_ids)))
    return cycles


def _hamiltonian_cycle(subset, witness):
    """Return a Hamiltonian cycle order of subset in the witness graph."""
    subset = list(subset)
    k = len(subset)
    if k < 3:
        return None
    if k == 3:
        a, b, c = subset
        if witness.get((a, b)) and witness.get((a, c)) \
                and witness.get((b, c)):
            return [a, b, c]
        return None
    degrees = {v: 0 for v in subset}
    for u in subset:
        for v in subset:
            if u < v and witness.get((u, v)):
                degrees[u] += 1
                degrees[v] += 1
    if any(d < 2 for d in degrees.values()):
        return None
    first = subset[0]
    rest = subset[1:]
    for perm in permutations(rest):
        order = [first] + list(perm)
        ok = True
        for j in range(k):
            u, v = order[j], order[(j + 1) % k]
            key = (u, v) if u < v else (v, u)
            if not witness.get(key):
                ok = False
                break
        if ok:
            return order
    return None


def _packing_brute(cycle_masks, index=0, chosen=0):
    """Return the max number of pairwise disjoint cycle masks."""
    best = 0
    for i in range(index, len(cycle_masks)):
        if cycle_masks[i] & chosen:
            continue
        value = 1 + _packing_brute(cycle_masks, i + 1,
                                   chosen | cycle_masks[i])
        if value > best:
            best = value
    return best


def packing_and_transversal(n, cycles):
    """Return (packing, transversal) numbers for special cycle sets.

    The packing number counts special odd cycles whose full triangle
    vertex sets are pairwise disjoint; those combine into a block
    diagonal submatrix with determinant 2^packing. The transversal
    number is the minimum vertex set hitting the special vertex set
    of every cycle; deleting such a set removes all special cycles.
    Brute force, exact for small n.
    """
    cycle_masks = []
    full_masks = []
    for vertices, triangles in cycles:
        mask = 0
        for v in vertices:
            mask |= 1 << v
        cycle_masks.append(mask)
        full = 0
        for t in triangles:
            for v in t:
                full |= 1 << v
        full_masks.append(full)
    packing = _packing_brute(full_masks)
    transversal = None
    for size in range(0, n + 1):
        for subset in combinations(range(n), size):
            mask = 0
            for v in subset:
                mask |= 1 << v
            if all(mask & c for c in cycle_masks):
                transversal = size
                break
        if transversal is not None:
            break
    if transversal is None:
        transversal = n
    return packing, transversal


def clique_number(n, edges):
    """Return the exact clique number of a graph (small n)."""
    adj = adjacency_masks(n, edges)
    best = 0
    for mask in range(1 << n):
        size = bin(mask).count("1")
        if size <= best:
            continue
        ok = True
        remaining = mask
        while remaining:
            low = remaining & -remaining
            v = low.bit_length() - 1
            remaining ^= low
            if adj[v] & mask != mask ^ low:
                ok = False
                break
        if ok:
            best = size
    return best


def graph_stats(n, edges, maxdet_limit=None, matrix=None, cycles=None,
                omega=None):
    """Return the round 4 census statistics for one graph.

    Precomputed triangle matrix, special cycles, and clique number
    may be passed to share work across a census run.
    """
    tris = triangles_of(n, edges)
    m = len(tris)
    if matrix is None:
        matrix = triangle_matrix(n, edges)
    if m == 0:
        return {
            "n": n, "edges": len(edges), "m": 0, "maxdet": 0,
            "omega": clique_number(n, edges) if omega is None else omega,
            "special_cycles": 0,
            "packing": 0, "transversal": 0, "is_tu": True,
        }
    if cycles is None:
        cycles = special_odd_cycles(n, edges, tris=tris)
    if omega is None:
        omega = clique_number(n, edges)
    if maxdet_limit is None:
        maxdet, witness = max_subdeterminant(matrix)
        over = False
    else:
        maxdet, witness = max_subdeterminant(matrix, limit=maxdet_limit)
        over = maxdet > maxdet_limit
    packing, transversal = packing_and_transversal(n, cycles)
    return {
        "n": n, "edges": len(edges), "m": m, "maxdet": maxdet,
        "maxdet_over": over, "omega": omega,
        "special_cycles": len(cycles), "packing": packing,
        "transversal": transversal, "is_tu": maxdet <= 1,
    }


def enumerate_graph_masks(n):
    """Yield edge masks of all graphs on n labeled vertices."""
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    total = 1 << len(pairs)
    for mask in range(total):
        edges = [pairs[i] for i in range(len(pairs))
                 if (mask >> i) & 1]
        yield edges


def edges_from_mask(n, mask):
    """Return the edge list encoded by a graph bitmask."""
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    return [pairs[i] for i in range(len(pairs)) if (mask >> i) & 1]
