"""Independent exact verification of candidate and solver claims.

This module decides whether a claimed solution is feasible, binary,
and attains its claimed objective, using exact integer arithmetic
only. It also maps candidate/reference comparisons to verdicts.
"""

from fractions import Fraction

VERDICT_CORRECT = "correct"
VERDICT_WRONG_OPTIMUM = "wrong_optimum"
VERDICT_FALSE_INFEASIBILITY = "false_infeasibility"
VERDICT_INFEASIBLE_SOLUTION = "infeasible_solution"
VERDICT_NONBINARY_SOLUTION = "nonbinary_solution"
VERDICT_WRONG_OBJECTIVE_CLAIM = "wrong_objective_claim"
VERDICT_MISSING_SOLUTION = "missing_solution"
VERDICT_INCONSISTENT_REFERENCE = "inconsistent_reference"
VERDICT_UNRESOLVED = "unresolved"
VERDICT_UNVERIFIED = "unverified"
VERDICT_ERROR = "error"


def is_binary(x):
    """Check that x is a tuple or list of 0/1 entries."""
    return x is not None and all(v == 0 or v == 1 for v in x)


def verify_feasible(instance, x):
    """Check A x <= b exactly for a binary point x."""
    if x is None or len(x) != instance.n or not is_binary(x):
        return False
    for i, row in enumerate(instance.A):
        if sum(row[j] * x[j] for j in range(instance.n)) > instance.b[i]:
            return False
    return True


def objective_of(instance, x):
    """Return c^T x exactly."""
    return Fraction(sum(instance.c[j] * x[j] for j in range(instance.n)))


def verify_optimal_claim(instance, x, claimed_objective):
    """Verify that x is feasible, binary, and attains the claim."""
    if not verify_feasible(instance, x):
        return False, "solution is infeasible or nonbinary"
    if Fraction(claimed_objective) != objective_of(instance, x):
        return False, "objective claim does not match the solution"
    return True, ""


def lp_violation(lp, x):
    """Return the largest constraint violation of x for an LP."""
    worst = 0.0
    for i, row in enumerate(lp.A):
        lhs = sum(float(row[j]) * float(x[j]) for j in range(lp.n))
        worst = max(worst, lhs - float(lp.b[i]))
    return worst


def classify(candidate, reference, instance):
    """Assign a verdict by comparing a candidate to an exact reference.

    Accepts any pair of objects exposing status, x, and objective.
    The reference must be exact; numeric references must be screened
    by the caller before this function is used.
    """
    if candidate.status == VERDICT_ERROR:
        return VERDICT_ERROR
    if reference.status not in ("optimal", "infeasible"):
        return VERDICT_UNVERIFIED
    if candidate.status not in ("optimal", "infeasible"):
        return VERDICT_UNRESOLVED
    if reference.status == "infeasible":
        if candidate.status == "infeasible":
            return VERDICT_CORRECT
        if candidate.x is None:
            return VERDICT_MISSING_SOLUTION
        if verify_feasible(instance, candidate.x):
            return VERDICT_INCONSISTENT_REFERENCE
        return VERDICT_INFEASIBLE_SOLUTION
    if candidate.status == "infeasible":
        return VERDICT_FALSE_INFEASIBILITY
    if candidate.x is None:
        return VERDICT_MISSING_SOLUTION
    if not is_binary(candidate.x):
        return VERDICT_NONBINARY_SOLUTION
    if not verify_feasible(instance, candidate.x):
        return VERDICT_INFEASIBLE_SOLUTION
    if candidate.objective is None:
        return VERDICT_WRONG_OBJECTIVE_CLAIM
    true_value = objective_of(instance, candidate.x)
    if Fraction(candidate.objective) != true_value:
        return VERDICT_WRONG_OBJECTIVE_CLAIM
    if true_value < reference.objective:
        return VERDICT_INCONSISTENT_REFERENCE
    if true_value == reference.objective:
        return VERDICT_CORRECT
    return VERDICT_WRONG_OPTIMUM
