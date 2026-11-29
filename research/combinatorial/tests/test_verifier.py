import unittest
from fractions import Fraction

from iplp.model import CandidateResult, IPInstance
from iplp.solvers import SolverResult
from iplp.verifier import (classify, is_binary, lp_violation,
                           objective_of, verify_feasible,
                           verify_optimal_claim)


class TestVerifier(unittest.TestCase):
    def setUp(self):
        self.inst = IPInstance(n=2, A=((1, 1),), b=(1,), c=(-1, -1))

    def test_is_binary(self):
        self.assertTrue(is_binary([0, 1]))
        self.assertFalse(is_binary([0.5, 1]))
        self.assertFalse(is_binary([2, 0]))
        self.assertFalse(is_binary(None))
        self.assertFalse(is_binary((0, -1)))

    def test_feasible(self):
        self.assertTrue(verify_feasible(self.inst, [1, 0]))
        self.assertTrue(verify_feasible(self.inst, (0, 0)))
        self.assertFalse(verify_feasible(self.inst, [1, 1]))
        self.assertFalse(verify_feasible(self.inst, [1]))
        self.assertFalse(verify_feasible(self.inst, None))

    def test_optimal_claim(self):
        ok, _ = verify_optimal_claim(self.inst, [1, 0], Fraction(-1))
        self.assertTrue(ok)
        ok, _ = verify_optimal_claim(self.inst, [0, 0], Fraction(0))
        self.assertTrue(ok)
        ok, why = verify_optimal_claim(self.inst, [1, 0], Fraction(0))
        self.assertFalse(ok)
        ok, why = verify_optimal_claim(self.inst, [1, 1], Fraction(-2))
        self.assertFalse(ok)

    def test_objective_of(self):
        self.assertEqual(objective_of(self.inst, (1, 0)), Fraction(-1))

    def test_lp_violation(self):
        lp = self.inst.lp_relaxation()
        self.assertLessEqual(lp_violation(lp, (0.4, 0.4)), 1e-12)
        self.assertGreater(lp_violation(lp, (0.9, 0.9)), 0.5)

    def test_classify(self):
        ref_ok = SolverResult(status="optimal", x=(1, 0),
                              objective=Fraction(-1), is_exact=True)
        ref_inf = SolverResult(status="infeasible", x=None, objective=None,
                               is_exact=True)

        cand_ok = CandidateResult(status="optimal", x=(1, 0),
                                  objective=Fraction(-1))
        self.assertEqual(classify(cand_ok, ref_ok, self.inst), "correct")

        cand_wrong = CandidateResult(status="optimal", x=(0, 0),
                                     objective=Fraction(0))
        self.assertEqual(
            classify(cand_wrong, ref_ok, self.inst), "wrong_optimum")

        cand_infeasible = CandidateResult(status="infeasible")
        self.assertEqual(
            classify(cand_infeasible, ref_ok, self.inst),
            "false_infeasibility")

        cand_bad_x = CandidateResult(status="optimal", x=(1, 1),
                                     objective=Fraction(-2))
        self.assertEqual(
            classify(cand_bad_x, ref_ok, self.inst), "infeasible_solution")

        cand_nonbinary = CandidateResult(status="optimal",
                                         x=(Fraction(1, 2), 0),
                                         objective=Fraction(-1))
        self.assertEqual(
            classify(cand_nonbinary, ref_ok, self.inst),
            "nonbinary_solution")

        cand_claim = CandidateResult(status="optimal", x=(1, 0),
                                     objective=Fraction(0))
        self.assertEqual(
            classify(cand_claim, ref_ok, self.inst),
            "wrong_objective_claim")

        cand_missing = CandidateResult(status="optimal", x=None,
                                       objective=Fraction(-1))
        self.assertEqual(
            classify(cand_missing, ref_ok, self.inst), "missing_solution")

        self.assertEqual(classify(cand_infeasible, ref_inf, self.inst),
                         "correct")
        self.assertEqual(
            classify(cand_ok, ref_inf, self.inst), "inconsistent_reference")
        self.assertEqual(
            classify(cand_bad_x, ref_inf, self.inst), "infeasible_solution")

        cand_unknown = CandidateResult(status="unknown")
        self.assertEqual(
            classify(cand_unknown, ref_ok, self.inst), "unresolved")

        cand_error = CandidateResult(status="error", note="boom")
        self.assertEqual(classify(cand_error, ref_ok, self.inst), "error")
