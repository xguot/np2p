#!/usr/bin/env python3
"""Exact checks for the compositional block certificate session.

Six checks with exact integer arithmetic:

1. Terminal digit sets and residue-class candidate enumerations match
   explicit subset-sum enumeration.
2. The carry decision is exact on every level structure found by the
   builder, and the gap walk agrees with it where the gap chain holds.
3. Every rejection certificate verifies, and its size stays within the
   candidate-count bound sigma * levels.
4. Certificates survive tampering checks: a corrupted node is rejected.
5. Overlapping (gap-violating) level structures are decided exactly.
6. The candidate matches the trusted evaluator on structured and
   standard families, and witnesses reproduce their targets.

Exit status 0 means every check passed. The proofs in the session note
carry the universal claims; these checks falsify code and examples.
"""

import random
import sys
from itertools import combinations_with_replacement

sys.path.insert(0, "research/combinatorial/code")

from iplp.candidates import get_candidate
from iplp.compose import (BudgetExceeded, Unsupported, build_levels,
                          carry_bound, carry_product, carry_witness,
                          certificate_depth, certificate_size, chain_ok,
                          decide_carry, level_witness, terminal_candidates,
                          terminal_contains, terminal_kind, total_reachable,
                          verify_rejection, walk_contains)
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


def values_of(levels):
    """Return the coefficient multiset of a level structure."""
    out = []
    for weight, units, _ in levels:
        out.extend(weight * u for u in units)
    return sorted(out)


def levels_from_blocks(blocks, budget=8):
    """Build a level structure from (weight, unit list) pairs."""
    out = []
    for weight, units in blocks:
        units = sorted(units)
        kind = terminal_kind(units, budget)
        if kind is None:
            raise ValueError("block is not terminal")
        out.append((weight, tuple(units), kind))
    return out


def check_terminal():
    """Check digit sets and candidate enumerations against enumeration."""
    stats = {"kinds": 0, "membership": 0, "residue_classes": 0}
    for n in range(1, 6):
        for units in combinations_with_replacement(range(1, 9), n):
            kind = terminal_kind(list(units), 8)
            if kind is None:
                continue
            stats["kinds"] += 1
            sums = subset_sums(units)
            limit = sum(units)
            for d in range(0, limit + 2):
                stats["membership"] += 1
                if terminal_contains(kind, d) != (d in sums):
                    raise AssertionError(f"membership {units} {d}")
            for modulus in range(1, 9):
                for residue in range(modulus):
                    stats["residue_classes"] += 1
                    got = terminal_candidates(kind, residue, modulus, limit)
                    want = sorted(d for d in sums
                                  if d % modulus == residue % modulus)
                    if got != want:
                        raise AssertionError(
                            f"candidates {units} {modulus} {residue}")
    return stats


def check_carry_decisions():
    """Check the carry decision and the gap walk against enumeration."""
    stats = {"families": 0, "gapped": 0, "decisions": 0}
    for n in range(1, 8):
        for values in combinations_with_replacement(range(0, 13), n):
            positive = [v for v in values if v > 0]
            levels = build_levels(positive, 1, 16)
            if levels is None:
                continue
            stats["families"] += 1
            if values_of(levels) != sorted(positive):
                raise AssertionError(f"reconstruction {values}")
            sums = subset_sums(values)
            top = max(sums)
            if total_reachable(levels) != top:
                raise AssertionError(f"total {values}")
            gapped = chain_ok(levels)
            if gapped:
                stats["gapped"] += 1
            for target in range(0, top + 2):
                stats["decisions"] += 1
                ok, proof, _ = decide_carry(levels, target)
                if ok != (target in sums):
                    raise AssertionError(f"decision {values} {target}")
                if not ok:
                    verify_rejection(levels, target, proof)
                if gapped and walk_contains(levels, target) != (target in sums):
                    raise AssertionError(f"walk {values} {target}")
    return stats


