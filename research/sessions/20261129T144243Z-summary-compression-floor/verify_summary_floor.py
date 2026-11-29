#!/usr/bin/env python3
"""Exact checks for the session on summary compression.

Four independent checks, all with exact integer arithmetic:

1. The residue-class dominance dynamic program, its iff-theorem
   (exact exactly when the modulus exceeds the target), and a
   counterexample family for every modulus at or below the target.
2. The distinguishing-suffix step behind the one-pass state bound.
3. The gap lemma: consecutive reachable sums differ by at most the
   largest element, so every unreachable run is shorter than it.
4. The run-merged interval solver against full enumeration, with
   witness validation, and one pass through the trusted evaluator.

Every assertion failure raises. Exit status 0 means all checks passed.
The checks falsify implementations and examples; they do not prove the
universal statements, which are argued in the session note.
"""

import sys
from itertools import combinations, combinations_with_replacement


sys.path.insert(0, "research/combinatorial/code")

from iplp.candidates import get_candidate
from iplp.evaluator import evaluate
from iplp.generators import subset_sum_equality_bip
from iplp.run_dp import reachable_runs, solve_interval


def subset_sums(values):
    """Return the set of all subset sums."""
    sums = {0}
    for v in values:
        sums |= {s + v for s in sums}
    return sums


def dominance_dp(values, target, modulus):
    """Return the residue-class max summary decision for the target."""
    best = [None] * modulus
    best[0] = 0
    for v in values:
        if v > target:
            continue
        nxt = best[:]
        for r in range(modulus):
            w = best[(r - v) % modulus]
            if w is not None and w + v <= target:
                if nxt[r] is None or w + v > nxt[r]:
                    nxt[r] = w + v
        best = nxt
    return best[target % modulus] == target


def check_dominance():
    """Check exactness above the target, failure at and below it."""
    stats = {"instances": 0, "targets": 0, "triples": 0,
             "mismatch_below_target": 0, "mismatch_above_target": 0,
             "false_feasible": 0}
    for n in range(1, 5):
        for values in combinations_with_replacement(range(1, 8), n):
            stats["instances"] += 1
            sums = subset_sums(values)
            total = sum(values)
            for target in range(0, total + 1):
                stats["targets"] += 1
                truth = target in sums
                for modulus in range(1, target + 3):
                    stats["triples"] += 1
                    got = dominance_dp(values, target, modulus)
                    if got == truth:
                        continue
                    if modulus > target:
                        stats["mismatch_above_target"] += 1
                        raise AssertionError(
                            f"modulus above target errs: {values} "
                            f"{target} {modulus}")
                    stats["mismatch_below_target"] += 1
                    if got and not truth:
                        stats["false_feasible"] += 1
    if stats["false_feasible"] != 0:
        raise AssertionError("dominance summary claimed a false feasible set")

    family = []
    for q in range(1, 41):
        values = (q, q + 1)
        target = q + 1
        truth = target in subset_sums(values)
        got = dominance_dp(values, target, q)
        if not truth or got:
            raise AssertionError(f"family check failed at q={q}")
        family.append(q)
    stats["family_moduli"] = family
    return stats


def check_summary_bound():
    """Check the reduced summary key and its separating suffixes.

    A prefix that already reaches the target answers yes for every
    suffix, so its key collapses to a single absorbing class. A
    remaining prefix needs the whole set of reachable values below the
    target, encoded as distances to the target.
    """
    values = [1, 2, 4, 8, 16, 32, 64, 128]
    target = 127
    groups = {}
    prefixes = 0
    absorbing = 0
    for size in range(1, len(values) + 1):
        for chosen in combinations(values, size):
            prefixes += 1
            sums = subset_sums(chosen)
            if target in sums:
                absorbing += 1
                key = "absorbing"
            else:
                key = frozenset(target - s for s in sums if s <= target)
                below = tuple(v for v in chosen if v <= target)
                expected = frozenset(target - s for s in subset_sums(below)
                                      if s <= target)
                if key != expected:
                    raise AssertionError(
                        "summary key depends on values above the target")
            groups.setdefault(key, []).append(chosen)
    plain = [item for item in groups.items() if item[0] != "absorbing"]
    if len(groups) != 1 << 7:
        raise AssertionError(f"expected 128 keys, got {len(groups)}")
    if absorbing != 2:
        raise AssertionError("the two prefixes containing all small powers "
                             "should reach 127")
    separating = 0
    pairs = 0
    for i in range(0, len(plain), 3):
        for j in range(1, len(plain), 5):
            if i == j:
                continue
            key_a, group_a = plain[i]
            key_b, group_b = plain[j]
            difference = key_a ^ key_b
            if not difference:
                continue
            pairs += 1
            suffix = min(difference)
            if suffix < 0:
                raise AssertionError("suffix must be nonnegative")
            base_a = subset_sums(group_a[0])
            base_b = subset_sums(group_b[0])
            hit_a = target in base_a or target - suffix in base_a
            hit_b = target in base_b or target - suffix in base_b
            if hit_a == hit_b:
                raise AssertionError(
                    "suffix failed to separate two prefixes")
            separating += 1
    return {"prefixes": prefixes, "distinct_keys": len(groups),
            "absorbing": absorbing, "separated_pairs": separating,
            "pairs_checked": pairs}


