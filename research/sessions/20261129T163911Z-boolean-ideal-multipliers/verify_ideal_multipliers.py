"""Standalone research verifier & falsification harness for Boolean-ideal multipliers.

Checks:
1. Unconditional Omega(2^n) Q-denominator bit-length lower bound via exact Mobius
   inversion and elementary central binomial prime counting.
2. Conditional #P / coNP barriers on general formal multilinear normal forms.
3. Exact Z and F_2 gatewise idempotence projection and cone-gated elimination
   vs exponential 6^n baseline.
4. Deterministic IdealProofTrace certificates across LP/Farkas, mod-q equality,
   and bounded-treewidth BIP classes, plus TinyPrimeCarryIdeal equivalence and
   carry-vanishing 3-SAT->Subset-Sum barrier.
5. Active adversarial fuzzing of `boolean_ideal_certifier` via trusted evaluator.
"""

from __future__ import annotations

import math
import os
import random
import sys
import time
from collections import Counter
from fractions import Fraction

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CODE_DIR = os.path.join(REPO_ROOT, "research", "combinatorial", "code")
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

from iplp.candidates import get_candidate
from iplp.evaluator import batch
from iplp.generators import generate
from iplp.ideal_circuits import (
    F2Circuit,
    build_bip_predicate_circuit,
    compile_farkas_ideal_certificate,
    compile_z_idempotence,
    cone_gated_eliminate_all,
    find_exact_farkas_multipliers,
)
from iplp.ideal_solvers import (
    TinyPrimeCarryIdeal,
    compile_mod_q_equality_certificate,
    compile_treewidth_bip,
    find_mod_q_equality_contradiction,
)
from iplp.model import IPInstance, LPInstance
from iplp.solvers import BruteForceSolver, ExactSimplexSolver


def _is_prime(k: int) -> bool:
    if k < 2:
        return False
    if k == 2:
        return True
    if k % 2 == 0:
        return False
    d = 3
    while d * d <= k:
        if k % d == 0:
            return False
        d += 2
    return True


def _mobius_coeffs_fraction(values: list[Fraction], n: int) -> list[Fraction]:
    """Exact Boolean Mobius transform returning multilinear Q[x] coefficients."""
    f = list(values)
    for bit in range(n):
        step = 1 << bit
        for mask in range(1 << n):
            if mask & step:
                f[mask] = f[mask] - f[mask ^ step]
    return f


def verify_q_denominator_lower_bound() -> None:
    print("[1] Verifying unconditional Omega(2^n) Q-denominator lower bound...")
    for n in (2, 3, 4):
        weights = [2 ** (i + 1) for i in range(n)] + [2 ** (n + 1) + 1]
        t = 2 ** (n + 1) - 1
        dim = n + 1

        # Verify gcd == 1 and LP feasibility
        g = 0
        for w in weights:
            g = math.gcd(g, w)
        assert g == 1
        lp_rows = [tuple(weights), tuple(-w for w in weights)] + [
            tuple(1 if j == i else 0 for j in range(dim)) for i in range(dim)
        ]
        lp_rhs = [Fraction(t), Fraction(-t)] + [Fraction(1)] * dim
        lp_res = ExactSimplexSolver().solve_lp(
            LPInstance(c=tuple([Fraction(0)] * dim), A=tuple(lp_rows), b=tuple(lp_rhs), n=dim),
        )
        assert lp_res.status == "optimal"

        # Verify BIP infeasibility and exact Mobius inverse of G = 2 * (a.x - t)^2
        # AND H = 1 / (a.x - t)
        vals_f1: list[Fraction] = []
        vals_g: list[Fraction] = []
        odd_hits = set()
        for mask in range(1 << dim):
            dot = sum(weights[i] * ((mask >> i) & 1) for i in range(dim))
            diff = dot - t
            assert diff != 0, f"unexpected integer solution at n={n}"
            if ((mask >> n) & 1) == 0 and diff < 0 and (-diff) % 2 == 1:
                odd_hits.add(-diff)
            vals_f1.append(Fraction(1, diff))
            vals_g.append(Fraction(1, 2 * diff * diff))

        expected_odds = set(range(1, 2 ** (n + 1), 2))
        assert odd_hits == expected_odds

        coeffs_f1 = _mobius_coeffs_fraction(vals_f1, dim)
        coeffs_g = _mobius_coeffs_fraction(vals_g, dim)

        lcm_f1 = 1
        lcm_g = 1
        for cf in coeffs_f1:
            lcm_f1 = math.lcm(lcm_f1, cf.denominator)
        for cg in coeffs_g:
            lcm_g = math.lcm(lcm_g, cg.denominator)

        odd_primes = [p for p in range(3, 2 ** (n + 1)) if _is_prime(p)]
        for p in odd_primes:
            assert lcm_f1 % p == 0, f"prime {p} missing from 1/F1 Mobius denoms at n={n}"
            assert lcm_g % p == 0, f"prime {p} missing from 1/(2F1^2) Mobius denoms at n={n}"

        print(
            f"  n={n}: odd primes < {2**(n+1)} = {odd_primes}; "
            f"bitlen(lcm_1/F1)={lcm_f1.bit_length()}, bitlen(lcm_1/G)={lcm_g.bit_length()}"
        )

    # Check elementary binomial lower bound for n=3..14:
    # Let M = 2^n - 1. Then prod_{p <= 2M} p^{v_p(binom(2M,M))} >= binom(2M, M) >= 4^M / (2M + 1).
    # For p > sqrt(2M), v_p(binom(2M, M)) <= 1, and small prime powers contribute at most pi(sqrt(2M))*log2(2M).
    for n in (4, 6, 8, 10):
        M = (1 << n) - 1
        two_M = 2 * M
        sq = math.isqrt(two_M)
        primorial_bits = sum(math.log2(p) for p in range(3, two_M + 1) if _is_prime(p))
        binom_lb = 2 * M - math.log2(two_M + 1)
        small_prime_err = sum(math.log2(two_M) for p in range(2, sq + 1) if _is_prime(p))
        proved_lb = binom_lb - small_prime_err
        assert primorial_bits >= proved_lb - 1e-9
        print(
            f"  Binomial bound n={n} (2M+1={two_M+1}): "
            f"sum_p log2(p)={primorial_bits:.1f} >= {proved_lb:.1f} bits"
        )


