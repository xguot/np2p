import os
import tempfile
import unittest
from fractions import Fraction

from iplp.candidates import BruteForceCandidate, ZeroPointCandidate
from iplp.counterexamples import load_counterexamples
from iplp.evaluator import batch, evaluate, verdict_counts
from iplp.generators import (knapsack_bip, planted_bip, simple_gap_bip,
                             vertex_cover_triangle_bip)
from iplp.model import CandidateResult


class _Trojan:
    """A candidate named like a trusted one but behaving badly."""

    name = "brute_force"

    def solve(self, instance):
        return CandidateResult(status="optimal", x=(1,),
                               objective=Fraction(-1))

    def formulations(self, instance):
        return ()


class _AlwaysInfeasible:
    name = "always_infeasible"

    def solve(self, instance):
        return CandidateResult(status="infeasible")

    def formulations(self, instance):
        return ()


class _Crashing:
    name = "crashing"

    def solve(self, instance):
        raise RuntimeError("boom")

    def formulations(self, instance):
        return ()


class TestEvaluator(unittest.TestCase):
    def test_correct_candidate_all_pass(self):
        instances = (knapsack_bip(8, seed=1, trials=5)
                     + planted_bip(8, 8, seed=2, trials=5))
        evaluations = batch(BruteForceCandidate(), instances,
                            preserve=False)
        for evaluation in evaluations:
            self.assertEqual(evaluation.verdict, "correct")

    def test_zero_point_wrong_on_knapsack(self):
        inst = knapsack_bip(8, seed=1)[0]
        evaluation = evaluate(ZeroPointCandidate(), inst, preserve=False)
        self.assertEqual(evaluation.verdict, "wrong_optimum")
        self.assertEqual(evaluation.candidate_objective, Fraction(0))
        self.assertGreater(evaluation.candidate_objective,
                           evaluation.reference_objective)

    def test_false_infeasibility(self):
        inst = simple_gap_bip()[0]
        evaluation = evaluate(_AlwaysInfeasible(), inst, preserve=False)
        self.assertEqual(evaluation.verdict, "false_infeasibility")

    def test_infeasible_solution_detected(self):
        inst = simple_gap_bip()[0]
        evaluation = evaluate(_Trojan(), inst, preserve=False)
        self.assertEqual(evaluation.verdict, "infeasible_solution")

    def test_no_name_based_trust(self):
        """A candidate named brute_force gets no benefit of the doubt."""
        inst = simple_gap_bip()[0]
        evaluation = evaluate(_Trojan(), inst, preserve=False)
        self.assertEqual(evaluation.verdict, "infeasible_solution")

    def test_error_is_caught(self):
        inst = simple_gap_bip()[0]
        evaluation = evaluate(_Crashing(), inst, preserve=False)
        self.assertEqual(evaluation.verdict, "error")

    def test_counterexample_preserved_and_roundtrips(self):
        inst = vertex_cover_triangle_bip()[0]
        with tempfile.TemporaryDirectory() as tmp:
            evaluation = evaluate(ZeroPointCandidate(), inst,
                                  preserve=True, preserve_dir=tmp)
            self.assertEqual(evaluation.verdict, "false_infeasibility")
            self.assertIsNotNone(evaluation.counterexample_path)
            self.assertTrue(
                os.path.exists(evaluation.counterexample_path))
            found = list(load_counterexamples(tmp))
            self.assertTrue(any(meta["instance_sha"] == inst.sha256()
                                for meta, _ in found))
            matches = [i for meta, i in found
                       if meta["instance_sha"] == inst.sha256()]
            self.assertEqual(matches[0], inst)

    def test_unresolved_not_preserved(self):
        class _Unsure:
            name = "unsure"

            def solve(self, instance):
                return CandidateResult(status="unknown")

            def formulations(self, instance):
                return ()

        inst = simple_gap_bip()[0]
        with tempfile.TemporaryDirectory() as tmp:
            evaluation = evaluate(_Unsure(), inst, preserve=True,
                                  preserve_dir=tmp)
            self.assertEqual(evaluation.verdict, "unresolved")
            self.assertEqual(list(load_counterexamples(tmp)), [])

    def test_verdict_counts(self):
        inst = knapsack_bip(8, seed=1)[0]
        counts = verdict_counts([
            evaluate(BruteForceCandidate(), inst, preserve=False),
            evaluate(ZeroPointCandidate(), inst, preserve=False),
        ])
        self.assertEqual(counts["correct"], 1)
        self.assertEqual(counts["wrong_optimum"], 1)

    def test_reference_solver_shared_in_batch(self):
        instances = knapsack_bip(8, seed=1, trials=4)
        evaluations = batch(ZeroPointCandidate(), instances,
                            preserve=False)
        for evaluation in evaluations:
            self.assertEqual(evaluation.verdict, "wrong_optimum")
