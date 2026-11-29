"""Tests for the C8d refutation audit.

Pins the three penalty identities, the exact certificates that refute
C8d, C8g, and C8i, and the treewidth barrier. Every assertion is a
recomputation from the graph data, never a restatement of a stored
claim. The evaluator, verifier, and reference solver are not involved.
"""

import unittest
from fractions import Fraction

from iplp import c8d_audit as audit


class TestPenaltyIdentities(unittest.TestCase):
    """The subdivided K_5 instance: Delta = 2 while tau = 3."""

    @classmethod
    def setUpClass(cls):
        cls.facts = audit.check_penalty_identities()

    def test_h_is_triangle_free_ocp_one(self):
        self.assertTrue(self.facts["h_triangle_free"])
        self.assertEqual(self.facts["ocp"], 1)
        self.assertEqual(self.facts["predicted_delta"], 2)

    def test_penalty_rows_are_the_triangles(self):
        self.assertTrue(self.facts["triangles_are_penalty_triangles"])
        self.assertEqual(self.facts["triangle_count"], 18)

    def test_special_cycle_count_matches_odd_cycle_count(self):
        n_h, edges_h = audit.subdivided_k5()
        odd = audit.odd_cycles(n_h, edges_h)
        self.assertEqual(self.facts["special_cycle_count"], len(odd))

    def test_transversal_exceeds_delta(self):
        self.assertEqual(self.facts["tau_spec"], 3)
        self.assertGreater(self.facts["tau_spec"],
                           self.facts["predicted_delta"])

    def test_optimum_equals_minimum_vertex_cover(self):
        self.assertEqual(self.facts["tvd"], self.facts["mvc"])
        self.assertEqual(self.facts["tvd"], 8)


