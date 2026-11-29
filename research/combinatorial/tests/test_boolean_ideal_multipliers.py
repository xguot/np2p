"""Unit tests for compositional Boolean-ideal multipliers and solvers."""

import random
import unittest

from iplp.candidates import get_candidate, list_candidates
from iplp.evaluator import batch
from iplp.generators import generate
from iplp.ideal_circuits import (
    F2Circuit,
    IdealProofTrace,
    ZCircuit,
    build_bip_predicate_circuit,
    compile_f2_idempotence,
    compile_farkas_ideal_certificate,
    compile_z_idempotence,
    cone_gated_eliminate_all,
    find_exact_farkas_multipliers,
    LOCAL_ADDER_LEMMAS,
    ProofLine,
    _eval_template_poly,
)
from iplp.ideal_solvers import (
    TinyPrimeCarryIdeal,
    compile_mod_q_equality_certificate,
    compile_treewidth_bip,
    find_mod_q_equality_contradiction,
)
from iplp.model import IPInstance
from iplp.solvers import BruteForceSolver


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


def _assert_ideal_certificate_valid(
    tc: unittest.TestCase,
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    res: dict,
) -> None:
    tc.assertIsNotNone(res)
    tc.assertTrue(res["trace_verified"])
    c: F2Circuit = res["circuit"]
    n = len(A[0])

    # Check exact Boolean predicate equivalence on 2^n points if small
    if n <= 8:
        c_ref, _, _, sem_ref, _ = build_bip_predicate_circuit(A, b)
        for mask in range(1 << n):
            asgn = {i: (mask >> i) & 1 for i in range(n)}
            tc.assertEqual(c.evaluate(res["target_sem"], asgn), 0)
            tc.assertEqual(c_ref.evaluate(sem_ref, asgn), 0)

    # Check polynomial ring identity in F_2[x] at GF(2^64) extension points
    rhs = res["target_sem"]
    for xi, qi in enumerate(res["input_multipliers"]):
        if qi != c.zero:
            rhs = c.add(rhs, c.mul(qi, c.bool_gen_node(xi)))
    rng = random.Random(12345)
    for _ in range(3):
        vals = {i: rng.getrandbits(64) for i in range(n)}
        tc.assertEqual(_eval_gf64(c, rhs, vals), 0)


