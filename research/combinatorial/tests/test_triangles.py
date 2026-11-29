"""Tests for the round 4 triangle vertex deletion machinery.

Covers the triangles generator family and the two candidates
(triangle_lp_certifier, triangle_transversal_solver). Verdicts are
always produced by the independent evaluator against the exact brute
force reference, never by trusting candidate code. Soundness is
pinned: the candidates may be unresolved but never wrong.
"""

import unittest

from iplp.candidates import get_candidate
from iplp.evaluator import evaluate, verdict_counts
from iplp.generators import triangle_tvd_bip
from iplp.solvers import BruteForceSolver


class TestTriangleGenerator(unittest.TestCase):

    def test_deterministic(self):
        a = triangle_tvd_bip(n=8, seed=7, trials=2, model="random")
        b = triangle_tvd_bip(n=8, seed=7, trials=2, model="random")
        self.assertEqual(a[0].sha256(), b[0].sha256())
        self.assertEqual(a[1].sha256(), b[1].sha256())

    def test_covering_rows_and_known_optimum(self):
        for model in ("windmill", "chain", "book", "wheel", "ring",
                      "tree", "random", "union"):
            inst = triangle_tvd_bip(n=8, seed=3, trials=1,
                                    model=model)[0]
            self.assertEqual(len(inst.A), inst.m)
            for row, rhs in zip(inst.A, inst.b):
                self.assertEqual(rhs, -1)
                self.assertEqual(sum(1 for v in row if v), 3)
                self.assertTrue(all(v in (0, -1) for v in row))
            self.assertEqual(inst.metadata["known_optimum"],
                             _brute_optimum(inst))

    def test_structured_maxdet_metadata(self):
        wheel = triangle_tvd_bip(n=8, seed=0, model="wheel")[0]
        self.assertEqual(wheel.metadata["max_subdeterminant"], 2)
        self.assertEqual(wheel.metadata["transversal"], 1)
        ring = triangle_tvd_bip(n=8, seed=0, model="ring")[0]
        self.assertEqual(ring.metadata["max_subdeterminant"], 3)
        self.assertEqual(ring.metadata["transversal"], 2)
        windmill = triangle_tvd_bip(n=7, seed=0, model="windmill")[0]
        self.assertEqual(windmill.metadata["max_subdeterminant"], 1)
        self.assertTrue(windmill.metadata["totally_unimodular"])
        self.assertEqual(windmill.metadata["special_cycles"], 0)


def _brute_optimum(instance):
    return BruteForceSolver().solve_ip(instance).objective


class TestTvdCandidates(unittest.TestCase):

    MODELS = ("windmill", "chain", "book", "wheel", "ring", "tree",
              "random", "union", "disjoint_rings")

    def test_lp_certifier_sound_and_strong_on_tu(self):
        for model in self.MODELS:
            for seed in (0, 1, 2):
                inst = triangle_tvd_bip(n=8, seed=seed, trials=1,
                                        model=model)[0]
                candidate = get_candidate("triangle_lp_certifier")
                evaluation = evaluate(candidate, inst, preserve=False)
                self.assertNotIn(evaluation.verdict,
                                 ("wrong_optimum", "false_infeasibility",
                                  "false_optimality"),
                                 f"{model} seed {seed}")
                if inst.metadata.get("totally_unimodular"):
                    self.assertEqual(evaluation.verdict, "correct",
                                     f"{model} seed {seed} should be "
                                     "certified by the LP")

    def test_transversal_solver_exact_on_models(self):
        for model in self.MODELS:
            inst = triangle_tvd_bip(n=8, seed=1, trials=1,
                                    model=model)[0]
            candidate = get_candidate("triangle_transversal_solver")
            evaluation = evaluate(candidate, inst, preserve=False)
            self.assertNotIn(evaluation.verdict,
                             ("wrong_optimum", "false_infeasibility",
                              "false_optimality"), model)
            self.assertEqual(evaluation.verdict, "correct", model)

    def test_candidates_decline_non_covering_instances(self):
        from iplp.generators import random_bip
        inst = random_bip(6, 4, seed=2)[0]
        for name in ("triangle_lp_certifier",
                     "triangle_transversal_solver"):
            candidate = get_candidate(name)
            evaluation = evaluate(candidate, inst, preserve=False)
            self.assertEqual(evaluation.verdict, "unresolved")
            self.assertEqual(evaluation.candidate_status, "unknown")

    def test_batch_random_instances_never_wrong(self):
        for seed in range(4):
            instances = triangle_tvd_bip(n=9, seed=seed, trials=3,
                                         model="random", p=0.4)
            for name in ("triangle_lp_certifier",
                         "triangle_transversal_solver"):
                candidate = get_candidate(name)
                counts = {}
                for inst in instances:
                    evaluation = evaluate(candidate, inst, preserve=False)
                    counts[evaluation.verdict] = \
                        counts.get(evaluation.verdict, 0) + 1
                for bad in ("wrong_optimum", "false_infeasibility",
                            "false_optimality"):
                    self.assertEqual(counts.get(bad, 0), 0,
                                     f"{name} seed {seed} {counts}")

    def test_transversal_solver_solves_k5(self):
        instances = triangle_tvd_bip(n=5, seed=0, trials=1,
                                     model="clique")
        candidate = get_candidate("triangle_transversal_solver")
        counts = verdict_counts([evaluate(candidate, inst,
                                          preserve=False)
                                 for inst in instances])
        self.assertEqual(counts.get("wrong_optimum", 0), 0)
        self.assertEqual(counts["correct"], 1)


if __name__ == "__main__":
    unittest.main()
