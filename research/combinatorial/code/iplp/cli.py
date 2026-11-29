"""Command line interface for the research framework."""

import argparse
import json

from .candidates import get_candidate, list_candidates
from .evaluator import batch, verdict_counts
from .generators import generate
from .records import DATA_DIR, RecordStore

SELFTEST_FAMILIES = [
    ("random", {"n": 8, "m": 8, "seed": 1, "trials": 8}),
    ("planted", {"n": 8, "m": 8, "seed": 2, "trials": 8}),
    ("knapsack", {"n": 10, "seed": 3, "trials": 4}),
    ("3sat", {"n_vars": 6, "n_clauses": 12, "seed": 4, "trials": 4}),
    ("pigeonhole", {"n_holes": 3, "trials": 1}),
    ("matching", {"k": 4, "seed": 5, "trials": 2}),
    ("odd_cycle", {}),
    ("vertex_cover", {}),
    ("gap", {}),
]


def cmd_selftest(args):
    store = RecordStore()
    experiment = store.start_experiment(
        "selftest", "end to end framework check")
    instances = []
    for family, params in SELFTEST_FAMILIES:
        instances.extend(generate(family, **params))
    print(f"{len(instances)} instances across "
          f"{len(SELFTEST_FAMILIES)} families")
    for name in ("brute_force", "zero_point", "lp_relax_round"):
        candidate = get_candidate(name)
        evaluations = batch(candidate, instances, store=store)
        for evaluation, instance in zip(evaluations, instances):
            store.add_run(
                experiment, instance, candidate=evaluation.candidate,
                verdict=evaluation.verdict,
                candidate_status=evaluation.candidate_status,
                reference_status=evaluation.reference_status,
                candidate_objective=evaluation.candidate_objective,
                reference_objective=evaluation.reference_objective,
                candidate_time_ns=evaluation.candidate_time_ns,
                reference_time_ns=evaluation.reference_time_ns,
                size=evaluation.size,
                formulations=evaluation.formulations,
                note=evaluation.note,
            )
        print(f"{name:>16}: {verdict_counts(evaluations)}")
    print("store:", json.dumps(store.summarize()))
    print("data dir:", DATA_DIR)
    store.close()


def cmd_evaluate(args):
    store = RecordStore()
    experiment = store.start_experiment(
        "cli evaluate",
        f"{args.candidate} on {args.family} "
        f"n={args.n} m={args.m} seed={args.seed}",
    )
    params = {"seed": args.seed, "trials": args.trials}
    if args.family == "3sat":
        params.update({"n_vars": args.n, "n_clauses": args.m})
    elif args.family == "matching":
        params.update({"k": args.n})
    elif args.family == "pigeonhole":
        params.update({"n_holes": args.n})
    elif args.family == "knapsack":
        params.update({"n": args.n})
    else:
        params.update({"n": args.n, "m": args.m})
    instances = generate(args.family, **params)
    candidate = get_candidate(args.candidate)
    evaluations = batch(candidate, instances, store=store)
    for evaluation, instance in zip(evaluations, instances):
        store.add_run(
            experiment, instance, candidate=evaluation.candidate,
            verdict=evaluation.verdict,
            candidate_status=evaluation.candidate_status,
            reference_status=evaluation.reference_status,
            candidate_objective=evaluation.candidate_objective,
            reference_objective=evaluation.reference_objective,
            candidate_time_ns=evaluation.candidate_time_ns,
            reference_time_ns=evaluation.reference_time_ns,
            size=evaluation.size,
            formulations=evaluation.formulations,
            note=evaluation.note,
        )
        print(
            f"{instance.name:24} verdict={evaluation.verdict:>22} "
            f"cand={evaluation.candidate_status} obj="
            f"{evaluation.candidate_objective} "
            f"ref={evaluation.reference_status} obj="
            f"{evaluation.reference_objective} "
            f"t={evaluation.candidate_time_ns / 1e6:.1f}ms"
        )
    print("summary:", verdict_counts(evaluations))
    store.close()


def cmd_records(args):
    store = RecordStore()
    print(json.dumps(store.summarize(), indent=2))
    for conjecture in store.list_conjectures():
        print(f"conjecture {conjecture['id']} "
              f"[{conjecture['status']}]: {conjecture['statement']}")
    for approach in store.list_approaches():
        print(f"approach {approach['id']} [{approach['outcome']}]: "
              f"{approach['name']} failure_mode={approach['failure_mode']}")
    for row in store.list_counterexamples():
        print(f"counterexample: {row['candidate']} {row['verdict']} "
              f"{row['instance_sha'][:12]}")
    store.close()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="iplp",
        description="Exact binary integer programming research framework",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("selftest", help="run the end to end self check")

    ev = sub.add_parser("evaluate", help="evaluate one candidate")
    ev.add_argument("--candidate", required=True,
                    choices=list_candidates())
    ev.add_argument("--family", default="random")
    ev.add_argument("--n", type=int, default=8)
    ev.add_argument("--m", type=int, default=8)
    ev.add_argument("--seed", type=int, default=0)
    ev.add_argument("--trials", type=int, default=10)
    ev.add_argument("--no-preserve", action="store_true",
                    help="do not archive counterexamples")

    sub.add_parser("records", help="print the persistent record summary")

    args = parser.parse_args(argv)
    if args.command == "selftest":
        cmd_selftest(args)
    elif args.command == "evaluate":
        cmd_evaluate(args)
    elif args.command == "records":
        cmd_records(args)
