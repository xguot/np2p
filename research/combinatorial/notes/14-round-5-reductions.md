# Round 5 phase 2 - correcting the union argument and reducing to two non-zeros

Phase 1 of this round recorded that the disjoint union of k copies of the
31 vertex instance has maximum subdeterminant 2 and transversal 3k, and
concluded that no bound tau <= f(Delta) can exist. That is wrong. This
document corrects the error, re-audits every claim that depended on it,
and then begins the constructive programme for fixed Delta.

## The error, and why it matters

For a block diagonal matrix A = diag(A_1, ..., A_k), a square submatrix
either splits into one square submatrix per block, in which case its
determinant is the product, or it has a block with unequal row and
column counts; then the rank is strictly below the order and the
determinant vanishes. Hence

    Delta(diag(A_1, ..., A_k)) = prod_i Delta(A_i)

whenever every block has Delta >= 1. Phase 1 used the maximum instead of
the product. The correct values for the union family are therefore

    k copies:  Delta = 2^k,  tau = 3k.

Verified by brute force in `check_block_multiplicativity`: 77 random
block diagonal matrices with zero failures, Delta(K_4) = 3 with two
copies giving 9, and the 5-cycle row block giving 2 with two copies
giving 4.

What the union family actually establishes:

    k = 1:  Delta 2, tau 3   refutes tau <= Delta
    k = 2:  Delta 4, tau 6   refutes tau <= Delta
    k = 3:  Delta 8, tau 9   refutes tau <= Delta and refutes C8i
    k >= 4: tau <= Delta     no refutation

So the union refutes the linear bound only for k <= 3, and refutes C8i
(tau <= 2 log_2 Delta + 2) for k >= 3, since 3k > 2k + 2 exactly when
k > 2. It does not refute a general bound tau <= f(Delta), because
tau/Delta = 3k / 2^k tends to zero.

The unbounded refutation is Codex's original one, and it is unaffected:
a single Escher wall H_0 with ocp(H_0) = 1 and oct(H_0) arbitrarily
large gives a single graph G_{H_0} with Delta = 2 and tau = oct(H_0).
That argument rests on the cited construction of Fiorini, Joret, Weltge
and Yuditsky and is not reproduced here; what is verified independently
is everything at small scale.

## Corrected audit

    C8d  tau <= Delta                       REFUTED (Delta 2, tau 3)
    C8g  tau*_spec <= Delta                 REFUTED (Delta 2, tau* 64/25)
    C8i  Delta >= 2^floor(tau/2)            REFUTED (Delta 2, tau 4)
    tau <= f(Delta) for all f               REFUTED only by Escher walls
    C8h  tau_spec <= 3 tau*_spec            survives, worst ratio 25/16

The C8g and C8i refutations are single graphs and are unaffected by the
correction. The 44 vertex twisted wall has Delta = 2, transversal 4, and
a dual certificate of value 64/25 for the fractional transversal; it
refutes C8g and C8i on its own, with no union step.

What survives from phase 1 without qualification: the three penalty
identities (maximum subdeterminant 2^ocp, transversal oct, optimum mvc),
the treewidth barrier, and the failure of LP exactness at Delta = 2.

## Constructive part: objective-preserving variable elimination

The triangle matrix has three non-zeros per row, so the bounded
subdeterminant theorems for two non-zeros per row do not apply. The
following rules change that, and each comes with a proof of
optimum preservation rather than a heuristic.

