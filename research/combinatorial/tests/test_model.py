import json
import os
import tempfile
import unittest
from fractions import Fraction

from iplp.model import (CandidateResult, Formulation, IPInstance,
                        LPInstance)


class TestIPInstance(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            IPInstance(n=2, A=((1,),), b=(1,), c=(0, 0))
        with self.assertRaises(ValueError):
            IPInstance(n=2, A=((1, 0),), b=(1,), c=(0,))
        with self.assertRaises(ValueError):
            IPInstance(n=2, A=((1, 0),), b=(1, 2), c=(0, 0))

    def test_rational_normalization(self):
        inst = IPInstance.from_rational(
            n=2,
            A=[[Fraction(1, 2), Fraction(1, 3)],
               [Fraction(-1, 4), Fraction(1)]],
            b=[Fraction(1), Fraction(1, 2)],
            c=[Fraction(1, 2), Fraction(1, 3)],
        )
        self.assertEqual(inst.A, ((6, 4), (-3, 12)))
        self.assertEqual(inst.b, (12, 6))
        self.assertEqual(inst.c, (6, 4))

    def test_encoding_length(self):
        inst = IPInstance(n=1, A=((2,),), b=(1,), c=(-1,))
        self.assertEqual(inst.encoding_length(), 7)

    def test_json_roundtrip(self):
        inst = IPInstance(n=2, A=((1, -2), (0, 3)), b=(4, -1), c=(2, 5),
                          name="x", family="f", metadata={"k": 1})
        data = json.loads(inst.to_json())
        self.assertEqual(IPInstance.from_dict(data), inst)

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "i.json")
            inst = IPInstance(n=1, A=((1,),), b=(2,), c=(3,), name="n")
            inst.save(path)
            self.assertEqual(IPInstance.load(path), inst)

    def test_sha_stable_and_sensitive(self):
        a = IPInstance(n=1, A=((1,),), b=(1,), c=(0,))
        b = IPInstance(n=1, A=((1,),), b=(2,), c=(0,))
        self.assertEqual(a.sha256(), a.sha256())
        self.assertNotEqual(a.sha256(), b.sha256())

    def test_lp_relaxation_bounds(self):
        inst = IPInstance(n=2, A=((1, 0),), b=(1,), c=(0, 0))
        lp = inst.lp_relaxation()
        self.assertEqual(lp.m, 3)
        self.assertEqual(lp.A[1], (1, 0))
        self.assertEqual(lp.A[2], (0, 1))

    def test_objective_at(self):
        inst = IPInstance(n=2, A=(), b=(), c=(3, -2))
        self.assertEqual(inst.objective_at((1, 1)), Fraction(1))


class TestLPInstance(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            LPInstance(c=(0, 0), A=((1,),), b=(1,), n=2)


class TestResultTypes(unittest.TestCase):
    def test_candidate_result_defaults(self):
        result = CandidateResult(status="unknown")
        self.assertIsNone(result.x)
        self.assertEqual(result.metrics, {})

    def test_formulation(self):
        f = Formulation(kind="lp", rows=2, cols=3, nnz=4,
                        max_abs_coeff=5, note="n")
        self.assertEqual(f.kind, "lp")
