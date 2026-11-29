"""Tests for the round 4 exact determinant and structure analysis.

The numeric assertions encode hand-verified mathematics and the
round 4 structural theorems: cycle matrices have determinant 2 for
odd length and 0 for even length, the triangle ring C_k^2 has
determinant 3 for k not divisible by 3, clique faces give J - I with
determinant +-(k - 1), and special odd cycles are exactly the
determinant-2 obstructions.
"""

import unittest

from iplp.subdet import (clique_number, det_by_permutation, det_int,
                         enumerate_graph_masks, graph_stats, is_tu,
                         max_subdeterminant, packing_and_transversal,
                         special_odd_cycles, triangle_matrix,
                         triangles_of)


def cycle_matrix(k):
    """The k x k 0/1 matrix with ones at (i, i) and (i, i + 1)."""
    return [[1 if j in (i, (i + 1) % k) else 0 for j in range(k)]
            for i in range(k)]


def ring_graph(k):
    """The square of a cycle: triangles {i, i + 1, i + 2} mod k."""
    return [(i, (i + 1) % k) for i in range(k)] + \
           [(i, (i + 2) % k) for i in range(k)]


def wheel_graph(r):
    """Hub 0 joined to every rim vertex of a cycle of length r."""
    return [(0, i) for i in range(1, r + 1)] + \
           [(i, i + 1) for i in range(1, r)] + [(r, 1)]


class TestBareiss(unittest.TestCase):

    def test_matches_permutation_expansion(self):
        cases = [
            [[1, 1, 0], [0, 1, 1], [1, 0, 1]],
            [[1, 1, 1, 0], [0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1]],
            [[2, -1, 0, 1], [0, 3, 1, -1], [1, 1, -2, 0], [0, 0, 1, 4]],
        ]
        for matrix in cases:
            with self.subTest(matrix=matrix):
                self.assertEqual(det_int(matrix),
                                 det_by_permutation(matrix))

    def test_singular_and_zero(self):
        self.assertEqual(det_int([[1, 1], [2, 2]]), 0)
        self.assertEqual(det_int([[1, 0, 0], [0, 0, 0], [1, 1, 1]]), 0)
        self.assertEqual(det_int([[5]]), 5)
        self.assertEqual(det_int([]), 1)

    def test_cycle_determinants(self):
        for k in range(3, 9):
            expected = 2 if k % 2 == 1 else 0
            self.assertEqual(det_int(cycle_matrix(k)), expected,
                             f"cycle length {k}")

    def test_ring_determinants(self):
        for k in range(4, 12):
            expected = 0 if k % 3 == 0 else 3
            consecutive = [[1 if j in (i, (i + 1) % k, (i + 2) % k)
                            else 0 for j in range(k)]
                           for i in range(k)]
            self.assertEqual(det_int(consecutive), expected,
                             f"ring length {k}")

    def test_odd_ring_triangle_matrix_is_consecutive(self):
        for k in (7, 9, 11, 13):
            self.assertEqual(
                abs(det_int(triangle_matrix(k, ring_graph(k)))),
                0 if k % 3 == 0 else 3,
                f"odd ring length {k}")

    def test_clique_face_determinants(self):
        for k in range(4, 8):
            faces = []
            for i in range(k):
                face = [1] * k
                face[i] = 0
                faces.append(face)
            self.assertEqual(abs(det_int(faces)), k - 1,
                             f"clique size {k}")

    def test_odd_cycle_submatrix_means_not_tu(self):
        self.assertEqual(max_subdeterminant(cycle_matrix(5))[0], 2)
        self.assertFalse(is_tu(cycle_matrix(5)))
        self.assertTrue(is_tu(cycle_matrix(4)))


class TestTriangles(unittest.TestCase):

    def test_triangles_of(self):
        edges = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3)]
        self.assertEqual(triangles_of(4, edges), [(0, 1, 2), (0, 1, 3)])

    def test_triangle_free(self):
        self.assertEqual(triangles_of(4, [(0, 1), (1, 2), (2, 3)]), [])


