import random
import unittest
from fractions import Fraction
from itertools import combinations

from iplp.model import IPInstance, LPInstance
from iplp.solvers import (BRUTE_FORCE_MAX_N, SCIPY_AVAILABLE,
                          BruteForceSolver, ScipySolver)


def _solve_square(mat, vec):
    n = len(vec)
    M = [list(row) + [vec[i]] for i, row in enumerate(mat)]
    row = 0
    for col in range(n):
        piv = next((r for r in range(row, n) if M[r][col] != 0), None)
        if piv is None:
            continue
        M[row], M[piv] = M[piv], M[row]
        p = M[row][col]
        M[row] = [v / p for v in M[row]]
        for r in range(n):
            if r != row and M[r][col] != 0:
                f = M[r][col]
                M[r] = [a - f * b for a, b in zip(M[r], M[row])]
        row += 1
    for r in range(row, n):
        if M[r][-1] != 0 and all(M[r][c] == 0 for c in range(n)):
            return None
    if row < n:
        return None
    return [M[i][-1] for i in range(n)]


def vertex_lp_value(c, A, b):
    """Exact LP optimum by vertex enumeration; test oracle only."""
    n = len(c)
    constraints = [(list(row), bi) for row, bi in zip(A, b)]
    for j in range(n):
        row = [Fraction(0)] * n
        row[j] = Fraction(-1)
        constraints.append((row, Fraction(0)))
    best = None
    for combo in combinations(range(len(constraints)), n):
        mat = [[constraints[i][0][j] for j in range(n)] for i in combo]
        vec = [constraints[i][1] for i in combo]
        x = _solve_square(mat, vec)
        if x is None:
            continue
        if all(sum(constraints[i][0][j] * x[j] for j in range(n))
               <= constraints[i][1]
               for i in range(len(constraints))):
            value = sum(c[j] * x[j] for j in range(n))
            if best is None or value < best:
                best = value
    return best


class TestBruteForce(unittest.TestCase):
    def test_known_optima(self):
        solver = BruteForceSolver()
        inst = IPInstance(n=2, A=((1, 1),), b=(1,), c=(-1, -1))
        res = solver.solve_ip(inst)
        self.assertEqual(res.status, "optimal")
        self.assertEqual(res.objective, Fraction(-1))
        self.assertTrue(res.is_exact)

        inst = IPInstance(n=2, A=((1, 1),), b=(1,), c=(-1, -2))
        res = solver.solve_ip(inst)
        self.assertEqual(res.x, (0, 1))
        self.assertEqual(res.objective, Fraction(-2))

    def test_infeasible(self):
        inst = IPInstance(n=1, A=((1,), (-1,)), b=(0, -2), c=(0,))
        res = BruteForceSolver().solve_ip(inst)
        self.assertEqual(res.status, "infeasible")

    def test_refuses_large_n(self):
        big = BRUTE_FORCE_MAX_N + 1
        inst = IPInstance(n=big, A=(), b=(),
                          c=tuple([0] * big))
        with self.assertRaises(ValueError):
            BruteForceSolver().solve_ip(inst)

    def test_matches_reference_on_random(self):
        rng = random.Random(9)
        solver = BruteForceSolver()
        for _ in range(10):
            n = rng.randint(1, 6)
            m = rng.randint(1, 5)
            A = tuple(tuple(rng.randint(-2, 2) for _ in range(n))
                      for _ in range(m))
            b = tuple(rng.randint(-1, 3) for _ in range(m))
            c = tuple(rng.randint(-3, 3) for _ in range(n))
            inst = IPInstance(n=n, A=A, b=b, c=c)
            res = solver.solve_ip(inst)
            # independent slow check of the same enumeration
            best = None
            for mask in range(1 << n):
                x = [(mask >> j) & 1 for j in range(n)]
                if all(sum(A[i][j] * x[j] for j in range(n)) <= b[i]
                       for i in range(m)):
                    v = sum(c[j] * x[j] for j in range(n))
                    best = v if best is None else min(best, v)
            if best is None:
                self.assertEqual(res.status, "infeasible")
            else:
                self.assertEqual(res.objective, Fraction(best))


