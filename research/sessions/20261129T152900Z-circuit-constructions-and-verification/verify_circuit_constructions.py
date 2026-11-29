#!/usr/bin/env python3
"""Exact checks for the circuit-construction session.

Nine checks with exact integer and rational arithmetic:

1. The unit criterion: the multilinear inverse exists exactly on the
   infeasible instances, and the orbit table is empty exactly on them.
2. The closed-form coefficients at target one, against Mobius inversion.
3. Full support of the inverse on (2, 3, 2, ..., 2) at target one.
4. Orbit certificates verify, and single-entry tampering is rejected.
5. The elementary-symmetric basis expansion equals the inverse at every
   cube point.
6. The cube-identity reduction from a CNF formula: the circuit built from
   the clauses vanishes on the cube exactly when the formula is
   unsatisfiable.
7. Sampling detection fractions for rare-solution instances.
8. Mixed-radix decisions, extremes, and witnesses against enumeration.
9. Three-term-progression freeness and the exact minimum progression
   cover of the digit sets, plus candidate evidence through the trusted
   evaluator and a direct witness check where the reference is
   unavailable.

Exit status 0 means every check passed. The checks falsify code and
examples; the proofs in the session note carry the universal claims.
"""

import sys
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb, prod

sys.path.insert(0, "research/combinatorial/code")
sys.path.insert(0, "research/combinatorial/tests")

from iplp.candidates import get_candidate
from iplp.certificates import (CertificateError, circuit_gate_count,
                               closed_form_inverse, instance_is_feasible,
                               inverse_by_mobius, inverse_orbit_table,
                               orbit_count, orbit_profile,
                               sampling_soundness_gap,
                               symmetric_basis_coefficients, value_classes,
                               verify_orbit_certificate)
from iplp.evaluator import evaluate
from iplp.generators import (knapsack_bip, modular_twin_bip,
                             subset_sum_equality_bip)
from iplp.model import IPInstance
from iplp.radix import (Unsupported, detect_radix_capacity, digit_set_is_three_ap_free,
                        digit_witness, expand_witness, max_at_most,
                        min_at_least, reachable, total_sum)

from test_circuit_constructions import digit_set, min_progression_cover, subset_sums


def check_unit_criterion():
    """Check the inverse exists exactly on infeasible instances."""
    stats = {"pairs": 0, "infeasible": 0, "feasible": 0}
    for n in range(1, 8):
        for values in combinations_with_replacement(range(1, 8), n):
            total = sum(values)
            for target in range(1, total + 1):
                stats["pairs"] += 1
                coeffs = inverse_by_mobius(values, target)
                table = inverse_orbit_table(values, target)
                feasible = instance_is_feasible(values, target)
                if feasible:
                    stats["feasible"] += 1
                    if coeffs is not None or table is not None:
                        raise AssertionError(f"inverse on feasible {values} {target}")
                else:
                    stats["infeasible"] += 1
                    if coeffs is None or table is None:
                        raise AssertionError(f"missing inverse {values} {target}")
    return stats


def check_closed_form():
    """Check the closed form against Mobius inversion at target one."""
    checked = 0
    for n in range(1, 8):
        for values in combinations_with_replacement(range(2, 8), n):
            if instance_is_feasible(values, 1):
                raise AssertionError("target one should be infeasible here")
            if closed_form_inverse(values) != inverse_by_mobius(values, 1):
                raise AssertionError(f"closed form mismatch {values}")
            checked += 1
    try:
        closed_form_inverse((1, 3))
    except CertificateError:
        raise AssertionError("closed_form_inverse should report None, not raise")
    if closed_form_inverse((1, 3)) is not None:
        raise AssertionError("closed form should decline a unit coefficient")
    return {"multisets": checked, "unit_coefficient_declined": True}


def check_support():
    """Check that the Codex family has full coefficient support at target one."""
    rows = []
    for n in range(2, 11):
        values = (2, 3) + (2,) * (n - 2)
        coeffs = inverse_by_mobius(values, 1)
        support = sum(1 for v in coeffs.values() if v)
        rows.append({"n": n, "support": support, "total": len(coeffs),
                     "orbits": orbit_count(values),
                     "gates": circuit_gate_count(values)})
        if support != 1 << n:
            raise AssertionError(f"support not full at n={n}")
    return rows


