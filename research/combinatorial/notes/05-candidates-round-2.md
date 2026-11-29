# Round 2 candidates

Round 2 implements the continuous relaxation direction: an exact
rational LP engine and two cutting plane candidates over it. Both
candidates are sound when they answer from an LP certificate and return
unknown when their cut budgets exhaust. The exact-simplex pivot cap can
also raise an explicit error. The evaluator is unchanged.

## ExactSimplexSolver (substrate)

Two-phase simplex with Bland's rule in Fraction arithmetic, solving
min c^T x subject to A x <= b, x >= 0 exactly. Correctness and
complexity are Theorem 5 of 04-theorems-round-2.md. It solves LPs
only and raises on integer programs, so the reference machinery and
the evaluator are untouched. The implementation caps each phase at
20,000 pivots and raises if the cap is hit; the uncapped Bland method
is the complete algorithm analyzed in Theorem 5. Validated by a randomized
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
    Theorem 7 is corrected: the full CG closure has polynomial rank for
    every 0/1 relaxation. This candidate enumerates only a finite subset
    of cuts, so its decline is a limit of that enumeration, not evidence
    against polynomial full-closure rank. Optimizing over the first full
    closure is itself NP-hard in general.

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

Exact arithmetic
    Although the tableau cut is first written with rational fractional
    parts, substituting the integral row slacks makes the cut added to
    the original variables an integer CG cut (Theorem 5b). After T cuts,
    row bit lengths are O(B_0 + T log(m+T+1)), where B_0 is the input
    coefficient bit length. Thus bit growth alone would not block a
    polynomial cut count. It does not establish that the algorithm finds
    an integral optimum in polynomially many iterations or pivots.

Complexity
    Each iteration costs one exact LP solve plus polynomially many
    arithmetic operations for the cut. The candidate stops after 32
    cuts. Its exact-simplex implementation can use exponentially many
    pivots in the worst case, so the candidate is not claimed to be a
    polynomial-time solver. Pudlák's bound gives an exponential cut
    requirement for every sequential CG proof of the clique--coloring
    hard family, independent of tableau-row selection. It is a
    proof-system lower bound on that family, not a lower bound for every
    BIP instance or for stronger inference systems.

Failure mode
    Declines with unknown when the 32-cut budget is exhausted
    (stable set K_12 in the evaluation). One-sidedness is preserved
    regardless of budget.

## Stable set family and rank metadata

The stable_set generator family records the proven CG rank
ceil(log_2(n - 1)) from Theorem 6 as metadata, together with the LP
relaxation value -n/2 and the IP optimum -1, so every evaluation on
the family can be checked against the theorem.