class TestExactSimplex(unittest.TestCase):
    def setUp(self):
        from iplp.solvers import ExactSimplexSolver
        self.solver = ExactSimplexSolver()

    def test_known_lp_values(self):
        from iplp.generators import (pigeonhole_bip, simple_gap_bip,
                                     vertex_cover_triangle_bip)
        res = self.solver.solve_lp(simple_gap_bip()[0].lp_relaxation())
        self.assertEqual((res.status, res.objective),
                         ("optimal", Fraction(-1, 2)))
        res = self.solver.solve_lp(
            vertex_cover_triangle_bip()[0].lp_relaxation())
        self.assertEqual((res.status, res.objective),
                         ("optimal", Fraction(3, 2)))
        res = self.solver.solve_lp(pigeonhole_bip(2)[0].lp_relaxation())
        self.assertEqual(res.status, "infeasible")

    def test_matches_vertex_enumeration_oracle(self):
        rng = random.Random(21)
        for _ in range(40):
            n = rng.randint(1, 5)
            m = rng.randint(0, 5)
            A = [[Fraction(rng.randint(-3, 3)) for _ in range(n)]
                 for _ in range(m)]
            b = [Fraction(rng.randint(-2, 5)) for _ in range(m)]
            c = [Fraction(rng.randint(-3, 3)) for _ in range(n)]
            for j in range(n):
                row = [Fraction(0)] * n
                row[j] = Fraction(1)
                A.append(row)
                b.append(Fraction(5))
            lp = LPInstance(c=tuple(c),
                            A=tuple(tuple(r) for r in A),
                            b=tuple(b), n=n)
            expected = vertex_lp_value(c, A, b)
            res = self.solver.solve_lp(lp)
            if expected is None:
                self.assertEqual(res.status, "infeasible")
            else:
                self.assertEqual(res.status, "optimal")
                self.assertEqual(res.objective, expected)

    def test_refuses_ip(self):
        inst = IPInstance(n=1, A=(), b=(), c=(0,))
        with self.assertRaises(NotImplementedError):
            self.solver.solve_ip(inst)


@unittest.skipUnless(SCIPY_AVAILABLE, "scipy not installed")
class TestScipy(unittest.TestCase):
    def test_lp_matches_vertex_enumeration(self):
        rng = random.Random(5)
        for _ in range(20):
            n = rng.randint(1, 4)
            m = rng.randint(1, 5)
            A = [[Fraction(rng.randint(-3, 3)) for _ in range(n)]
                 for _ in range(m)]
            b = [Fraction(rng.randint(1, 6)) for _ in range(m)]
            c = [Fraction(rng.randint(-3, 3)) for _ in range(n)]
            for j in range(n):
                row = [Fraction(0)] * n
                row[j] = Fraction(1)
                A.append(row)
                b.append(Fraction(5))
            lp = LPInstance(c=tuple(c),
                            A=tuple(tuple(r) for r in A),
                            b=tuple(b), n=n)
            expected = vertex_lp_value(c, A, b)
            res = ScipySolver().solve_lp(lp)
            self.assertEqual(res.status, "optimal")
            self.assertAlmostEqual(float(res.objective),
                                   float(expected), places=5)

    def test_milp_matches_brute_force(self):
        rng = random.Random(11)
        for _ in range(10):
            n = rng.randint(1, 6)
            m = rng.randint(1, 4)
            A = tuple(tuple(rng.randint(-2, 2) for _ in range(n))
                      for _ in range(m))
            b = tuple(rng.randint(-1, 3) for _ in range(m))
            c = tuple(rng.randint(-3, 3) for _ in range(n))
            inst = IPInstance(n=n, A=A, b=b, c=c)
            ref = BruteForceSolver().solve_ip(inst)
            res = ScipySolver().solve_ip(inst)
            self.assertEqual(res.status, ref.status)
            if ref.status == "optimal":
                self.assertAlmostEqual(float(res.objective),
                                       float(ref.objective), places=5)

    def test_floating_backend_not_exact(self):
        res = ScipySolver().solve_ip(
            IPInstance(n=1, A=((1,),), b=(1,), c=(0,)))
        self.assertFalse(res.is_exact)
