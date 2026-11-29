#!/usr/bin/env python3
"""Exact checks for the arithmetic-progression representation session.

Five independent checks with exact integer arithmetic:

1. The residue-class description is exact: membership, component
   reachability, and extremes against full enumeration.
2. Representation length and state cardinality are separated on three
   families, with the minimum progression count computed by an exact
   set-cover search on small sizes.
3. The derivation trace is accepted when it follows the rule and
   rejected when one step is altered.
4. The bounded-distinct-value optimizer matches enumeration.
5. The registered candidate matches the trusted evaluator on small
   instances, an independent bitmask dynamic program on a large dense
   instance, and stays span free on huge coefficients.

Exit status 0 means every check passed. The checks falsify code and
examples; the universal statements rest on the session note's proofs.
"""

import random
import sys
from itertools import combinations_with_replacement, product
from math import gcd

sys.path.insert(0, "research/combinatorial/code")
sys.path.insert(0, "research/combinatorial/tests")

from iplp.apsets import (best_description, classes_contain,
                         components_from_classes, describe_by_step,
                         describe_trace, description_length,
                         extreme_from_classes, fixed_value_optimum,
                         verify_trace)
from iplp.candidates import get_candidate
from iplp.evaluator import evaluate
from iplp.generators import (knapsack_bip, modular_twin_bip,
                             subset_sum_equality_bip, superincreasing_bip)
from iplp.model import IPInstance
from test_apsets import min_ap_cover, subset_sums


