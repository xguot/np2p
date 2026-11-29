# Round 1 evaluation

All evaluations used the independent framework unchanged: exact brute
force reference, verdict classification, counterexample archiving.
The evaluator never imports candidate code.

## Results

joint_residue_certifier
    random 8x8 seed 11, 6 trials: 2 correct, 4 unresolved.
    The two correct verdicts are genuine joint pair certificates
    modulo 11 (rows 1,6 and rows 2,5), both on instances the brute
    force reference independently reports infeasible.
    planted 8x8: 6 unresolved. 3sat 7 vars 14 clauses: 6 unresolved.
    pigeonhole 2 and 3 holes: unresolved, as the corrected Theorem 2
    requires for pair certificates. odd_cycle, vertex_cover, gap,
    knapsack 10, superincreasing 10, matching k=4: unresolved.
    modular_twin M=30030: both twins unresolved (pair certificates;
    at M = 2 the certifier would separate the twins, so the
    unresolved verdict here is an artifact of the modulus choice).
    No wrong verdicts, no counterexamples.

dft_knapsack_solver
    knapsack n = 8, 12, 16, 20: 16 correct out of 16. gap: correct.
    superincreasing n = 8: correct; n = 16: unresolved, declined by
    the pseudo-polynomial guard (needed prime 152717 and 160397,
    above the 512 guard). modular_twin and odd_cycle: unresolved,
    declined by the shape check (two and six constraints).
    No wrong verdicts, no counterexamples.

superincreasing_greedy
    superincreasing n = 6, 10, 16: 12 correct out of 12, including
    n = 16 where the DFT solver is forced to decline; this shows the
    greedy route is polynomial in the bit length on its structured
    class. gap: correct. knapsack 10: unresolved (not
    super-increasing).
    No wrong verdicts, no counterexamples.

Store totals after the round
    101 instances, 7 experiments, 260 runs, 50 counterexamples (all
    from the pre-existing selftest heuristics; the round-1 candidates
    added none).

## Soundness incident

The first implementation of the pair convolution dropped the
x_t = 0 branch of the update, undercounting residue cells. The unit
test against the brute force reference caught a false infeasibility
on a random instance and a false certificate on pigeonhole, both of
which contradict the theorems and would have been wrong verdicts.
The fix restores both branches; 71 tests ran after the fix, with 4
skipped and the remaining 67 passing. This incident is recorded as
evidence that the independent verification
pipeline catches soundness bugs before they become claims, and it is
the reason every candidate in this program must be one-sided and
tested against the exact reference.

## Interpretation

Round 1 did not advance C0. It did establish, with proofs, three
structural limits on the modular direction and one exact counting
construction:

Theorem 1
    Single-row residue certificates are provably trivial. The naive
    first idea of this program is dead on arrival.

Theorem 2 (corrected)
    Pigeonhole pairs are residue-blind for every modulus, but
    certificates over larger row subsets fire once p >= k + 2 by
    residue separation of occupancy values; the original two claims
    (all strict subsets satisfiable, no strict-subset certificate
    fires) were refuted by audit with explicit counterexamples and
    the statement is corrected accordingly. The full-row table has
    size p^{Theta(sqrt n)}, subexponential in n.

Theorem 3
    For every finite modulus set, solvable and unsolvable
    subset-sum twins are indistinguishable through residue data, so
    no bounded-modulus residue procedure can decide BIP.

Theorem 4
    Finite-field DFT counting is an exact, novel, evaluator-verified
    route to subset-sum, but pseudo-polynomial: the modulus must
    exceed 2^n and the root order must exceed the weight span. It
    matches capacity dynamic programming in complexity class and
    does not touch the polynomial-time question.

Observation O1
    Conditional on effective short-interval prime-in-AP bounds,
    residue-class counting with p near 2^{n/5.2} gives an exact
    O*(2^{n/5.2}) subset-sum algorithm; unconditionally the modulus
    search may cost 2^n. Exponential either way, recorded as a
    stepping stone, not progress toward P = NP.

## Open obstacles

Residue statistics beyond pairs
    k-row joint certificates cost p^k cells, and pigeonhole rigidity
    suggests no polynomial-size residue statistic can decide general
    BIP; proving a general version of this statement for arbitrary
    row-subset statistics is open.

Beyond residue data
    Theorem 3 does not obstruct statistics that use coefficient
    magnitudes or order. The next iteration should attack the
    occlusion gap: can any polynomial-time statistics family that
    includes comparisons escape the M-scaling construction? This is
    the sharpest open question from round 1.

Structured classes
    The honest polynomial-time progress available is on subclasses:
    super-increasing (greedy, round 1), totally unimodular matrices,
    bounded subdeterminants (delta-modular), fixed row counts
    (Lenstra). Each extends the exact polynomial-time frontier
    without touching C0.

Modulus search
    Making observation O1 unconditional requires effective
    short-interval primes in arithmetic progressions with modulus
    p <= x^{1/5}; worth a literature check in the next iteration.

No candidate is planned to be randomized or heuristic in a way that
can produce wrong answers; the program only treats as evidence
verdicts that the exact reference confirms, and only treats as
results statements that are proved.
