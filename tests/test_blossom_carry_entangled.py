"""Unit tests for blossom-style inequalities on carry-entangled Subset Sum."""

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
    / "20261130T031933Z-blossom-carry-entangled"
    / "verify_blossom_carry_entangled.py"
)

spec = importlib.util.spec_from_file_location("verify_blossom_carry_entangled", VERIFIER_PATH)
mod = importlib.util.module_from_spec(spec)
sys.modules["verify_blossom_carry_entangled"] = mod
spec.loader.exec_module(mod)


class BlossomCarryEntangledTests(unittest.TestCase):
    def test_anatomy_and_signed_lift_separator(self):
        mod.check_section_1_and_2_anatomy()

    def test_stationary_hybrid1_failure_and_blossom_recovery(self):
        sx = mod.ExactSimplexSolver()
        for k in range(1, 9):
            wk, tk, lp_h1, wit = mod.stationary_hybrid1_witness_wk(k)
            in_cls, _ = mod.recognize_ec1_class(wk, tk)
            self.assertTrue(in_cls)
            self.assertTrue(mod.verify_lp_point_exact(lp_h1, wit))
            lp_b_full, info_b_full = mod.build_blossom_lp(wk, tk, include_carry_wires=True)
            y_dual = mod.farkas_infeasibility_certificate_wk(lp_b_full, info_b_full, k)
            self.assertTrue(mod.verify_lp_farkas_infeasible_exact(lp_b_full, y_dual))
            if k in (1, 2, 3):
                lp_b_sx = lp_b_full if k == 1 else mod.build_blossom_lp(wk, tk, include_carry_wires=False)[0]
                self.assertEqual(sx.solve_lp(lp_b_sx).status, "infeasible")

    def test_ec1_exactness_yes_and_no(self):
        sx = mod.ExactSimplexSolver()
        bf = mod.BruteForceSolver()
        for a, t in [
            ((2, 3, 4, 7), 8),
            ((2, 3, 4, 7), 7),
            ((2, 3, 4, 7), 6),
            ((2, 4, 5, 7, 9), 8),
            ((2, 4, 5, 7, 9), 11),
            ((-4, 2, 5, 7, 9), 4),
            ((-4, 2, 5, 7, 9), 5),
        ]:
            in_cls, _ = mod.recognize_ec1_class(a, t)
            self.assertTrue(in_cls, f"Expected {(a, t)} in K_{{EC-1}}")
            ref = bf.solve_ip(mod.subset_sum_to_bip(a, t))
            lp_b, _ = mod.build_blossom_lp(a, t, include_carry_wires=False)
            res = sx.solve_lp(lp_b)
            self.assertEqual(ref.status == "optimal", res.status == "optimal")

    def test_boundary_counterexamples_tier1_and_tier2(self):
        mod.check_section_4_boundary_counterexamples()


if __name__ == "__main__":
    unittest.main()