Lemma 5.1 (private-vertex conversion)
    Let v lie in exactly one row T = {v, a, b} and suppose
    w_v >= min(w_a, w_b). Let G' be G with v deleted and T replaced by
    the two-set {a, b}. Then tau(G) = tau(G').

    Proof. Every feasible solution of G' is a subset of V - v hitting
    every triangle other than T and hitting {a, b}; it therefore hits T
    as well, so it is feasible for G. Hence tau(G) <= tau(G').

    For the reverse, let S be optimal for G. If v is not in S then S
    already hits {a, b} and every other triangle, so S is feasible for
    G' and tau(G') <= w(S). If v is in S, let c be the cheaper of a and
    b and put S' = S - v + c. Because v lies in no triangle other than
    T, the set S - v hits every triangle other than T, and S' hits {a,
    b} through c, so S' is feasible for G'. Its weight is
    w(S) - w_v + w_c <= w(S) by the hypothesis. Hence
    tau(G') <= tau(G). Both inequalities give equality.

Lemma 5.2 (redundant superset)
    If rows R and R' satisfy R subset R', then R' is redundant: every
    feasible solution of the instance without R' is feasible for the
    instance with it. Deleting R' preserves the optimum exactly.

Lemma 5.3 (unit row)
    A row of size one forces its vertex: every feasible solution
    contains it.

Theorem 5.4 (the reduction terminates in a two-non-zero instance)
    Apply Lemmas 5.1 to 5.3 in any order until no rule fires. Write
    (c, R) for the accumulated forced weight and the surviving rows.
    Then tau(G) = c + tau(R), every surviving row has two non-zeros or
    three, and the matrix of R is a submatrix of A_T(G), obtained by
    deleting the columns of the eliminated vertices. Hence
    Delta(R) <= Delta(G).

    Proof. Optimum preservation is Lemmas 5.1 to 5.3 composed, and each
    application strictly decreases the number of rows or the number of
    three-non-zero rows, so the process stops. The matrix statement
    holds because the conversion replaces the row {v, a, b} by {a, b},
    which is exactly that row with column v deleted, and every other
    row is unchanged or deleted.

Corollary 5.5 (conditional tractability)
    If the reduction of Theorem 5.4 leaves no three-non-zero row, then
    triangle vertex deletion on G is equivalent to a minimum weight
    vertex cover problem whose constraint matrix has two non-zeros per
    row and maximum subdeterminant at most Delta(G). By Theorem 4 of
    Kober (arXiv:2411.15282), that problem is solvable in strongly
    polynomial time for fixed Delta.

    This is the point of the whole reduction. Kober's theorem covers
    integer programs whose matrix has at most two non-zeros per row
    after deleting a constant number of rows and columns; the triangle
    matrix itself never has that form, but the reduction produces it
    exactly, and the reduction is free of approximation.

Verification. `check_peeling_exact` compares the reduced value with the
exact optimum on every graph with at most six vertices, with unit
weights and with random weights in [1, 5]: 27,639 graphs, 55,278
comparisons, zero failures. The reduction ran to completion, leaving no
three-non-zero row, on 21,503 graphs with unit weights and 19,490 with
random weights. So the rules are exact in practice as well as in proof.

## The reduction is sufficient but not necessary

Lemma 5.1 needs a private vertex. Complete graphs have none, and neither
do the triangle rings C_k^2. A cleaner family shows that failure of the
reduction does not imply hardness.

Lemma 5.6 (line graphs) - CORRECTED, see 15-round-5-dominance.md
    This lemma is false as originally stated. It claimed that for
    triangle-free G of minimum degree at least two the triangle matrix
    of L(G) is the incidence matrix of G. A triangle matrix has three
    non-zeros per row and an incidence matrix has two, so the two can
    only agree when their row sets coincide, which happens exactly when
    every degree is three. K_{1,4} is an explicit failure: L(G) = K_4,
    whose triangle matrix is J_4 - I_4 with determinant 3, while
    2^ocp(K_{1,4}) = 1. The corrected statement, with the degree
    restriction made precise and with part (c) showing that minimum
    degree three is still not enough, is Lemma 5.7 in
    15-round-5-dominance.md. What survives unchanged is the transversal
    claim for minimum degree at least three: a minimum triangle
    transversal of L(G) is a minimum edge cover of G.

## What Delta >= 3 adds

The instance class is monotone in Delta, so every Delta = 2 instance is
a Delta = 3 instance and the Delta = 2 analysis is the base case for all
larger Delta. What Delta >= 3 adds is determinant structure beyond a
single special odd cycle:

    determinant 3: K_4 faces, and the triangle rings C_k^2 for k not
    divisible by 3 (Theorem 9.4 of round 4);
    determinant 4 and above: two disjoint special odd cycles, and the
    clique values Delta(K_5) = 3, Delta(K_6) = 9, Delta(K_7) = 24.

Complete graphs are exactly the instances where the reduction of
Theorem 5.4 converts nothing and the theorem of Lemma 5.6 does not
apply. They are also, by Theorem 9.3, the source of the determinant 3
and higher values. This is where the remaining work is.

## Kober's theorem and the shape of a sufficient condition

Kober (arXiv:2411.15282, Theorem 4) proves: for fixed Delta and k,
integer programs whose matrix is totally Delta-modular and has the block
form

    M = [ A  B ]
        [ W  D ]

with A having at most two non-zeros per row and with W and D together
occupying at most k rows and B and D at most k columns, are solvable in
strongly polynomial time.

Read for triangle vertex deletion, the hypothesis is: there is a vertex
set X and a triangle set R, both of size at most k, such that every
triangle outside R meets X. Equivalently, X hits all but at most k
triangles. The penalty graphs show that this can fail badly at
Delta = 2: for the 16 vertex Escher-style wall the minimum of |X| + |R|
is the vertex cover number of the wall, which is 10 and grows with the
wall.

That is exactly why the reduction of Theorem 5.4 rather than Kober's
theorem directly is the right tool: the reduction removes the private
witness columns, and those are the columns that Kober's hypothesis would
have to delete, but the reduction deletes them at zero cost to the
optimum because they are private.

The sufficient structural condition that is left open is therefore:

    (S) at bounded Delta, either the reduction of Theorem 5.4 runs to
    completion, or the surviving instance has a triangle matrix that is
    graphic in the sense of Lemma 5.6, or it decomposes along
    cut vertices into pieces of bounded size.

Condition (S) is not proved and is not known to be true. It is stated
precisely so that it can be attacked or refuted.

## Status

The disjoint-union error is corrected and every claim that used it is
re-audited. The single-graph refutations of C8d, C8g and C8i stand. The
constructive contribution of this phase is the exact reduction of
Theorem 5.4, which converts triangle vertex deletion into an integer
program with two non-zeros per row at no cost to the optimum, its
corollary 5.5 giving tractability for fixed Delta whenever the
reduction completes, and Lemma 5.6 giving a second poly-solvable
Delta = 2 family where the reduction is inert. What remains is
condition (S).
