import unittest
from fractions import Fraction

from iplp.candidates import (REGISTRY, BruteForceCandidate,
                             CandidateAlgorithm, LPRelaxRoundCandidate,
                             ZeroPointCandidate, get_candidate,
                             list_candidates)
from iplp.generators import simple_gap_bip, vertex_cover_triangle_bip
from iplp.model import CandidateResult
from iplp.solvers import SCIPY_AVAILABLE


class TestRegistry(unittest.TestCase):
    def test_registered(self):
        for name in ("brute_force", "zero_point", "lp_relax_round"):
            self.assertIn(name, REGISTRY)
            self.assertIn(name, list_candidates())

    def test_unknown(self):
        with self.assertRaises(KeyError):
            get_candidate("not_a_candidate")

    def test_abc_enforced(self):
        with self.assertRaises(TypeError):
            CandidateAlgorithm()

    def test_duck_typed_candidates_supported(self):
        class Dummy:
            name = "dummy"
            description = "not registered"

            def solve(self, instance):
                return CandidateResult(status="unknown")

            def formulations(self, instance):
                return ()

        result = Dummy().solve(simple_gap_bip()[0])
        self.assertIsInstance(result, CandidateResult)


class TestExampleCandidates(unittest.TestCase):
    def test_brute_force_correct_on_gap(self):
        inst = simple_gap_bip()[0]
        result = BruteForceCandidate().solve(inst)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(result.objective, Fraction(0))
        self.assertEqual(result.x, (0,))

    def test_zero_point(self):
        inst = vertex_cover_triangle_bip()[0]
        result = ZeroPointCandidate().solve(inst)
        self.assertEqual(result.status, "infeasible")

        inst = simple_gap_bip()[0]
        result = ZeroPointCandidate().solve(inst)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(result.objective, Fraction(0))

    @unittest.skipUnless(SCIPY_AVAILABLE, "scipy not installed")
    def test_lp_relax_round_runs(self):
        for inst in (simple_gap_bip()[0], vertex_cover_triangle_bip()[0]):
            result = LPRelaxRoundCandidate().solve(inst)
            self.assertIn(result.status, ("optimal", "unknown"))
            self.assertIsInstance(result.formulations, tuple)


class TestJointResidueCertifier(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import JointResidueCertifier
        from iplp.model import IPInstance
        self.candidate = JointResidueCertifier()
        self.IPInstance = IPInstance

    def test_registered(self):
        for name in ("joint_residue_certifier", "dft_knapsack_solver",
                     "superincreasing_greedy"):
            self.assertIn(name, REGISTRY)

    def test_immediate_row_bound(self):
        inst = self.IPInstance(
            n=1, A=((1,),), b=(-1,), c=(0,), name="t")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "infeasible")

    def test_pair_certificate_fires(self):
        from iplp.solvers import BruteForceSolver
        inst = self.IPInstance(
            n=2, A=((1, 1), (-1, -1)), b=(1, -2), c=(0, 0), name="t")
        self.assertEqual(
            BruteForceSolver().solve_ip(inst).status, "infeasible")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "infeasible")

    def test_never_false_infeasibility_on_random(self):
        from iplp.generators import random_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        for seed in range(40):
            inst = random_bip(7, 7, seed=seed)[0]
            result = self.candidate.solve(inst)
            if result.status == "infeasible":
                self.assertEqual(
                    solver.solve_ip(inst).status, "infeasible",
                    f"false infeasibility at seed {seed}")

    def test_pigeonhole_never_certified(self):
        from iplp.generators import pigeonhole_bip
        for holes in (2, 3):
            inst = pigeonhole_bip(holes)[0]
            result = self.candidate.solve(inst)
            self.assertEqual(
                result.status, "unknown",
                "corrected Theorem 2: no pair certificate can "
                "certify pigeonhole infeasibility")

    def test_five_row_certificate_fires_on_pigeonhole(self):
        from itertools import product
        from iplp.generators import pigeonhole_bip
        inst = pigeonhole_bip(2)[0]
        subset = (1, 3, 5, 6, 7)

        def fires(modulus):
            allowed = []
            for i in subset:
                row = inst.A[i]
                lo = sum(min(0, v) for v in row)
                residues = set()
                for w in range(lo, min(inst.b[i], lo + modulus - 1) + 1):
                    residues.add(w % modulus)
                allowed.append(residues)
            attained = set()
            for mask in range(1 << inst.n):
                key = tuple(
                    sum(inst.A[i][j] * ((mask >> j) & 1)
                        for j in range(inst.n)) % modulus
                    for i in subset)
                attained.add(key)
            return all(cell not in attained
                       for cell in product(*allowed))

        self.assertTrue(fires(5), "audit counterexample: 5-row "
                        "certificate fires on PHP(2) for p = 5")
        self.assertFalse(fires(2), "residue collisions at p = 2 "
                         "keep some cell attained")

    def test_twin_separation_at_small_modulus(self):
        from iplp.generators import modular_twin_bip
        twins = modular_twin_bip(M=2)
        solvable = self.candidate.solve(twins[0])
        unsolvable = self.candidate.solve(twins[1])
        self.assertEqual(unsolvable.status, "infeasible")
        self.assertEqual(solvable.status, "unknown")

    def test_modular_twins_both_unknown(self):
        from iplp.generators import modular_twin_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        twins = modular_twin_bip(M=30030)
        self.assertEqual(solver.solve_ip(twins[0]).status, "optimal")
        self.assertEqual(solver.solve_ip(twins[1]).status, "infeasible")
        for inst in twins:
            result = self.candidate.solve(inst)
            self.assertEqual(
                result.status, "unknown",
                "Theorem 3: residue data cannot separate the twins")


