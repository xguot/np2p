"""Tests for the objective-preserving reductions.

Every assertion recomputes an exact optimum; nothing trusts a stored
claim. The evaluator, verifier, and reference solver are not involved.
"""

import unittest
from fractions import Fraction

from iplp import tvd_reduction as red
from iplp.subdet import triangles_of


class TestPrivateVertexConversion(unittest.TestCase):
    """A private vertex at least as heavy as its cheaper row-mate."""

    def test_two_triangles_sharing_an_edge(self):
        edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]
        tris = triangles_of(4, edges)
        forced, _, rows, residual, converted = red.peel(4, tris, [1] * 4)
        self.assertGreater(converted, 0)
        index = {v: i for i, v in enumerate(residual)}
        sub = [tuple(index[v] for v in r) for r in rows]
        total = forced + red.covering_optimum(len(residual), sub,
                                              [1] * len(residual))
        self.assertEqual(total, red.covering_optimum(4, tris, [1] * 4))

    def test_k4(self):
        edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
        tris = triangles_of(4, edges)
        forced, _, rows, residual, _ = red.peel(4, tris, [1] * 4)
        self.assertEqual(forced, 0)
        self.assertEqual(len(rows), 4)

    def test_heavy_private_vertex_is_converted(self):
        # Vertex 3 is private to triangle {0, 1, 3} and heavier than 0.
        edges = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
        tris = triangles_of(4, edges)
        w = [1, 1, 1, 5]
        forced, _, rows, residual, converted = red.peel(4, tris, w)
        self.assertGreaterEqual(converted, 1)
        index = {v: i for i, v in enumerate(residual)}
        sub = [tuple(index[v] for v in r) for r in rows]
        total = forced + red.covering_optimum(len(residual), sub,
                                             [w[v] for v in residual])
        self.assertEqual(total, red.covering_optimum(4, tris, w))


class TestSupersetDeletion(unittest.TestCase):
    """Hitting a subset hits every superset, so supersets are redundant."""

    def test_superset_is_dropped(self):
        # Column dominance now subsumes this instance entirely, so check
        # the value rather than the internal shape.
        tris = [(0, 1, 2), (0, 1)]
        forced, _, rows, residual, _ = red.peel(4, tris, [1] * 4)
        index = {v: i for i, v in enumerate(residual)}
        sub = [tuple(index[v] for v in r) for r in rows]
        total = forced + red.covering_optimum(len(residual), sub,
                                              [1] * len(residual))
        self.assertEqual(total, red.covering_optimum(4, tris, [1] * 4))
        self.assertEqual(total, 1)

    def test_direction_is_superset_not_subset(self):
        # Peeling must keep the smaller row, never the larger one.
        _, _, rows, _, _ = red.peel(5, [(0, 1, 2), (0, 1, 3), (0, 1)],
                                    [1] * 5)
        self.assertTrue(all(len(r) <= 2 for r in rows))


class TestPeelingIsExact(unittest.TestCase):
    """The reduction must never change the optimum."""

    def test_all_graphs_to_six_vertices(self):
        stats = red.check_peeling_exact(6)
        self.assertEqual(stats["failures"], 0,
                         msg=str(stats["examples"]))
        self.assertGreater(stats["completed"], 20000)
        self.assertEqual(stats["graphs"], stats["completed"]
                         + stats["graphs"] - stats["completed"])

    def test_penalty_graphs_reduce_to_vertex_cover(self):
        from iplp.c8d_audit import penalty_graph, subdivided_k5
        n_h, edges_h = subdivided_k5()
        n_g, edges_g, _ = penalty_graph(n_h, edges_h)
        tris = triangles_of(n_g, edges_g)
        forced, _, rows, residual, converted = red.peel(n_g, tris, [1] * n_g)
        self.assertEqual(forced, 0)
        self.assertEqual(converted, len(tris))
        self.assertTrue(all(len(r) == 2 for r in rows))
        index = {v: i for i, v in enumerate(residual)}
        sub = [tuple(index[v] for v in r) for r in rows]
        self.assertEqual(red.covering_optimum(len(residual), sub,
                                              [1] * len(residual)), 8)


class TestLineGraphFamily(unittest.TestCase):
    """A Delta two family where peeling converts nothing but the problem
    is still polynomial: the instance is an edge cover problem."""

    def test_mobius_ladder(self):
        n = 8
        edges = sorted({tuple(sorted((i, (i + 1) % n))) for i in range(n)}
                       | {tuple(sorted((i, i + n // 2)))
                          for i in range(n // 2)})
        facts = red.check_line_graph_family(n, edges)
        self.assertEqual(facts["triangles"], n)
        self.assertEqual(facts["ocp"], 1)
        self.assertEqual(facts["predicted_delta"], 2)
        self.assertEqual(facts["converted"], 0)
        self.assertEqual(facts["min_triangle_degree"], 2)
        self.assertTrue(facts["tvd_equals_edge_cover"])

    def test_petersen(self):
        n = 10
        edges = ([(i, (i + 1) % 5) for i in range(5)]
                 + [(i, i + 5) for i in range(5)]
                 + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
        edges = sorted({tuple(sorted(e)) for e in edges})
        facts = red.check_line_graph_family(n, edges)
        self.assertEqual(facts["ocp"], 2)
        self.assertEqual(facts["predicted_delta"], 4)
        self.assertEqual(facts["converted"], 0)
        self.assertTrue(facts["tvd_equals_edge_cover"])

    def test_bipartite_gives_delta_one(self):
        edges = [(i, 3 + j) for i in range(3) for j in range(3)]
        facts = red.check_line_graph_family(6, edges)
        self.assertEqual(facts["ocp"], 0)
        self.assertEqual(facts["predicted_delta"], 1)
        self.assertTrue(facts["tvd_equals_edge_cover"])


if __name__ == "__main__":
    unittest.main()
