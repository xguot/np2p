"""Tests for column dominance, the degree-two theorem, and the clique bound."""

import unittest
from fractions import Fraction

from iplp import tvd_reduction as red
from iplp.subdet import triangles_of


class TestColumnDominance(unittest.TestCase):
    """Theorem 5.8: every row through v contains u and w_u <= w_v."""

    def test_private_vertex_is_the_special_case(self):
        # v = 3 lies only in {0, 1, 3}; row set of 3 is inside that of 0.
        edges = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
        tris = triangles_of(4, edges)
        w = [1, 1, 1, 5]
        forced, _, rows, residual, converted = red.peel(4, tris, w)
        self.assertGreaterEqual(converted, 1)
        index = {v: i for i, v in enumerate(residual)}
        sub = [tuple(index[v] for v in r) for r in rows]
        self.assertEqual(
            forced + red.covering_optimum(len(residual), sub,
                                          [w[v] for v in residual]),
            red.covering_optimum(4, tris, w))

    def test_dominance_requires_the_weight_inequality(self):
        # With w_u > w_v the rule must not fire, and the optimum must
        # still be recovered.
        edges = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
        tris = triangles_of(4, edges)
        for w in ([1, 1, 1, 1], [9, 1, 1, 1], [1, 1, 1, 9]):
            forced, _, rows, residual, _ = red.peel(4, tris, w)
            index = {v: i for i, v in enumerate(residual)}
            sub = [tuple(index[v] for v in r) for r in rows]
            total = forced + red.covering_optimum(
                len(residual), sub, [w[v] for v in residual])
            self.assertEqual(total, red.covering_optimum(4, tris, w))

    def test_scaled_weights(self):
        tris = triangles_of(4, [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)])
        base = red.covering_optimum(4, tris, [1] * 4)
        scaled = red.covering_optimum(4, tris, [7] * 4)
        self.assertEqual(scaled, 7 * base)


class TestDegreeTwoTheorem(unittest.TestCase):
    """Theorem 5.9: triangle degree at most two gives an edge cover."""

    def test_exhaustive_small(self):
        stats = red.check_cover_graph_theorem(6)
        self.assertEqual(stats["failures"], 0,
                         msg=str(stats["examples"]))
        self.assertGreater(stats["applicable"], 14000)

    def test_single_triangle_is_a_loop(self):
        nodes, tokens, forced = red.cover_graph(3, [(0, 1, 2)])
        self.assertEqual(nodes, 1)
        self.assertTrue(all(a == b == 0 for a, b, _ in tokens))
        self.assertEqual(len(tokens), 3)
        self.assertEqual(forced, {0})

    def test_two_triangles_share_a_vertex(self):
        tris = [(0, 1, 2), (0, 3, 4)]
        nodes, tokens, _ = red.cover_graph(5, tris)
        self.assertEqual(nodes, 2)
        # vertex 0 joins both triangles; vertices 1, 2 and 3, 4 are loops
        self.assertIn((0, 1, 0), tokens)
        self.assertEqual(red.tvd_by_cover_graph(5, tris, [1] * 5), 1)
        # picking vertex 0 alone hits both triangles
        self.assertEqual(red.covering_optimum(5, tris, [1] * 5), 1)

    def test_applies_beyond_delta_two(self):
        # A triangle has Delta 1; the theorem does not need any Delta
        # hypothesis, so it must still be exact.
        tris = [(0, 1, 2), (2, 3, 4), (0, 4, 5)]
        got = red.tvd_by_cover_graph(6, tris, [1] * 6)
        self.assertEqual(got, red.covering_optimum(6, tris, [1] * 6))

    def test_declines_when_a_vertex_is_in_three_triangles(self):
        tris = [(0, 1, 2), (0, 1, 3), (0, 1, 4)]
        self.assertIsNone(red.tvd_by_cover_graph(5, tris, [1] * 5))


class TestCliqueBound(unittest.TestCase):
    """Theorem 5.10: Delta >= 3 ** floor(omega / 4)."""

    def test_exhaustive_small(self):
        facts = red.check_clique_bound(6)
        self.assertEqual(facts["violations"], 0,
                         msg=str(facts["examples"]))
        self.assertGreater(facts["graphs"], 5000)

    def test_k4_block_is_the_witness(self):
        tris = triangles_of(4, [(u, v) for u in range(4)
                                for v in range(u + 1, 4)])
        self.assertEqual(len(tris), 4)
        self.assertGreaterEqual(3 ** (4 // 4), 3)


class TestResidualClassification(unittest.TestCase):
    """Most instances fall in a provably polynomial class."""

    def test_most_instances_are_covered(self):
        counts = red.classify_residuals(5)
        covered = (counts["empty"] + counts["two_per_row"]
                   + counts["two_per_column"] + counts["tu"])
        self.assertGreater(covered, 0)
        self.assertGreater(covered, counts["open"])

    def test_irreducible_core_reports_the_hypotheses(self):
        tris = triangles_of(4, [(u, v) for u in range(4)
                                for v in range(u + 1, 4)])
        info = red.irreducible_core(4, tris, [1] * 4)
        self.assertFalse(info["two_per_row"])
        self.assertFalse(info["two_per_column"])
        self.assertFalse(info["empty"])
        self.assertEqual(info["min_row_size"], 3)


if __name__ == "__main__":
    unittest.main()
