"""Tests for the core refutation, block decomposition, and bandwidth DP."""

import unittest
from fractions import Fraction

from iplp import tvd_reduction as red
from iplp.c8d_audit import max_subdeterminant, triangles_of
from iplp.tvd_reduction import triangle_matrix


def ring_power(k):
    """Return C_k^2 as (n, edges)."""
    edges = set()
    for i in range(k):
        for d in (1, 2):
            a, b = i, (i + d) % k
            edges.add((min(a, b), max(a, b)))
    return k, sorted(edges)


class TestCoreSizeIsUnbounded(unittest.TestCase):
    """Theorem 5.12: C_k^2 for 3 | k has Delta 2 and is irreducible."""

    def test_c9_is_irreducible_with_delta_two(self):
        n, edges = ring_power(9)
        tris = triangles_of(n, edges)
        self.assertEqual(len(tris), 9)
        _, _, rows, residual, converted = red.peel(n, tris, [1] * n)
        self.assertEqual(converted, 0)
        self.assertEqual(len(residual), 9)
        self.assertTrue(all(len(r) == 3 for r in rows))
        self.assertLessEqual(max_subdeterminant(triangle_matrix(n, tris),
                                                limit=2), 2)

    def test_c12_is_irreducible_with_delta_two(self):
        n, edges = ring_power(12)
        tris = triangles_of(n, edges)
        self.assertEqual(len(tris), 12)
        _, _, rows, residual, converted = red.peel(n, tris, [1] * n)
        self.assertEqual(converted, 0)
        self.assertEqual(len(residual), 12)
        self.assertLessEqual(max_subdeterminant(triangle_matrix(n, tris),
                                                limit=2), 2)

    def test_c7_has_delta_at_least_three(self):
        n, edges = ring_power(7)
        tris = triangles_of(n, edges)
        self.assertGreater(max_subdeterminant(triangle_matrix(n, tris),
                                              limit=2), 2)


class TestBlockDecomposition(unittest.TestCase):
    """Theorem 5.13: Delta multiplies over blocks, TVD is subadditive."""

    def test_exhaustive_small(self):
        stats = red.check_block_multiplicativity(6)
        self.assertEqual(stats["violations"], 0,
                         msg=str(stats["examples"]))
        self.assertGreater(stats["graphs"], 1000)

    def test_two_triangles_sharing_a_cut_vertex(self):
        # 0-1-2 and 0-3-4 share only vertex 0. Both blocks are K_3.
        edges = [(0, 1), (1, 2), (0, 2), (0, 3), (3, 4), (0, 4)]
        n = 5
        tris = triangles_of(n, edges)
        self.assertEqual(len(tris), 2)
        blocks = [b for b in red.block_decomposition(n, edges)
                  if len(b[0]) >= 3]
        self.assertEqual(len(blocks), 2)
        # Delta is the product of the two block values, both 1
        self.assertEqual(max_subdeterminant(triangle_matrix(n, tris)), 1)
        # TVD is 1 (vertex 0 serves both blocks), strictly below the sum 2
        self.assertEqual(red.covering_optimum(n, tris, [1] * n), 1)

    def test_tvd_is_strictly_subadditive(self):
        edges = [(0, 1), (1, 2), (0, 2), (0, 3), (3, 4), (0, 4)]
        n = 5
        tris = triangles_of(n, edges)
        blocks = [b for b in red.block_decomposition(n, edges)
                  if len(b[0]) >= 3]
        total = 0
        for verts, be in blocks:
            bt = triangles_of(len(verts),
                              [(verts.index(u), verts.index(v))
                               for u, v in be])
            total += red.covering_optimum(len(verts), bt, [1] * len(verts))
        self.assertEqual(total, 2)
        self.assertLess(red.covering_optimum(n, tris, [1] * n), total)


class TestBandwidthTheorem(unittest.TestCase):
    """Theorem 5.14: bounded bandwidth gives a polynomial DP."""

    def test_rings_are_exact(self):
        for row in red.check_bandwidth_theorem((7, 8, 9, 12)):
            self.assertTrue(row["ok"], msg=str(row))

    def test_octahedron_is_solved_by_span_dp(self):
        n, edges = ring_power(6)
        tris = triangles_of(n, edges)
        got = red.bandwidth_tvd(n, tris, [1] * n, list(range(n)), 3)
        self.assertEqual(got, red.covering_optimum(n, tris, [1] * n))
        self.assertEqual(got, 2)

    def test_consecutive_check(self):
        n, edges = ring_power(9)
        tris = triangles_of(n, edges)
        self.assertTrue(red.is_consecutive(list(range(n)), tris, 3))
        n6, edges6 = ring_power(6)
        self.assertFalse(red.is_consecutive(list(range(n6)),
                                            triangles_of(n6, edges6), 3))

    def test_dp_is_weight_sensitive(self):
        # Greedy rounding would fail here; the DP must branch.
        n, edges = ring_power(9)
        tris = triangles_of(n, edges)
        w = [1, 5, 1, 5, 1, 5, 1, 5, 1]
        self.assertEqual(red.bandwidth_tvd(n, tris, w, list(range(n)), 3),
                         red.covering_optimum(n, tris, w))


