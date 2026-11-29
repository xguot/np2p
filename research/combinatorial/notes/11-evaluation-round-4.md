# Round 4 evaluation

All evaluations used the independent framework unchanged: exact brute
force reference, verdict classification, counterexample archiving.
The evaluator never imports candidate code. The round's candidates
are the triangle_lp_certifier and the triangle_transversal_solver on
the new triangles family (triangle vertex deletion instances in the
A x <= b convention, rows -A_T(G), right-hand side -1).

Historical note: the census and C8d conclusions recorded below were
the round 4 state. Round 5 refutes C8d; see the status update at the
end and 12-c8d-refutation.md for the counterexample and audit.

## Candidate results

random triangles n = 8, seed 0, 6 trials
    triangle_lp_certifier: 6 correct, 0 unresolved, 0 wrong.
    triangle_transversal_solver: 6 correct, 0 unresolved, 0 wrong.
    Both candidates agree with the exact reference on every trial.

structured models (windmill, chain, book, wheel, ring, tree,
clique K_7, disjoint rings) plus random n = 9 p = 0.4 (5 trials)
and random n = 10 p = 0.3 (5 trials)
    triangle_lp_certifier: 16 correct, 2 unresolved, 0 wrong. The
    two declines are exactly the instances whose covering LP vertex
    is fractional: K_7 and the disjoint union of two triangle rings.
    triangle_transversal_solver: 17 correct, 1 unresolved, 0 wrong.
    The single decline is K_7, which exceeds the branching row
    budget (35 rows against MAX_ROWS = 24). The K_5 instance, whose
    transversal number 3 sits exactly at the MAX_X_SIZE boundary,
    is solved correctly.

Across every round 4 evaluation run the verdict counts contain zero
wrong_optimum, zero false_infeasibility, and zero false_optimality
entries. The candidates are one-sided by construction, and the
evaluator confirms they stay that way in practice.

## Census results

Every graph on at most 6 vertices (26,979 with at least one
triangle) was analyzed exactly: maximum subdeterminant, special odd
cycles, packing, transversal, and clique number.

Max determinant value table for n <= 6
    Delta = 1: 21,090 graphs, transversal 0 in every case.
    Delta = 2: 747 graphs, transversal at most 2.
    Delta = 3: 4,241 graphs, transversal at most 3.
    Delta = 4: 780 graphs, transversal at most 3.
    Delta = 6: 120 graphs, transversal at most 3.
    Delta = 9: 1 graph (K_6), transversal 4.

Conjecture C8d (transversal <= Delta) holds on every graph with at
most 6 vertices, with zero exceptions. Conjecture C8f (no special
odd cycle implies total unimodularity) holds in the same range: all
21,090 graphs without a special odd cycle have Delta = 1. The
packing bound of Theorem 9.2 and the K_4 bound of Theorem 9.3 hold
on every graph, as pinned by the regression test.

n = 7 census
    All 2,097,152 graphs were analyzed (special cycles, packing,
    transversal, clique number; maximum determinant either exactly
    or through theorem-level witnesses). Results:

    Delta = 1: 1,197,021 graphs, transversal 0 in every case, so
    C8f (balanced implies TU) holds exhaustively on n = 7.
    transversal 1: 146,748 graphs (Delta >= 2 by Theorem 9.1).
    transversal 2: 560,115 graphs (Delta >= 2 by Theorem 9.1).
    transversal 3: 59,346 graphs, every one with Delta >= 3.
    transversal 4: 420 graphs, every one with Delta >= 4.
    transversal 5: 1 graph (K_7, Delta = 24 exact).

    Zero violations of C8d, C8f, and the packing bound across all
    two million graphs. The full record lives in
    data/census/n7.json.

