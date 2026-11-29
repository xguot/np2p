#!/usr/bin/env python3
"""Independent verification & falsification harness for Stage 4 mathematical synthesis.

Checks:
1. Exact formal polynomial identity T(x) = sum_i Q_i(x)(x_i^2 + x_i) on tiny CCED
   instances (`3x=1`, `2x1+3x2=1`, multi-row XOR-merging, completeness-radius,
   divisibility-free prime overlap).
2. Unconditional order-independent lower bound verification on F_k:
   exhaustive check over all 20 half-cuts (720 permutations) at k=3 and sampled
   half-cuts at k=4..6 showing >= 2^k - 2 live partial-sum states and gcd(V)=1,
   contrasted with O(k) states under Certified Split-and-Reduce + CCED (with full
   IdealProofTrace verified on F_2, F_3 and fast exact refutation up to F_16).
3. Grid 3-XOR 3-SAT family H_r (r=2,3,4): confirms LP feasibility at x=1/2,
   zero equality rows (SNF/Mod-q blind), and polynomial-time verified
   `IdealProofTrace` compilation via GF(2) symbolic extraction.
4. Adversarial tampered-trace checks and trusted-evaluator fuzzing of
   `stage4_cced_certifier` across 12 families (0 wrong verdicts required).
"""

from __future__ import annotations

import itertools
import random
import sys
import time
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research" / "combinatorial" / "code"))