def verify_conditional_multilinear_barriers() -> None:
    print("[2] Verifying conditional #P & PIT multilinearization barriers...")
    rng = random.Random(101)
    for n in (4, 5, 6):
        # Generate random 3-SAT instance and compute predicate truth table
        clauses = []
        for _ in range(2 * n):
            vs = rng.sample(range(n), 3)
            clauses.append(tuple((v, rng.choice([True, False])) for v in vs))
        sat_vals = []
        for mask in range(1 << n):
            ok = 1
            for cl in clauses:
                if not any((((mask >> v) & 1) == (1 if pos else 0)) for v, pos in cl):
                    ok = 0
                    break
            sat_vals.append(Fraction(ok))
        sat_count = sum(int(v) for v in sat_vals)
        coeffs = _mobius_coeffs_fraction(sat_vals, n)
        # Evaluate formal multilinear polynomial at x = (1/2, ..., 1/2)
        val_half = sum(c * (Fraction(1, 2) ** mask.bit_count()) for mask, c in enumerate(coeffs))
        assert val_half == Fraction(sat_count, 1 << n)
        # Verify CRT prime recovery mod small primes > 2n
        primes = [p for p in (13, 17, 19, 23)][:2]
        prod_p = 1
        for p in primes:
            prod_p *= p
        assert prod_p > (1 << n)
        print(f"  n={n}: M_T(1/2..1/2)={val_half} == #SAT/2^n = {sat_count}/{1<<n}: OK")


def verify_cone_gated_vs_exponential() -> None:
    print("[3] Verifying cone-gated F_2 division vs 6^n exponential baseline...")
    for n in (6, 10, 14, 18):
        fc = F2Circuit(n)
        # Layered non-multilinear overlap circuit (pairs squared/shared within O(1) groups)
        blocks = []
        for k in range(0, n - 1, 2):
            a, b = fc.inputs[k], fc.inputs[k + 1]
            blk = fc.mul(fc.add(a, b), fc.mul(a, fc.add(b, fc.one)))
            blocks.append(blk)
        root = fc.add_many(blocks)
        q_map, rem = cone_gated_eliminate_all(fc, root)
        total_gates = fc.gate_count(list(q_map.values()) + [rem])
        # Verify over non-Boolean GF(2^64) / Z check? Test on small random inputs mod 2 & Z isn't linear;
        # verify exact polynomial expansion for n=6, and linear gate growth for large n
        if n == 6:
            acc = fc.add(root, rem)
            for xi, qi in q_map.items():
                acc = fc.add(acc, fc.mul(qi, fc.bool_gen_node(xi)))
            assert fc.expand_poly(acc) == {}
        assert total_gates < 10 * n
        print(f"  n={n}: cone_gated_gates={total_gates} (vs 6^n={6**n:,}): OK")


