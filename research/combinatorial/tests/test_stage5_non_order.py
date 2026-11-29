"""Unit tests for Stage 5 non-order-based certified reductions into IdealProofTrace."""

import random
import unittest

from iplp.candidates import get_candidate, list_candidates
from iplp.evaluator import batch
from iplp.generators import generate
from iplp.ideal_circuits import (
    F2Circuit,
    ProofLine,
    compile_farkas_ideal_certificate,
    find_exact_farkas_multipliers,
)
from iplp.ideal_solvers import find_mod_q_equality_contradiction
from iplp.solvers import BruteForceSolver, ExactSimplexSolver
from iplp.stage4_synthesis import make_grid_3xor_3sat_family, make_shifted_ternary_family
from iplp.stage5_non_order import (
    compile_general_radix_peel_step,
    detect_general_radix_unpack,
    make_Jk_hall_violator,
    make_permutation_Jk,
    make_tutte_barrier_matching_family,
    solve_via_non_order_unpacking,
)
from iplp.verifier import verify_feasible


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
            cache[cur] = (
                (cache[spec[1]] ^ cache[spec[2]])
                if kind == "add"
                else _gf64_mul(cache[spec[1]], cache[spec[2]])
            )
        else:
            stack.append((cur, True))
            if spec[2] not in cache:
                stack.append((spec[2], False))
            if spec[1] not in cache:
                stack.append((spec[1], False))
    return cache[root]


def _assert_ring_identity(tc: unittest.TestCase, cert: dict, n: int) -> None:
    tc.assertIsNotNone(cert)
    tc.assertTrue(cert["trace_verified"])
    c: F2Circuit = cert["circuit"]
    rhs = cert["target_sem"]
    for xi, qi in enumerate(cert["input_multipliers"]):
        if qi != c.zero:
            rhs = c.add(rhs, c.mul(qi, c.bool_gen_node(xi)))
    rng = random.Random(2026)
    for _ in range(3):
        vals = {i: rng.getrandbits(64) for i in range(n)}
        tc.assertEqual(_eval_gf64(c, rhs, vals), 0)


