# Round 5 phase 5 - ring determinants, the penalty family, and a second obstruction

This phase completes the analytic structure of the ring family that
refuted the bounded-core hypothesis, resolves the penalty family as
tractable, and finds a second irreducible bounded-Delta family that is
not a ring. Every statement below is labelled PROVED (analytic
argument) or COMPUTED (exact computation, no proof), and every
negative is recorded with its certificate.

This revision incorporates the phase 6 corrections: the penalty
tractability now rests on Fiorini-Joret-Weltge-Yuditsky (arXiv
2106.05947) instead of a false Erdos-Posa premise, and the bandwidth
claim for the chorded rings is corrected from cyclic intervals to
span with the interleaved order.

## The analytic completion of Theorem 5.12

Let M_k = I + P + P^2 be the triangle matrix of C_k^2 for k >= 7, with
P the cyclic shift. All statements below are verified exactly in
`check_ring_theorem` and `check_ring_null_structure`.

Theorem 5.12a (eigenvalues, PROVED). As a circulant with symbol
1 + t + t^2, the eigenvalues of M_k are 1 + w^j + w^(2j) for the kth
roots of unity. The factor vanishes exactly when w^j is a primitive
third root, so det M_k = 3 when gcd(k, 3) = 1 and det M_k = 0 when 3
divides k. Verified computationally: det is 3 for k = 7, 8, 10, 11,
13, 14 and 0 for k = 6, 9, 12, 15, 18.

Theorem 5.12b (null space, PROVED). For 3 | k the null space is
exactly the 3-periodic zero-sum vectors. Row i of M_k is
x_i + x_{i+1} + x_{i+2}, so u = (1, -1, 0, 1, -1, 0, ...) and
w = (0, 1, -1, 0, 1, -1, ...) annihilate every row, and rank
M_k = k - 2 because the nullity of the full system
x_i + x_{i+1} + x_{i+2} = 0 is two. The same vectors span the left
null space, since M_k^T has the same period-three kernel.

Theorem 5.12c (column differences, PROVED). (I - P) M_k =
M_k (I - P) = I - P^3. The column differences of M_k are therefore
the oriented incidence matrix of the cycle or cycles of step three, a
totally unimodular matrix. The rank identity rank(I - P^3) =
rank M_k - 1 holds in both residue cases: k - 3 = (k - 2) - 1 for
3 | k and k - 1 = k - 1 otherwise. This is the oriented-incidence
connection requested in the phase 4 brief, and it is exact.

Theorem 5.12d (maximal minors, PROVED). For 3 | k every
(k - 2) x (k - 2) minor equals du * dc, where du and dc are the
2 x 2 minors of the null basis [u w] on the deleted row pair and the
deleted column pair. The 2 x 2 minors are plus or minus one for pairs
of distinct residue classes and zero for pairs in the same class, and
in the latter case the maximal minor vanishes too. In particular
every maximal minor is plus or minus one, never zero, and any two of
them have ratio exactly the product of the two corresponding 2 x 2
null minors. Verified for every row pair and column pair of
k = 9, 12, 15.

Theorem 5.12e (the value of Delta). PROVED for the bounds that
follow from 5.12a-5.12d: Delta(C_k^2) >= 2 for 3 | k with k >= 9
(the special odd cycle: rows T_0, T_2, T_4, T_6, T_8 with columns
0, 2, 4, 6, 8 form the 5-cycle incidence, of determinant 2) and
Delta(C_k^2) >= 3 for gcd(k, 3) = 1 (the full determinant).

The upper bounds are COMPUTED, not proved: the statement
"every non-maximal minor of M_k has absolute value at most 2 for
3 | k, and at most 3 for the other residue" is a computational
observation. It is verified exhaustively for k = 7, 8, 9 (all 3,432,
12,870, and 48,620 square submatrices), by every submatrix of size at
most six plus all (k - 1)-minors for k = 10, 11, by every submatrix
of size at most five plus all maximal minors for k = 12, 15, 18, by
sizes at most four plus all cofactors for k = 13, 14, and by 20,000
random samples per intermediate size throughout. Nothing above 2
appears for 3 | k and nothing above 3 for the other residue.

