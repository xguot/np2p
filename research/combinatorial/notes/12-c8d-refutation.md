# C8d refutation and audit of the balanced-LP reduction

## Finding

Conjecture C8d is false. There is a graph whose triangle incidence matrix
has maximum absolute subdeterminant 2 but whose minimum special odd-cycle
transversal has size 3. More strongly, for every positive integer $r$,
there are graphs with maximum subdeterminant 2 and special odd-cycle
transversal at least $r$. Thus no bound depending only on $\Delta$ exists
for this transversal parameter.

This refutes the determinant-to-balanced-transversal step in the round 4
program. It does not refute polynomial-time solvability of triangle vertex
deletion on totally Δ-modular instances: a solver could use structure other
than a bounded special-cycle transversal.

## A reduction from odd-cycle transversal

Let $H=(U,F)$ be any triangle-free simple graph. Construct $G_H$ by
adding one new vertex $z_e$ for each edge $e=uv$ in $F$, and add the three
edges $uv,uz_e,vz_e$. Add no edges between new vertices. The triangles of
$G_H$ are exactly

\[
T_e=\{u,v,z_e\}\qquad(e=uv\in F).
\]

Indeed, $H$ itself has no triangle, and each $z_e$ has only the two
neighbors that are the endpoints of $e$, so every triangle containing
$z_e$ is exactly $T_e$.

Write $B_H$ for the edge-by-vertex 0/1 incidence matrix of $H$. Ordering
the rows by $F$, and ordering the columns as $U$ followed by the private
witnesses $z_e$, gives

\[
A_T(G_H)=[B_H\mid I_{|F|}].
\]

### Lemma 12.1 (determinants are preserved)

\[
\Delta(A_T(G_H))=\Delta(B_H)=2^{\operatorname{ocp}(H)},
\]

where $\operatorname{ocp}(H)$ is the maximum number of pairwise
vertex-disjoint odd cycles in $H$.

Proof. Every square minor of $[B_H\mid I]$ either omits the identity
columns, giving a minor of B_H, or includes some identity columns. A
selected identity column with its row absent makes the minor zero. Otherwise
expand along all selected identity columns; the remaining determinant is a
square minor of B_H. Conversely every minor of B_H is a minor of the
larger matrix. Hence the two maximum subdeterminants agree. The graph
incidence theorem of Grossman, Kulkarni, and Schochetman identifies the
maximum absolute minor of an unsigned graph incidence matrix as
\(2^{\operatorname{ocp}(H)}\). Transposing the usual vertex-by-edge
convention does not change the absolute minors. □

### Lemma 12.2 (special cycles are exactly odd cycles of H)

The special odd-cycle vertex sets of T(G_H) are precisely the vertex sets
of odd cycles of H. Therefore

\[
\tau(A_T(G_H))=\operatorname{oct}(H).
\]

Proof. A private witness z_e occurs in only one triangle row, while each
special vertex of a special cycle occurs in two distinct cycle rows. Thus no
z_e can be special. Each row T_e has exactly two vertices in U, namely the
endpoints of e. The rows in a special cycle therefore trace a simple odd
cycle in H. Conversely, an odd cycle in H, using the row T_e for each of
its edges, is a special odd cycle because every z_e
lies outside its special vertex set. Hitting all such special sets is exactly
an odd-cycle transversal of H. □

Together, these lemmas give the general identity

\[
\Delta(A_T(G_H))=2^{\operatorname{ocp}(H)},\qquad
\tau(A_T(G_H))=\operatorname{oct}(H).
\]

This construction isolates the obstacle: determinant packing sees the
vertex-disjoint odd-cycle packing number, while C8d asks for a bound on its
transversal number.

## Explicit finite counterexample

Start with K_5, on branch vertices 0, 1, 2, 3, 4. Keep the six edges
between {0,1} and {2,3,4}. Replace each of

\[
01,\quad 23,\quad 24,\quad 34
\]

by a path of length 3. Call the resulting graph H. It has 13 vertices
and 18 edges. Its direct edges induce K_{2,3}, and each subdivided edge
has two private internal vertices, so H is triangle-free. Every base
edge is replaced by an odd-length path, so cycles preserve parity.

The graph K_5 has odd-cycle transversal number 3: every bipartite
induced subgraph has at most two vertices, and deleting any three vertices
leaves at most one edge. Subdivision preserves this transversal number.
For the lower bound, map each deleted internal subdivision vertex to one
endpoint of its base edge; any transversal of the subdivision then maps to
a transversal of K_5 no larger than itself. Deleting three branch
vertices gives the upper bound. Thus \(\operatorname{oct}(H)=3\).

Every cycle in H uses at least three of the five branch vertices, so
there cannot be two vertex-disjoint cycles. An odd cycle exists: the base
triangle 012 becomes the 5-cycle 0-5-6-1-2-0. Hence
\(\operatorname{ocp}(H)=1\).

Apply the private-witness construction to H. The resulting graph G_H
has 31 vertices, 54 edges, and exactly 18 triangles. Lemmas 12.1 and 12.2
give

\[
\boxed{\Delta(A_T(G_H))=2 < 3=\tau(A_T(G_H)).}
\]

The 5-cycle gives an explicit determinant-2 minor. The exact upper bound 2
uses Lemma 12.1 and \(\operatorname{ocp}(H)=1\), rather than a brute-force
scan of every minor of the 18-by-31 triangle matrix. The reproducible graph
construction and independent finite checks are in
[`c8d_refutation.py`](../code/iplp/c8d_refutation.py).

## No determinant-only transversal bound