class TestDftKnapsackSolver(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import DftKnapsackSolver
        self.candidate = DftKnapsackSolver()

    def test_matches_brute_force_on_knapsack(self):
        from iplp.generators import knapsack_bip
        from iplp.solvers import BruteForceSolver
        from iplp.verifier import verify_feasible
        solver = BruteForceSolver()
        for n in (3, 6, 9, 12, 15, 18, 20):
            for seed in (1, 2, 3):
                inst = knapsack_bip(n, seed=seed)[0]
                result = self.candidate.solve(inst)
                ref = solver.solve_ip(inst)
                self.assertEqual(result.status, "optimal")
                self.assertTrue(verify_feasible(inst, result.x))
                self.assertEqual(
                    Fraction(result.objective), ref.objective,
                    f"n={n} seed={seed}")

    def test_gap_family_exact(self):
        inst = simple_gap_bip()[0]
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(result.objective, Fraction(0))
        self.assertEqual(result.x, (0,))

    def test_negative_coefficients(self):
        from iplp.model import IPInstance
        from iplp.solvers import BruteForceSolver
        inst = IPInstance(
            n=3, A=((5, -3, 2),), b=(2,),
            c=(-5, 3, -2), name="neg")
        result = self.candidate.solve(inst)
        ref = BruteForceSolver().solve_ip(inst)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(Fraction(result.objective), ref.objective)

    def test_declines_multiconstraint(self):
        inst = vertex_cover_triangle_bip()[0]
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "unknown")


class TestSuperincreasingGreedy(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import SuperincreasingGreedy
        self.candidate = SuperincreasingGreedy()

    def test_exact_on_superincreasing_family(self):
        from iplp.generators import superincreasing_bip
        from iplp.solvers import BruteForceSolver
        from iplp.verifier import verify_feasible
        solver = BruteForceSolver()
        for n in (3, 8, 15):
            inst = superincreasing_bip(n, seed=7)[0]
            self.assertTrue(inst.metadata["super_increasing"])
            result = self.candidate.solve(inst)
            ref = solver.solve_ip(inst)
            self.assertEqual(result.status, "optimal")
            self.assertTrue(verify_feasible(inst, result.x))
            self.assertEqual(Fraction(result.objective), ref.objective)

    def test_declines_general_knapsack(self):
        from iplp.generators import knapsack_bip
        from iplp.solvers import BruteForceSolver
        inst = knapsack_bip(9, seed=5)[0]
        result = self.candidate.solve(inst)
        if result.status == "optimal":
            ref = BruteForceSolver().solve_ip(inst)
            self.assertEqual(Fraction(result.objective), ref.objective)

    def test_duplicate_coefficients_declined(self):
        from iplp.model import IPInstance
        inst = IPInstance(
            n=2, A=((1, 1),), b=(1,), c=(-1, -1), name="dup")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "unknown")

    def test_negative_capacity_infeasible(self):
        from iplp.model import IPInstance
        inst = IPInstance(
            n=3, A=((1, 2, 4),), b=(-1,), c=(-1, -2, -4),
            name="negcap")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "infeasible")


