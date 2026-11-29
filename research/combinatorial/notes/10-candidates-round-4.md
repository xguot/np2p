# Round 4 candidates

Round 4 implements two candidates for triangle vertex deletion
(TVD), both registered in the framework and both one-sided: they
answer only when a proof of optimality is in hand and return unknown
otherwise. Neither candidate is imported by the evaluator; every
verdict below comes from the independent evaluation pipeline against
the exact brute force reference.

## triangle_lp_certifier

Design
    Recognize the covering shape (rows 0/-1 with exactly three
    nonzeros, right-hand side -1, nonnegative objective). Solve the
    covering LP

        min w^T x  subject to  -sum_{v in T} x_v <= -1 for every
        triangle T,  0 <= x <= 1

    with the exact two-phase simplex (Fraction arithmetic). If the
    returned vertex is binary, return it as optimal. Otherwise
    return unknown.

Correctness
    Theorem 9.6: the LP is a relaxation of the IP, so an integral LP
    vertex is feasible and optimal. Soundness needs no assumption
    about the instance. Balanced triangle hypergraphs are a sufficient
    completeness class by Fulkerson-Hoffman-Oppenheim. The candidate
    may also answer on a nonbalanced instance when the simplex returns
    an integral optimal vertex; merely having some integral optimum
    does not guarantee that it will do so.

Complexity
    One exact LP solve with a polynomial-size system; with a
    strongly polynomial LP algorithm (Tardos 1986) the running time
    is polynomial in the bit length. The shipped exact simplex has
    the exponential Bland-rule pivot bound of round 2 Theorem 5,
    which is the honest implementation limit.

Observed behavior
    Solves every balanced family (windmill, chain, book, tree) and,
    for the tested weights, the wheel, ring, and random instances
    whose LP vertex is integral even though the polytope is not
    (the certificate is objective-dependent, which is a feature).
    Declines on disjoint rings where the LP vertex is fractional.

## triangle_transversal_solver

Design
    For every vertex set X up to the budget (MAX_X_SIZE = 3) and
    every guess Y of the deleted vertices inside X, build the
    residual covering problem over V minus X and solve its LP
    exactly. Let L = min_Y (w(Y) + residual LP value). When the
    minimizing Y has an integral LP vertex s, the point Y union s is
    feasible with weight L, and L <= OPT by the true guess argument,
    so the candidate returns it as optimal. The first certified X
    wins; otherwise unknown.

Correctness
    Theorem 9.7. Soundness is unconditional. Completeness: whenever
    the enumeration contains a set X that hits the special vertex
    set of every special odd cycle, all residual LPs are integral
    (FHO) and the candidate certifies. In particular, under
    conjecture C8d with f(Delta) = Delta the candidate would be
    complete on every totally Delta-modular instance. C8d is refuted
    in 12-c8d-refutation.md, so this determinant-only completeness
    claim does not hold in general. The conditional result for a
    supplied transversal remains correct.

Complexity
    At most sum_{s <= b} C(n, s) 2^s exact LP solves plus exact
    verification, polynomial for fixed budget b with a strongly
    polynomial LP oracle. Implementation budgets: MAX_X_SIZE = 3,
    MAX_N = 14, MAX_ROWS = 24, MAX_LP_SOLVES = 4000; the exact
    simplex inherits the Bland-rule pivot bound.

Observed behavior
    Correct on every structured model tested, including the ring
    C_8^2 (transversal 2), the wheel, disjoint rings, and K_5
    (transversal 3, exactly at the budget boundary). The evaluation
    notes record the runs.

## Construction incidents (preserved)

The first version of the generator emitted the covering rows with
positive signs and right-hand side +1, which encodes sum x_v <= 1 in
the framework convention (A x <= b) instead of sum x_v >= 1. The
independent evaluator immediately returned wrong_optimum verdicts
against the brute force reference on the smoke runs, because the
reference interpreted the instances in the framework semantics. The
generator now emits -A_T(G) with right-hand side -1. The residual LP
builder of the branching candidate was subsequently found to carry
the same sign convention error in its restricted rows and was fixed;
before the fix the candidate could not certify any branching step.
The spurious counterexample artifacts from the incident runs were
removed from the data directory, and the fixes are pinned by the
test suite, which verifies the covering shape of every generated row
and evaluates both candidates against the reference on all models.
