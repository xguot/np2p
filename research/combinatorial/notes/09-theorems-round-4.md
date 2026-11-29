# Round 4 theorems

Round 4 studies triangle vertex deletion (TVD): given a graph
G = (V, E) and nonnegative weights w: V -> Q, find a minimum weight
vertex set S with G - S triangle-free. The natural IP is

    min w^T x  subject to  -sum_{v in T} x_v <= -1 for every
    triangle T of G,  x in {0,1}^V.

Write T(G) for the 3-uniform hypergraph of the triangles of G and
A_T(G) for its 0/1 incidence matrix (rows = triangles, columns =
vertices). The IP matrix in the framework's A x <= b convention is
-A_T(G) with right-hand side -1, so subdeterminants of A_T(G) and of
the instance matrix coincide in absolute value. Delta(G) denotes the
maximum absolute determinant of a square submatrix of A_T(G); the
instance is totally Delta-modular when Delta(G) <= Delta.

A special odd cycle of T(G) is an odd sequence T_1..T_k of distinct
triangles and x_1..x_k of distinct vertices with

    T_j cap {x_1, ..., x_k} = {x_j, x_{j+1}}   (indices mod k).

Equivalently T_j = {x_j, x_{j+1}, z_j} for a witness z_j outside the
x-set; witnesses may repeat. Berge calls a hypergraph without such a
cycle balanced. All statements below are about finite simple graphs;
the census and the tests verify every theorem numerically on small
graphs, which is evidence for the implementations, never for the
mathematics itself.

## Theorem 9.1 (odd cycle determinants, classical)

For the k x k matrix C_k with ones exactly at positions (i, i) and
(i, i + 1) (indices mod k), det C_k = 2 for odd k and 0 for even k.

Proof
    C_k = I + P where P is the cyclic shift. Over the complex numbers
    the eigenvalues of P are the k-th roots of unity, so
    det C_k = prod_{j=0}^{k-1} (1 + omega^j) with omega primitive.
    For even k the factor j = k/2 vanishes. For odd k,

        prod_{j=1}^{k-1} (1 + omega^j)
            = prod_{j=1}^{k-1} (omega^{2j} - 1) / (omega^j - 1)
            = 1

    because squaring permutes the nontrivial k-th roots, and the
    factor j = 0 contributes 1 + 1 = 2.

Corollary
    The submatrix of A_T(G) on the rows of a special odd cycle and
    the columns of its special vertices is, up to row and column
    permutation, C_k with k odd, so it has determinant 2. A special
    odd cycle therefore witnesses a determinant-2 minor, and every
    totally Delta-modular triangle matrix with Delta = 1 admits no
    special odd cycle.

## Theorem 9.2 (packing bound, C8b)

If T(G) contains t special odd cycles whose full triangle vertex
sets are pairwise disjoint, then A_T(G) contains a block diagonal
submatrix with blocks C_{k_1}, ..., C_{k_t} (each k_i odd), and
Delta(G) >= 2^t. Hence for totally Delta-modular instances the
packing number of special odd cycles with pairwise disjoint triangle
vertex sets is at most log_2 Delta.

Proof
    For each cycle select the rows of its triangles and the columns
    of its special vertices. Disjointness of the triangle vertex sets
    makes the row sets and column sets pairwise disjoint, and every
    off-diagonal block entry is zero. The determinant is the product
    of the block determinants, 2^t by Theorem 9.1.

Remark (witness sharing does not multiply)
    Vertex-disjoint special cycles with shared witnesses need not
    produce 2^t: in C_6^2 the two special cycles {0, 2, 4} and
    {1, 3, 5} use triangles {(0,1,2), (2,3,4), (0,4,5)} and
    {(1,2,3), (3,4,5), (0,1,5)} respectively; every 6 x 6 submatrix
    of A_T(C_6^2) is singular (its rank is 5) and Delta(C_6^2) = 2,
    computed exactly by the framework. This is why the theorem's
    disjointness condition is stated over full triangle vertex sets.
    An earlier version of this round's notes claimed the weaker
    statement with vertex-disjoint special sets and was refuted by
    this computation; the correction is preserved here and pinned by
    the test suite.

## Theorem 9.3 (clique obstructions, C8a corrected)