def check_description():
    """Check membership, components, and extremes against enumeration."""
    stats = {"membership": 0, "components": 0, "extremes": 0}
    for n in range(1, 6):
        for values in combinations_with_replacement(range(0, 7), n):
            sums = subset_sums(values)
            total = sum(values)
            for step in range(1, 8):
                for cap in sorted({total, total // 2, 3}):
                    if cap < 0:
                        continue
                    classes, _ = describe_by_step(list(values), step, cap)
                    for t in range(0, cap + 1):
                        stats["membership"] += 1
                        if classes_contain(classes, step, t) != (t in sums):
                            raise AssertionError(
                                f"membership mismatch {values} {step} {cap} {t}")
                    for base, diff, length in components_from_classes(
                            classes, step):
                        for k in range(length + 1):
                            point = base + k * diff
                            stats["components"] += 1
                            if point not in sums or point > cap:
                                raise AssertionError(
                                    f"component outside the reachable set "
                                    f"{values} {step} {base} {diff} {length}")
                    for low in range(0, cap + 1):
                        for high in range(low, cap + 1):
                            inside = sorted(s for s in sums
                                            if low <= s <= high)
                            for want_max in (False, True):
                                stats["extremes"] += 1
                                got = extreme_from_classes(
                                    classes, step, low, high, want_max)
                                expected = (None if not inside else
                                            inside[-1] if want_max
                                            else inside[0])
                                if got != expected:
                                    raise AssertionError(
                                        f"extreme mismatch {values} {step} "
                                        f"{low} {high} {want_max}")
    return stats


def check_separations():
    """Check cardinality against representation length on three families."""
    rows = []
    for n in range(1, 5):
        twos = [1 << j for j in range(n)]
        sums = subset_sums(twos)
        classes, _ = describe_by_step(twos, 1, sum(twos))
        cover = min_ap_cover(sums)
        rows.append(("powers_of_two", n, len(sums),
                     description_length(classes), cover))
        if len(sums) != 1 << n or cover != 1:
            raise AssertionError(f"powers of two failed at n={n}")
    for n in range(1, 5):
        threes = [3 ** j for j in range(n)]
        sums = subset_sums(threes)
        classes, _ = describe_by_step(threes, 1, sum(threes))
        cover = min_ap_cover(sums)
        rows.append(("powers_of_three", n, len(sums),
                     description_length(classes), cover))
        if len(sums) != 1 << n or cover != 1 << (n - 1):
            raise AssertionError(f"powers of three failed at n={n}")
        if description_length(classes) != 1 << (n - 1):
            raise AssertionError(f"three description failed at n={n}")
    for n in range(5, 13):
        threes = [3 ** j for j in range(n)]
        classes, _ = describe_by_step(threes, 1, sum(threes))
        if description_length(classes) != 1 << (n - 1):
            raise AssertionError(f"three description failed at n={n}")
        rows.append(("powers_of_three", n, 1 << n,
                     description_length(classes), None))
    ratio = []
    for v, b0 in ((7, 2), (10, 3), (13, 2), (11, 4), (16, 5)):
        if gcd(v, b0) != 1 or v < b0 + 2:
            continue
        for m in (1, 2, 3, 4, 5, 8, 12):
            values = [v] * m + [b0]
            sums = subset_sums(values)
            wide, work_wide = describe_by_step(values, 1, sum(values))
            narrow, work_narrow = describe_by_step(values, v, sum(values))
            cover = min_ap_cover(sums) if len(sums) <= 18 else None
            if len(sums) != 2 * (m + 1):
                raise AssertionError(f"ratio cardinality {v} {b0} {m}")
            if description_length(narrow) != 2:
                raise AssertionError(f"narrow description {v} {b0} {m}")
            if description_length(wide) != 2 * (m + 1):
                raise AssertionError(f"wide description {v} {b0} {m}")
            if cover is not None and cover != 2:
                raise AssertionError(f"ratio cover {v} {b0} {m} {cover}")
            ratio.append((v, b0, m, len(sums),
                          description_length(narrow),
                          description_length(wide), work_wide, work_narrow))
    return rows, ratio


def check_trace():
    """Check that a derivation trace is accepted and tampering rejected."""
    stats = {"accepted": 0, "rejected": 0}
    for n in range(1, 5):
        for values in combinations_with_replacement(range(1, 6), n):
            total = sum(values)
            for step in (1, 2, 3):
                trace = describe_trace(list(values), step, total)
                final = verify_trace(list(values), step, total, trace)
                classes, _ = describe_by_step(list(values), step, total)
                if final != classes:
                    raise AssertionError(f"trace disagrees {values} {step}")
                stats["accepted"] += 1
                for position in range(len(trace)):
                    broken = list(trace)
                    broken[position] = ()
                    if position == 0:
                        continue
                    try:
                        verify_trace(list(values), step, total, broken)
                    except ValueError:
                        stats["rejected"] += 1
                    else:
                        raise AssertionError(
                            f"tampered trace accepted {values} {step} "
                            f"{position}")
    return stats


def check_fixed_values():
    """Check the bounded-distinct-value optimizer against enumeration."""
    checked = 0
    for k in range(1, 4):
        for values in product(range(1, 4), repeat=k):
            if list(values) != sorted(set(values)):
                continue
            for counts in product(range(0, 3), repeat=k):
                total = sum(v * c for v, c in zip(values, counts))
                for low in range(0, total + 2):
                    for high in range(low, total + 2):
                        reach = set()
                        for combo in product(
                                *[range(c + 1) for c in counts]):
                            s = sum(v * i for v, i in zip(values, combo))
                            if low <= s <= high:
                                reach.add(s)
                        for want_max in (False, True):
                            got = fixed_value_optimum(
                                list(values), counts, low, high, want_max)
                            checked += 1
                            if not reach:
                                if got is not None:
                                    raise AssertionError("phantom optimum")
                                continue
                            expected = max(reach) if want_max else min(reach)
                            if got is None or got[0] != expected:
                                raise AssertionError(
                                    f"optimum mismatch {values} {counts} "
                                    f"{low} {high} {want_max}")
    return {"windows": checked}


def check_candidate():
    """Check the candidate against the evaluator and a bitmask oracle."""
    candidate = get_candidate("ap_summary_solver")
    verdicts = {}
    instances = (subset_sum_equality_bip(n=11, seed=41, trials=8)
                 + knapsack_bip(n=10, seed=42, trials=6)
                 + superincreasing_bip(n=9, seed=43, trials=4)
                 + modular_twin_bip(M=20, trials=4))
    for instance in instances:
        evaluation = evaluate(candidate, instance, preserve=False)
        verdicts[evaluation.verdict] = verdicts.get(evaluation.verdict, 0) + 1
        if evaluation.verdict != "correct":
            raise AssertionError(
                f"evaluator rejected {instance.name}: {evaluation.note}")
    huge = []
    rng = random.Random(7)
    for trial in range(6):
        base = 1 << (150 + 20 * trial)
        direction = [base + k for k in range(4)]
        target = rng.choice((0, base, 2 * base + 1, 4 * base + 6))
        rows = (tuple(direction), tuple(-v for v in direction))
        instance = IPInstance(n=4, A=rows, b=(target, -target),
                              c=tuple(direction))
        evaluation = evaluate(candidate, instance, preserve=False)
        huge.append((base.bit_length(), evaluation.verdict,
                     evaluation.candidate_time_ns))
        if evaluation.verdict != "correct":
            raise AssertionError(f"huge coefficient failure: {evaluation.note}")

    forced = get_candidate("ap_summary_solver")
    forced.MAX_ENUMERATION = 1
    forced_verdicts = {}
    for instance in instances:
        evaluation = evaluate(forced, instance, preserve=False)
        forced_verdicts[evaluation.verdict] = \
            forced_verdicts.get(evaluation.verdict, 0) + 1
        if evaluation.verdict != "correct":
            raise AssertionError(
                f"description path failed {instance.name}: {evaluation.note} "
                f"status {evaluation.candidate_status}")

    counts = {2: 700, 3: 700}
    values = sorted(counts)
    expanded = []
    for v in values:
        expanded.extend([v] * counts[v])
    reach = 1
    for v in expanded:
        reach |= reach << v
    dense = {}
    for target in (1987, 2000, 2999, 3201, 3499, 3501, 1):
        rows = (tuple(expanded), tuple(-v for v in expanded))
        instance = IPInstance(n=len(expanded), A=rows, b=(target, -target),
                              c=tuple(expanded))
        result = candidate.solve(instance)
        expected_feasible = (reach >> target) & 1 if target >= 0 else 0
        dense[target] = (result.status, bool(expected_feasible))
        if bool(expected_feasible) != (result.status == "optimal"):
            raise AssertionError(
                f"dense instance mismatch at {target}: {result.status} "
                f"{expected_feasible}")
    return {"verdicts": verdicts, "huge": huge,
            "forced": forced_verdicts, "dense_n": len(expanded),
            "dense": dense}


def main():
    separations, ratio = check_separations()
    report = {
        "description": check_description(),
        "trace": check_trace(),
        "fixed_values": check_fixed_values(),
        "candidate": check_candidate(),
    }
    print("description", report["description"])
    print("trace", report["trace"])
    print("fixed_values", report["fixed_values"])
    print("candidate", report["candidate"])
    print("separations")
    for row in separations:
        print("  ", row)
    print("ratio family")
    for row in ratio:
        print("  ", row)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