def check_orbit_certificate():
    """Check orbit verification and tamper rejection."""
    stats = {"accepted": 0, "rejected": 0}
    for values in ((2, 3, 2, 2), (5, 5, 5), (2, 2, 3, 3, 3), (2, 3, 2, 2, 2, 3)):
        table = inverse_orbit_table(values, 1)
        verify_orbit_certificate(values, 1, table)
        stats["accepted"] += 1
        for profile in orbit_profile(values):
            broken = dict(table)
            broken[profile] = broken[profile] + 1
            try:
                verify_orbit_certificate(values, 1, broken)
            except CertificateError:
                stats["rejected"] += 1
            else:
                raise AssertionError(f"tamper accepted {values} {profile}")
        try:
            verify_orbit_certificate(values, 1, {})
        except CertificateError:
            stats["rejected"] += 1
        else:
            raise AssertionError("empty table accepted")
    return stats


def check_basis_expansion():
    """Check the elementary-symmetric expansion equals the inverse."""
    checked = 0
    for values in ((2, 3, 2, 2), (2, 2, 2), (5, 5, 5), (4, 6, 6, 6), (2, 3, 2)):
        groups = value_classes(values)[1]
        total = sum(values)
        for target in range(1, total + 1):
            if instance_is_feasible(values, target):
                continue
            alpha = symmetric_basis_coefficients(values, target)
            for mask in range(1 << len(values)):
                counts = [sum(1 for i in g if mask >> i & 1) for g in groups]
                expanded = sum(
                    (c * prod(comb(r, d) for r, d in zip(counts, profile))
                     for profile, c in alpha.items()), Fraction(0))
                want = 1 / Fraction(
                    sum(values[i] for i in range(len(values))
                        if mask >> i & 1) - target)
                if expanded != want:
                    raise AssertionError(
                        f"basis mismatch {values} {target} {mask}")
                checked += 1
    return {"cube_points": checked}


def clause_circuit(clauses):
    """Build the cube-identity circuit for a CNF formula as a callable.

    Each clause factor is 1 - prod(1 - literal), so the product over
    clauses is 1 exactly on satisfying assignments.
    """
    def evaluate(point):
        total = 1
        for clause in clauses:
            inner = 1
            for variable, positive in clause:
                literal = point[variable] if positive else 1 - point[variable]
                inner *= 1 - literal
            total *= 1 - inner
        return total
    return evaluate


def check_cube_identity_reduction():
    """Check the CNF reduction: the circuit vanishes iff the formula is unsat."""
    checked = 0
    for n in range(1, 5):
        for mask in range(1 << (3 * n)):
            clauses = []
            for i in range(n):
                clause = []
                for slot in range(3):
                    code = (mask >> (3 * i + slot)) & 1
                    clause.append((i, code == 1))
                clauses.append(clause)
            circuit = clause_circuit(clauses)
            sat = any(circuit(p) != 0 for p in product((0, 1), repeat=n))
            direct = any(
                all(any((p[v] == 1) if pos else (p[v] == 0) for v, pos in clause)
                    for clause in clauses)
                for p in product((0, 1), repeat=n))
            if sat != direct:
                raise AssertionError(f"reduction mismatch {clauses}")
            checked += 1
    return {"formulas": checked}


def check_sampling():
    """Check the sampling detection fraction is exponentially small."""
    rows = []
    for n in (8, 12, 16):
        values = tuple(1 << i for i in range(n))
        fraction = sampling_soundness_gap(values, (1 << n) - 1)
        rows.append({"n": n, "fraction": str(fraction)})
        if fraction != Fraction(1, 1 << n):
            raise AssertionError(f"sampling fraction wrong at n={n}")
    return rows


