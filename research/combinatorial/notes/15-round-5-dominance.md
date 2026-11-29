# Round 5 phase 3 - corrected line graphs, dominance, and the residual core

This phase corrects Lemma 5.6 of 14-round-5-reductions.md, which is
false as stated, generalizes the elimination rules, and proves two new
tractability theorems. Every claim below is backed by a proof and by a
recomputation in `iplp/tvd_reduction.py`.

## The error in Lemma 5.6

Phase 2 claimed that for triangle-free G the triangle matrix of the
line graph L(G) is the vertex-edge incidence matrix of G. That cannot
be right: every row of a triangle matrix has exactly three non-zeros,
while every row of an incidence matrix has exactly two.

Concretely, take G = K_{1,4} with centre c and leaves l_1..l_4. Its line
graph is K_4. The triangle matrix of K_4 is 4 x 4, one row per triple of
edges at c, and equals J_4 - I_4, so Delta = 3. The incidence matrix of
K_{1,4} is 4 x 5, one row per edge. They do not even have the same
shape, and 2^ocp(K_{1,4}) = 2^0 = 1 while the true value is 3.

The hypothesis of phase 2 was minimum degree at least two, which
K_{1,4} violates, so that statement was not literally contradicted. But
minimum degree two is also not the right condition, and the quantity
phase 2 compared was never computed: the checks compared the transversal
with an edge cover and never computed the maximum subdeterminant of the
line graph's triangle matrix. The correct statement follows.

## Lemma 5.7 (line graphs, corrected)

Let G be triangle-free with degrees d(v). The columns of A_T(L(G)) are
the edges of G, and its rows are the triples of edges at a common
vertex: vertex v contributes exactly C(d(v), 3) rows.

    (a) If every degree equals 3, then each vertex contributes exactly
        one row, namely the set of its three incident edges. The row
        set is therefore exactly the row set of B_G^T, the transpose of
        the edge-vertex incidence matrix. Hence

            A_T(L(G)) = B_G^T

        up to row order, so Delta(L(G)) = 2^ocp(G), and a minimum
        triangle transversal of L(G) is a minimum edge cover of G.

    (b) If every degree is at most 3, then the rows of A_T(L(G)) form a
        row submatrix of B_G^T. Hence Delta(L(G)) <= Delta(B_G) =
        2^ocp(G). Vertices of degree below three contribute no row, so
        the transversal is the minimum set of edges meeting the star of
        every degree-three vertex, a b-edge-cover type problem.

    (c) If some degree is at least 4, the conclusion fails even at
        minimum degree three. Let v have neighbours a_1..a_4. The four
        triples of edges at v give four rows restricted to the four
        columns va_1..va_4, which form J_4 - I_4 with determinant 3.
        So Delta(L(G)) >= 3 while ocp(G) may be 0.

Proof of (a). For each vertex v of degree three the three edges at v
form a triangle of L(G), so there is a row indexed by that triple, and
no other row can contain more than three of the columns of delta(v)
because only triples at a single vertex occur. Since B^T has one row
per vertex of G, namely its three incident edges, the two row sets
coincide. The determinant claim is the incidence-minor theorem of
Grossman, Kulkarni and Schochetman; the transversal claim holds because
a set of edges meets every star delta(v) exactly when it covers every
vertex.

Verification. K_{1,4}: L(G) = K_4, Delta = 3, ocp = 0, so 2^ocp = 1 and
the identity fails. K_{4,4}: all degrees 4, L(G) has 32 rows, and the
four triples at one vertex give a 4 x 4 minor of determinant 3 while
ocp = 0, so (c) holds with minimum degree 3 and 4. Petersen and the
Mobius ladder M_8: every degree is 3, and the row sets of A_T(L(G)) and
B_G^T are equal as sets, confirming (a).

## Theorem 5.8 (column dominance)

Let v and u be vertices such that every row through v also contains u,
and w_u <= w_v. Then deleting v from the instance, and shrinking every
row through it, preserves the optimum exactly.

Proof. Let S be feasible for the original instance.

    If u is in S, then S - v is feasible for the reduced instance: every
    row through v contains u, and u survives, so those rows stay hit;
    other rows are untouched. The weight drops by w_v or more.

    If u is not in S, then S' = S - v + u is feasible for the reduced
    instance: the rows through v are hit by u, and every other row was
    hit by S and does not contain v. The weight changes by w_u - w_v,
    which is at most zero.

In both cases the reduced instance has a feasible set of weight at most
w(S), so its optimum is at most that of the original. Conversely every
feasible set of the reduced instance is feasible for the original,
because shrinking a row only weakens it, so the optimum of the original
is at most that of the reduced one. Equality follows.

