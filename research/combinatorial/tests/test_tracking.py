import unittest

from iplp.generators import simple_gap_bip
from iplp.model import Formulation
from iplp.tracking import formulation_size, instance_size, summarize_scaling


class TestTracking(unittest.TestCase):
    def test_instance_size(self):
        inst = simple_gap_bip()[0]
        size = instance_size(inst)
        self.assertEqual(size["n"], 1)
        self.assertEqual(size["m"], 1)
        self.assertEqual(size["nnz"], 1)
        self.assertEqual(size["max_abs_coeff"], 2)
        self.assertEqual(size["family"], "gap")

    def test_formulation_size(self):
        f = Formulation(kind="lp", rows=3, cols=2, nnz=4, max_abs_coeff=7)
        size = formulation_size(f)
        self.assertEqual(size["nnz"], 4)
        self.assertEqual(size["kind"], "lp")

    def test_summarize_scaling(self):
        runs = [
            {"n": 2, "time_ns": 10},
            {"n": 2, "time_ns": 20},
            {"n": 4, "time_ns": 100},
        ]
        table = summarize_scaling(runs)
        self.assertEqual(table[0][0], 2)
        self.assertEqual(table[0][1], 2)
        self.assertEqual(table[0][2], 15)
        self.assertEqual(table[0][3], 15)
        self.assertEqual(table[0][4], 20)
        self.assertEqual(table[1][0], 4)
