"""Exact checks for the bounded-subdeterminant limit theorem.

Session 20261129T134900Z-bounded-delta-cannot-capture-np-hardness.

What is checked, all with exact integer arithmetic:
1. The vertex-cover constraint matrix of a graph has maximum absolute
   subdeterminant at least 2^m when the graph contains m vertex-disjoint
   triangles, so the bound is unbounded.
2. It is exactly 2^m on the block-diagonal witness submatrix, and the value is
   even in every nonzero case, because each row has exactly two ones.
3. The Petersen graph has maximum absolute subdeterminant 4 although it is
   triangle-free, so triangles are not the only source of growth.
4. Bipartite graphs give 1 (totally unimodular), non-bipartite give at least 2.
5. Connected variants retain the same lower bound, so connectedness does not
   rescue boundedness.

These are finite checks of an elementary proof, not the proof itself. The
general statements are argued in notes/bounded-delta-limit.md.
"""

from itertools import combinations


def bareiss_det(matrix):
    """Return the determinant exactly, using fraction-free elimination."""
    n = len(matrix)
    if n == 0:
        return 1
    work = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for k in range(n - 1):
        if work[k][k] == 0:
            pivot = next((r for r in range(k + 1, n) if work[r][k] != 0), None)
            if pivot is None:
                return 0
            work[k], work[pivot] = work[pivot], work[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                work[i][j] = (work[i][j] * work[k][k]
                              - work[i][k] * work[k][j]) // previous
        previous = work[k][k]
        for i in range(k + 1, n):
            work[i][k] = 0
    return sign * work[n - 1][n - 1]


def vc_matrix(edges, n_vertices):
    """Edge-vertex 0/1 incidence matrix: one row per edge, two ones each."""
    return [[1 if v in edge else 0 for v in range(n_vertices)] for edge in edges]


def max_subdeterminant(matrix):
    """Return (max |det|, witness rows, witness columns)."""
    rows, cols = len(matrix), len(matrix[0]) if matrix else 0
    best, best_rows, best_cols = 0, (), ()
    for size in range(1, min(rows, cols) + 1):
        for chosen_rows in combinations(range(rows), size):
            for chosen_cols in combinations(range(cols), size):
                sub = [[matrix[r][c] for c in chosen_cols] for r in chosen_rows]
                value = abs(bareiss_det(sub))
                if value > best:
                    best, best_rows, best_cols = value, chosen_rows, chosen_cols
    return best, best_rows, best_cols


def disjoint_triangles(count, connect=False):
    """Return (edges, vertices) for `count` vertex-disjoint triangles."""
    edges = []
    for t in range(count):
        base = 3 * t
        edges.extend([(base, base + 1), (base + 1, base + 2), (base, base + 2)])
    if connect:
        for t in range(count - 1):
            edges.append((3 * t, 3 * (t + 1)))
    return edges, 3 * count


def check_triangle_family():
    for count in range(1, 7):
        edges, vertices = disjoint_triangles(count)
        matrix = vc_matrix(edges, vertices)
        witness_rows = list(range(3 * count))
        sub = [[matrix[r][c] for c in range(vertices)] for r in witness_rows]
        value = abs(bareiss_det(sub))
        assert value == 2 ** count, (count, value, 2 ** count)
        assert value % 2 == 0, count
        print("  m=%d disjoint triangles: witness block determinant %d = 2^%d"
              % (count, value, count))


def check_connected_family():
    for count in range(2, 5):
        edges, vertices = disjoint_triangles(count, connect=True)
        matrix = vc_matrix(edges, vertices)
        sub = [[matrix[r][c] for c in range(vertices)]
               for r in range(3 * count)]
        value = abs(bareiss_det(sub))
        assert value == 2 ** count, (count, value)
        print("  m=%d connected: %d vertices, %d edges, witness determinant %d"
              % (count, vertices, len(edges), value))


def check_petersen():
    petersen = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
                (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
                (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]
    matrix = vc_matrix(petersen, 10)
    value, rows, _ = max_subdeterminant(matrix)
    assert value == 4, value
    triangles = [c for c in combinations(range(10), 3)
                 if all((min(a, b), max(a, b)) in set(petersen)
                        for a, b in combinations(c, 2))]
    assert triangles == [], triangles
    print("  Petersen: %d edges, triangle-free, maximum |subdeterminant| = %d"
          % (len(petersen), value))


def check_bipartite_and_not():
    path = [(0, 1), (1, 2), (2, 3)]
    complete_bipartite = [(i, 3 + j) for i in range(3) for j in range(3)]
    for name, (edges, vertices) in {
            "path P4": (path, 4),
            "K_{3,3}": (complete_bipartite, 6)}.items():
        matrix = vc_matrix(edges, vertices)
        value, _, _ = max_subdeterminant(matrix)
        assert value == 1, (name, value)
        print("  bipartite %-8s: maximum |subdeterminant| = 1 (totally unimodular)"
              % name)
    for name, (edges, vertices) in {
            "K3": ([(0, 1), (1, 2), (0, 2)], 3),
            "C5": ([(i, (i + 1) % 5) for i in range(5)], 5),
            "K5": ([(i, j) for i in range(5) for j in range(i + 1, 5)], 5)}.items():
        matrix = vc_matrix(edges, vertices)
        value, _, _ = max_subdeterminant(matrix)
        assert value == 2, (name, value)
        print("  non-bipartite %-3s: maximum |subdeterminant| = 2" % name)


def check_non_bipartite_witness():
    """Exhaustive: every non-bipartite graph on <= 6 vertices has an odd-cycle
    submatrix with |det| = 2, so Delta >= 2. Also confirm bipartiteness via
    2-colouring, and spot-check Delta = 1 on bipartite graphs.

    A parity shortcut is false and is not used: individual order-1 minors are
    the matrix entries themselves, so odd minors exist in every graph.
    """
    def is_bipartite(edges, n):
        adjacency = {v: [] for v in range(n)}
        for u, v in edges:
            adjacency[u].append(v)
            adjacency[v].append(u)
        colour = {}
        for start in range(n):
            if start in colour:
                continue
            colour[start] = 0
            stack = [start]
            while stack:
                node = stack.pop()
                for nxt in adjacency[node]:
                    if nxt not in colour:
                        colour[nxt] = 1 - colour[node]
                        stack.append(nxt)
                    elif colour[nxt] == colour[node]:
                        return False, None
        return True, colour

    def odd_cycle_from(edges, n):
        """Return the edge list of an odd cycle, or None."""
        adjacency = {v: [] for v in range(n)}
        for index, (u, v) in enumerate(edges):
            adjacency[u].append((v, index))
            adjacency[v].append((u, index))
        parent = {}
        depth = {}
        for start in range(n):
            if start in depth:
                continue
            depth[start] = 0
            parent[start] = None
            stack = [start]
            while stack:
                node = stack.pop()
                for nxt, index in adjacency[node]:
                    if nxt not in depth:
                        depth[nxt] = depth[node] + 1
                        parent[nxt] = (node, index)
                        stack.append(nxt)
                    elif parent[node] is not None and parent[node][0] == nxt:
                        continue
                    else:
                        # back edge
                        path_a, path_b = [], []
                        x, y = node, nxt
                        while x is not None:
                            path_a.append(x)
                            x = parent[x][0] if parent[x] else None
                        while y is not None:
                            path_b.append(y)
                            y = parent[y][0] if parent[y] else None
                        common = next((v for v in path_a if v in path_b), None)
                        if common is None:
                            continue
                        cycle_nodes = []
                        x = node
                        while x != common:
                            cycle_nodes.append(x)
                            x = parent[x][0]
                        cycle_nodes.append(common)
                        y_path = []
                        y = nxt
                        while y != common:
                            y_path.append(y)
                            y = parent[y][0]
                        cycle_nodes.extend(reversed(y_path))
                        if len(cycle_nodes) % 2 == 1:
                            return cycle_nodes
        return None

    checked = 0
    non_bipartite = 0
    for n in range(3, 7):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for mask in range(1 << len(pairs)):
            edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
            checked += 1
            bipartite, _ = is_bipartite(edges, n)
            if bipartite:
                continue
            non_bipartite += 1
            cycle = odd_cycle_from(edges, n)
            assert cycle, (n, edges)
            cyclic_edges = [(cycle[i], cycle[(i + 1) % len(cycle)])
                            for i in range(len(cycle))]
            matrix = [[1 if v in e else 0 for v in cycle] for e in cyclic_edges]
            value = abs(bareiss_det(matrix))
            assert value == 2, (n, edges, cycle, value)
    print("  %d graphs on 3..6 vertices; %d non-bipartite, each with an"
          " odd-cycle minor of |det| 2" % (checked, non_bipartite))

    bipartite_samples = [("P4", [(0, 1), (1, 2), (2, 3)], 4),
                         ("K3,3", [(i, 3 + j) for i in range(3) for j in range(3)], 6),
                         ("C6", [(i, (i + 1) % 6) for i in range(6)], 6)]
    for name, edges, n in bipartite_samples:
        matrix = vc_matrix(edges, n)
        value, _, _ = max_subdeterminant(matrix)
        assert value == 1, (name, value)
    print("  bipartite samples P4, K3,3, C6 all have Delta = 1")


def check_crosscheck_bareiss():
    assert bareiss_det([[1, 1, 0], [1, 0, 1], [0, 1, 1]]) == -2
    assert bareiss_det([[2, 1, 0], [1, 3, 1], [0, 1, 2]]) == 8
    assert bareiss_det([[1, 0], [0, 1]]) == 1
    print("  Bareiss cross-checks: K3 -> -2, a 3x3 matrix -> 8, identity -> 1")


def main():
    print("triangle family (lower bound 2^m):")
    check_triangle_family()
    print("connected variants:")
    check_connected_family()
    print("Petersen graph (growth without triangles):")
    check_petersen()
    print("bipartite versus non-bipartite:")
    check_bipartite_and_not()
    print("non-bipartite witness and bipartite samples:")
    check_non_bipartite_witness()
    print("determinant routine:")
    check_crosscheck_bareiss()
    print("all bounded-subdeterminant checks passed")


if __name__ == "__main__":
    main()