def check_gap_lemma():
    """Check that consecutive reachable sums differ by at most the maximum."""
    checked = 0
    largest_hole = 0
    for n in range(1, 7):
        for values in combinations_with_replacement(range(1, 11), n):
            sums = sorted(subset_sums(values))
            largest = max(values)
            total = sum(values)
            hole = 0
            for left, right in zip(sums, sums[1:]):
                if right - left > largest:
                    raise AssertionError(
                        f"gap exceeds maximum: {values} {left} {right}")
                hole = max(hole, right - left - 1)
            if hole > largest - 1:
                raise AssertionError(f"hole run bound violated: {values}")
            largest_hole = max(largest_hole, hole)
            for target in range(0, total + 1):
                window = [s for s in sums
                          if target <= s <= min(total, target + largest - 1)]
                if not window:
                    raise AssertionError(f"window empty: {values} {target}")
                checked += 1
    for size in range(2, 21):
        sums = sorted(subset_sums((size,)))
        hole = sums[1] - sums[0] - 1
        if hole != size - 1:
            raise AssertionError("single-element hole should be sharp")
    return {"windows": checked, "largest_hole": largest_hole}


def check_run_solver():
    """Check the run-merged solver against enumeration with witnesses."""
    checked = 0
    for n in range(1, 7):
        for values in combinations_with_replacement(range(0, 8), n):
            total = sum(values)
            for low in range(0, total + 2):
                for high in range(low, total + 2):
                    for want_max in (False, True):
                        got = solve_interval(list(values), low, high,
                                             want_max)
                        reachable = sorted(s for s in subset_sums(values)
                                           if low <= s <= high)
                        checked += 1
                        if not reachable:
                            if got is not None:
                                raise AssertionError(
                                    f"false report: {values} {low} {high}")
                            continue
                        if got is None:
                            raise AssertionError(
                                f"missed value: {values} {low} {high}")
                        value, pick = got
                        expected = reachable[-1] if want_max else reachable[0]
                        if value != expected:
                            raise AssertionError(
                                f"wrong extreme: {values} {low} {high} "
                                f"{value} {expected}")
                        if any(p not in (0, 1) for p in pick):
                            raise AssertionError("nonbinary witness")
                        if sum(v * p for v, p in zip(values, pick)) != value:
                            raise AssertionError("witness sum mismatch")
    return {"intervals": checked}


def check_run_counts():
    """Check run counts for one dense and one sparse family."""
    dense = [1 << j for j in range(12)]
    runs, _ = reachable_runs(dense, sum(dense))
    sparse = [2 * 3 ** j for j in range(10)]
    runs_sparse, _ = reachable_runs(sparse, sum(sparse))
    if len(runs) != 1:
        raise AssertionError("complete sequence should have one run")
    if len(runs_sparse) != 1 << 10:
        raise AssertionError("even dissociated family should have one run "
                             "per sum")
    return {"dense_runs": len(runs), "sparse_runs": len(runs_sparse),
            "sparse_sums": len(subset_sums(sparse))}


def check_evaluator():
    """Run the candidate once through the trusted evaluator."""
    candidate = get_candidate("run_interval_solver")
    instances = subset_sum_equality_bip(n=10, seed=11, trials=6)
    verdicts = []
    for instance in instances:
        evaluation = evaluate(candidate, instance, preserve=False)
        verdicts.append(evaluation.verdict)
        if evaluation.verdict != "correct":
            raise AssertionError(
                f"evaluator rejected the candidate: {evaluation.verdict}")
    return {"verdicts": verdicts}


def main():
    report = {
        "dominance": check_dominance(),
        "summary_bound": check_summary_bound(),
        "gap_lemma": check_gap_lemma(),
        "run_solver": check_run_solver(),
        "run_counts": check_run_counts(),
        "evaluator": check_evaluator(),
    }
    for name, payload in report.items():
        print(name, payload)
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
