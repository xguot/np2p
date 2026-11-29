import unittest
from fractions import Fraction

from iplp.generators import (bipartite_matching_bip, generate, knapsack_bip,
                             odd_cycle_matching_bip, pigeonhole_bip,
                             planted_bip, random_3sat_bip, random_bip,
                             simple_gap_bip, vertex_cover_triangle_bip)
from iplp.solvers import BruteForceSolver
from iplp.verifier import verify_feasible


def _relaxation_check(instance, x):
    lp = instance.lp_relaxation()
    for i, row in enumerate(lp.A):
        lhs = sum(Fraction(row[j]) * x[j] for j in range(lp.n))
        if lhs > Fraction(lp.b[i]):
            return False
    return True


class TestGenerators(unittest.TestCase):
    def test_determinism(self):
        self.assertEqual(random_bip(6, 5, seed=7)[0],
                         random_bip(6, 5, seed=7)[0])
        self.assertNotEqual(random_bip(6, 5, seed=7)[0],
                            random_bip(6, 5, seed=8)[0])

    def test_pigeonhole_infeasible(self):
        for holes in (2, 3):
            inst = pigeonhole_bip(holes)[0]
            self.assertEqual(
                BruteForceSolver().solve_ip(inst).status, "infeasible")
            self.assertFalse(inst.metadata["known_feasible"])

    def test_odd_cycle_lp_gap(self):
        inst = odd_cycle_matching_bip()[0]
        self.assertEqual(
            BruteForceSolver().solve_ip(inst).status, "infeasible")
        half = [Fraction(1, 2)] * 3
        self.assertTrue(_relaxation_check(inst, half))

    def test_vertex_cover_gap(self):
        inst = vertex_cover_triangle_bip()[0]
        res = BruteForceSolver().solve_ip(inst)
        self.assertEqual(res.objective, Fraction(2))
        half = [Fraction(1, 2)] * 3
        self.assertTrue(_relaxation_check(inst, half))
        self.assertEqual(
            Fraction(sum(inst.c[j] * half[j] for j in range(3))),
            Fraction(3, 2))

    def test_simple_gap(self):
        inst = simple_gap_bip()[0]
        res = BruteForceSolver().solve_ip(inst)
        self.assertEqual(res.status, "optimal")
        self.assertEqual(res.objective, Fraction(0))
        self.assertTrue(_relaxation_check(inst, [Fraction(1, 2)]))
        self.assertFalse(_relaxation_check(inst, [Fraction(3, 4)]))

    def test_matching_known_optimum(self):
        for k in (3, 4):
            inst = bipartite_matching_bip(k, seed=3)[0]
            ref = BruteForceSolver().solve_ip(inst)
            self.assertEqual(ref.objective,
                             Fraction(inst.metadata["known_optimum"]))

    def test_knapsack_zero_feasible(self):
        for n in (5, 9):
            inst = knapsack_bip(n, seed=2)[0]
            self.assertTrue(verify_feasible(inst, [0] * n))
            self.assertTrue(inst.metadata["known_feasible"])

    def test_planted_feasible(self):
        inst = planted_bip(8, 8, seed=4)[0]
        self.assertTrue(verify_feasible(inst, inst.metadata["planted_x"]))

    def test_3sat_reduction(self):
        for trial in range(25):
            inst = random_3sat_bip(n_vars=6, n_clauses=10,
                                   seed=100 + trial)[0]
            feasible = BruteForceSolver().solve_ip(inst).status == "optimal"
            self.assertEqual(feasible, inst.metadata["known_feasible"])

    def test_generate_registry(self):
        self.assertEqual(generate("gap")[0].family, "gap")
        with self.assertRaises(KeyError):
            generate("nope")

    def test_superincreasing_family(self):
        inst = generate("superincreasing", n=10, seed=2)[0]
        self.assertTrue(inst.metadata["super_increasing"])
        weights = sorted(inst.A[0])
        total = 0
        for value in weights:
            self.assertGreater(value, total)
            total += value

    def test_modular_twin_family(self):
        twins = generate("modular_twin", M=30030)
        solver = BruteForceSolver()
        self.assertEqual(solver.solve_ip(twins[0]).status, "optimal")
        self.assertEqual(solver.solve_ip(twins[1]).status, "infeasible")
        for prime in (2, 3, 5, 7, 11, 13):
            for inst in twins:
                self.assertTrue(all(v % prime == 0 for v in inst.A[0]))
                self.assertTrue(all(v % prime == 0 for v in inst.b))

    def test_stable_set_family(self):
        from math import log2, ceil
        from iplp.generators import stable_set_cg_rank
        for n in range(3, 10):
            inst = generate("stable_set", n=n)[0]
            self.assertEqual(inst.metadata["known_optimum"], -1)
            self.assertEqual(inst.metadata["lp_optimum"], f"-{n}/2")
            expected = ceil(log2(n - 1))
            self.assertEqual(inst.metadata["cg_rank"], expected)
            self.assertEqual(stable_set_cg_rank(n), expected)
        for n in (3, 4, 5, 6, 7, 8):
            inst = generate("stable_set", n=n)[0]
            self.assertEqual(
                BruteForceSolver().solve_ip(inst).objective, Fraction(-1))