def check_certificate_sizes():
    """Check certificate sizes against the candidate-count bound."""
    stats = {"certificates": 0, "max_ratio": 0.0, "max_depth": 0}
    rng = random.Random(20261129)
    for _ in range(1500):
        depth = rng.randint(2, 4)
        weights = [1]
        for _ in range(depth - 1):
            weights.append(weights[-1] * rng.choice((2, 3, 5)))
        blocks = []
        for w in weights:
            blocks.append((w, rng.choice([[1], [1, 1], [1, 2], [1, 3],
                                          [1, 1, 1], [2], [1, 2, 4], [1, 4]])))
        levels = levels_from_blocks(blocks)
        values = values_of(levels)
        sums = subset_sums(values)
        top = max(sums)
        if top == 0 or top > 3000:
            continue
        sigma = 1
        for j in range(len(levels) - 1):
            weight, units, _ = levels[j]
            sigma *= (weight * sum(units)) // levels[j + 1][0] + 1
        bound = sigma * len(levels)
        for target in range(0, top + 1):
            ok, proof, _ = decide_carry(levels, target)
            if ok:
                continue
            verify_rejection(levels, target, proof)
            stats["certificates"] += 1
            size = certificate_size(proof)
            if size > bound:
                raise AssertionError(
                    f"certificate size {size} above bound {bound}")
            stats["max_ratio"] = max(stats["max_ratio"], size / bound)
            stats["max_depth"] = max(stats["max_depth"],
                                     certificate_depth(proof))
    return stats


def corrupt(proof):
    """Return structural corruptions of a rejection certificate."""
    out = []
    if proof is None:
        return out
    if proof[0] == "branch":
        _, level, rho, children = proof
        if children:
            out.append(("branch", level, rho, tuple(children[:-1])))
            out.append(("branch", level, rho, ()))
        else:
            out.append(("branch", level, rho + 1, children))
    elif proof[0] == "exhaust":
        _, level, residue, modulus, limit = proof
        out.append(("exhaust", level, (residue + 1) % modulus, modulus, limit))
        out.append(("exhaust", level, residue, modulus, limit + 1))
    elif proof[0] == "reject":
        _, level, digit = proof
        if digit is not None:
            out.append(("reject", level, digit + 1))
    return out


def check_tampering():
    """Check that corrupted certificates are rejected."""
    levels = levels_from_blocks([(1, [1, 2, 4]), (10, [1, 3])])
    sums = subset_sums(values_of(levels))
    rejected = accepted = 0
    for target in range(0, max(sums) + 1):
        ok, proof, _ = decide_carry(levels, target)
        if ok:
            continue
        accepted += 1
        for mutated in corrupt(proof):
            try:
                verify_rejection(levels, target, mutated)
            except (ValueError, IndexError, TypeError):
                rejected += 1
            else:
                raise AssertionError(
                    f"tampered certificate accepted {target} as {mutated}")
        for mutated in (("empty", target), ("branch", 0, target, ()),
                        ("reject", 0, 0)):
            try:
                verify_rejection(levels, target, mutated)
            except (ValueError, IndexError, TypeError):
                rejected += 1
    if accepted == 0:
        raise AssertionError("no certificate was produced to test")
    if rejected == 0:
        raise AssertionError("no corruption was attempted")
    return {"accepted": accepted, "rejected": rejected}


def check_overlapping():
    """Check gap-violating level structures against enumeration."""
    families = 0
    decisions = 0
    rng = random.Random(7)
    for _ in range(6000):
        depth = rng.randint(2, 3)
        weights = [1]
        for _ in range(depth - 1):
            weights.append(weights[-1] * rng.choice((2, 3)))
        blocks = []
        for w in weights:
            blocks.append((w, rng.choice([[1], [1, 1], [1, 2], [1, 3],
                                          [1, 1, 1], [2], [1, 4]])))
        levels = levels_from_blocks(blocks)
        if chain_ok(levels):
            continue
        values = values_of(levels)
        sums = subset_sums(values)
        top = max(sums)
        if top == 0 or top > 400:
            continue
        families += 1
        for target in range(0, top + 1):
            decisions += 1
            ok, proof, _ = decide_carry(levels, target)
            if ok != (target in sums):
                raise AssertionError(f"overlap decision {blocks} {target}")
            if not ok:
                verify_rejection(levels, target, proof)
    if families == 0:
        raise AssertionError("no overlapping family was generated")
    return {"families": families, "decisions": decisions}