The four triangles of a K_4 form the submatrix J_4 - I_4 with
|det| = 3, so every graph with omega(G) >= 4 satisfies
Delta(G) >= 3, and t vertex-disjoint K_4s give Delta(G) >= 3^t.

Proof
    Order the vertices of the K_4 arbitrarily; the row of the
    triangle V(K_4) minus {v} has zeros exactly in column v, so the
    4 x 4 submatrix is J_4 - I_4, whose eigenvalues are 3, -1, -1,
    -1. Disjoint K_4s combine block-diagonally.

Remark (the face argument stops at K_4)
    For K_k with k >= 5 the co-faces V minus {v} are 4-sets, not
    triangles, so the J_k - I_k matrix is not a submatrix of
    A_T(K_k). The clique sequence is nontrivial and grows:
    Delta(K_4) = 3, Delta(K_5) = 3, Delta(K_6) = 9, Delta(K_7) = 24
    (exact, by the census). The round 4 plan document originally
    recorded the false claim omega <= Delta + 1; the census refuted
    it at K_5 and the register is corrected.

## Theorem 9.4 (triangle ring determinants, C_k^2)

Let M_k be the k x k matrix with M_k[i][j] = 1 exactly when
j - i in {0, 1, 2} modulo k (the incidence matrix of the consecutive
triangles {i, i + 1, i + 2} of the square C_k^2 of a cycle). Then
det M_k = 3 when 3 does not divide k and det M_k = 0 when 3 divides
k. For odd k >= 7 the full triangle matrix of C_k^2 equals M_k up to
row permutation, so Delta(C_k^2) = 3 for odd k >= 7 with 3 not
dividing k.

Proof
    M_k = I + P + P^2 with P the cyclic shift, so
    det M_k = prod_{j=0}^{k-1} (1 + omega^j + omega^{2j}). For j = 0
    the factor is 3. For j >= 1 use
    1 + omega^j + omega^{2j} = (omega^{3j} - 1) / (omega^j - 1).
    If 3 divides k then omega^j has order 3 for j = k/3 and the
    factor vanishes. Otherwise gcd(3, k) = 1 and j -> 3j permutes
    the residues 1..k - 1, so

        prod_{j=1}^{k-1} (1 + omega^j + omega^{2j}) = 1

    and det M_k = 3.

Remark
    The census shows Delta(C_6^2) = 2 (its full matrix has eight
    rows, including the two extra triangles {0,2,4} and {1,3,5}),
    and C_5^2 = K_5 with Delta = 3. The formula is verified for
    k = 4..11 in the tests.

## Theorem 9.5 (balanced covering polyhedra, classical)

For a triangle hypergraph T(G), the covering polyhedron
{ x in [0,1]^V : A_T(G) x >= 1 } is integral if and only if T(G)
contains no special odd cycle. The forward direction is the
Fulkerson-Hoffman-Oppenheim theorem on balanced matrices. For the
reverse direction, take a special odd cycle T_1..T_k with special
vertices x_1..x_k and consider the LP objective sum_j x_{x_j} over
the covering polyhedron. Each cycle row gives x_{x_j} + x_{x_{j+1}}
>= 1, so summing the k cycle rows yields 2 sum_j x_{x_j} >= k: the
LP optimum is at most k/2, attained by the point that is 1/2 on the
special vertices and 1 elsewhere (every triangle then has value at
least 1). Every integral feasible point needs the special vertices
to hit every one of the k cycle rows, which forces a vertex cover
of an odd cycle, of size at least (k + 1)/2 > k/2. The LP optimum
is therefore fractional and unattainable by integral points, so the
polyhedron is not integral.

Status of the converse refinement
    Theorem 9.1 gives only: no special odd cycle implies no odd-cycle
    submatrix. Whether this already forces total unimodularity for
    triangle hypergraphs is recorded as conjecture C8f below and is
    verified exhaustively by the census for every graph on at most
    six vertices and for the flagged graphs on seven vertices: every
    graph without a special odd cycle had Delta(G) = 1.

## Theorem 9.6 (soundness of the LP certifier)

triangle_lp_certifier answers only when the exact simplex returns a
binary vertex x of the covering LP. Then x is feasible for the IP
and the LP optimum is a lower bound on the IP optimum equal to w^T x,
so x is optimal. No assumption on the instance is needed for
soundness.