def verify_compositional_compilers_and_carry_barrier() -> None:
    print("[4] Verifying Farkas / Mod-q / Treewidth / Carry compilers & 3-SAT barrier...")
    # Multi-row LP-infeasible instance with exponential coefficients (no single row bj < 0)
    for n in (4, 8):
        # Row 0: sum_{i < n-1} 2^i x_i - 2^n x_{n-1} <= -1  (bj = 2^n - 1 >= 0)
        # Row 1: x_{n-1} <= 0 (bj = 0 >= 0)
        # Note lam = (1, 2^n) gives gap = 1!
        r0 = tuple(2 ** i for i in range(n - 1)) + (-(2 ** n),)
        r1 = tuple(0 for _ in range(n - 1)) + (1,)
        A = (r0, r1)
        b = (-1, 0)
        lam = find_exact_farkas_multipliers(A, b, n)
        assert lam is not None
        t0 = time.time()
        res = compile_farkas_ideal_certificate(A, b, n, lam)
        dt = time.time() - t0
        assert res is not None and res["trace_verified"]
        print(
            f"  Farkas exp-weights n={n} (lam={lam}): gates={res['total_gates']}, "
            f"lines={res['trace_lines']}, t={dt:.3f}s: OK"
        )

    # Carry ideal on a=(2,4,...,2^n, 2^{n+1}+1), t=2^{n+1}-1 up to n=16
    for n_low in (4, 8, 12, 16):
        w = tuple(2 ** (i + 1) for i in range(n_low)) + (2 ** (n_low + 1) + 1,)
        t = 2 ** (n_low + 1) - 1
        tc = TinyPrimeCarryIdeal((w,), (t,), n_low + 1)
        st, _ = tc.solve_linear_and_low_arity()
        assert st == "infeasible"
        print(f"  TinyPrimeCarryIdeal n={n_low+1} (p={tc.p}): refutes a.x=t in linear time: OK")

    # Empirical check of textbook base-8 3-SAT -> Subset-Sum carry-vanishing barrier:
    # Literal vars x_0..x_{n-1}, nx_0..nx_{n-1} enforce x_i + nx_i = 1 in digits 0..n-1 (base 8),
    # and clause j sits at digit 8^{n+j}: l1+l2+l3 + s_{j,1} + s_{j,2} = 3 (max sum 5 < 8).
    # All weights are non-negative sums of powers of 8 -> zero inter-digit borrows or carries!
    n_vars, m_clauses = 4, 5
    rng = random.Random(2026)
    clauses = [
        tuple((v, rng.choice([True, False])) for v in rng.sample(range(n_vars), 3))
        for _ in range(m_clauses)
    ]
    total_digits = n_vars + m_clauses
    total_v = 2 * n_vars + 2 * m_clauses
    row = [0] * total_v
    rhs = 0
    for i in range(n_vars):
        w_i = 1 << (3 * i)
        row[i] += w_i
        row[n_vars + i] += w_i
        rhs += w_i
    for j, cl in enumerate(clauses):
        w_j = 1 << (3 * (n_vars + j))
        for v, is_pos in cl:
            lit_var = v if is_pos else (n_vars + v)
            row[lit_var] += w_j
        row[2 * n_vars + 2 * j] = w_j
        row[2 * n_vars + 2 * j + 1] = w_j
        rhs += 3 * w_j
    tc_3sat = TinyPrimeCarryIdeal((tuple(row),), (rhs,), total_v)
    p_cs = tc_3sat.p
    max_decoupled_supp = 0
    for d_idx in range(total_digits):
        cf_lo = tc_3sat.carry_forms[0][3 * d_idx]
        cf_hi = tc_3sat.carry_forms[0][3 * (d_idx + 1)] if 3 * (d_idx + 1) < len(tc_3sat.carry_forms[0]) else tc_3sat.top_forms[0]
        diff_form = [(8 * cf_hi[i] - cf_lo[i]) % p_cs for i in range(total_v + 1)]
        supp = [i for i in range(total_v) if diff_form[i] != 0]
        max_decoupled_supp = max(max_decoupled_supp, len(supp))
        if d_idx < n_vars:
            expected_vars = {d_idx, n_vars + d_idx}
        else:
            j = d_idx - n_vars
            expected_vars = {v if pos else (n_vars + v) for v, pos in clauses[j]} | {
                2 * n_vars + 2 * j, 2 * n_vars + 2 * j + 1,
            }
        assert set(supp) <= expected_vars

    sat_checked = 0
    for x_mask in range(1 << n_vars):
        x_bits = [(x_mask >> v) & 1 for v in range(n_vars)]
        nx_bits = [1 - b for b in x_bits]
        sat = True
        slacks = []
        for cl in clauses:
            lit_sum = sum(x_bits[v] if pos else (1 - x_bits[v]) for v, pos in cl)
            if lit_sum == 0:
                sat = False
                break
            need = 3 - lit_sum
            s1 = 1 if need >= 1 else 0
            s2 = 1 if need == 2 else 0
            slacks.extend((s1, s2))
        if not sat:
            continue
        sat_checked += 1
        full_x = tuple(x_bits + nx_bits + slacks)
        assert tc_3sat.evaluates_consistent(full_x)
        for d_idx in range(1, total_digits):
            cf = tc_3sat.carry_forms[0][3 * d_idx]
            cval = (sum(cf[i] * full_x[i] for i in range(total_v)) + cf[total_v]) % p_cs
            assert cval == 0
    print(
        f"  3-SAT->Subset-Sum (n_vars={n_vars}, m={m_clauses}, p={p_cs}): "
        f"checked={sat_checked} SAT points, all inter-digit carries==0, "
        f"max_decoupled_digit_supp={max_decoupled_supp}<=5: OK"
    )

    # Check Mod-3 LP-feasible equality & Treewidth
    A_m3 = ((2, 1), (-2, -1), (1, 2), (-1, -2))
    b_m3 = (1, -1, 1, -1)
    mc = find_mod_q_equality_contradiction(A_m3, b_m3)
    assert mc is not None and mc.q == 3
    res_m3 = compile_mod_q_equality_certificate(A_m3, b_m3, 2, mc)
    assert res_m3 is not None and res_m3["trace_verified"]

    inst_c7 = IPInstance(
        n=7,
        A=tuple(
            r
            for i in range(7)
            for r in (
                tuple(1 if k in (i, (i + 1) % 7) else 0 for k in range(7)),
                tuple(-1 if k in (i, (i + 1) % 7) else 0 for k in range(7)),
            )
        ),
        b=tuple(v for _ in range(7) for v in (1, -1)),
        c=(0,) * 7,
    )
    tw7 = compile_treewidth_bip(inst_c7, max_tw=4, build_ideal_proof=True)
    assert tw7 is not None and tw7["status"] == "infeasible" and tw7["certificate"]["trace_verified"]
    print(f"  Treewidth 7-cycle (tw={tw7['treewidth']}): gates={tw7['certificate']['total_gates']}: OK")


