"""Unit tests for Stage 4 unified synthesis: CCED, Split-and-Reduce, GF(2) extraction."""

import itertools
import random
import unittest
from fractions import Fraction
from math import gcd

from iplp.candidates import get_candidate, list_candidates
from iplp.evaluator import batch
from iplp.generators import generate
from iplp.ideal_circuits import (
    F2Circuit,
    ProofLine,
    _f2_poly_add,
    _f2_poly_mul,
    build_bip_predicate_circuit,
)
from iplp.model import IPInstance
from iplp.solvers import BruteForceSolver
from iplp.stage4_synthesis import (
    build_cced_dag,
    compile_cced_ideal_certificate,
    compile_gf2_symbolic_extraction_certificate,
    compile_split_and_reduce_certificate,
    completeness_radius_split,
    detect_affine_shift_split,
    make_grid_3xor_3sat_family,
    make_shifted_ternary_family,
)


def _gf64_mul(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        carry = a >> 63
        a = (a << 1) & ((1 << 64) - 1)
        if carry:
            a ^= 0x1B
    return r


def _eval_gf64(circuit: F2Circuit, root: int, vals: dict[int, int]) -> int:
    cache: dict[int, int] = {}
    stack = [(root, False)]
    while stack:
        cur, exp = stack.pop()
        if cur in cache:
            continue
        spec = circuit.nodes[cur]
        kind = spec[0]
        if kind == "const":
            cache[cur] = spec[1]
        elif kind == "var":
            cache[cur] = vals[spec[1]]
        elif exp:
            if kind == "add":
                cache[cur] = cache[spec[1]] ^ cache[spec[2]]
            else:
                cache[cur] = _gf64_mul(cache[spec[1]], cache[spec[2]])
        else:
            stack.append((cur, True))
            if spec[2] not in cache:
                stack.append((spec[2], False))
            if spec[1] not in cache:
                stack.append((spec[1], False))
    return cache[root]


def _assert_stage4_cert_valid(
    tc: unittest.TestCase,
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    cert: dict,
) -> None:
    tc.assertIsNotNone(cert)
    tc.assertTrue(cert["trace_verified"])
    c: F2Circuit = cert["circuit"]
    n = len(A[0])
    if n <= 8:
        c_ref, _, _, sem_ref, _ = build_bip_predicate_circuit(A, b)
        for mask in range(1 << n):
            asgn = {i: (mask >> i) & 1 for i in range(n)}
            tc.assertEqual(c.evaluate(cert["target_sem"], asgn), 0)
            tc.assertEqual(c_ref.evaluate(sem_ref, asgn), 0)
    rhs = cert["target_sem"]
    for xi, qi in enumerate(cert["input_multipliers"]):
        if qi != c.zero:
            rhs = c.add(rhs, c.mul(qi, c.bool_gen_node(xi)))
    rng = random.Random(2026)
    for _ in range(4):
        vals = {i: rng.getrandbits(64) for i in range(n)}
        tc.assertEqual(_eval_gf64(c, rhs, vals), 0)


class TestStage4Synthesis(unittest.TestCase):
    def test_cced_exact_poly_on_3x_eq_1(self):
        inst = IPInstance(c=(Fraction(0),), A=((3,), (-3,)), b=(1, -1), n=1)
        res = build_cced_dag(inst)
        self.assertEqual(res.status, "infeasible")
        cert = compile_cced_ideal_certificate(inst.A, inst.b, inst.n, res)
        self.assertIsNotNone(cert)
        self.assertTrue(cert["trace_verified"])
        c = cert["circuit"]
        lhs = c.expand_poly(cert["target_sem"], total_vars=1)
        rhs = {}
        for i, qi in enumerate(cert["input_multipliers"]):
            rhs = _f2_poly_add(
                rhs,
                _f2_poly_mul(c.expand_poly(qi, total_vars=1), c.expand_poly(c.bool_gen_node(i), total_vars=1)),
            )
        self.assertEqual(lhs, rhs)

    def test_cced_xor_merge_and_pow2_carry_prune(self):
        # 2x1 + 3x2 = 1 exercises both pow2_mod and row_overflow pruning
        inst2 = IPInstance(c=(Fraction(0), Fraction(0)), A=((2, 3), (-2, -3)), b=(1, -1), n=2)
        r2 = build_cced_dag(inst2)
        self.assertEqual(r2.status, "infeasible")
        cert2 = compile_cced_ideal_certificate(inst2.A, inst2.b, inst2.n, r2)
        _assert_stage4_cert_valid(self, inst2.A, inst2.b, cert2)

        # Multi-row merging: (1,0) and (0,1) merge into a single shared state wire!
        inst3 = IPInstance(
            c=(Fraction(0),) * 3,
            A=((1, 1, 1), (-1, -1, -1), (3, 3, 5), (-3, -3, -5)),
            b=(2, -2, 4, -4),
            n=3,
        )
        r3 = build_cced_dag(inst3)
        self.assertEqual(r3.status, "infeasible")
        cert3 = compile_cced_ideal_certificate(inst3.A, inst3.b, inst3.n, r3)
        _assert_stage4_cert_valid(self, inst3.A, inst3.b, cert3)

        # Tampered trace must be rejected
        tr = cert3["trace"]
        bad = tr.lines[-1]
        tr.lines[-1] = ProofLine(node=cert3["circuit"].one, rule=bad.rule, args=bad.args)
        self.assertFalse(tr.verify())

    def test_cced_completeness_radius_and_overlap_unification(self):
        # Complete prefix B = [1, 2, 4, 8] (R=15), stalled C = [40, 100], target = 30 -> infeasible
        # Top-down CCED processes C=[100, 40] first and empties at layer 2 WITHOUT expanding B!
        a = (1, 2, 4, 8, 40, 100)
        t = 30
        B_idx, C_idx, R = completeness_radius_split(a)
        self.assertEqual(len(B_idx), 4)
        self.assertEqual(R, 15)
        self.assertEqual(len(C_idx), 2)
        inst = IPInstance(c=(Fraction(0),) * 6, A=(a, tuple(-v for v in a)), b=(t, -t), n=6)
        r = build_cced_dag(inst)
        self.assertEqual(r.status, "infeasible")
        self.assertLessEqual(len(r.layers), 2)  # Terminates before touching B!
        cert = compile_cced_ideal_certificate(inst.A, inst.b, inst.n, r)
        _assert_stage4_cert_valid(self, inst.A, inst.b, cert)

        # Divisibility-free prime superincreasing family: a = (3, 7, 17, 41, 97), t = 50
        # M_{j-1} < a_j holds (3<7, 10<17, 27<41, 68<97), no divisibility chain!
        ap = (3, 7, 17, 41, 97)
        inst_p = IPInstance(c=(Fraction(0),) * 5, A=(ap, tuple(-v for v in ap)), b=(50, -50), n=5)
        rp = build_cced_dag(inst_p)
        self.assertEqual(rp.status, "infeasible")
        self.assertLessEqual(rp.total_states, 6)
        cert_p = compile_cced_ideal_certificate(inst_p.A, inst_p.b, inst_p.n, rp)
        _assert_stage4_cert_valid(self, inst_p.A, inst_p.b, cert_p)

    def test_shifted_ternary_lower_bound_and_split_separation(self):
        # F_3 (n=6): verify EVERY half-size subset has gcd=1 and ALL 720 permutations
        # have >= 2^3 - 2 = 6 live partial-sum states at layer 3!
        f3 = make_shifted_ternary_family(3)
        a = f3.A[0]
        t = f3.b[0]
        for V in itertools.combinations(range(6), 3):
            g = 0
            for i in V:
                g = gcd(g, a[i])
            self.assertEqual(g, 1)
            U = [i for i in range(6) if i not in V]
            M_V = sum(a[i] for i in V)
            live = set()
            for mask in range(1 << 3):
                s = sum(a[U[p]] for p in range(3) if (mask >> p) & 1)
                if t - M_V <= s <= t:
                    live.add(s)
            self.assertGreaterEqual(len(live), (1 << 3) - 2)

        # Now verify Split-and-Reduce collapses F_2 (with full IdealProofTrace) and F_8 (n=16)!
        f2 = make_shifted_ternary_family(2)
        sp2 = detect_affine_shift_split(f2.A, f2.b, f2.n)
        self.assertIsNotNone(sp2)
        cert_f2 = compile_split_and_reduce_certificate(f2.A, f2.b, f2.n, sp2, build_ideal_proof=True)
        _assert_stage4_cert_valid(self, f2.A, f2.b, cert_f2)
        self.assertEqual(cert_f2["cced_states"], 1)

        f8 = make_shifted_ternary_family(8)
        sp8 = detect_affine_shift_split(f8.A, f8.b, f8.n)
        self.assertIsNotNone(sp8)
        res_f8 = compile_split_and_reduce_certificate(f8.A, f8.b, f8.n, sp8, build_ideal_proof=False)
        self.assertEqual(res_f8["status"], "infeasible")
        self.assertLessEqual(res_f8["cced_states"], 8)

    def test_grid_3xor_3sat_gf2_extraction_certificate(self):
        for r in (2, 3):
            hr = make_grid_3xor_3sat_family(r)
            # Confirm x = 1/2 satisfies every row (LP-feasible!)
            for row, rhs in zip(hr.A, hr.b):
                lhs_half = sum(Fraction(v, 2) for v in row)
                self.assertLessEqual(lhs_half, rhs)
            cert = compile_gf2_symbolic_extraction_certificate(hr.A, hr.b, hr.n, build_ideal_proof=True)
            _assert_stage4_cert_valid(self, hr.A, hr.b, cert)

    def test_stage4_candidate_registered_and_sound_on_evaluator(self):
        self.assertIn("stage4_cced_certifier", list_candidates())
        cand = get_candidate("stage4_cced_certifier")
        instances = []
        instances.extend(generate("random", n=6, m=8, trials=6, seed=19))
        instances.extend(generate("planted", n=7, m=8, trials=6, seed=19))
        instances.extend(generate("3sat", n_vars=6, n_clauses=12, trials=4, seed=19))
        instances.extend(generate("pigeonhole", n_holes=2, trials=1))
        instances.extend(generate("odd_cycle"))
        instances.extend(generate("subset_sum_equality", n=6, trials=5, seed=19))
        instances.append(make_shifted_ternary_family(3))
        instances.append(make_grid_3xor_3sat_family(2))
        # Feasible shifted instance with non-trivial objective
        base = 1000
        a_feas = (base + 1, base + 3, base + 9, base + 27)
        t_feas = 2 * base + 10
        inst_feas = IPInstance(
            c=(5, 2, 7, 1),
            A=(a_feas, tuple(-v for v in a_feas)),
            b=(t_feas, -t_feas),
            n=4,
        )
        bf = BruteForceSolver().solve_ip(inst_feas)
        res_feas = cand.solve(inst_feas)
        self.assertEqual(res_feas.status, "optimal")
        self.assertEqual(res_feas.objective, bf.objective)

        evals = batch(cand, instances, preserve=False)
        for ev in evals:
            self.assertIn(ev.verdict, ("correct", "unresolved"))


if __name__ == "__main__":
    unittest.main()
