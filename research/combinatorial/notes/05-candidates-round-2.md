# Round 2 candidates

Round 2 implements the continuous relaxation direction: an exact
rational LP engine and two cutting plane candidates over it. Both
candidates are one-sided: they answer only when the LP (with cuts)
proves the answer, and decline with unknown otherwise. The evaluator
is unchanged.

## ExactSimplexSolver (substrate)

Two-phase simplex with Bland's rule in Fraction arithmetic, solving
min c^T x subject to A x <= b, x >= 0 exactly. Correctness and
complexity are Theorem 5 of 04-theorems-round-2.md. It solves LPs
only and raises on integer programs, so the reference machinery and
the evaluator are untouched. Validated by a randomized
dictionary-equivalence checker and an independent vertex-enumeration
oracle over 40 random LPs.

## CgClosureSolver

Registered name cg_closure_solver.

Design
    Iterate Chvatal-Gomory closure rounds in the natural variable
    space. Each round enumerates every multiplier vector lambda in
    {0/D, ..., (D-1)/D}^m with lambda A integral and adds the cut
    (lambda A) x <= floor(lambda b). The denominator D is chosen
    largest in {2, 3, 4} with D^m inside the enumeration budget, m
    bounded by MAX_ROWS = 10, rounds by MAX_ROUNDS = 4. Each round
    ends with an exact LP solve.

Correctness
    Every cut is valid for the 0/1 hull, so the LP remains a
    relaxation: an infeasible LP proves IP infeasibility, and an
    integral LP optimum is the IP optimum. The candidate never
    answers otherwise. Sound by construction; confirmed one-sided by
    tests and the evaluator.

Complexity
    O(D^m (m n + cut count)) integer operations per round plus an
    exact LP solve; polynomial for fixed D and m. Worst-case bit
    cost polynomial in the input length with the exact simplex
    bound of Theorem 5.

Failure mode
    The D-bounded closure is a strict subsystem of the true closure:
    round-two cuts of the stable set family need lambda = 1/3 (D = 3)
    while round three needs denominator 70, so the candidate solves
    K_3 and declines K_4, exactly at the boundary the budget allows.
    Theorem 6 gives the true ranks, and Theorem 7 shows that no
    polynomial-round budget can be complete in general, so the
    decline is a documented barrier, not an implementation gap.

## GomoryCutSolver

Registered name gomory_cut_solver.

Design
    The objective-dependent candidate. Solve the LP exactly; if the
    optimum vertex is integral, answer. Otherwise take the tableau
    row of the most fractional basic variable and add the classical
    Gomory fractional cut, which is violated by the current vertex.
    Iterate up to MAX_CUTS = 32 and decline beyond it. Cuts are
    generated at the current optimum, so each step is driven by the
    objective, not by the polytope alone.

Correctness
    Validity: at every binary point the row sum is congruent to the
    right-hand side modulo 1, giving the fractional cut (Theorem 5b).
    Soundness is identical to the closure candidate: only proven
    infeasibility or integral optimality is ever reported.

Magnitude preservation
    Cut coefficients are fractional parts of tableau entries, whose
    denominators divide the current basis determinant: every number
    in the loop has bit length O(n log Delta + log b). This is the
    algebraic contrast to the round 1 residue machinery: magnitudes
    survive the relaxation exactly (Theorems 5 and 5b).

Complexity
    Each iteration costs one exact LP solve plus O(m n) arithmetic
    for the cut. No polynomial bound on the iteration count is
    claimed: pure Gomory loops admit exponential lower bounds in the
    literature, recorded as the honest limitation.

Failure mode
    Declines with unknown when the 32-cut budget is exhausted
    (stable set K_12 in the evaluation). One-sidedness is preserved
    regardless of budget.

## Stable set family and rank metadata

The stable_set generator family records the proven CG rank
ceil(log_2(n - 1)) from Theorem 6 as metadata, together with the LP
relaxation value -n/2 and the IP optimum -1, so every evaluation on
the family can be checked against the theorem.