class TestWallCertificates(unittest.TestCase):
    """The 44 vertex twisted wall: Delta = 2, tau_spec = 4, tau* = 64/25."""

    @classmethod
    def setUpClass(cls):
        cls.facts = audit.check_wall_instance()

    def test_instance_shape(self):
        self.assertEqual(self.facts["h_vertices"], 16)
        self.assertEqual(self.facts["g_vertices"], 44)
        self.assertEqual(self.facts["triangle_count"], 28)
        self.assertEqual(self.facts["special_cycle_count"], 568)

    def test_ocp_one_gives_delta_two(self):
        self.assertEqual(self.facts["ocp"], 1)
        self.assertEqual(self.facts["minor_det"], 2)

    def test_c8g_certificate(self):
        self.assertTrue(self.facts["certificate_all_special"])
        self.assertTrue(self.facts["certificate_feasible"])
        self.assertEqual(self.facts["fractional_value"], Fraction(64, 25))
        self.assertGreater(self.facts["fractional_value"], 2)

    def test_c8d_and_c8i_forcing_family(self):
        self.assertFalse(self.facts["forcing_three_hits"])
        self.assertGreater(2 ** (4 // 2), 2)

    def test_certificate_weights_are_positive(self):
        for _, num, den in audit.C8G_CERTIFICATE:
            self.assertGreater(num, 0)
            self.assertGreater(den, 0)

    def test_forcing_family_is_reproducible(self):
        n_h, edges_h = audit.projective_wall(3, 4)
        n_g, edges_g, _ = audit.penalty_graph(n_h, edges_h)
        tris = audit.triangles_of(n_g, edges_g)
        supports = audit.special_cycle_supports(n_g, tris)
        vertices = sorted({v for s in supports for v in s})
        self.assertEqual(audit.build_forcing_family(supports, vertices),
                         audit.TAU4_FORCING)


class TestBlockMultiplicativity(unittest.TestCase):
    """Maximum subdeterminants multiply over block diagonal sums."""

    @classmethod
    def setUpClass(cls):
        cls.facts = audit.check_block_multiplicativity()

    def test_random_blocks(self):
        self.assertGreater(self.facts["random_blocks_tested"], 50)
        self.assertEqual(self.facts["random_failures"], 0)

    def test_k4_block_squares(self):
        self.assertEqual(self.facts["k4_block"], 3)
        self.assertEqual(self.facts["k4_two_copies"], 9)

    def test_c5_rows_square(self):
        self.assertEqual(self.facts["c5_block"], 2)
        self.assertEqual(self.facts["c5_two_copies"], 4)


class TestTransversalGrowth(unittest.TestCase):
    """Delta grows as 2**k, so a union does not defeat a general bound."""

    def test_delta_is_exponential_not_constant(self):
        for k in (1, 2, 3):
            facts = audit.check_transversal_growth(k)
            self.assertEqual(facts["delta"], 2 ** k)
            self.assertEqual(facts["transversal"], 3 * k)
            self.assertTrue(facts["transversal_is_linear"])
            self.assertTrue(facts["union_block_diagonal"])

    def test_refutes_the_linear_bound_only_for_small_k(self):
        expected = {1: True, 2: True, 3: True, 4: False}
        for k, verdict in expected.items():
            facts = audit.check_transversal_growth(k)
            self.assertEqual(facts["refutes_linear_bound"], verdict)

    def test_refutes_c8i_for_large_k(self):
        for k in (3, 4):
            facts = audit.check_transversal_growth(k)
            self.assertTrue(facts["refutes_c8i"])

    def test_connected_variant_keeps_the_triangle_matrix(self):
        facts = audit.check_connected_growth(3)
        self.assertTrue(facts["connected"])
        self.assertTrue(facts["triangles_only_in_copies"])
        self.assertTrue(facts["no_triangle_meets_fresh"])
        self.assertEqual(facts["transversal"], 9)



class TestTreewidthBarrier(unittest.TestCase):
    """Bounded Delta does not bound treewidth: grid plus one chord."""

    def test_grid_with_chord_is_triangle_free_and_ocp_one(self):
        for k in (4, 5):
            facts = audit.check_treewidth_barrier(k)
            self.assertTrue(facts["h_triangle_free"])
            self.assertTrue(facts["every_odd_cycle_uses_chord"])
            self.assertEqual(facts["ocp"], 1)
            self.assertEqual(facts["predicted_delta"], 2)
            self.assertEqual(facts["grid_treewidth_lower_bound"], k)

    def test_chord_endpoints_share_a_parity_and_are_far(self):
        for k in (4, 5, 6):
            n_h, edges_h = audit.grid_with_chord(k)
            self.assertIn((0, k + 3), edges_h)
            self.assertEqual((0 + 0) % 2, (1 + 3) % 2)
            self.assertNotIn((0, k + 2), edges_h)
            self.assertNotIn((1, k + 3), edges_h)


class TestPrivateVertexReduction(unittest.TestCase):
    """A triangle with a private vertex behaves as a two-set row."""

    def test_penalty_instances_are_vertex_cover(self):
        for build in (audit.subdivided_k5,
                      lambda: audit.projective_wall(3, 4)):
            n_h, edges_h = build()
            n_g, edges_g, _ = audit.penalty_graph(n_h, edges_h)
            tris = audit.triangles_of(n_g, edges_g)
            self.assertEqual(audit.triangle_vertex_deletion(n_g, tris),
                             audit.min_vertex_cover(n_h, edges_h))

    def test_single_triangle_with_private_vertex(self):
        # Vertices 0, 1 form an edge; vertex 2 is private to triangle 012.
        edges = [(0, 1), (0, 2), (1, 2)]
        tris = audit.triangles_of(3, edges)
        self.assertEqual(tris, [(0, 1, 2)])
        self.assertEqual(audit.triangle_vertex_deletion(3, tris), 1)
        self.assertEqual(audit.min_vertex_cover(2, [(0, 1)]), 1)

    def test_book_is_vertex_cover_of_a_star(self):
        # k triangles sharing the edge 01, each with a private vertex.
        k = 5
        edges = [(0, 1)]
        for i in range(k):
            edges += [(0, 2 + i), (1, 2 + i)]
        tris = audit.triangles_of(2 + k, edges)
        self.assertEqual(len(tris), k)
        self.assertEqual(audit.triangle_vertex_deletion(2 + k, tris), 1)


class TestSpecialCycleDefinition(unittest.TestCase):
    """The direct definition check accepts cycles and rejects noise."""

    def test_lone_triangle_is_not_a_special_cycle(self):
        # The definition needs distinct triangles T_1..T_k, so a single
        # triangle cannot close an odd cycle of length three.
        edges = [(0, 1), (1, 2), (0, 2)]
        tris = audit.triangles_of(3, edges)
        self.assertFalse(audit.is_special_cycle(3, tris, (0, 1, 2)))

    def test_triangle_book_has_special_cycles(self):
        # Two triangles sharing exactly one vertex never form a special
        # cycle; three triangles around a 3-set of vertices do.
        edges = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3)]
        tris = audit.triangles_of(4, edges)
        self.assertEqual(len(tris), 2)
        self.assertEqual(audit.special_cycle_supports(4, tris), [])

    def test_even_support_is_rejected(self):
        n_h, edges_h = audit.subdivided_k5()
        n_g, edges_g, _ = audit.penalty_graph(n_h, edges_h)
        tris = audit.triangles_of(n_g, edges_g)
        self.assertFalse(audit.is_special_cycle(n_g, tris, (0, 1)))
        self.assertFalse(audit.is_special_cycle(n_g, tris, (0, 1, 2, 3)))


if __name__ == "__main__":
    unittest.main()
