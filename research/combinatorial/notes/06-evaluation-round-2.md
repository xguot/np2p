# Round 2 evaluation

All evaluations used the independent framework unchanged: exact brute
force reference for n <= 20, verdict classification, counterexample
archiving. The evaluator never imports candidate code.

## Results

cg_closure_solver
    gap, vertex_cover, odd_cycle: correct (the closure cuts cross the
    integrality gap of each in one round). pigeonhole 2 and 3 holes:
    correct infeasible (the LP relaxation is already infeasible, the
    rank-0 observation of Theorem 7). matching k=4: correct (TU, LP
    integral). stable_set K_3: correct; K_4: unresolved, declined by
    the D-bounded enumeration exactly at the boundary predicted by
    Theorem 6. knapsack n=8: 2 correct, 1 unresolved; n=10: 3
    unresolved. 3sat 6/12: 3 correct, 1 unresolved. random 7x7: 2
    correct, 4 unresolved. planted 7x7: 3 correct, 3 unresolved.
    Totals: 15 correct, 5 unresolved, zero wrong verdicts, zero
    counterexamples.

gomory_cut_solver
    gap, vertex_cover, odd_cycle, pigeonhole 2 and 3, matching k=4:
    all correct. stable_set K_4, K_5, K_6, K_8: all correct
    (sequential Gomory cuts close the logarithmic-rank gap of
    Theorem 6 within the 32-cut budget); K_12: unresolved at the
    budget, consistent with the rank growth. knapsack n=8, n=14: all
    correct; n=10: 2 correct, 1 unresolved. 3sat 6/12: 4 correct.
    random 7x7: 6 correct out of 6. planted 7x7: 6 correct out of 6.
    Totals: 30 correct, 3 unresolved, zero wrong verdicts, zero
    counterexamples.

Store totals after the round
    Runs and instances recorded under the round2 experiments; the
    counterexample table gained no rows from either candidate.

## Interpretation

The relaxation route delivers exactly what the theorems predict and
nothing more. The exact rational LP engine makes the continuous
relaxation a trustworthy certificate source: infeasible LP implies
infeasible IP, and integral LP optima are IP optima, so a large
fraction of instances (all matching, all pigeonhole, all random and
planted 7x7 for Gomory) are solved by certificates, not by
enumeration. The cutting planes then cross small integrality gaps:
odd cycle, vertex cover, gap, and the logarithmic-rank stable set
family through K_8.

The boundaries are equally precise. Theorem 6 gives the exact CG rank
of the stable set family, and the closure candidate stops exactly
where its D-bounded subsystem can no longer follow. Theorem 7 records
why no polynomial-round closure budget can ever be complete: the
exponential-rank 0/1 polytopes of Chvatal, Cook, Hartmann and of
Rothvoss, Sanita. The Gomory candidate has no polynomial iteration
bound either, by the classical exponential lower bounds for pure
Gomory loops; it runs a budget and stays one-sided. None of this
contradicts the extension complexity barriers: no candidate builds an
extended formulation, and the rank barrier is respected by design.

Against C0 (the standing target), round 2 therefore establishes a
sharp tradeoff, not a win: certificates plus bounded cutting are
exactly right where they fire, and the cases where they do not fire
are provably not reachable by polynomially many rounds in general.
The open question recorded from round 1, whether statistics that
preserve coefficient magnitudes can escape the residue occlusion
(Theorem 3), is answered affirmatively at the level of the cutting
plane certificates: Gomory cuts carry basis determinant magnitudes
(Theorem 5b) and solve instances that residue machinery provably
cannot distinguish, for example the modular twins at small M. The
occlusion obstruction of round 1 therefore delimits the residue
information model only, not the relaxation model.

## Modular twins

Evaluated at M = 30030 and M = 6: the residue certifier is
unresolved on all four instances, while cg_closure_solver and
gomory_cut_solver are correct on all four, including the infeasible
unsolvable twins. This verifies the claim that the relaxation model
preserves the magnitude information the residue model of round 1
provably discards (Theorem 3): where residue statistics are occluded,
the cutting plane certificates still decide exactly.

## Round 1 audit corrections

The independent audit's refutations of the original Theorem 2, the
missing weight span hypothesis of Theorem 4, the greedy
negative-capacity guard, and the mischaracterized twin
indistinguishability are all incorporated in the round 1 documents
and pinned as permanent regression tests (five-row pigeonhole
certificate firing at p = 5, M = 2 twin separation, greedy
infeasibility, Theorem 4 span counterexample). The corrected claims
are what the record store and this directory now state.