class TestRingAnalyticStructure(unittest.TestCase):
    """The analytic determinant structure of M_k = I + P + P^2."""

    def test_det_and_null_space(self):
        for row in red.check_ring_null_structure((9, 12)):
            self.assertTrue(row["null_ok"])
            self.assertTrue(row["factorization_holds"])
            self.assertEqual(row["maximal_minor"], 1)
            self.assertEqual(row["rank"], row["k"] - 2)

    def test_delta_is_two_or_three_by_residue(self):
        # gcd(k, 3) = 1 gives det 3; 3 | k gives rank k - 2 and Delta 2.
        for row in red.check_ring_theorem((7, 8, 9)):
            self.assertTrue(row["irreducible"], msg=str(row))
            self.assertEqual(row["delta"],
                             2 if row["k"] % 3 == 0 else 3,
                             msg=str(row))

    def test_irreducible_for_all_k_at_least_seven(self):
        for row in red.check_ring_theorem((10, 11)):
            self.assertTrue(row["irreducible"], msg=str(row))
            self.assertEqual(row["delta"], 3, msg=str(row))


class TestChordedRings(unittest.TestCase):
    """C_k^2 plus one chord is a second irreducible bounded-Delta
    family, solved by the guessed-chord DP."""

    def test_chorded_ring_delta_four(self):
        for row in red.check_chorded_rings((7, 8, 9)):
            self.assertEqual(row["converted"], 0, msg=str(row))
            self.assertEqual(row["delta"], 4, msg=str(row))

    def test_guessed_chord_dp_exact(self):
        for row in red.check_chorded_rings((7, 8, 9, 10, 11, 12)):
            self.assertTrue(row["unit"], msg=str(row))
            self.assertTrue(row["random"], msg=str(row))


class TestBandwidthHeadRows(unittest.TestCase):
    """Rows that sit entirely in the head window are validated."""

    def test_unit_row_in_head_is_enforced(self):
        tris = [(0, 1), (2,), (1, 2, 3)]
        got = red.bandwidth_tvd(4, tris, [1, 1, 1, 1], [0, 1, 2, 3], 3)
        self.assertEqual(got, 2)

    def test_unit_row_at_position_zero_is_enforced(self):
        tris = [(0,), (1, 2), (2, 3)]
        got = red.bandwidth_tvd(4, tris, [1, 1, 1, 1], [0, 1, 2, 3], 3)
        self.assertEqual(got, 2)


class TestChordCliqueTheorem(unittest.TestCase):
    """Theorem 5.18: a chord completes a K_4 block of determinant 3."""

    def _chorded(self, k, chords):
        from iplp.c8d_audit import triangles_of

        edges = set()
        for i in range(k):
            for d in (1, 2):
                a, b = i, (i + d) % k
                edges.add((min(a, b), max(a, b)))
        for a, b in chords:
            edges.add((a, b))
        tris = triangles_of(k, sorted(edges))
        return tris, triangle_matrix(k, tris)

    def test_chord_completes_k4_block(self):
        from iplp.c8d_audit import det_int

        tris, m = self._chorded(9, [(0, 3)])
        rows = [tris.index(t) for t in
                ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))]
        sub = [[m[r][c] for c in (0, 1, 2, 3)] for r in rows]
        self.assertEqual(sub, [[1, 1, 1, 0], [1, 1, 0, 1],
                               [1, 0, 1, 1], [0, 1, 1, 1]])
        self.assertEqual(abs(det_int(sub)), 3)

    def test_two_chords_give_block_diagonal_nine(self):
        from iplp.c8d_audit import det_int

        tris, m = self._chorded(12, [(0, 3), (6, 9)])
        rows = [tris.index(t) for t in
                ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3),
                 (6, 7, 8), (6, 7, 9), (6, 8, 9), (7, 8, 9))]
        cols = (0, 1, 2, 3, 6, 7, 8, 9)
        sub = [[m[r][c] for c in cols] for r in rows]
        self.assertEqual(abs(det_int(sub)), 9)


class TestSpanBandwidth(unittest.TestCase):
    """The window DP needs only span, not cyclic intervals."""

    def test_non_interval_rows_qualify(self):
        # {8, 9, 1} is not a cyclic interval in the natural order but
        # lies within the two boundary windows of width 3 for n = 10.
        order = list(range(10))
        self.assertFalse(red.is_consecutive(order, [(8, 9, 1)], 3))
        self.assertTrue(red.within_span(order, [(8, 9, 1)], 3))

    def test_interleaved_order_solves_chorded_rings(self):
        for row in red.check_span_solve_chorded((7, 8, 9, 10, 11, 12)):
            self.assertTrue(row["span_ok"], msg=str(row))
            self.assertTrue(row["unit"], msg=str(row))
            self.assertTrue(row["random"], msg=str(row))

    def test_interleaved_order_solves_multichord_rings(self):
        for row in red.check_span_solve_multichord():
            self.assertTrue(row["span_ok"], msg=str(row))
            self.assertTrue(row["unit"], msg=str(row))
            self.assertTrue(row["random"], msg=str(row))


if __name__ == "__main__":
    unittest.main()