def verify_mixed_radix_family(values):
    """Check one mixed-radix family and return its decision count."""
    weights, counts, radices = detect_radix_capacity(values)
    sums = subset_sums(values)
    top = total_sum(weights, counts)
    if top != max(sums):
        raise AssertionError(f"total mismatch {values}")
    checks = 0
    for target in range(0, top + 2):
        checks += 1
        if reachable(weights, counts, radices, target) != (target in sums):
            raise AssertionError(f"decision mismatch {values} {target}")
    for high in range(-1, top + 2):
        inside = [s for s in sums if s <= high]
        if max_at_most(weights, counts, radices, high) != (
                max(inside) if inside else None):
            raise AssertionError(f"max mismatch {values} {high}")
    for low in range(-1, top + 2):
        inside = [s for s in sums if s >= low]
        if min_at_least(weights, counts, radices, low) != (
                min(inside) if inside else None):
            raise AssertionError(f"min mismatch {values} {low}")
    for target in sorted(sums):
        multiplicity = digit_witness(weights, counts, radices, target)
        pick = expand_witness(values, weights, counts, multiplicity)
        if sum(v * p for v, p in zip(values, pick)) != target:
            raise AssertionError(f"witness mismatch {values} {target}")
    return checks


def check_radix():
    """Check mixed-radix decisions, extremes, and witnesses exhaustively."""
    families = 0
    checks = 0
    for depth in range(1, 5):
        for bundle in product(range(2, 6), repeat=depth):
            for prefix in product(*[range(1, r) for r in bundle]):
                values = []
                weight = 1
                for i in range(depth):
                    values.extend([weight] * prefix[i])
                    weight *= bundle[i]
                families += 1
                checks += verify_mixed_radix_family(values)
    return {"families": families, "decisions": checks}


def check_separation():
    """Check progression freeness and the exact minimum cover."""
    rows = []
    for base in (3, 4, 5):
        for depth in range(1, 7):
            points = digit_set(base, depth)
            free, witness = digit_set_is_three_ap_free(base, depth)
            if not free:
                raise AssertionError(f"three-term progression {base} {depth} {witness}")
            cover = min_progression_cover(points) if depth <= 4 else None
            if cover is not None and cover != len(points) // 2:
                raise AssertionError(f"cover mismatch {base} {depth}")
            rows.append({"base": base, "depth": depth, "size": len(points),
                         "cover": cover})
    return rows


def check_candidate():
    """Run the candidate through the evaluator and check one large witness."""
    candidate = get_candidate("radix_capacity_solver")
    verdicts = {}
    instances = (subset_sum_equality_bip(n=11, seed=71, trials=8)
                 + knapsack_bip(n=10, seed=72, trials=6)
                 + modular_twin_bip(M=16, trials=4))
    for instance in instances:
        evaluation = evaluate(candidate, instance, preserve=False)
        verdicts[evaluation.verdict] = verdicts.get(evaluation.verdict, 0) + 1
        if evaluation.verdict == "wrong_optimum" or \
                evaluation.verdict == "false_infeasibility":
            raise AssertionError(
                f"candidate wrong on {instance.name}: {evaluation.verdict}")
    direction = []
    weight = 1
    for _ in range(60):
        direction.append(weight)
        weight *= 3
    target = sum(direction[i] for i in range(0, 60, 3))
    instance = IPInstance(
        n=60, A=(tuple(direction), tuple(-v for v in direction)),
        b=(target, -target), c=tuple(direction))
    result = candidate.solve(instance)
    if result.status != "optimal":
        raise AssertionError(f"large instance status {result.status}")
    reached = sum(v * x for v, x in zip(direction, result.x))
    if reached != target or result.objective != target:
        raise AssertionError("large witness does not reach the target")
    for row, bound in zip(instance.A, instance.b):
        if sum(r * x for r, x in zip(row, result.x)) > bound:
            raise AssertionError("large witness is infeasible")
    unsupported = IPInstance(n=3, A=((2, 3, 5), (-2, -3, -5)),
                             b=(7, -7), c=(2, 3, 5))
    if candidate.solve(unsupported).status != "unknown":
        raise AssertionError("candidate should decline outside its class")
    return {"verdicts": verdicts, "large_n": 60, "large_target_bits": target.bit_length()}


def main():
    report = {
        "unit_criterion": check_unit_criterion(),
        "closed_form": check_closed_form(),
        "orbit_certificate": check_orbit_certificate(),
        "basis_expansion": check_basis_expansion(),
        "cube_identity_reduction": check_cube_identity_reduction(),
        "sampling": check_sampling(),
        "radix": check_radix(),
    }
    for name, payload in report.items():
        print(name, payload)
    print("support", check_support())
    print("separation", check_separation())
    print("candidate", check_candidate())
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