class TestSpecialCycles(unittest.TestCase):

    def test_single_triangle_no_cycle(self):
        edges = [(0, 1), (1, 2), (0, 2)]
        self.assertEqual(special_odd_cycles(3, edges), [])

    def test_k4_has_special_cycle(self):
        edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        cycles = special_odd_cycles(4, edges)
        self.assertTrue(cycles)
        for vertices, triangles in cycles:
            self.assertEqual(len(vertices), len(triangles))
            self.assertEqual(len(vertices) % 2, 1)
            for j, t in enumerate(triangles):
                self.assertEqual(
                    set(t) & set(vertices),
                    {vertices[j], vertices[(j + 1) % len(vertices)]})

    def test_windmill_has_no_cycle(self):
        edges = [(0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (3, 4),
                 (0, 5), (0, 6), (5, 6)]
        self.assertEqual(special_odd_cycles(7, edges), [])

    def test_wheel_odd_rim_has_special_cycle(self):
        edges = wheel_graph(5)
        cycles = special_odd_cycles(6, edges)
        self.assertTrue(cycles)
        self.assertEqual(max_subdeterminant(triangle_matrix(6, edges))[0],
                         2)

    def test_wheel_even_rim_balanced_and_tu(self):
        edges = wheel_graph(4)
        self.assertEqual(special_odd_cycles(5, edges), [])
        self.assertTrue(is_tu(triangle_matrix(5, edges)))

    def test_ring_cycles(self):
        edges = ring_graph(7)
        cycles = special_odd_cycles(7, edges)
        self.assertTrue(cycles)
        stats = graph_stats(7, edges)
        self.assertEqual(stats["maxdet"], 3)
        self.assertEqual(stats["transversal"], 2)
        self.assertEqual(stats["packing"], 1)

    def test_ring6_two_disjoint_cycles(self):
        edges = ring_graph(6)
        cycles = special_odd_cycles(6, edges)
        packing, transversal = packing_and_transversal(6, cycles)
        self.assertEqual(packing, 1)
        self.assertEqual(transversal, 2)
        stats = graph_stats(6, edges)
        self.assertEqual(stats["maxdet"], 2)

    def test_k4_packing_and_transversal(self):
        edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        cycles = special_odd_cycles(4, edges)
        packing, transversal = packing_and_transversal(4, cycles)
        self.assertEqual(packing, 1)
        self.assertEqual(transversal, 2)
        self.assertEqual(clique_number(4, edges), 4)


class TestCensusInvariants(unittest.TestCase):
    """The proven round 4 theorems hold on every graph up to n = 5.

    K_4 forces determinant 3, so omega >= 4 implies maxdet >= 3.
    Packing bound: special cycles with pairwise disjoint triangle
    vertex sets combine block-diagonally, so 2^packing <= maxdet.
    A special odd cycle always witnesses a determinant-2 submatrix,
    so special cycles exist only when maxdet >= 2. The empirical
    conjecture check (no special cycle implies TU) is also asserted
    and verified exhaustively here for n <= 5.
    """

    def test_all_graphs_n5(self):
        for edges in enumerate_graph_masks(5):
            stats = graph_stats(5, edges)
            if stats["omega"] >= 4:
                self.assertGreaterEqual(stats["maxdet"], 3)
            self.assertLessEqual(1 << stats["packing"],
                                 max(stats["maxdet"], 1))
            if stats["special_cycles"] == 0:
                self.assertLessEqual(stats["maxdet"], 1)
            else:
                self.assertGreaterEqual(stats["maxdet"], 2)


if __name__ == "__main__":
    unittest.main()


class TestCompositionLemma(unittest.TestCase):
    """Theorem 9.9: block upper triangular determinants compose."""

    def test_two_block_composition(self):
        from random import Random
        from iplp.subdet import det_int
        rng = Random(7)
        for _ in range(200):
            k1, k2 = rng.randint(1, 4), rng.randint(1, 4)
            b1 = [[rng.randint(0, 1) for _ in range(k1)]
                  for _ in range(k1)]
            b2 = [[rng.randint(0, 1) for _ in range(k2)]
                  for _ in range(k2)]
            d1, d2 = det_int(b1), det_int(b2)
            if d1 == 0 or d2 == 0:
                continue
            upper = [[rng.randint(0, 1) for _ in range(k2)]
                     for _ in range(k1)]
            zero = [[0] * k1 for _ in range(k2)]
            matrix = [b1[i] + upper[i] for i in range(k1)] + \
                     [zero[i] + b2[i] for i in range(k2)]
            self.assertEqual(det_int(matrix), d1 * d2)

    def test_c6sq_chain_composition(self):
        from iplp.subdet import det_int, triangle_matrix
        edges = []
        for r in range(4):
            base = 4 * r
            for i in range(6):
                edges.append((base + i, base + (i + 1) % 6))
                edges.append((base + i, base + (i + 2) % 6))
        matrix = triangle_matrix(18, edges)
        witness = [(0, 1, 2), (0, 4, 5), (1, 3, 5), (2, 3, 4),
                   (4, 6, 8), (5, 6, 7)]
        cols1 = [0, 1, 2, 4, 5, 6]
        row_index = {tuple(sorted(t)): i for i, t in
                     enumerate([tuple(j for j, v in enumerate(row) if v)
                                for row in matrix])}
        rows1 = [row_index[tuple(sorted(t))] for t in witness]
        rows2 = [row_index[tuple(sorted(v + 8 for v in t))]
                 for t in witness]
        cols2 = [c + 8 for c in cols1]
        sub = [[matrix[r][c] for c in cols1 + cols2]
               for r in rows1 + rows2]
        self.assertEqual(det_int(sub), 16)