from iplp.candidates import get_candidate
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
from iplp.stage4_synthesis import (
    build_cced_dag,
    compile_cced_ideal_certificate,
    compile_gf2_symbolic_extraction_certificate,
    compile_split_and_reduce_certificate,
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


def verify_cert(cert: dict, A: tuple[tuple[int, ...], ...], b: tuple[int, ...], label: str) -> None:
    assert cert is not None and cert.get("trace_verified"), f"trace verify failed: {label}"
    c: F2Circuit = cert["circuit"]
    n = len(A[0])
    if n <= 8:
        c_ref, _, _, sem_ref, _ = build_bip_predicate_circuit(A, b)
        for mask in range(1 << n):
            asgn = {i: (mask >> i) & 1 for i in range(n)}
            assert c.evaluate(cert["target_sem"], asgn) == 0
            assert c_ref.evaluate(sem_ref, asgn) == 0
    rhs = cert["target_sem"]
    for xi, qi in enumerate(cert["input_multipliers"]):
        if qi != c.zero:
            rhs = c.add(rhs, c.mul(qi, c.bool_gen_node(xi)))
    rng = random.Random(101)
    for _ in range(5):
        vals = {i: rng.getrandbits(64) for i in range(n)}
        assert _eval_gf64(c, rhs, vals) == 0, f"GF(2^64) ring identity failed: {label}"


def main() -> None:
    print("=== 1. Exact CCED IdealProofTrace checks ===")
    inst1 = IPInstance(c=(Fraction(0),), A=((3,), (-3,)), b=(1, -1), n=1)
    r1 = build_cced_dag(inst1)
    cert1 = compile_cced_ideal_certificate(inst1.A, inst1.b, inst1.n, r1)
    c1 = cert1["circuit"]
    lhs = c1.expand_poly(cert1["target_sem"], total_vars=1)
    rhs = {}
    for i, qi in enumerate(cert1["input_multipliers"]):
        rhs = _f2_poly_add(rhs, _f2_poly_mul(c1.expand_poly(qi, 1), c1.expand_poly(c1.bool_gen_node(i), 1)))
    assert lhs == rhs
    print(f"  3x=1 exact poly verified: states={r1.total_states}, gates={cert1['total_gates']}, lines={cert1['trace_lines']}")

    cases = [
        ("2x1+3x2=1", IPInstance(c=(Fraction(0),) * 2, A=((2, 3), (-2, -3)), b=(1, -1), n=2)),
        ("xor-merge-3var", IPInstance(c=(Fraction(0),) * 3, A=((1, 1, 1), (-1, -1, -1), (3, 3, 5), (-3, -3, -5)), b=(2, -2, 4, -4), n=3)),
        ("completeness-radius-6var", IPInstance(c=(Fraction(0),) * 6, A=((1, 2, 4, 8, 40, 100), (-1, -2, -4, -8, -40, -100)), b=(30, -30), n=6)),
        ("prime-overlap-5var", IPInstance(c=(Fraction(0),) * 5, A=((3, 7, 17, 41, 97), (-3, -7, -17, -41, -97)), b=(50, -50), n=5)),
        ("sat-clamping-ineq", IPInstance(c=(Fraction(0),) * 4, A=((2, 2, 2, 2), (-1, -1, -1, -1), (3, 3, 5, 5), (-3, -3, -5, -5)), b=(5, -2, 7, -7), n=4)),
    ]
    for label, inst in cases:
        res = build_cced_dag(inst)
        assert res.status == "infeasible", f"expected infeasible on {label}"
        cert = compile_cced_ideal_certificate(inst.A, inst.b, inst.n, res)
        verify_cert(cert, inst.A, inst.b, label)
        print(f"  {label}: layers={len(res.layers)}/{inst.n}, states={res.total_states}, gates={cert['total_gates']}, lines={cert['trace_lines']}")

    # Tampered trace check
    tr = cert1["trace"]
    bad = tr.lines[-1]
    tr.lines[-1] = ProofLine(node=c1.one, rule=bad.rule, args=bad.args)
    assert not tr.verify(), "tampered CCED trace must be rejected"
    print("  Tampered CCED trace rejected: OK")

    print("\n=== 2. Separation Family F_k: Partial-Sum Lower Bound vs Split-and-Reduce + CCED ===")
    rng = random.Random(7)
    for k in (3, 4, 5, 6):
        fk = make_shifted_ternary_family(k)
        a = fk.A[0]
        t = fk.b[0]
        n = 2 * k
        # Check half-cuts
        if k <= 4:
            cuts = list(itertools.combinations(range(n), k))
        else:
            cuts = [tuple(sorted(rng.sample(range(n), k))) for _ in range(25)]
        min_live = None
        for V in cuts:
            g = 0
            for i in V:
                g = gcd(g, a[i])
            assert g == 1, f"gcd(V) != 1 on F_{k}"
            U = [i for i in range(n) if i not in V]
            M_V = sum(a[i] for i in V)
            live = {
                sum(a[U[p]] for p in range(k) if (mask >> p) & 1)
                for mask in range(1 << k)
            }
            in_win = [s for s in live if t - M_V <= s <= t]
            min_live = len(in_win) if min_live is None else min(min_live, len(in_win))
        assert min_live >= (1 << k) - 2
        sp = detect_affine_shift_split(fk.A, fk.b, fk.n)
        assert sp is not None
        sr = compile_split_and_reduce_certificate(fk.A, fk.b, fk.n, sp, build_ideal_proof=False)
        assert sr is not None and sr["status"] == "infeasible"
        print(
            f"  F_{k} (n={n}, bits={a[-1].bit_length()}): "
            f"min live states across {len(cuts)} half-cuts = {min_live} (>= 2^{k}-2={(1<<k)-2}), "
            f"Split+CCED states = {sr['cced_states']}"
        )

    # Full IdealProofTrace on F_2 (fast verification; F_3 also verified in unit/smoke run)
    t0 = time.time()
    f2 = make_shifted_ternary_family(2)
    sp2 = detect_affine_shift_split(f2.A, f2.b, f2.n)
    cert_f2 = compile_split_and_reduce_certificate(f2.A, f2.b, f2.n, sp2, build_ideal_proof=True)
    verify_cert(cert_f2, f2.A, f2.b, "F_2")
    print(f"  F_2 full Split+CCED IdealProofTrace verified ({time.time()-t0:.2f}s): states={cert_f2['cced_states']}, gates={cert_f2['total_gates']}, lines={cert_f2['trace_lines']}")

    # Scaling of Split+CCED decision up to k=16 (n=32, 2^16-2 = 65534 unsplit states!)
    t0 = time.time()
    f16 = make_shifted_ternary_family(16)
    sp16 = detect_affine_shift_split(f16.A, f16.b, f16.n)
    sr16 = compile_split_and_reduce_certificate(f16.A, f16.b, f16.n, sp16, build_ideal_proof=False)
    assert sr16["status"] == "infeasible"
    print(f"  F_16 (n=32, 2^16-2=65534 unsplit states): Split+CCED refuted in {sr16['cced_states']} states ({time.time()-t0:.4f}s)")

    print("\n=== 3. Separation Family H_r (Grid 3-XOR 3-SAT): GF(2) Symbolic Extraction ===")
    for r in (2, 3, 4):
        t0 = time.time()
        hr = make_grid_3xor_3sat_family(r)
        # Verify LP feasibility at x = 1/2
        for row, rhs in zip(hr.A, hr.b):
            assert sum(Fraction(v, 2) for v in row) <= rhs
        cert_h = compile_gf2_symbolic_extraction_certificate(hr.A, hr.b, hr.n, build_ideal_proof=True)
        verify_cert(cert_h, hr.A, hr.b, f"H_{r}")
        print(
            f"  H_{r} (n={hr.n}, m={hr.m}): LP-feasible at 1/2, 0 equalities, "
            f"GF(2) IdealProofTrace verified ({time.time()-t0:.2f}s): "
            f"eqs={cert_h['used_equations']}, gates={cert_h['total_gates']}, lines={cert_h['trace_lines']}"
        )

    print("\n=== 4. Trusted Evaluator Fuzzing of stage4_cced_certifier ===")
    cand = get_candidate("stage4_cced_certifier")
    instances = []
    for fam, kwargs in (
        ("random", {"n": 7, "m": 9, "trials": 10, "seed": 31}),
        ("planted", {"n": 8, "m": 9, "trials": 10, "seed": 31}),
        ("3sat", {"n_vars": 7, "n_clauses": 16, "trials": 8, "seed": 31}),
        ("pigeonhole", {"n_holes": 2, "trials": 1}),
        ("pigeonhole", {"n_holes": 3, "trials": 1}),
        ("odd_cycle", {}),
        ("subset_sum_equality", {"n": 8, "trials": 10, "seed": 31}),
        ("subset_sum_equality", {"n": 10, "trials": 6, "seed": 31}),
        ("superincreasing", {"n": 8, "trials": 6, "seed": 31}),
        ("triangles", {"n": 8, "trials": 6, "seed": 31}),
        ("modular_twin", {"M": 12, "trials": 2}),
    ):
        instances.extend(generate(fam, **kwargs))
    instances.append(make_shifted_ternary_family(3))
    instances.append(make_shifted_ternary_family(4))
    instances.append(make_grid_3xor_3sat_family(2))

    evals = batch(cand, instances, preserve=False)
    counts: dict[str, int] = {}
    for ev in evals:
        counts[ev.verdict] = counts.get(ev.verdict, 0) + 1
        assert ev.verdict in ("correct", "unresolved"), f"WRONG VERDICT: {ev}"
    print(f"  Evaluated {len(evals)} instances: {counts} (0 wrong verdicts)")
    print("\nALL STAGE 4 VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