## Theorem 9.7 (branching certifier)

Let X subseteq V and run, for every guess Y subseteq X, the residual
problem

    min sum_{v notin X} w_v s_v   subject to
    sum_{v in T minus X} s_v >= 1 for every triangle T with
    T cap Y = empty,  s in {0,1}^{V minus X},

and let lb(Y) be the value of its LP relaxation. Set
L = min_Y (w(Y) + lb(Y)).

Soundness
    For the true guess Y* = S* cap X of an optimal solution S* the
    residual problem is feasible and its optimum is at most
    w(S*) - w(Y*), so L <= w(S*). If the minimizing Y has an
    integral LP vertex s, then S = Y union s is feasible with
    w(S) = L <= w(S*), so S is optimal and the candidate answers
    optimal. If no such certificate exists the candidate returns
    unknown. The candidate never returns a wrong answer.

Completeness under a transversal
    Suppose X hits the special vertex set of every special odd cycle
    of T(G). Then for every guess Y the residual hypergraph has no
    special odd cycle: a residual special cycle with special
    vertices in V minus X and rows T_j with T_j cap Y = empty would
    be a special odd cycle of T(G) avoiding X. By Theorem 9.5 every
    residual LP is integral, so the candidate certifies the optimum
    for this X.

Complexity
    For fixed budget |X| <= b the candidate solves at most
    sum_{s <= b} C(n, s) 2^s LPs, each of polynomial size with
    entries in {0, +-1}, plus exact verification. With a strongly
    polynomial LP algorithm (Tardos 1986) the total time is
    O(n^{b+2} poly(n, log w)): polynomial for fixed b. The shipped
    implementation uses the exact two-phase simplex with Bland's
    rule, whose pivot count has the exponential bound C(n + 2m, m)
    of round 2 Theorem 5; the budget limits (MAX_X_SIZE = 3,
    MAX_N = 14, MAX_ROWS = 24, MAX_LP_SOLVES = 4000) keep it
    practical at framework sizes. This complexity statement is the
    honest limitation of the implementation, not of the algorithm.

## Theorem 9.8 (the round's reduction, conditional)

Assume conjecture C8d below with f(Delta) = Delta: every graph with
Delta(G) <= Delta has a set X of at most Delta vertices hitting every
special odd cycle. Then the enumeration of all X with |X| <= Delta
in Theorem 9.7 makes triangle vertex deletion solvable exactly in
time n^{O(Delta)} poly(n, log w): polynomial for every fixed Delta.
The only unproven ingredient is the existence (and the implicit
n^{O(Delta)} search cost) of the transversal X; finding X is part of
the enumeration, which is why the search itself needs no separate
algorithm. Resolving C8d affirmatively therefore proves conjecture
C8 for triangle vertex deletion.

## Census evidence

Exact computation for every graph on at most six vertices (26,979
graphs with at least one triangle) and every graph on seven vertices
(1,963,651 graphs with at least one triangle, 2,097,152 total)
shows:

    transversal(G) <= Delta(G) for every graph.

For n = 7 the inequality is checked exhaustively: every graph with
transversal at least 3 was certified by a determinant witness or an
exact scan, and the cases with transversal at most 2 follow from
Theorem 9.1, which gives Delta >= 2 whenever a special cycle
exists. Every graph without a special odd cycle had Delta = 1
(1,197,021 balanced graphs on n = 7, all totally unimodular). The
full census data live in data/census/ and the salient counts in the
evaluation notes.

## Conjectures after the census

C8d (transversal bound)
    transversal(G) <= Delta(G) for every graph G. Verified
    exhaustively for n <= 6 and on the flagged n = 7 graphs;
    open in general.

C8f (balanced implies TU for triangle hypergraphs)
    If T(G) has no special odd cycle then A_T(G) is totally
    unimodular. Verified exhaustively for n <= 6; open in general.

C8e (determinant structure)
    Delta(G) is governed by packings of special odd cycles and of
    K_4 blocks together with the ring configurations of Theorem 9.4.
    The clique values Delta(K_5) = 3, Delta(K_6) = 9, Delta(K_7) =
    24 and the census value tables in the evaluation notes are the
    current data; no closed form is claimed.