class TestStage5NonOrderReductions(unittest.TestCase):
    def test_clears_canonical_and_weighted_Jk_through_k10(self):
        rng = random.Random(17)
        for k in (3, 4, 6, 8, 10):
            costs = tuple(rng.randint(1, 25) for _ in range(k * k))
            inst, _ = make_permutation_Jk(k, costs=costs)
            res = solve_via_non_order_unpacking(
                inst,
                build_ideal_proof=(k == 3),
                max_trace_n=12,
                max_trace_blocks=8,
            )
            self.assertIsNotNone(res)
            self.assertEqual(res["status"], "optimal")
            self.assertTrue(verify_feasible(inst, res["x"]))
            if k == 3:
                bf = BruteForceSolver().solve_ip(inst)
                self.assertEqual(res["objective"], bf.objective)
                _assert_ring_identity(self, res["optimality_certificate"], inst.n)

    def test_clears_infeasible_Jk_hall_with_verified_ideal_proof_trace(self):
        for k in (3, 4, 6, 8):
            inst, _ = make_Jk_hall_violator(k)
            res = solve_via_non_order_unpacking(
                inst,
                build_ideal_proof=(k <= 4),
                max_trace_n=12,
                max_trace_blocks=10,
            )
            self.assertIsNotNone(res)
            self.assertEqual(res["status"], "infeasible")
            if k <= 4:
                _assert_ring_identity(self, res["certificate"], inst.n)
                # Tampered trace must be rejected
                tr = res["certificate"]["trace"]
                bad = tr.lines[-1]
                tr.lines[-1] = ProofLine(node=res["certificate"]["circuit"].one, rule=bad.rule, args=bad.args)
                self.assertFalse(tr.verify())

    def test_non_power_of_2_bases_and_general_radix_peel_trace(self):
        for k, B in ((4, 5), (6, 7), (8, 9), (6, 101)):
            inst, _ = make_permutation_Jk(k, base=B)
            res = solve_via_non_order_unpacking(inst, build_ideal_proof=False)
            self.assertIsNotNone(res)
            self.assertEqual(res["status"], "optimal")
            self.assertTrue(verify_feasible(inst, res["x"]))

            inst_h, _ = make_Jk_hall_violator(k, base=B)
            res_h = solve_via_non_order_unpacking(inst_h, build_ideal_proof=False)
            self.assertIsNotNone(res_h)
            self.assertEqual(res_h["status"], "infeasible")

        # Exact verified base-3 general radix peeling trace on LP-feasible 1*x0 + 3*x1 + 9*x2 = 5
        a_g = (1, 3, 9)
        t_g = 5
        A_g = (a_g, tuple(-v for v in a_g))
        b_g = (t_g, -t_g)
        steps, _ = detect_general_radix_unpack(a_g, t_g)
        cert_g = compile_general_radix_peel_step(
            A_g, b_g, 3, 0, 1, steps[0], (False, False, False),
            lambda An, bn: compile_farkas_ideal_certificate(An, bn, 3, find_exact_farkas_multipliers(An, bn, 3)),
        )
        _assert_ring_identity(self, cert_g, 3)

    def test_tutte_barrier_next_separating_family_in_P(self):
        # T_1 (10 vertices, 12 edges): infeasible, yet LP-feasible & Mod-q/SNF blind even unpacked!
        t1_unp = make_tutte_barrier_matching_family(1, packed=False)
        bf = BruteForceSolver().solve_ip(t1_unp)
        self.assertEqual(bf.status, "infeasible")
        lp = ExactSimplexSolver().solve_lp(t1_unp.lp_relaxation())
        self.assertEqual(lp.status, "optimal")
        self.assertIsNone(find_mod_q_equality_contradiction(t1_unp.A, t1_unp.b))
        t1_pk = make_tutte_barrier_matching_family(1, packed=True)
        self.assertIsNone(solve_via_non_order_unpacking(t1_pk, build_ideal_proof=False))

    def test_stage5_candidate_registered_and_sound_on_evaluator(self):
        self.assertIn("stage5_non_order_certifier", list_candidates())
        cand = get_candidate("stage5_non_order_certifier")

        # Verify J_6 (n=36, where Stage-4 CCED stalled with unknown!) clears immediately!
        j6, _ = make_permutation_Jk(6)
        r6 = cand.solve(j6)
        self.assertEqual(r6.status, "optimal")
        self.assertTrue(verify_feasible(j6, r6.x))

        # Verify evaluator soundness across diverse families + F_3 + H_2 + J_3 + J_3_hall
        instances = []
        instances.extend(generate("random", n=6, m=8, trials=6, seed=23))
        instances.extend(generate("planted", n=7, m=8, trials=6, seed=23))
        instances.extend(generate("3sat", n_vars=6, n_clauses=12, trials=4, seed=23))
        instances.extend(generate("pigeonhole", n_holes=2, trials=1))
        instances.extend(generate("odd_cycle"))
        instances.extend(generate("subset_sum_equality", n=6, trials=5, seed=23))
        instances.append(make_shifted_ternary_family(3))
        instances.append(make_grid_3xor_3sat_family(2))
        j3, _ = make_permutation_Jk(3)
        j3h, _ = make_Jk_hall_violator(3)
        instances.extend([j3, j3h])

        evals = batch(cand, instances, preserve=False)
        for ev in evals:
            self.assertIn(ev.verdict, ("correct", "unresolved"))

    def test_pow2_trace_edge_cases(self):
        """Regression tests for empty-block, over-capacity-block, and total-cancellation traces."""
        from iplp.model import IPInstance

        cand = get_candidate("stage5_non_order_certifier")
        edge_cases = [
            ((2, 4), 1),      # empty block 0 == 1
            ((1, 8), 6),      # empty middle block 0 == 1
            ((1, 1, 8), 3),   # over-capacity block x0 + x1 == 3 > 2
            ((36, 24), 48),   # modtwin-unsol-12-0: exact total variable cancellation
        ]
        for a, t in edge_cases:
            n = len(a)
            inst = IPInstance(
                n=n, c=(0,) * n, A=(a, tuple(-v for v in a)), b=(t, -t),
                family="edge", name=f"edge-{a}-{t}",
            )
            res = solve_via_non_order_unpacking(inst, build_ideal_proof=True, max_trace_n=10, max_trace_blocks=10)
            self.assertIsNotNone(res)
            self.assertEqual(res["status"], "infeasible")
            _assert_ring_identity(self, res["certificate"], n)
            ev = batch(cand, [inst], preserve=False)[0]
            self.assertEqual(ev.verdict, "correct")


if __name__ == "__main__":
    unittest.main()