class TestCgClosureSolver(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import CgClosureSolver
        self.candidate = CgClosureSolver()

    def test_solves_gap_vertex_cover_odd_cycle(self):
        from iplp.generators import (odd_cycle_matching_bip, simple_gap_bip,
                                     vertex_cover_triangle_bip)
        result = self.candidate.solve(simple_gap_bip()[0])
        self.assertEqual((result.status, result.objective),
                         ("optimal", Fraction(0)))
        result = self.candidate.solve(vertex_cover_triangle_bip()[0])
        self.assertEqual((result.status, result.objective),
                         ("optimal", Fraction(2)))
        result = self.candidate.solve(odd_cycle_matching_bip()[0])
        self.assertEqual(result.status, "infeasible")

    def test_lp_infeasible_families(self):
        from iplp.generators import pigeonhole_bip
        for holes in (2, 3):
            result = self.candidate.solve(pigeonhole_bip(holes)[0])
            self.assertEqual(result.status, "infeasible")

    def test_lp_integral_families(self):
        from iplp.generators import bipartite_matching_bip
        inst = bipartite_matching_bip(4, seed=5)[0]
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(Fraction(result.objective),
                         Fraction(inst.metadata["known_optimum"]))

    def test_stable_set_rank_boundary(self):
        from iplp.generators import stable_set_clique_bip
        result = self.candidate.solve(stable_set_clique_bip(3)[0])
        self.assertEqual((result.status, result.objective),
                         ("optimal", Fraction(-1)))
        result = self.candidate.solve(stable_set_clique_bip(4)[0])
        self.assertEqual(result.status, "unknown")

    def test_one_sided_on_random(self):
        from iplp.generators import random_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        for seed in range(20):
            inst = random_bip(6, 6, seed=seed)[0]
            result = self.candidate.solve(inst)
            ref = solver.solve_ip(inst)
            if result.status == "infeasible":
                self.assertEqual(ref.status, "infeasible",
                                 f"false infeasibility seed {seed}")
            elif result.status == "optimal":
                self.assertEqual(Fraction(result.objective), ref.objective,
                                 f"wrong optimum seed {seed}")


class TestGomoryCutSolver(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import GomoryCutSolver
        self.candidate = GomoryCutSolver()

    def test_solves_gap_vertex_cover_odd_cycle(self):
        from iplp.generators import (odd_cycle_matching_bip, simple_gap_bip,
                                     vertex_cover_triangle_bip)
        result = self.candidate.solve(simple_gap_bip()[0])
        self.assertEqual((result.status, result.objective),
                         ("optimal", Fraction(0)))
        result = self.candidate.solve(vertex_cover_triangle_bip()[0])
        self.assertEqual((result.status, result.objective),
                         ("optimal", Fraction(2)))
        result = self.candidate.solve(odd_cycle_matching_bip()[0])
        self.assertEqual(result.status, "infeasible")

    def test_pigeonhole_lp_infeasible(self):
        from iplp.generators import pigeonhole_bip
        result = self.candidate.solve(pigeonhole_bip(3)[0])
        self.assertEqual(result.status, "infeasible")

    def test_stable_set_family(self):
        from iplp.generators import stable_set_clique_bip
        for n in (4, 5, 8):
            result = self.candidate.solve(stable_set_clique_bip(n)[0])
            self.assertEqual((result.status, result.objective),
                             ("optimal", Fraction(-1)), f"K{n}")

    def test_one_sided_on_knapsack(self):
        from iplp.generators import knapsack_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        for n in (6, 8, 10):
            for seed in (1, 2):
                inst = knapsack_bip(n, seed=seed)[0]
                result = self.candidate.solve(inst)
                ref = solver.solve_ip(inst)
                if result.status == "infeasible":
                    self.assertEqual(ref.status, "infeasible")
                elif result.status == "optimal":
                    self.assertEqual(Fraction(result.objective),
                                     ref.objective)


class TestResidueNoCertifier(unittest.TestCase):
    def setUp(self):
        from iplp.candidates import ResidueNoCertifier
        self.candidate = ResidueNoCertifier()

    def test_fires_on_unsolvable(self):
        from iplp.model import IPInstance
        from iplp.solvers import BruteForceSolver
        inst = IPInstance(
            n=2, A=((3, 3), (-3, -3)), b=(1, -1), c=(3, 3),
            name="fire")
        self.assertEqual(
            BruteForceSolver().solve_ip(inst).status, "infeasible")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "infeasible")
        self.assertIn("modulo 3", result.note)

    def test_trivial_span_bound(self):
        from iplp.model import IPInstance
        inst = IPInstance(
            n=2, A=((1, 1), (-1, -1)), b=(5, -5), c=(1, 1),
            name="span")
        result = self.candidate.solve(inst)
        self.assertEqual(result.status, "infeasible")

    def test_zero_target_optimal(self):
        from iplp.model import IPInstance
        inst = IPInstance(
            n=3, A=((1, 2, 3), (-1, -2, -3)), b=(0, 0), c=(1, 2, 3),
            name="zero")
        result = self.candidate.solve(inst)
        self.assertEqual((result.status, result.x),
                         ("optimal", (0, 0, 0)))

    def test_occluded_twins_with_identical_counts(self):
        from iplp.generators import modular_twin_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        twins = modular_twin_bip(M=30030)
        self.assertEqual(solver.solve_ip(twins[0]).status, "optimal")
        self.assertEqual(solver.solve_ip(twins[1]).status, "infeasible")
        for p in (2, 3, 5, 7, 11, 13):
            counts = [self.candidate._residue_counts(twins[k].A[0], p)
                      for k in range(2)]
            self.assertEqual(counts[0], counts[1],
                             "Theorem 8: identical residue count vectors")
        solvable = self.candidate.solve(twins[0])
        unsolvable = self.candidate.solve(twins[1])
        self.assertEqual(solvable.status, "unknown",
                         "occluded for every modulus dividing M")
        self.assertEqual(unsolvable.status, "infeasible",
                         "correct certificate at a modulus not dividing M")

    def test_positive_count_is_not_a_solution(self):
        from iplp.generators import modular_twin_bip
        unsolvable = modular_twin_bip(M=30030)[1]
        for p in (2, 3, 5):
            counts = self.candidate._residue_counts(unsolvable.A[0], p)
            self.assertGreater(counts[unsolvable.b[0] % p], 0,
                               "aliased weights fill the target class")

    def test_one_sided_on_random_equality(self):
        from iplp.generators import subset_sum_equality_bip
        from iplp.solvers import BruteForceSolver
        solver = BruteForceSolver()
        for seed in range(30):
            inst = subset_sum_equality_bip(9, seed=seed)[0]
            result = self.candidate.solve(inst)
            ref = solver.solve_ip(inst)
            if result.status == "infeasible":
                self.assertEqual(ref.status, "infeasible",
                                 f"false NO certificate seed {seed}")
            elif result.status == "optimal":
                self.assertEqual(Fraction(result.objective),
                                 ref.objective)

    def test_dft_identity_matches_convolution(self):
        import random as random_mod
        rng = random_mod.Random(17)
        for _ in range(6):
            n = rng.randint(3, 8)
            a = [rng.randint(1, 12) for _ in range(n)]
            for p in (5, 7, 11):
                q = (1 << n) + 1
                while not (q % 2 and (q - 1) % p == 0
                           and all(q % d for d in range(3, int(q ** 0.5) + 1, 2))):
                    q += 1
                conv = self.candidate._residue_counts(a, p)
                factors = []
                value = q - 1
                d = 2
                while d * d <= value:
                    if value % d == 0:
                        factors.append(d)
                        while value % d == 0:
                            value //= d
                    d += 1
                if value > 1:
                    factors.append(value)
                g = 2
                while any(pow(g, (q - 1) // f, q) == 1 for f in factors):
                    g += 1
                omega = pow(g, (q - 1) // p, q)
                inv_p = pow(p, q - 2, q)
                dft = []
                for r in range(p):
                    acc = 0
                    cur = 1
                    w_inv = pow(omega, (-r) % p, q)
                    for k in range(p):
                        prod = 1
                        for aj in a:
                            prod = prod * (1 + pow(omega, (k * aj) % p, q)) % q
                        acc = (acc + prod * cur) % q
                        cur = cur * w_inv % q
                    dft.append(acc * inv_p % q)
                self.assertEqual(conv, dft, f"p={p} a={a}")
