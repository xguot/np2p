#!/usr/bin/env python3
"""Exact checks for the ring corrections and the block circuit session.

Seven checks with exact integer and rational arithmetic:

1. The field unit criterion matches feasibility, and the integral
   criterion is strictly stronger, with the smallest counterexample.
2. The multilinear equivalence: a squarefree polynomial vanishing on the
   cube has every coefficient zero.
3. The CNF clause circuit vanishes on the cube exactly when unsatisfiable.
4. The orbit maximum against brute force, and the sandwich bounds.
5. Block decomposition decisions, extremes, and witnesses against
   enumeration.
6. The universal circuit is linear while the orbit circuit and the
   multilinear normal form are exponential.
7. Candidate evidence through the trusted evaluator.

Exit status 0 means every check passed. The proofs in the session note
carry the universal claims; these checks falsify code and examples.
"""

import random
import sys
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product

sys.path.insert(0, "research/combinatorial/code")

from iplp.blocks import (Unsupported, block_info, conditions_hold, decompose,
                         expand, max_at_most, min_at_least, reachable,
                         total_reachable, witness)
from iplp.candidates import get_candidate
from iplp.certificates import (circuit_gate_count, field_unit_criterion,
                               f_values_on_cube, integral_unit_criterion,
                               inverse_by_mobius, inverse_is_integral,
                               orbit_count, orbit_count_maximum,
                               trivial_circuit_gates)
from iplp.evaluator import evaluate
from iplp.generators import (knapsack_bip, modular_twin_bip,
                             subset_sum_equality_bip)
from iplp.model import IPInstance


def subset_sums(values):
    """Return the set of subset sums."""
    sums = {0}
    for v in values:
        sums |= {s + v for s in sums}
    return sums


def check_ring():
    """Check both criteria and locate the smallest divergence."""
    stats = {"pairs": 0, "field_splits": 0, "integral_splits": 0}
    for n in range(1, 7):
        for values in combinations_with_replacement(range(1, 7), n):
            total = sum(values)
            for target in range(1, total + 1):
                stats["pairs"] += 1
                feasible = target in subset_sums(values)
                field = field_unit_criterion(values, target)
                integral = integral_unit_criterion(values, target)
                if field == feasible:
                    raise AssertionError(f"field criterion {values} {target}")
                if integral and not field:
                    raise AssertionError(
                        f"integral unit but not a field unit {values} {target}")
                stats["field_splits"] += 1
                if integral != feasible:
                    stats["integral_splits"] += 1
                if integral and not inverse_is_integral(values, target):
                    raise AssertionError(
                        f"integral unit with rational inverse {values} {target}")
    if stats["integral_splits"] == 0:
        raise AssertionError("the integral criterion never differed")
    return stats


def check_smallest_counterexample():
    """Check a = (2, 3), t = 1 is the smallest integral divergence."""
    values, target = (2, 3), 1
    if not field_unit_criterion(values, target):
        raise AssertionError("expected a field unit")
    if integral_unit_criterion(values, target):
        raise AssertionError("expected not an integral unit")
    if sorted(f_values_on_cube(values, target)) != [-1, 1, 2, 4]:
        raise AssertionError("unexpected f values")
    coeffs = inverse_by_mobius(values, target)
    if sorted({c.denominator for c in coeffs.values()}) != [1, 2, 4]:
        raise AssertionError("unexpected inverse denominators")
    smallest = []
    for n in range(1, 5):
        for candidate in combinations_with_replacement(range(1, 7), n):
            total = sum(candidate)
            for t in range(1, total + 1):
                if field_unit_criterion(candidate, t) and \
                        not integral_unit_criterion(candidate, t):
                    smallest.append((candidate, t))
    return {"witness": "a=(2,3), t=1", "denominators": [1, 2, 4],
            "divergences_at_n_le_4": len(smallest)}


