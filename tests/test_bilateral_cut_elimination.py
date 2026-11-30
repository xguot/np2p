"""Unit tests for Bilateral Cut-Grouping and Elimination (BCGE) on Subset Sum."""

import importlib.util
from math import comb
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFIER_PATH = (
    REPO_ROOT
    / "research"
    / "sessions"
    / "20261130T052929Z-bilateral-cut-elimination"
    / "verify_bilateral_cut_elimination.py"
)

spec = importlib.util.spec_from_file_location("verify_bilateral_cut_elimination", VERIFIER_PATH)
mod = importlib.util.module_from_spec(spec)
sys.modules["verify_bilateral_cut_elimination"] = mod
spec.loader.exec_module(mod)


class BilateralCutEliminationTests(unittest.TestCase):
    def test_pruned_flow_middle_cut_identity_minor_and_bcge_collapse(self):
        for k in (2, 4, 6, 12, 16):
            m_half = k // 2
            a_exp, t_exp = mod.make_pruned_flow_blowup_instance(k, live_prime=False)
            status, wit, tel = mod.bcge_solve(a_exp, t_exp)
            self.assertEqual(status, "YES")
            self.assertFalse(tel["entered_phase_5"])
            self.assertLessEqual(tel["max_reduce_state_entries"], 4 * k + 2)
            self.assertEqual(sum(ai * xi for ai, xi in zip(a_exp, wit)), t_exp)
            if k <= 6:
                _, flow_stats = mod.reduce_subset_sum_flow_lp(a_exp, t_exp)
                self.assertGreaterEqual(flow_stats["max_layer_width"], comb(k, m_half))
            if k >= 4:
                a_live, t_live = mod.make_pruned_flow_blowup_instance(k, live_prime=True)
                self.assertLess(a_live[-1], t_live)
                st_l, wit_l, tel_l = mod.bcge_solve(a_live, t_live)
                self.assertEqual(st_l, "YES")
                self.assertFalse(tel_l["entered_phase_5"])
                self.assertEqual(sum(ai * xi for ai, xi in zip(a_live, wit_l)), t_live)

            # Infeasible target q = k - 1
            a_no, t_no = mod.make_pruned_flow_blowup_instance(k, q_mult=k - 1, live_prime=False)
            st_no, wit_no, tel_no = mod.bcge_solve(a_no, t_no)
            self.assertEqual(st_no, "NO")
            self.assertIsNone(wit_no)
            self.assertFalse(tel_no["entered_phase_5"])

    def test_shifted_ternary_fk_collapse(self):
        for k in (2, 3, 4, 5):
            m_base = 3 ** (2 * k + 1) + 1
            a_fk = tuple(m_base + 3**i for i in range(2 * k))
            t_fk = k * m_base + 2 * (3**k)
            st, wit, tel = mod.bcge_solve(a_fk, t_fk)
            self.assertEqual(st, "NO")
            self.assertIsNone(wit)
            self.assertFalse(tel["entered_phase_5"])

    def test_universal_invariant_and_witness_reconstruction(self):
        mod.check_section_3_universal_invariant()

    def test_scalable_dissociated_counterexample_families(self):
        mod.check_section_4_scalable_counterexamples()


if __name__ == "__main__":
    unittest.main()