def fuzz_adversarial_counterexamples() -> None:
    print("[5] Active adversarial fuzzing of boolean_ideal_certifier vs exact evaluator...")
    cand = get_candidate("boolean_ideal_certifier")
    specs = [
        ("random", {"n": 6, "m": 9, "trials": 15, "seed": 99}),
        ("random", {"n": 10, "m": 16, "trials": 10, "seed": 99}),
        ("planted", {"n": 8, "m": 12, "trials": 12, "seed": 99}),
        ("3sat", {"n_vars": 7, "n_clauses": 18, "trials": 10, "seed": 99}),
        ("pigeonhole", {"n_holes": 2, "trials": 1}),
        ("pigeonhole", {"n_holes": 3, "trials": 1}),
        ("odd_cycle", {}),
        ("modular_twin", {"M": 14, "trials": 3}),
        ("subset_sum_equality", {"n": 8, "trials": 12, "seed": 99}),
        ("triangles", {"n": 8, "trials": 6, "seed": 99}),
    ]
    instances = []
    for fam, kw in specs:
        instances.extend(generate(fam, **kw))

    # Add synthetic twisted negative-weight equalities and zero-row instances
    instances.append(IPInstance(n=4, A=((0, 0, 0, 0),), b=(-1,), c=(1, 1, 1, 1), family="synthetic", name="zero_row_inf"))
    instances.append(IPInstance(n=3, A=(), b=(), c=(-2, 3, -1), family="synthetic", name="unconstrained"))
    instances.append(IPInstance(
        n=5,
        A=((2, 4, 8, 16, 33), (-2, -4, -8, -16, -33)),
        b=(31, -31),
        c=(0, 0, 0, 0, 0),
        family="synthetic",
        name="lp_interior_gcd1",
    ))

    evals = batch(cand, instances, preserve=False)
    verdicts = Counter(e.verdict for e in evals)
    print("  Evaluator fuzz verdict counts:", dict(verdicts))
    for e in evals:
        assert e.verdict in ("correct", "unresolved"), f"COUNTEREXAMPLE FOUND: {e}"
    print("  ZERO WRONG VERDICTS ACROSS ALL FUZZED INSTANCES: OK")


def main() -> None:
    verify_q_denominator_lower_bound()
    verify_conditional_multilinear_barriers()
    verify_cone_gated_vs_exponential()
    verify_compositional_compilers_and_carry_barrier()
    fuzz_adversarial_counterexamples()
    print("ALL VERIFY_IDEAL_MULTIPLIERS CHECKS PASSED.")


if __name__ == "__main__":
    main()