Status of 5.12e: the exact values Delta(C_k^2) = 2 for 3 | k and
Delta(C_k^2) = 3 for gcd(k, 3) = 1 are PROVED as lower bounds and
COMPUTED as upper bounds. The analytic proof that the non-maximal
minors of M_k stay within {0, +-1, +-2} for 3 | k is an open gap and
is stated here rather than papered over.

Theorem 5.12f (irreducibility, all k >= 7, PROVED). Every row of
M_k is a 3-set, the rows are pairwise distinct, every vertex lies in
exactly three rows, so no row is a superset of another, no column is
dominated, no vertex is private, and no row is a unit row. The
reduction of Theorem 5.8 is therefore inert and the core is the whole
instance. This holds for every k >= 7, including the 3 | k case
beyond the k = 15 timeout recorded in phase 4, and it extends the
family to the other residue class: C_7^2, C_8^2, C_10^2, C_11^2 are
irreducible with Delta = 3. Verified by zero conversions and full
core rows for k = 7 through 12.

## Theorem 5.16 (penalty family tractable, corrected)

The phase 5 draft proved the penalty family polynomial through a
false premise, and this revision corrects the record.

The transversal identity (PROVED, self-contained). For any odd
cycle transversal X of H,

    mvc(H) = min over T subset of X with X - T independent of
        |T| + |N(X - T) outside X| + mvc(H - X - N(X - T)),

where the last term is a bipartite vertex cover, equal to a maximum
matching by Konig. Proof. A minimum cover S meets X in some set T, so
the vertices of X - T lie outside S and force all their neighbours
in; the residual edges lie in H - X - N(X - T), which is bipartite.
The enumeration over T is exact, and the converse direction is
immediate. Verified against brute force on all 33,861 graphs with at
most six vertices, zero failures.

The false premise (RETRACTED). The draft cited Reed's theorem as the
Erdos-Posa property "ocp(H) <= p implies oct(H) <= f(p)". That
property is false. Lovasz and Schrijver observed that there are
n-vertex graphs with ocp = 1 and oct = Omega(sqrt n); these are the
Escher walls. The phase 1 audit of this repository already recorded
the Escher wall family (ocp = 1 with oct arbitrarily large, from
Fiorini, Joret, Weltge and Yuditsky); the phase 5 draft contradicted
that record, and the contradiction is resolved here in favour of the
phase 1 record. What Reed proved is the correct dichotomy: graphs
with ocp <= k and oct >= f(k, h) contain an Escher wall of height h
for some computable f. The census observation (ocp = 1 implies
oct <= 3 on all graphs with at most six vertices, worst case K_5)
stands, but it is a small-n fact and does not extend: Escher walls
are large.

The correct tractability theorem (FJWH, arXiv:2106.05947). Fiorini,
Joret, Weltge and Yuditsky prove that the weighted stable set
problem, and hence minimum vertex cover, on graphs with at most k
vertex-disjoint odd cycles is solvable in polynomial time for every
constant k; previously this was known only for k <= 1. Their
algorithm first handles small oct via the Kawarabayashi-Reed odd
cycle transversal algorithm together with exactly the identity above
(in stable set language), and handles the Escher wall case through
the structure theory of graph minors. Consequently the penalty
family is polynomial at every fixed Delta: for triangle-free H the
instance G_H has Delta = 2^ocp(H) (Lemmas 12.3 and the
Grossman-Kulkarni-Schochetman incidence theorem) and TVD(G_H) =
mvc(H) (Lemma 12.5), and FJWH solve mvc(H) in polynomial time for
each fixed ocp bound.