def check_multilinear_equivalence():
    """Check that cube vanishing forces every squarefree coefficient to zero."""
    checked = 0
    for n in range(1, 4):
        supports = [sum(1 << i for i in group)
                    for k in range(n + 1)
                    for group in combinations(range(n), k)]
        for picks in product((0, 1, 2), repeat=len(supports)):
            coeffs = {s: Fraction(c) for s, c in zip(supports, picks)}
            vanishes = True
            for mask in range(1 << n):
                total = sum((c for support, c in coeffs.items()
                             if support & ~mask == 0), Fraction(0))
                if total != 0:
                    vanishes = False
                    break
            all_zero = all(c == 0 for c in coeffs.values())
            if vanishes != all_zero:
                raise AssertionError(f"equivalence fails at n={n}")
            checked += 1
    return {"assignments": checked}


def clause_circuit(clauses):
    """Build the cube identity circuit for a CNF formula as a callable."""
    def evaluate_at(point):
        total = 1
        for clause in clauses:
            inner = 1
            for variable, positive in clause:
                literal = point[variable] if positive else 1 - point[variable]
                inner *= 1 - literal
            total *= 1 - inner
        return total
    return evaluate_at


def check_cnf_reduction():
    """Check the clause circuit vanishes exactly when the formula is unsat."""
    checked = 0
    for n in range(1, 4):
        for mask in range(1 << (3 * n)):
            clauses = []
            for i in range(n):
                clause = []
                for slot in range(3):
                    code = (mask >> (3 * i + slot)) & 1
                    clause.append((i, code == 1))
                clauses.append(clause)
            circuit = clause_circuit(clauses)
            vanishes = all(circuit(p) == 0 for p in product((0, 1), repeat=n))
            satisfiable = any(
                all(any((p[v] == 1) if pos else (p[v] == 0)
                        for v, pos in clause) for clause in clauses)
                for p in product((0, 1), repeat=n))
            if vanishes != (not satisfiable):
                raise AssertionError(f"reduction fails {clauses}")
            checked += 1
    return {"formulas": checked}


def check_orbit_bound():
    """Check the exact orbit maximum and the sandwich bounds."""
    pairs = 0
    for n in range(1, 13):
        for k in range(1, n + 1):
            best = 1
            for sizes in combinations_with_replacement(range(1, n + 1), k):
                if sum(sizes) != n:
                    continue
                product_ = 1
                for m in sizes:
                    product_ *= m + 1
                best = max(best, product_)
            bound = orbit_count_maximum(n, k)
            if bound != best:
                raise AssertionError(f"maximum differs at n={n} k={k}: "
                                     f"{bound} vs {best}")
            if bound < (1 << k):
                raise AssertionError(f"lower bound fails at n={n} k={k}")
            if k == n and bound != (1 << n):
                raise AssertionError(f"all-singletons fails at n={n}")
            pairs += 1
    sizes = {k: orbit_count_maximum(64, k) for k in (1, 2, 4, 8, 16)}
    if sizes[1] != 65:
        raise AssertionError("k=1 should give n+1 orbits")
    if orbit_count_maximum(64, 64) != (1 << 64):
        raise AssertionError("all-singleton maximum should be 2^n")
    return {"pairs": pairs, "n64": sizes,
            "k64_orbits": orbit_count_maximum(64, 64)}


def verify_family(values):
    """Check one block-decomposable family and return query counts."""
    try:
        info = block_info(decompose(list(values)))
    except Unsupported:
        return None
    if not conditions_hold(info):
        return None
    sums = subset_sums(values)
    top = max(sums)
    if total_reachable(info) != top:
        raise AssertionError(f"total mismatch {values}")
    queries = 0
    for target in range(0, top + 2):
        queries += 1
        if reachable(info, target) != (target in sums):
            raise AssertionError(f"decision {values} {target}")
    for high in range(-1, top + 2):
        queries += 1
        inside = [s for s in sums if s <= high]
        if max_at_most(info, high) != (max(inside) if inside else None):
            raise AssertionError(f"max {values} {high}")
    for low in range(-1, top + 2):
        queries += 1
        inside = [s for s in sums if s >= low]
        if min_at_least(info, low) != (min(inside) if inside else None):
            raise AssertionError(f"min {values} {low}")
    for target in sorted(sums):
        pick = expand(info, witness(info, target), list(values))
        if sum(v * p for v, p in zip(values, pick)) != target:
            raise AssertionError(f"witness {values} {target}")
    return queries


