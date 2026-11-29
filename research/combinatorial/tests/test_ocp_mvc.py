"""Tests for bounded odd cycle packing vertex cover machinery."""

import unittest

from iplp import ocp_mvc as om
from iplp.c8d_audit import min_vertex_cover, penalty_graph, triangles_of
from iplp.subdet import enumerate_graph_masks


class TestBipartiteMvc(unittest.TestCase):
    """Konig: bipartite vertex cover equals maximum matching."""

    def test_matches_brute_force(self):
        for n in range(2, 6):
            for edges in enumerate_graph_masks(n):
                if om.is_bipartite(n, edges) is None:
                    continue
                got = om.min_vertex_cover_bipartite(n, edges)
                self.assertEqual(got, min_vertex_cover(n, edges),
                                 msg=f"n={n} edges={edges}")


class TestMvcViaOct(unittest.TestCase):
    """The transversal identity is exact on every small graph."""

    def test_exact_on_all_graphs_to_six(self):
        stats = om.check_mvc_via_oct(n_max=6)
        self.assertEqual(stats["failures"], 0, msg=str(stats["examples"]))
        self.assertEqual(stats["graphs"], 33861)

    def test_k5_needs_three_for_oct(self):
        edges = [(u, v) for u in range(5) for v in range(u + 1, 5)]
        self.assertEqual(len(om.minimum_oct(5, edges)), 3)
        self.assertEqual(om.mvc_via_oct(5, edges,
                                        set(om.minimum_oct(5, edges))), 4)


class TestOcpOctCensus(unittest.TestCase):
    """Reed's theorem at packing one: the census constant is three."""

    def test_ocp_one_implies_oct_at_most_three(self):
        census = om.census_ocp_oct(n_max=6)
        self.assertEqual(census["worst_oct"], 3, msg=str(census))
        self.assertGreater(census["ocp1_graphs"], 20000)

    def test_bounded_ocp_solver_matches_brute_force(self):
        for n in range(2, 6):
            for edges in enumerate_graph_masks(n):
                if om.odd_cycle_packing(n, edges) != 1:
                    continue
                got = om.mvc_bounded_ocp(n, edges, cap=3)
                self.assertEqual(got, min_vertex_cover(n, edges),
                                 msg=f"n={n} edges={edges}")


class TestPenaltyTractability(unittest.TestCase):
    """The penalty family is polynomial at fixed Delta via Reed."""

    def test_penalty_link_exact(self):
        stats = om.check_penalty_tractability(n_max=5, seed=0)
        self.assertEqual(stats["failures"], 0, msg=str(stats["examples"]))
        self.assertEqual(stats["graphs"], 450)

    def test_subdivided_k5_is_covered(self):
        from iplp.c8d_audit import subdivided_k5

        n, edges = subdivided_k5()
        n_g, edges_g, _ = penalty_graph(n, edges)
        tris = triangles_of(n_g, edges_g)
        self.assertEqual(om.odd_cycle_packing(n, edges), 1)
        self.assertEqual(
            om.mvc_via_oct(n, edges, set(om.minimum_oct(n, edges))),
            min_vertex_cover(n, edges))
        from iplp.c8d_audit import triangle_vertex_deletion

        self.assertEqual(triangle_vertex_deletion(n_g, tris),
                         min_vertex_cover(n, edges))


if __name__ == "__main__":
    unittest.main()