This still answers the open question of the phase 1 audit ("whether
bounded ocp is enough"): it is enough, but through FJWH's algorithm,
not through a bounded transversal. The penalty family was the only
known candidate for hardness of TVD at Delta = 2 and the refuter of
C8d, C8g, and C8i; it is now covered constructively.

Honesty notes. FJWH's theorem is cited, not re-proved; the identity
is proved here independently and is also the small-oct case of their
algorithm. The literature status of the identity itself was not
checked; it is recorded as derived.

## The second obstruction family: chorded rings

The phase 4 document asked whether some unbounded family of
irreducible bounded-Delta cores exists other than the rings. The
answer is yes.

Let G_k be C_k^2 plus the chord (0, 3). For k >= 8 the chord creates
exactly the two triangles {0, 1, 3} and {0, 2, 3}; for k = 7 it also
creates {0, 3, 5}. Then

    the reduction is inert: zero conversions and the whole instance
    as core for k = 7 through 12, verified (COMPUTED);

    Delta = 4 exactly: exhaustive for k = 7, 8, 9, and by exhaustive
    small sizes plus full maximal-minor checks for k = 10, 11
    (COMPUTED);

    the det-4 minors are 7 x 7 and use the wrap side of the ring. No
    witness confined to the chord neighbourhood exists (searched
    exhaustively), so the determinant mass is a global cyclic closure,
    like the special cycles (COMPUTED);

    no cyclic order makes every row a cyclic interval of length at
    most 5, for k = 8 and k = 9, exhaustive over all orders
    (COMPUTED). This is a fact about cyclic-interval orders.

So the chorded rings are irreducible, have bounded Delta, unbounded
size, and are not rings: the natural next conjecture, that rings are
the only obstruction, is false.

## Theorem 5.14 corrected: the window DP needs span, not intervals

The phase 4 statement of Theorem 5.14 required every row to be a
cyclic interval of bounded length. The DP never needed that: a row
is decided by the window ending at its last position whenever its
support lies within max_span consecutive positions, and a row is
validated at the end whenever its support meets only the first and
the last max_span positions. The corrected hypothesis is therefore

    every row either has linear span at most max_span in the order,
    or has its whole support inside the first max_span and the last
    max_span positions,

and under it the window DP is exact in O(2^(2 max_span) * m * n).
This is PROVED by the same argument as before, with the two
completeness cases above; the implementation is in `within_span`
and `bandwidth_tvd`, and rows that are subsets of windows but not
intervals (for example {8, 9, 1} in a 10-cycle at width 3) are
covered, which the phase 4 version declined. Full rows (the whole
vertex set) are declined when n exceeds the width; nothing else
changed.

The interleaved order resolves the chorded rings. Order the
vertices as 0, 1, k - 1, 2, k - 2, 3, k - 3, .... Under this order
every edge of C_k^2 has span at most 4 (cycle edges span 2, square
edges span 4) and every chord (a, a + 3) has span at most 6, so
every triangle of any chorded ring has span at most 6. The window
DP with max_span = 6 therefore solves every chorded ring exactly and
directly: no guessing, no bound on the chord count, no determinant
bound. Verified against the exact optimum for k = 7 through 12 with
one chord and for k = 12, 15, 16 with two chords, in unit and random
weights, zero failures (COMPUTED, with the span bound PROVED). The
octahedron C_6^2, which the phase 4 version declined, is also solved
by the corrected DP (value 2 on unit weights, exact).

Consequence for the record. The claim in the earlier revision that
"Theorem 5.14 does not apply" to the chorded rings was an artifact of
the too-strict interval hypothesis; it is retracted. The
cyclic-interval negative (no order makes all rows intervals of
length 5) remains true and is now stated as a fact about that
ordering property only. Theorems 5.17 (guessed deletions) and 5.18
(chord K_4 blocks, Delta >= 3^c) remain true, but for this family
they are superseded by the direct span solution, which needs neither
guessing nor a determinant bound.

## What this phase establishes

    Theorem 5.12 is analytically complete for det, rank, null space,
    and maximal minors, and Delta(C_k^2) is pinned exactly: 2 on
    3 | k, 3 on the other residue, where the lower bounds are PROVED
    and the upper bounds are COMPUTED with the gap stated above.

    Theorem 5.16 makes the penalty family polynomial at every fixed
    Delta through FJWH (arXiv:2106.05947), with the false
    Erdos-Posa premise retracted and the transversal identity proved
    independently.

    Theorem 5.14 is corrected to the span hypothesis that the DP
    actually needs, and the chorded rings are solved directly and
    unconditionally by the interleaved order at span 6.

    The phase 4 bandwidth DP also carried a latent bug (head-window
    rows were never validated), fixed and regression-tested; the
    evaluator, verifier, and reference solver are untouched.

C8 and C0 remain open. No claim beyond the statements above is made.