class TestIdealCircuitsAndTraces(unittest.TestCase):
    def test_local_lemma_verifier_rejects_missing_premise_references(self):
        spec = LOCAL_ADDER_LEMMAS["assoc_ds"]
        circuit = F2Circuit(spec.num_wires)
        trace = IdealProofTrace(circuit)
        trace.register_lemma(spec)
        wires = tuple(circuit.inputs)
        target = _eval_template_poly(circuit, spec.target_poly, wires)
        # A forged local-lemma line must not omit the premises that establish
        # the registered identity. Older verifier code accepted this line.
        trace.lines.append(ProofLine(
            node=target,
            rule="LOCAL_LEMMA",
            args=(spec.name, wires, ()),
        ))
        self.assertFalse(trace.verify())

    def test_farkas_compiler_rejects_negative_or_malformed_multipliers(self):
        self.assertIsNone(compile_farkas_ideal_certificate(
            ((0,),), (1,), 1, (-1,),
        ))
        self.assertIsNone(compile_farkas_ideal_certificate(
            ((1,),), (), 1, (1,),
        ))

    def test_f2_and_z_gatewise_idempotence(self):
        fc = F2Circuit(3)
        g0, _ = fc.new_gate_var("and", (fc.inputs[0], fc.inputs[1]), (fc.inputs[0], fc.inputs[1]))
        g1, _ = fc.new_gate_var("xor", (g0, fc.inputs[2]), (fc.semantic_of(g0), fc.inputs[2]))
        g2, _ = fc.new_gate_var("or", (g1, fc.inputs[0]), (fc.semantic_of(g1), fc.inputs[0]))
        g3, _ = fc.new_gate_var("not", (g2,), (fc.semantic_of(g2),))
        idem = compile_f2_idempotence(fc)
        self.assertEqual(len(idem), 4)
        for g_idx, (_op, _wp, _wire, sem) in enumerate(fc.gates):
            lhs = fc.add(fc.mul(sem, sem), sem)
            rhs = fc.zero
            for xi, u_gi in idem[g_idx].items():
                rhs = fc.add(rhs, fc.mul(u_gi, fc.bool_gen_node(xi)))
            self.assertEqual(fc.expand_poly(lhs), fc.expand_poly(rhs))

        zc = ZCircuit(3)
        w0, s0 = zc.new_gate_var("and", (zc.inputs[0], zc.inputs[1]), (zc.inputs[0], zc.inputs[1]))
        w1, s1 = zc.new_gate_var("xor", (w0, zc.inputs[2]), (s0, zc.inputs[2]))
        w2, s2 = zc.new_gate_var("or", (w1, zc.inputs[0]), (s1, zc.inputs[0]))
        w3, s3 = zc.new_gate_var("not", (w2,), (s2,))
        z_id = compile_z_idempotence(zc)
        for g_idx, (_op, _wp, _wire, sem) in enumerate(zc.gates):
            lhs = zc.sub(zc.mul(sem, sem), sem)
            rhs = zc.zero
            for xi, u_gi in z_id[g_idx].items():
                rhs = zc.add(rhs, zc.mul(u_gi, zc.sub(zc.mul(zc.inputs[xi], zc.inputs[xi]), zc.inputs[xi])))
            self.assertEqual(zc.expand_poly(lhs), zc.expand_poly(rhs))

    def test_cone_gated_elimination_read_once(self):
        n = 16
        fc = F2Circuit(n)
        terms = [
            fc.mul(fc.add(fc.inputs[2 * k], fc.one), fc.inputs[2 * k + 1])
            for k in range(n // 2)
        ]
        root = fc.add_many(terms)
        q_map, rem = cone_gated_eliminate_all(fc, root)
        self.assertEqual(q_map, {})
        self.assertEqual(rem, root)

        # Now multiply overlapping variables cleanly without exponential blowup
        expr = fc.one
        for k in range(n):
            expr = fc.mul(expr, fc.add(fc.inputs[k], fc.inputs[(k + 1) % n]))
        q_map2, rem2 = cone_gated_eliminate_all(fc, expr)
        vals_rng = random.Random(7)
        for _ in range(3):
            vals = {i: vals_rng.getrandbits(64) for i in range(n)}
            acc = fc.add(expr, rem2)
            for xi, qi in q_map2.items():
                acc = fc.add(acc, fc.mul(qi, fc.bool_gen_node(xi)))
            self.assertEqual(_eval_gf64(fc, acc, vals), 0)

    def test_tampered_trace_rejected(self):
        fc = F2Circuit(2)
        trace = IdealProofTrace(fc)
        l0 = trace.axiom_bool(0)
        l1 = trace.axiom_bool(1)
        _ = trace.add_lines(l0, l1)
        self.assertTrue(trace.verify())

        # Corrupt COMBINE node
        bad = trace.lines[-1]
        from iplp.ideal_circuits import ProofLine
        trace.lines[-1] = ProofLine(node=fc.one, rule=bad.rule, args=bad.args)
        self.assertFalse(trace.verify())

        # Corrupt RING_REWRITE with invalid polynomial claim
        trace2 = IdealProofTrace(fc)
        a0 = trace2.axiom_bool(0)
        trace2.lines.append(ProofLine(node=fc.one, rule="RING_REWRITE", args=(a0, ())))
        self.assertFalse(trace2.verify())

    def test_farkas_ideal_certificates_and_php2(self):
        small_cases = [
            (((1, 1),), (-1,)),
            (((1, 1), (-1, -1)), (0, -1)),
            (((2, 2), (-1, -1)), (1, -1)),
            (((1, 2, 1), (-1, -2, -1)), (1, -2)),
        ]
        for A, b in small_cases:
            lam = find_exact_farkas_multipliers(A, b, len(A[0]))
            self.assertIsNotNone(lam)
            res = compile_farkas_ideal_certificate(A, b, len(A[0]), lam)
            _assert_ideal_certificate_valid(self, A, b, res)

        php2 = generate("pigeonhole", n_holes=2)[0]
        A_p = tuple(tuple(int(v) for v in r) for r in php2.A)
        b_p = tuple(int(v) for v in php2.b)
        lam_p = find_exact_farkas_multipliers(A_p, b_p, php2.n)
        self.assertIsNotNone(lam_p)
        res_p = compile_farkas_ideal_certificate(A_p, b_p, php2.n, lam_p)
        _assert_ideal_certificate_valid(self, A_p, b_p, res_p)


class TestIdealSolversAndCandidate(unittest.TestCase):
    def test_mod_q_equality_certificates(self):
        cases = [
            (((1, 1, 0), (-1, -1, 0), (0, 1, 1), (0, -1, -1), (1, 0, 1), (-1, 0, -1)),
             (1, -1, 1, -1, 1, -1), 2),
            (((2, 1), (-2, -1), (1, 2), (-1, -2)),
             (1, -1, 1, -1), 3),
            (((5, 4), (-5, -4), (2, 5), (-2, -5)),
             (3, -3, 2, -2), 17),
        ]
        for A, b, exp_q in cases:
            mc = find_mod_q_equality_contradiction(A, b)
            self.assertIsNotNone(mc)
            self.assertEqual(mc.q, exp_q)
            res = compile_mod_q_equality_certificate(A, b, len(A[0]), mc)
            _assert_ideal_certificate_valid(self, A, b, res)

    def test_treewidth_feasible_and_infeasible_ideal(self):
        inst_opt = IPInstance(
            n=5,
            A=((1, 1, 0, 0, 0), (-1, -1, 0, 0, 0), (0, 1, 1, 0, 0),
               (0, 0, 1, 1, 0), (0, 0, 0, 1, 1), (0, 0, 0, -1, -1)),
            b=(1, -1, 1, 1, 1, -1),
            c=(3, 1, 2, 1, 5),
        )
        bf = BruteForceSolver().solve_ip(inst_opt)
        tw = compile_treewidth_bip(inst_opt, max_tw=4)
        self.assertIsNotNone(tw)
        self.assertEqual(tw["status"], "optimal")
        self.assertEqual(tw["objective"], bf.objective)

        A_c5 = (
            (1, 1, 0, 0, 0), (-1, -1, 0, 0, 0),
            (0, 1, 1, 0, 0), (0, -1, -1, 0, 0),
            (0, 0, 1, 1, 0), (0, 0, -1, -1, 0),
            (0, 0, 0, 1, 1), (0, 0, 0, -1, -1),
            (1, 0, 0, 0, 1), (-1, 0, 0, 0, -1),
        )
        b_c5 = (1, -1, 1, -1, 1, -1, 1, -1, 1, -1)
        inst_c5 = IPInstance(n=5, A=A_c5, b=b_c5, c=(0,) * 5)
        tw_inf = compile_treewidth_bip(inst_c5, max_tw=4, build_ideal_proof=True)
        self.assertIsNotNone(tw_inf)
        self.assertEqual(tw_inf["status"], "infeasible")
        self.assertLessEqual(tw_inf["treewidth"], 2)
        _assert_ideal_certificate_valid(self, A_c5, b_c5, tw_inf["certificate"])

    def test_tiny_prime_carry_ideal(self):
        # Test equivalence for positive & negative weights on all 2^5 inputs
        E = ((2, -3, 5, -7, 11),)
        d = (6,)
        tc = TinyPrimeCarryIdeal(E, d, 5)
        self.assertTrue(2 * 6 < tc.p < 4 * 6)
        for mask in range(1 << 5):
            x = tuple((mask >> i) & 1 for i in range(5))
            sat_z = sum(E[0][i] * x[i] for i in range(5)) == d[0]
            self.assertEqual(sat_z, tc.evaluates_consistent(x))

        # Test polynomial-time refutation of LP-interior gcd=1 contradiction
        for n_low in (4, 8, 12):
            weights = tuple(2 ** (i + 1) for i in range(n_low)) + (2 ** (n_low + 1) + 1,)
            rhs = 2 ** (n_low + 1) - 1
            tc_bad = TinyPrimeCarryIdeal((weights,), (rhs,), n_low + 1)
            status, _ = tc_bad.solve_linear_and_low_arity()
            self.assertEqual(status, "infeasible")

    def test_candidate_registered_and_sound(self):
        self.assertIn("boolean_ideal_certifier", list_candidates())
        cand = get_candidate("boolean_ideal_certifier")
        instances = []
        instances.extend(generate("random", n=6, m=8, trials=6, seed=11))
        instances.extend(generate("planted", n=7, m=8, trials=6, seed=11))
        instances.extend(generate("3sat", n_vars=6, n_clauses=12, trials=4, seed=11))
        instances.extend(generate("pigeonhole", n_holes=2, trials=1))
        instances.extend(generate("odd_cycle"))
        instances.extend(generate("subset_sum_equality", n=6, trials=5, seed=11))
        evals = batch(cand, instances, preserve=False)
        for ev in evals:
            self.assertIn(ev.verdict, ("correct", "unresolved"))


if __name__ == "__main__":
    unittest.main()