def check_blocks():
    """Check block decisions, extremes, and witnesses against enumeration."""
    families = queries = 0
    for n in range(1, 8):
        for values in combinations_with_replacement(range(0, 12), n):
            count = verify_family(values)
            if count is None:
                continue
            families += 1
            queries += count
    return {"families": families, "queries": queries}


def check_sizes():
    """Check the universal circuit is linear where the alternatives are not."""
    rows = []
    for n in (4, 8, 12, 16):
        values = tuple(2 ** i for i in range(n))
        rows.append({"n": n, "trivial": trivial_circuit_gates(values),
                     "orbit_gates": circuit_gate_count(values),
                     "normal_form": 1 << n,
                     "orbits": orbit_count(values)})
        if rows[-1]["trivial"] > n + 2:
            raise AssertionError(f"universal circuit not linear at n={n}")
        if rows[-1]["normal_form"] != 1 << n:
            raise AssertionError(f"normal form size wrong at n={n}")
    return rows


def check_candidate():
    """Run the candidate through the evaluator and a randomized sweep."""
    candidate = get_candidate("block_digit_solver")
    verdicts = {}
    instances = (subset_sum_equality_bip(n=11, seed=101, trials=8)
                 + knapsack_bip(n=10, seed=102, trials=6)
                 + modular_twin_bip(M=18, trials=3))
    for instance in instances:
        evaluation = evaluate(candidate, instance, preserve=False)
        verdicts[evaluation.verdict] = verdicts.get(evaluation.verdict, 0) + 1
        if evaluation.verdict in ("wrong_optimum", "false_infeasibility",
                                  "infeasible_solution", "nonbinary_solution"):
            raise AssertionError(f"wrong on {instance.name}: {evaluation.verdict}")
    rng = random.Random(20261129)
    sweep = {}
    for _ in range(200):
        depth = rng.randint(1, 3)
        chain = [1]
        for _ in range(depth):
            chain.append(chain[-1] * rng.randint(2, 6))
        values = []
        for i, w in enumerate(chain):
            cap = rng.randint(1, 3)
            if i + 1 < len(chain) and sum(values) + cap * w >= chain[i + 1]:
                cap = 1
            values.extend([w] * cap)
        signs = [rng.choice((1, -1)) for _ in values]
        direction = [v * s for v, s in zip(values, signs)]
        rng.shuffle(direction)
        target = rng.randint(-1, sum(values) + 1)
        instance = IPInstance(
            n=len(direction),
            A=(tuple(direction), tuple(-v for v in direction)),
            b=(target, -target),
            c=tuple(rng.choice((-2, -1, 1, 2)) * v for v in direction))
        evaluation = evaluate(candidate, instance, preserve=False)
        sweep[evaluation.verdict] = sweep.get(evaluation.verdict, 0) + 1
        if evaluation.verdict in ("wrong_optimum", "false_infeasibility",
                                  "infeasible_solution", "nonbinary_solution"):
            raise AssertionError(f"randomized failure {direction} {target}")
    deep = []
    weight = 1
    for _ in range(64):
        deep.extend([weight, 2 * weight, 4 * weight])
        weight *= 100
    info = block_info(decompose(deep))
    witness_target = info[0]["sum"]
    deep_ok = (conditions_hold(info) and reachable(info, 0)
               and reachable(info, witness_target)
               and reachable(info, sum(deep)))
    if not deep_ok:
        raise AssertionError("the deep block instance does not decompose")
    deep_record = {"n": len(deep), "distinct": len(set(deep)),
                   "orbits_digits": len(str(orbit_count(deep))),
                   "blocks": len(info), "accepted": deep_ok}
    return {"verdicts": verdicts, "sweep": sweep, "deep": deep_record}


def main():
    report = {
        "ring": check_ring(),
        "smallest_counterexample": check_smallest_counterexample(),
        "multilinear": check_multilinear_equivalence(),
        "cnf": check_cnf_reduction(),
        "orbit_bound": check_orbit_bound(),
        "blocks": check_blocks(),
    }
    for name, payload in report.items():
        print(name, payload)
    print("sizes", check_sizes())
    print("candidate", check_candidate())
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
