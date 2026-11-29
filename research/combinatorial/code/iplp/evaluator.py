"""Independent evaluator comparing candidates to the exact reference.

The evaluator imports only the model, verifier, solvers, tracking,
and counterexample modules. It never imports candidate
implementations and never trusts a candidate name, so results cannot
be biased by knowledge of the candidate.
"""

import time
from dataclasses import dataclass, field

from . import counterexamples
from .model import CandidateResult
from .solvers import reference_solution
from .tracking import formulation_size, instance_size
from .verifier import (VERDICT_ERROR, VERDICT_UNVERIFIED, classify)


@dataclass
class Evaluation:
    candidate: str
    instance_sha: str
    verdict: str
    candidate_status: str
    reference_status: str
    candidate_objective: object
    reference_objective: object
    candidate_time_ns: int
    reference_time_ns: int
    size: dict
    formulations: list = field(default_factory=list)
    note: str = ""
    counterexample_path: object = None


def evaluate(candidate, instance, reference_result=None, preserve=True,
             preserve_dir=None, store=None):
    """Evaluate one candidate on one instance against the reference."""
    size = instance_size(instance)
    try:
        formulations = [formulation_size(f)
                        for f in candidate.formulations(instance)]
    except Exception:
        formulations = []

    start = time.perf_counter_ns()
    try:
        result = candidate.solve(instance)
        candidate_error = None
    except Exception as exc:
        result = CandidateResult(
            status="error",
            note=f"{type(exc).__name__}: {exc}",
        )
        candidate_error = exc
    candidate_time_ns = time.perf_counter_ns() - start

    ref_time_ns = 0
    if reference_result is None:
        start = time.perf_counter_ns()
        reference_result = reference_solution(instance)
        ref_time_ns = time.perf_counter_ns() - start
        if reference_result is None:
            evaluation = Evaluation(
                candidate=candidate.name,
                instance_sha=instance.sha256(),
                verdict=VERDICT_UNVERIFIED,
                candidate_status=result.status,
                reference_status="unavailable",
                candidate_objective=result.objective,
                reference_objective=None,
                candidate_time_ns=candidate_time_ns,
                reference_time_ns=ref_time_ns,
                size=size,
                formulations=formulations,
                note="no reference solver available at this size",
            )
            return evaluation

    if candidate_error is not None:
        verdict = VERDICT_ERROR
        note = result.note
    elif not reference_result.is_exact:
        verdict = VERDICT_UNVERIFIED
        note = "reference backend is floating point; exactness unverified"
    else:
        verdict = classify(result, reference_result, instance)
        note = result.note

    evaluation = Evaluation(
        candidate=candidate.name,
        instance_sha=instance.sha256(),
        verdict=verdict,
        candidate_status=result.status,
        reference_status=reference_result.status,
        candidate_objective=result.objective,
        reference_objective=reference_result.objective,
        candidate_time_ns=candidate_time_ns,
        reference_time_ns=ref_time_ns,
        size=size,
        formulations=formulations,
        note=note,
    )

    if preserve and verdict not in (
            "correct", VERDICT_UNVERIFIED, "unresolved"):
        evaluation.counterexample_path = counterexamples.preserve(
            evaluation, result, reference_result, instance,
            store=store, directory=preserve_dir,
        )
    return evaluation


def batch(candidate, instances, preserve=True, preserve_dir=None,
          store=None):
    """Evaluate a candidate over a list of instances."""
    evaluations = []
    for instance in instances:
        evaluations.append(evaluate(
            candidate, instance, preserve=preserve,
            preserve_dir=preserve_dir, store=store,
        ))
    return evaluations


def verdict_counts(evaluations):
    counts = {}
    for evaluation in evaluations:
        counts[evaluation.verdict] = counts.get(evaluation.verdict, 0) + 1
    return counts
