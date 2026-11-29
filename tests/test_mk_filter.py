"""Tests for the M_k non-bipartite matching gate and the adaptive probe."""

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXPERIMENTS = REPO / "research" / "algebraic" / "experiments"
COMBINATORIAL = REPO / "research" / "combinatorial" / "code"
for path in (str(EXPERIMENTS), str(COMBINATORIAL)):
    if path not in sys.path:
        sys.path.insert(0, path)

import mk_filter
import probe_jk_adaptive


class InstanceTests(unittest.TestCase):
    def test_pairing_witness_is_a_perfect_matching(self):
        for k in (3, 4, 5, 6):
            instance = mk_filter.build(k)
            assignment = mk_filter.witness(k)
            self.assertTrue(mk_filter.is_perfect_matching(assignment, k),
                            f"pairing is not a matching at k={k}")
            total = sum(instance.weights[index] * assignment[index]
                        for index in range(instance.n))
            self.assertEqual(total, instance.target)

    def test_no_carry_digits_characterise_matchings(self):
        k = 3
        instance = mk_filter.build(k)
        for mask in range(1 << instance.n):
            assignment = tuple((mask >> index) & 1
                               for index in range(instance.n))
            total = sum(instance.weights[index] * assignment[index]
                        for index in range(instance.n))
            self.assertEqual(total == instance.target,
                             mk_filter.is_perfect_matching(assignment, k),
                             f"digit test disagrees at mask={mask}")

    def test_infeasible_variant_has_no_perfect_matching(self):
        import itertools
        for k in (3, 4, 5):
            instance = mk_filter.build(k, "infeasible")
            edges = instance.edges
            index_of = {edge: position for position, edge in enumerate(edges)}
            for permutation in itertools.permutations(range(2 * k)):
                cells = {tuple(sorted((permutation[2 * s],
                                       permutation[2 * s + 1])))
                         for s in range(k)}
                if len(cells) != k:
                    continue
                total = sum(instance.weights[index_of[cell]] for cell in cells)
                self.assertNotEqual(total, instance.target)

    def test_complete_graph_has_odd_cycles(self):
        k = 3
        instance = mk_filter.build(k)
        self.assertEqual(instance.vertices, 6)
        self.assertEqual(instance.n, 15)
        self.assertGreater(instance.length(), 0)

    def test_build_rejects_small_k(self):
        with self.assertRaises(ValueError):
            mk_filter.build(2)