Adversarial families
    Chains of triangle rings were tested as the natural threat to
    C8d. A chain of t rings C_7^2 sharing one boundary vertex has
    transversal 2t - 1 (explicit hitting set of size 2t - 1; t = 2
    confirmed exactly) while its first and last rings are disjoint
    and force Delta >= 3^ceil(t/2) block-diagonally, so the
    determinant bound dominates the transversal on the whole
    family. Two rings overlapping in two vertices have transversal
    2 and exact Delta 4 (the overlap itself creates a 9 x 9
    determinant-4 submatrix spanning both rings); three such rings
    have transversal 4 while rings one and three are disjoint and
    already force Delta >= 9. The census and these constructions
    give no counterexample to C8d.

## Construction incidents (preserved)

Two sign-convention bugs were introduced and caught in this round.
First, the generator emitted the covering rows with positive entries
and right-hand side +1, which in the framework's A x <= b convention
encodes sum x <= 1 instead of sum x >= 1; the evaluator immediately
returned wrong_optimum verdicts on the smoke runs, after which the
generator was fixed to emit -A_T(G) with right-hand side -1.
Second, the branching candidate built its residual LPs with the
same flipped sign and could not certify any branching step; the fix
restores the correct residual rows. The spurious counterexample
artifacts produced during the incident were removed from the data
directory, and both fixes are pinned by permanent tests. This
repeats the round 1 pattern: the independent evaluation pipeline
catches sign and soundness bugs before they become claims.

## Interpretation

Round 4 converts one of the open directions flagged by the two
papers into a precise algorithmic reduction. For triangle vertex
deletion, the single remaining structural question is C8d: does
transversal(G) <= Delta(G) hold for every graph? The census
verifies it exhaustively through n = 6 and on the n = 7 pilot; the
theorems show that an affirmative answer yields a polynomial-time
algorithm for every fixed Delta (Theorem 9.8), because the
branching certifier enumerates candidate transversals of size up to
the determinant bound and certifies each residual by an integral
covering LP (Fulkerson-Hoffman-Oppenheim).

The two supplied papers give the context for how far this goes.
Paper 2 (Fiorini et al.) lists hitting all triangles as the
representative open case of three-nonzeros-per-row covering
problems; this round resolves the algorithmic side conditionally
and leaves only the structural bound. Paper 1 (Naegele et al.)
shows the analogous recursion for group-constrained TU feasibility
stalls at depth 4; the round 4 recursion instead moves the
difficulty into a purely polyhedral statement about 3-uniform
covering. Whether C8d itself is provable by determinant-packing
arguments or fails for large graphs is the sharpest question the
next round must answer.

## Open obstacles

C8d proof
    No proof of transversal(G) <= Delta(G) is known beyond the
    census range. The census data catalogue the graphs where the
    transversal is large relative to n; the growth of Delta for
    cliques (3, 9, 24 at K_5, K_6, K_7) is consistent with the
    conjecture but unproven.

Transversal search beyond the enumeration
    The n^{O(Delta)} enumeration is polynomial for fixed Delta, so
    no separate search algorithm is needed for the theorem. A
    practical implementation would benefit from finding transversals
    directly (for example from fractional LP support), which stays
    open.

Clique determinants
    Delta(K_n) has no closed form here; the values 3, 9, 24 for
    n = 5, 6, 7 are recorded, and K_8 remains uncomputed because
    the exact scan costs billions of subdeterminants.

Literature audit
    The round's claims were checked against the two supplied papers.
    An online literature search was not possible in this
    environment; the audit therefore cannot rule out prior
    publication of the census-level observations or of the C8d
    conjecture in journals or preprints outside the two papers. The
    balanced-hypergraph and Fulkerson-Hoffman-Oppenheim material is
    classical and is cited as such in the theorems document.

## Status update (round 5)

The finite census results above remain historical and are consistent
with the counterexample in 12-c8d-refutation.md, whose host graph has
31 vertices. C8d and the broader determinant-only transversal bound
are refuted. The raw `data/census/n7.json` and SQLite records are not
present in this checkout because `data/` is ignored. The cycle code
stores one representative cycle per special-vertex set, sufficient
for the transversal statistic but not a complete inventory of cycle
supports for packing statistics. The mathematical C8b theorem remains
valid independently of those computed packing values.