def check_witnesses():
    """Check that reconstructed witnesses reproduce their targets."""
    checked = 0
    families = (
        [(1, [1, 2, 4]), (10, [1, 2])],
        [(1, [1, 6]), (2, [1, 6]), (4, [1])],
        [(1, [1, 1, 1]), (3, [1, 2])],
        [(1, [4, 7]), (30, [1, 2, 3])],
    )
    for blocks in families:
        levels = levels_from_blocks(blocks)
        values = values_of(levels)
        sums = subset_sums(values)
        for target in sorted(sums):
            taken = carry_witness(levels, target)
            if taken is None:
                raise AssertionError(f"witness missing {blocks} {target}")
            used = []
            for j, counts in enumerate(taken):
                for unit, count in counts.items():
                    used.extend([unit * levels[j][0]] * count)
            if sum(used) != target:
                raise AssertionError(f"witness sum {blocks} {target}")
            pool = list(values)
            for value in used:
                if value not in pool:
                    raise AssertionError(f"witness value {blocks} {target}")
                pool.remove(value)
            checked += 1
        if chain_ok(levels):
            for target in sorted(sums):
                taken = level_witness(levels, target)
                used = []
                for j, counts in enumerate(taken):
                    for unit, count in counts.items():
                        used.extend([unit * levels[j][0]] * count)
                if sum(used) != target:
                    raise AssertionError(f"walk witness {blocks} {target}")
    return {"witnesses": checked}


def check_candidate():
    """Check the candidate through the evaluator and structured families."""
    candidate = get_candidate("composed_block_certifier")
    verdicts = {}
    instances = (subset_sum_equality_bip(n=11, seed=131, trials=8)
                 + knapsack_bip(n=10, seed=132, trials=6)
                 + modular_twin_bip(M=18, trials=3))
    for instance in instances:
        evaluation = evaluate(candidate, instance, preserve=False)
        verdicts[evaluation.verdict] = verdicts.get(evaluation.verdict, 0) + 1
        if evaluation.verdict in ("wrong_optimum", "false_infeasibility",
                                  "infeasible_solution", "nonbinary_solution"):
            raise AssertionError(
                f"candidate wrong on {instance.name}: {evaluation.verdict}")

    structured = []
    for target in (101, 9, 460, 461, 300, 121):
        values = (4, 7, 30, 60, 120, 240)
        instance = IPInstance(
            n=6, A=(values, tuple(-v for v in values)),
            b=(target, -target), c=values)
        evaluation = evaluate(candidate, instance, preserve=False)
        structured.append((target, evaluation.verdict))
        if evaluation.verdict != "correct":
            raise AssertionError(f"structured {target} {evaluation.verdict}")

    long_values = []
    weight = 1
    for _ in range(50):
        long_values.extend([weight, 3 * weight])
        weight *= 1000
    instance = IPInstance(
        n=len(long_values),
        A=(tuple(long_values), tuple(-v for v in long_values)),
        b=(long_values[-1], -long_values[-1]),
        c=tuple(long_values))
    result = candidate.solve(instance)
    longs = {"n": len(long_values), "status": result.status,
             "value_bits": long_values[-1].bit_length()}
    if result.status == "optimal":
        if sum(v * x for v, x in zip(long_values, result.x)) != \
                long_values[-1]:
            raise AssertionError("long instance witness does not hit the bound")
    return {"verdicts": verdicts, "structured": structured, "long": longs}


def main():
    report = {
        "terminal": check_terminal(),
        "carry": check_carry_decisions(),
        "sizes": check_certificate_sizes(),
        "tampering": check_tampering(),
        "overlapping": check_overlapping(),
        "witnesses": check_witnesses(),
    }
    for name, payload in report.items():
        print(name, payload)
    print("candidate", check_candidate())
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
