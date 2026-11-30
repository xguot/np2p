"""Unit tests for target-dependent Subset Sum -> Rational LP Feasibility reductions."""

from fractions import Fraction
import importlib.util
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFIER_PATH = (
    REPO_ROOT
    / "research"
    / "sessions"
    / "20261130T010348Z-subset-sum-lp-feasibility"
    / "verify_subset_sum_lp_feasibility.py"
)

spec = importlib.util.spec_from_file_location("verify_subset_sum_lp_feasibility", VERIFIER_PATH)
mod = importlib.util.module_from_spec(spec)
sys.modules["verify_subset_sum_lp_feasibility"] = mod
spec.loader.exec_module(mod)


class SubsetSumLPFeasibilityTests(unittest.TestCase):
    def test_full_and_half_adder_hulls(self):
        mod.check_lemma_4_1_adder_hulls()

    def test_flow_lp_exactness_on_signed_and_stalled_instances(self):
        sx = mod.ExactSimplexSolver()
        bf = mod.BruteForceSolver()
        for a, t in [
            ((-3, 5, -2), 0),
            ((-4, -6, 10), 3),
            ((1, 3), 2),
            ((2, 3, 4, 7), 8),
            ((2, 3, 4, 7), 9),
        ]:
            ref = bf.solve_ip(mod.subset_sum_to_bip(a, t))
            lp, _ = mod.reduce_subset_sum_flow_lp(a, t)
            res = sx.solve_lp(lp)
            self.assertEqual(ref.status == "optimal", res.status == "optimal")

    def test_carry_hull_counterexample_1_3_t2(self):
        sx = mod.ExactSimplexSolver()
        lp, vmap, _ = mod.build_carry_hull_lp((1, 3), 2)
        res = sx.solve_lp(lp)
        self.assertEqual(res.status, "optimal")
        self.assertEqual(res.x[vmap[("u", 0)]], Fraction(1, 2))
        self.assertEqual(res.x[vmap[("u", 1)]], Fraction(1, 2))

    def test_hybrid_r1_clears_odd_and_even_base_jk(self):
        sx = mod.ExactSimplexSolver()
        for B in (3, 4):
            w_ok = tuple((B**i + B**(2 + j)) for i in range(2) for j in range(2))
            t_j2 = sum(B**u for u in range(4))
            lp_ok, info_ok = mod.build_hybrid_lp(w_ok, t_j2, level=1)
            self.assertEqual(info_ok["unpacked_count"], 4)
            self.assertEqual(sx.solve_lp(lp_ok).status, "optimal")

        for B in (4, 5):
            edges_hall3 = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
            w_no = tuple((B**i + B**(3 + j)) for i, j in edges_hall3)
            t_j3 = sum(B**u for u in range(6))
            lp_no, info_no = mod.build_hybrid_lp(w_no, t_j3, level=1)
            self.assertEqual(info_no["unpacked_count"], 6)
            self.assertEqual(sx.solve_lp(lp_no).status, "infeasible")

    def test_hybrid_r1_carry_entangled_counterexample(self):
        sx = mod.ExactSimplexSolver()
        bf = mod.BruteForceSolver()
        a, t = (2, 3, 4, 7), 8
        self.assertEqual(bf.solve_ip(mod.subset_sum_to_bip(a, t)).status, "infeasible")
        lp, _ = mod.build_hybrid_lp(a, t, level=1)
        res = sx.solve_lp(lp)
        self.assertEqual(res.status, "optimal")
        self.assertTrue(mod.verify_lp_point_exact(lp, res.x))

    def test_tutte_clique_asymptotic_counterexample_r1_and_r2(self):
        _, _, _, lp_d2, wit_d2 = mod.build_tutte_clique_witness(d=2, level=1, materialize_full_lp=True)
        self.assertTrue(mod.verify_lp_point_exact(lp_d2, wit_d2))
        mod.build_tutte_clique_witness(d=4, level=1, materialize_full_lp=False)
        mod.build_tutte_clique_witness(d=6, level=2, materialize_full_lp=False)

    def test_farkas_duality_equivalence(self):
        mod.check_theorem_5_1_farkas_equivalence()


if __name__ == "__main__":
    unittest.main()