The same reduction refutes the broader bound \(\tau\leq f(\Delta)\) for
every function $f$. Fiorini, Joret, Weltge, and Yuditsky note that Escher
walls give graphs $H_0$ with \(\operatorname{ocp}(H_0)=1\) and arbitrarily
large \(\operatorname{oct}(H_0)\). Replace every edge of $H_0$ by a path
of length 3. Every cycle in the subdivided graph contracts to a cycle in
the original graph, and the replacement path has odd length, so cycle
parity is unchanged. Internal path vertices are private to their edges,
so two cycles are vertex-disjoint after subdivision exactly when their
original cycles are vertex-disjoint; thus ocp is unchanged. A transversal
of the original graph remains a transversal after subdivision.
Conversely, map each deleted internal path vertex to a fixed endpoint of
its original edge, and keep deleted original vertices. Every odd cycle in
the original graph expands to an odd cycle hit by the subdivision
transversal; the mapped endpoint is on that original cycle. The image is
therefore an odd-cycle transversal no larger than the original deletion
set, so oct is unchanged. The resulting graph is triangle-free, and
Lemmas 12.1 and 12.2 give triangle-incidence matrices with $\Delta=2$
and unbounded $\tau$.

This is the same obstruction behind the failure of an ordinary
Erdős–Pósa bound for odd cycles: a bounded packing does not force a bounded
transversal. The round 4 C8b determinant-packing theorem remains correct,
but its packing parameter cannot control τ in general.

## Audit of the residual LP argument

The forward use of balancedness remains valid. The Fulkerson–Hoffman–
Oppenheim theorem says that a balanced 0/1 matrix has an integral covering
polyhedron. Therefore, if $X$ hits the special vertices of every special
odd cycle, each residual matrix in the branching scheme is balanced, and
every residual covering LP has an integral optimum. The guess-and-branch
soundness proof is also valid.

Two qualifications correct the prior notes:

1. The classical characterization is that a 0/1 matrix is balanced exactly
   when the covering polyhedron of **every submatrix** is integral. It does
   not say that integrality of the single full covering polyhedron implies
   balancedness. The reverse argument in Theorem 9.5 does not establish its
   claim: on a cycle row $T_j=\{x_j,x_{j+1},z_j\}$, the LP constraint also
   contains $x_{z_j}$, so it does not imply
   $x_{x_j}+x_{x_{j+1}}\geq1$. Setting all cycle witnesses to 1 and
   all special vertices to 0 is feasible on those rows with objective 0,
   so the claimed positive gap does not follow. The classical forward direction is all
   that the residual reduction needs.
2. The LP certifier may answer on a nonbalanced matrix when the simplex
   returns an integral optimal vertex. A nonintegral polyhedron can have
   an integral optimum for a given objective, but the solver might return
   a different fractional optimum. Its unconditional guarantee is
   soundness; balancedness is a sufficient completeness condition, not
   an exact characterization of when it answers.

The candidate implementation also has finite size and pivot guards. The
mathematical conditional algorithm has at most
\(\sum_{s\le b}\binom ns2^s=O(2^b n^b)\) LP calls for a supplied transversal
budget $b$. With a polynomial-bit-complexity LP algorithm (for example,
Tardos's algorithm for bounded matrix coefficients), this is polynomial
for fixed $b$. The shipped exact Bland-rule simplex has no such polynomial
running-time guarantee. Since the counterexample family has $\tau$ unbounded
at $\Delta=2$, determinant modularity does not supply a fixed $b$, and this
branching proof no longer establishes C8.

## Audit of the existing experiment record

The transversal statistic is computed from one representative special
cycle for each special-vertex set. This is sufficient for τ, since hitting
depends only on that set. The cycle routine does not enumerate every cycle
or every witness choice, so its counts and full-support packing values are
not a complete cycle catalogue. Any packing returned is a valid lower
bound, but the old notes should not describe those packing computations as
an exact enumeration of all cycle supports.

The original Codex branch checkout lacked ignored `data/` artifacts. The
migrated destination restores the source-main census summary and SQLite store
at `../code/data/census/n7.json` and `../code/data/records.sqlite`. The census
file stores aggregate counts rather than all 2,097,152 graph records, so the
n=7 run is not replayable from a raw per-graph archive here; it can be
regenerated by rerunning the census code. This does not affect the proof
above.

The independent evaluator, verifier, and reference solver were not changed.
The new construction is research-only and does not import those modules.

## Literature checked

- Berge; Fulkerson, Hoffman, and Oppenheim, [“On balanced matrices”](https://doi.org/10.1007/BFb0121244),
  *Mathematical Programming Study* 1 (1974), 120–132. The classical
  integrality theorem and its all-submatrices characterization.
- Grossman, Kulkarni, and Schochetman, [“On the minors of an incidence
  matrix and its Smith normal form,” *Linear Algebra and its Applications*
  218 (1995), 213–224](https://doi.org/10.1016/0024-3795(93)00173-W). Graph-incidence minors and odd-cycle packing.
- Fiorini, Joret, Weltge, and Yuditsky, [“Integer programs with bounded
  subdeterminants and two nonzeros per row”](https://arxiv.org/abs/2106.05947), FOCS 2021. Bounded subdeterminants
  reduce the two-nonzero case to bounded odd-cycle packing; the paper also
  discusses Escher walls and the failure of a packing-to-transversal bound.
- Fiorini et al., [“Combinatorial optimization with bounded subdeterminants”](https://arxiv.org/abs/2611.13065),
  arXiv:2611.13065 (2026). The paper identifies hitting all graph triangles
  as a promising three-nonzero-per-row covering case; it does not assert
  C8d.

The cited 2026 paper is also preserved in the shared
[research reference archive](../../geometric/references/combinatorial-optimization-bounded-subdeterminants-arxiv-2611.13065v1.pdf).
