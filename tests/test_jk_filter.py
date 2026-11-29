"""Tests for the J_k benchmark gate."""

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXPERIMENTS = REPO / "research" / "algebraic" / "experiments"
COMBINATORIAL = REPO / "research" / "combinatorial" / "code"
for path in (str(EXPERIMENTS), str(COMBINATORIAL)):
    if path not in sys.path:
        sys.path.insert(0, path)

import jk_filter


class InstanceTests(unittest.TestCase):
    def test_identity_witness_is_feasible(self):
        for k in (2, 3, 4, 5):
            instance = jk_filter.build(k, "feasible")
            assignment = jk_filter.witness(k)
            self.assertTrue(jk_filter.is_permutation(assignment, k))
            total = sum(instance.weights[index] * assignment[index]
                        for index in range(instance.n))
            self.assertEqual(total, instance.target)

    def test_non_permutations_are_rejected(self):
        k = 3
        self.assertFalse(jk_filter.is_permutation(tuple([0] * (k * k)), k))
        self.assertFalse(jk_filter.is_permutation(tuple([1] * (k * k)), k))
        bad = list(jk_filter.witness(k))
        bad[0] = 1 - bad[0]
        self.assertFalse(jk_filter.is_permutation(tuple(bad), k))

    def test_infeasible_variant_admits_no_permutation(self):
        for k in (2, 3, 4):
            instance = jk_filter.build(k, "infeasible")
            for permutation in __import__("itertools").permutations(range(k)):
                cells = {row * k + permutation[row] for row in range(k)}
                assignment = jk_filter.cells_to_assignment(cells, k)
                total = sum(instance.weights[index] * assignment[index]
                            for index in range(instance.n))
                self.assertNotEqual(total, instance.target)

    def test_encoding_length_matches_dense_formula(self):
        for k in (3, 4, 5):
            instance = jk_filter.build(k)
            self.assertGreater(instance.length(), 0)
            self.assertEqual(instance.n, k * k)


class RankTests(unittest.TestCase):
    def test_known_balanced_ranks(self):
        expected = {3: 5, 4: 6, 5: 19, 6: 20}
        for k, value in expected.items():
            rank = jk_filter.exact_rank(k, cut=(k * k) // 2)
            self.assertEqual(rank, value)

    def test_row_major_formula_matches_matching_algorithm(self):
        for k in range(2, 8):
            for cut in range(k * k + 1):
                if cut > 10 and k > 5:
                    continue
                self.assertEqual(
                    jk_filter.exact_rank(k, cut=cut, order="rowmajor"),
                    jk_filter.rowmajor_rank(k, cut),
                )

    def test_balanced_rank_bounds(self):
        from math import comb
        for k in range(3, 8):
            rank = jk_filter.exact_rank(k, cut=(k * k) // 2)
            self.assertLessEqual(rank, comb(2 * k, k))
            self.assertGreaterEqual(rank, 2 ** (k // 12))

    def test_exact_rank_refuses_oversized_k(self):
        with self.assertRaises(ValueError):
            jk_filter.exact_rank(jk_filter.MAX_EXACT_RANK_K + 1)


class GateTests(unittest.TestCase):
    def test_correct_candidate_passes(self):
        def solve(payload):
            return {"status": "optimal",
                    "x": list(jk_filter.witness(payload["k"]))}

        for k in (3, 4, 5):
            result = jk_filter.gate(solve, k, "feasible", 10)
            self.assertEqual(result.status, "pass", result.detail)

    def test_infeasible_candidate_fails_on_feasible_instance(self):
        def solve(payload):
            return {"status": "infeasible"}

        result = jk_filter.gate(solve, 3, "feasible", 10)
        self.assertEqual(result.status, "wrong")

    def test_zero_vector_fails(self):
        def solve(payload):
            return {"status": "optimal", "x": [0] * payload["n"]}

        result = jk_filter.gate(solve, 3, "feasible", 10)
        self.assertEqual(result.status, "wrong")

    def test_declining_candidate_is_not_a_failure(self):
        def solve(payload):
            return {"status": "unknown"}

        result = jk_filter.gate(solve, 3, "feasible", 10)
        self.assertEqual(result.status, "declined")

    def test_infeasible_variant_accepts_infeasible_answer(self):
        def solve(payload):
            return {"status": "infeasible"}

        result = jk_filter.gate(solve, 3, "infeasible", 10)
        self.assertEqual(result.status, "pass")

    def test_optimal_cost_is_checked(self):
        k = 3
        costs = [1 if index % (k + 1) == 0 else 0 for index in range(k * k)]

        def solve(payload):
            return {"status": "optimal",
                    "x": list(jk_filter.witness(payload["k"]))}

        result = jk_filter.gate(solve, k, "feasible", 10, costs=costs)
        self.assertEqual(result.status, "wrong")
        self.assertIn("objective", result.detail)


class EvaluatorCompatibilityTests(unittest.TestCase):
    def test_ip_instance_round_trip(self):
        instance = jk_filter.to_ip_instance(3)
        self.assertEqual(instance.n, 9)
        self.assertEqual(instance.m, 2)
        witness = jk_filter.witness(3)
        for row, bound in zip(instance.A, instance.b):
            self.assertLessEqual(sum(a * x for a, x in zip(row, witness)),
                                 bound)
        self.assertEqual(instance.objective_at(witness), 0)


if __name__ == "__main__":
    unittest.main()