Private-vertex conversion (Lemma 5.1) is the special case where the row
set of v is a single row, which then contains u. So dominance strictly
generalizes it, and it is the rule that carries the weight in practice.

## Theorem 5.9 (degree-two instances are edge covers)

Suppose every vertex of the instance lies in at most two triangles.
Build a multigraph H with one node per triangle, and one token per
vertex v of the instance: a loop at the unique triangle through v when
there is exactly one, and an edge joining the two triangles through v
when there are exactly two. Then

    TVD(G, w) = minimum weight edge cover of H,

and this value is computable in polynomial time.

Proof. A set S of vertices hits every triangle exactly when every node
of H is incident with the token of some member of S, because the token
of v is incident precisely with the triangles containing v. So the
feasible sets of the two problems correspond, with the same total
weight. Minimum weight edge cover reduces to weighted matching by the
standard transformation, and weighted matching is polynomial.

Note the hypothesis involves no bound on Delta at all. The class is
therefore unconditionally polynomial, which is a stronger kind of
statement than Corollary 5.5, whose hypothesis is a property of the
peeling outcome rather than of the input.

Verification. Over all graphs with at most six vertices, 14,983 of the
27,639 graphs with a triangle satisfy the hypothesis, and in every case
the transversal equals the minimum weight edge cover, in both unit and
random weights in [1,5]. Zero failures.

## Theorem 5.10 (bounded Delta bounds the clique number)

For every graph G,

    Delta(G) >= 3 ** floor(omega(G) / 4).

Hence bounded Delta implies omega(G) <= 4 log_3 Delta + 3.

Proof. Let K be a clique of order omega. Partition any 4 floor(omega/4)
of its vertices into floor(omega/4) disjoint four-sets. Each four-set
spans a K_4, whose four triangles on those four vertices give the block
J_4 - I_4 with determinant 3. The blocks have pairwise disjoint row
sets and column sets, so the determinant of the assembled submatrix is
the product, 3 ** floor(omega/4).

Verification. All 5,209 graphs with at most six vertices and clique
number at least four satisfy the bound; zero violations. The known
values Delta(K_4) = 3, Delta(K_5) = 3, Delta(K_6) = 9 and Delta(K_7) =
24 are consistent.

This is worth contrasting with the treewidth failure of phase 1: at
Delta = 2 the treewidth is unbounded, but the clique number is at most
three. Bounded Delta constrains cliques sharply and treewidth not at
all.

## Corollary 5.11 (few non-trivial components)

If G is a disjoint union of G_1, ..., G_k then Delta(G) is the product
of the Delta(G_i) and TVD is the sum of the TVD(G_i). Consequently at
most floor(log_2 Delta) components have Delta(G_i) >= 2, and all other
components are totally unimodular and solved by the covering LP.

Proof. The triangle matrix is block diagonal and maximum
subdeterminants multiply over block diagonal sums (verified in
`check_block_multiplicativity`: 77 random instances, the K_4 pair giving
9, the 5-cycle pair giving 4). The transversals add because the
components are vertex disjoint.

This is the corrected form of the phase 1 union argument. Multiplicativity
destroyed the claim that unions refute tau <= f(Delta); it also, and more
usefully, bounds how many components can carry determinant mass.

## The irreducible residual

Run the reduction to exhaustion with the rules of Theorems 5.8 and the
superset and unit-row rules. The residual is the irreducible core.

Measured over all 27,639 graphs with a triangle on at most six vertices:

    empty (solved outright)              23,029
    two non-zeros per row (Kober)         2,625
    unclassified                          1,984
       of which Delta = 2                    15

So 25,654 of 27,639 instances, 92.8 percent, fall into a provably
polynomial class, and only 15 of the unclassified instances are at
Delta = 2. Exactness of the reduction itself was checked on all of them
in both unit and random weights, with zero failures, and it converted
103,921 three-non-zero rows.

The residual instances that remain share a common shape: every vertex
lies in at least three triangles, no row is a superset of another, no
column dominates another, and at least one row has three non-zeros.
Cliques are the prototype, and Theorem 5.10 shows that bounded Delta
bounds their size.

## What is not proved

Condition (S) of phase 2 is not established, and this phase does not
assume it. The 1,984 unclassified residuals are a finite sample, not an
argument. What the phase does supply is that the polynomial classes are
much larger than phase 2 knew: column dominance subsumes private-vertex
conversion and solves 83 percent of instances outright, the degree-two
theorem gives an unconditional polynomial class, and the clique bound
shows the remaining cores are clique-like with bounded size at bounded
Delta.

The honest open question is now sharper: is every irreducible residual
at bounded Delta either a bounded-size clique-like core, or coverable by
the degree-two theorem after deleting boundedly many vertices?