class RankTests(unittest.TestCase):
    def test_known_ranks(self):
        expected = {
            (3, 6): 10,
            (4, 12): 38,
            (5, 20): 126,
            (6, 30): 452,
        }
        for (k, cut), value in expected.items():
            order_list = mk_filter.order_indices(k, "splitclique")
            rank = mk_filter.exact_rank(k, cut=cut, order_list=order_list)
            self.assertEqual(rank, value)

    def test_rank_is_bounded_by_even_subsets(self):
        for k in (3, 4, 5):
            order_list = mk_filter.order_indices(k, "splitclique")
            for cut in range(0, mk_filter.build(k).n + 1, 3):
                rank = mk_filter.exact_rank(k, cut=cut, order_list=order_list)
                self.assertLessEqual(rank, 1 << (2 * k - 1))

    def test_rank_at_zero_and_full_cut_is_one(self):
        for k in (3, 4):
            order_list = mk_filter.order_indices(k, "rowmajor")
            self.assertEqual(
                mk_filter.exact_rank(k, cut=0, order_list=order_list), 1)
            self.assertEqual(
                mk_filter.exact_rank(k, cut=mk_filter.build(k).n,
                                     order_list=order_list), 1)

    def test_block_lower_bound_matches_splitclique(self):
        for k in range(3, 10):
            order_list = mk_filter.order_indices(k, "splitclique")
            cut = k * (k - 1)
            rank = mk_filter.exact_rank(k, cut=cut, order_list=order_list)
            lower, count = mk_filter.rank_lower_bound(k, order_list, cut)
            self.assertEqual(lower, 1 << (k // 2))
            self.assertEqual(count, k // 2)
            self.assertLessEqual(lower, rank)

    def test_exact_rank_refuses_oversized_k(self):
        with self.assertRaises(ValueError):
            mk_filter.exact_rank(mk_filter.MAX_EXACT_RANK_K + 1)


class BlossomTests(unittest.TestCase):
    def test_half_integral_point_satisfies_degrees(self):
        for k in range(3, 9):
            data = mk_filter.check_blossom_certificate(k)
            self.assertTrue(data["degree_satisfied"])
            self.assertEqual(data["boundary_weight"], 0)

    def test_blossom_inequality_is_violated(self):
        for k in range(3, 8):
            data = mk_filter.check_blossom_certificate(k)
            self.assertTrue(data["blossom_violated"])

    def test_support_has_no_perfect_matching(self):
        for k in range(3, 8):
            data = mk_filter.check_blossom_certificate(k)
            self.assertFalse(data["support_has_perfect_matching"])

    def test_integrality_gap_is_strict(self):
        for k in range(3, 8):
            data = mk_filter.check_blossom_certificate(k)
            self.assertTrue(data["integrality_gap"])
            self.assertEqual(data["integer_cost"] - data["fractional_cost"], 1)


class GateTests(unittest.TestCase):
    def test_correct_candidate_passes(self):
        def solve(payload):
            return {"status": "optimal",
                    "x": list(mk_filter.witness(payload["k"]))}

        for k in (3, 4, 5):
            result = mk_filter.gate(solve, k, "feasible", 20)
            self.assertEqual(result.status, "pass", result.detail)

    def test_lp_support_fails_the_gate(self):
        """An answer built from the degree-LP support is rejected.

        The half-integral point of the degree relaxation is feasible for every
        degree constraint but its support is six triangle edges with no
        perfect matching. A candidate that trusts the relaxation therefore
        fails the gate, which is exactly the difference between M_k and J_k.
        """
        def solve(payload):
            k = payload["k"]
            point = mk_filter.blossom_certificate(k)
            support = {index for index, value in point.items()
                       if value > 0 and index not in _tail(point, k)}
            return {"status": "optimal",
                    "x": [1 if index in support else 0
                          for index in range(payload["n"])]}

        def _tail(point, k):
            edges = mk_filter.complete_edges(k)
            return {index for index in point
                    if all(vertex >= 6 for vertex in edges[index])}

        result = mk_filter.gate(solve, 4, "feasible", 20)
        self.assertEqual(result.status, "wrong")
        self.assertIn("perfect matching", result.detail)

    def test_declining_candidate_is_not_a_failure(self):
        def solve(payload):
            return {"status": "unknown"}

        result = mk_filter.gate(solve, 3, "feasible", 10)
        self.assertEqual(result.status, "declined")

    def test_infeasible_answer_accepted_only_on_infeasible_variant(self):
        def solve(payload):
            return {"status": "infeasible"}

        self.assertEqual(mk_filter.gate(solve, 3, "infeasible", 10).status,
                         "pass")
        self.assertEqual(mk_filter.gate(solve, 3, "feasible", 10).status,
                         "wrong")

    def test_optimal_cost_is_checked(self):
        k = 4
        costs = [1] * mk_filter.build(k).n

        def solve(payload):
            return {"status": "optimal",
                    "x": list(mk_filter.witness(payload["k"]))}

        result = mk_filter.gate(solve, k, "feasible", 20, costs=costs)
        self.assertEqual(result.status, "pass")

    def test_minimum_cost_matching_matches_brute_force(self):
        import itertools
        k = 3
        costs = list(range(mk_filter.build(k).n))
        best = None
        edges = mk_filter.complete_edges(k)
        index_of = {edge: position for position, edge in enumerate(edges)}
        for permutation in itertools.permutations(range(2 * k)):
            cells = {tuple(sorted((permutation[2 * s], permutation[2 * s + 1])))
                     for s in range(k)}
            if len(cells) != k:
                continue
            value = sum(costs[index_of[cell]] for cell in cells)
            if best is None or value < best:
                best = value
        self.assertEqual(mk_filter.minimum_cost_matching(k, costs), best)


class AdaptiveProbeTests(unittest.TestCase):
    def test_hall_detects_infeasibility_at_the_root(self):
        for k in range(3, 8):
            nodes, found, capped = probe_jk_adaptive.search(
                k, "infeasible", "static", 100_000, hall=True)
            self.assertFalse(capped)
            self.assertFalse(found)
            self.assertEqual(nodes, 1)

    def test_static_search_finds_the_feasible_witness(self):
        for k in range(3, 7):
            nodes, found, capped = probe_jk_adaptive.search(
                k, "feasible", "static", 100_000)
            self.assertTrue(found)
            self.assertFalse(capped)

    def test_infeasible_search_grows_faster_than_quadratic(self):
        counts = []
        for k in range(4, 8):
            nodes, found, capped = probe_jk_adaptive.search(
                k, "infeasible", "static", 2_000_000)
            self.assertFalse(found)
            self.assertFalse(capped)
            counts.append(nodes)
        for index in range(1, len(counts)):
            self.assertGreater(counts[index] / counts[index - 1], 2.0)

    def test_adaptive_heuristics_do_not_collapse_the_infeasible_search(self):
        for k in (5, 6):
            static, _, _ = probe_jk_adaptive.search(
                k, "infeasible", "static", 2_000_000)
            mrv, _, _ = probe_jk_adaptive.search(
                k, "infeasible", "mrv", 2_000_000)
            self.assertGreater(mrv, static / 4)


class EvaluatorCompatibilityTests(unittest.TestCase):
    def test_ip_instance_round_trip(self):
        instance = mk_filter.to_ip_instance(3)
        self.assertEqual(instance.n, 15)
        self.assertEqual(instance.m, 2)
        witness = mk_filter.witness(3)
        for row, bound in zip(instance.A, instance.b):
            self.assertLessEqual(sum(a * x for a, x in zip(row, witness)),
                                 bound)
        self.assertEqual(instance.objective_at(witness), 0)


if __name__ == "__main__":
    unittest.main()
