# Kober's two-sparse-most theorem and a reduction for triangle deletion

This note studies Stefan Kober's [Totally $\Delta$-modular IPs with two
non-zeros in most rows](https://arxiv.org/abs/2411.15282), version 2. It gives
a constructive extension of the private-witness result from
[`13-c8g_i-and-private-witness-tractability.md`](13-c8g_i-and-private-witness-tractability.md).
The extension handles any fixed number of triangle rows without a private
witness, for every fixed determinant bound including $D\ge3$.

## The part of Kober's theorem used here

Kober proves polynomial-time solvability, in fact strongly polynomial
solvability, for fixed $\delta,k$ of integer programs with coefficient
matrix

```text
       [ A  B ]
       [ W  D ]
```

that is totally $\delta$-modular, where $A$ has at most two nonzeros per
row and the bottom block has at most $k$ rows and the right block at most
$k$ columns. The other blocks can be arbitrary. This is the relevant
extension: a constant number of dense rows and their slack columns can be
kept while all remaining constraints are graph-edge constraints.

## Triangle rows with private witnesses

Let $G$ be a simple graph and let $\mathcal T$ be its triangle set. Define
the triangle frequency of a vertex $v$ as

```text
d_T(v) = |{T in T : v in T}|.
```

Call a triangle private if it contains a vertex of frequency one. From
each private triangle $T$, choose one such vertex $z_T$ as its witness.
These chosen witnesses are distinct. Let $U$ be the remaining vertices.
The two other vertices of $T$ form a pair in $U$. Let $H$ be the simple
graph on $U$ containing this pair as an edge whenever it occurs in one or
more private triangles. If several private triangles have the same pair
$e=uv$, aggregate their witness deletion costs into

```text
beta_e = sum_{T private with T - {z_T} = {u,v}} w(z_T).
```

Let $\mathcal C$ be the triangles with no frequency-one vertex, and put
$q=|\mathcal C|$. Every row in $\mathcal C$ is supported entirely on
$U$. Write $a_u=w(u)$ for $u\in U$.

**Theorem.** For fixed $D$ and $q$, weighted TVD is solvable in
polynomial time on instances with $\Delta(A_T(G))\le D$ and at most $q$
triangles without a private witness. The algorithm is strongly polynomial
for integer weights and has polynomial bit complexity for rational
nonnegative weights.

For a retained core set $S\subseteq U$, all core triangles are hit exactly
when $|S\cap C|\le2$ for each $C\in\mathcal C$. For a private triangle
with pair $e=uv$, if both endpoints are retained then its designated
witness must be deleted; if at least one endpoint is deleted then the
triangle is already hit. Nonnegative weights allow each unforced witness
to remain. Therefore the weighted TVD optimum is

```text
min_{S subset U, |S intersect C| <= 2 for each C in C}
       [ sum_{u notin S} a_u + sum_{e in E(H[S])} beta_e ].             (1)
```

This identity accounts for every vertex weight, including vertices that
happen to have frequency one but were not chosen as witnesses.

## Convert (1) to a two-sparse-most IP

Replace every edge $e=uv$ of $H$ by a length-three path
$u-p_e-r_e-v$, producing a graph $Q$. Give each core vertex $u$ weight
$a_u$ and give both internal vertices $p_e,r_e$ weight $\beta_e$.
For a fixed selected core set $S$, an independent set in this path gadget
can collect weight $\beta_e$ unless both $u,v$ are selected, in which
case it collects zero. Choices on different paths interact only through
their core endpoints. Add the $q$ restrictions $|S\cap C|\le2$ on the
core variables. If $\alpha$ is the maximum weight of an independent set
of $Q$ satisfying these additional restrictions, then

```text
alpha = sum_{e in E(H)} beta_e
        + max_{S subset U, |S intersect C| <= 2}
              [sum_{u in S} a_u - sum_{e in E(H[S])} beta_e].
```

Comparing with (1),

```text
OPT_TVD(G) = sum_{u in U} a_u + sum_{e in E(H)} beta_e - alpha.       (2)
```

The reduction is constructive. Given an optimal independent set with core
part $S$, delete the core vertices outside $S$ and delete every designated
witness whose pair lies entirely in $S$. Equation (1) proves that the
result is an optimal TVD set.

To solve for $\alpha$, use binary variables $x$ for vertices of $Q$ and
the edge inequalities $x_s+x_t\le1$ for each edge $st$ of $Q$. These rows
have two nonzeros. For each $C\in\mathcal C$, introduce an integer slack
$s_C$ and use

```text
       sum_{u in C} x_u + s_C = 2,       0 <= s_C <= 2.
```

Before converting the equalities, the coefficient matrix, with graph-edge
rows first, is

```text
       M' = [ B_Q   0 ]
            [ C     I_q ],
```

where $B_Q$ is the unsigned edge-vertex incidence matrix of $Q$, and each
row of $C$ has three ones. This equality-form matrix has $q$ exceptional
rows and $q$ exceptional columns; minimizing the negative stable-set
weight gives the required IP objective.

Kober's input is written with inequalities and integer variables. Encode
each displayed equality by its two opposite inequalities, and impose
$0\le x\le1$ and $0\le s\le2$ by unit-coefficient rows. The latter rows
are regular rows: after restricting to the regular $x$ columns they have
at most one nonzero, while entries in the $q$ slack columns lie in the
exceptional block $B$. The two signed copies of each core row give $2q$
exceptional rows, and there are $q$ exceptional columns, so Kober's
parameter can be set to $k=\max\{1,2q\}$. Adding unit rows cannot increase the
largest subdeterminant, by expansion along those rows. Repeating a row
with its negative also cannot increase it: a minor using both copies has
dependent rows, and otherwise row sign changes reduce it to a minor with
one copy. Thus the determinant estimate below applies to the actual
inequality matrix, including all variable bounds.

## Determinant and complexity proof

Assume the original triangle matrix satisfies $\Delta(A_T(G))\le D$.
Choose one representative private row for each edge of $H$. Restricting
those rows to columns $U$ gives $B_H$, so $\Delta(B_H)\le D$. The
unsigned-incidence determinant theorem gives

```text
Delta(B_H) = 2^ocp(H).
```

Replacing each edge by a length-three path preserves the odd-cycle packing
number, so

```text
Delta(B_Q) = 2^ocp(Q) = 2^ocp(H) = Delta(B_H) <= D.
```

Consider any square minor of $M'$ containing $s$ exceptional rows. Laplace
expansion along those rows has at most $4^s$ nonzero terms, since each row
has at most three entries from $C$ and one slack entry. Each cofactor is a
minor of $[B_Q\ 0]$, hence has absolute value at most $D$. Thus

```text
Delta(M') <= 4^q D.
```

For fixed $D$ and $q$, Kober's theorem applies with at most $2q$ exceptional
rows and $q$ exceptional columns after conversion to inequalities, and
total subdeterminant bound $4^qD$. It returns an
optimal integer solution in strongly polynomial time. The graph, rows,
weights, and slack bounds are constructible in polynomial time. Rational
nonnegative TVD weights can be multiplied by the product of their input
denominators; its bit length is at most the sum of denominator bit lengths,
so this scaling preserves polynomial bit complexity. Equation (2) then
recovers an optimal deletion set in polynomial time for every fixed
$(D,q)$.

This theorem applies at $D\ge3$ and is strictly broader than the
zero-exception private-witness case. It uses Kober's algorithm only after
an objective-preserving reduction; the original TVD matrix itself need
not have two nonzeros in most rows.

## Objective-specific cover LP and a failed gadget shortcut

Let $K$ be the hypergraph on $V(Q)$ whose hyperedges are the graph edges
of $Q$ and the core triples in $\mathcal C$. Complementing an independent
set of $Q$ gives a vertex cover of $K$, and the core-triangle restrictions
are exactly the requirement to hit those triples. If $\tau_w(K)$ is the
minimum cover weight using the weights on $Q$, then

```text
tau_w(K) = sum_{u in U} a_u + 2 sum_e beta_e - alpha,
OPT_TVD(G) = tau_w(K) - sum_e beta_e.
```

Thus a balanced incidence matrix for $K$ gives an objective-specific LP
algorithm: the weighted vertex-cover polyhedron of a balanced hypergraph
is integral. With nonnegative weights, an integral cover can be clipped
coordinatewise to $0/1$ without losing feasibility or increasing cost.
This is the same balanced-covering theorem recorded as Theorem 9.5 in
[`09-theorems-round-4.md`](09-theorems-round-4.md).
This is a useful exact reformulation, but bounded $\Delta$ does not force
this cover matrix to be balanced. In the private-witness
construction, an odd cycle of $H$ expands to an odd incidence cycle after
each pair-row is replaced by the three edge rows of its length-three path.
The C8d examples therefore remain outside this LP-integral case even
though their determinant is two.

A tempting way to remove the $q$ exceptional rows is the standard
clause-to-stable-set gadget: for each core triple, add a triangle of three
selector vertices, each adjacent to one of the three core variables. Give
each selector weight $M$, where $M$ exceeds the sum of all original
independent-set vertex weights. An optimum then maximizes the number of hit core
triples first and, since the all-zero core assignment hits every triple,
chooses one selector for every triple; among these choices it maximizes the
original stable-set objective. But the $q$ selector triangles are vertex
disjoint odd cycles in the gadget graph. The unsigned graph-incidence
matrix then has largest subdeterminant at least $2^q$, by the
odd-cycle-packing determinant theorem. So this objective-preserving
shortcut destroys the fixed determinant bound when $q$ is unbounded; it
does not extend the Kober reduction to arbitrary core rows.

## A second tractable residual class: bounded interaction treewidth

The optimization in (1) is also a binary finite-domain optimization with
unary terms on $U$, pairwise terms on edges of $H$, and one forbidden
three-variable assignment for each $C\in\mathcal C$. Let $J$ be the
interaction graph formed from $H$ by adding all three pairs from each
core triangle. If a tree decomposition of $J$ has width $t$, a standard
dynamic program stores the best value for each of the at most
$2^{t+1}$ assignments on a bag and enforces each unary, pairwise, and
triangle factor in a bag containing its variables; each core triple is a
clique of $J$, so it is contained in some bag. The running time is
$2^{O(t)}\operatorname{poly}(|V(G)|,|\mathcal T|,L)$, where $L$ is the
weight bit length. For fixed $t$, a suitable decomposition can also be
found in polynomial time by Bodlaender's fixed-width tree-decomposition
algorithm. Thus arbitrary numbers of non-private triangles are tractable
when their interaction graph has bounded treewidth.

For example, in the triangle-ring family $G=C_k^2$ (for odd $k\ge7$,
$3\nmid k$), no triangle has a private vertex and $q=k$, while the
incidence matrix has $\Delta=3$. The interaction graph is $C_k^2$, of
treewidth at most four, so this dynamic program handles the family even
though the bounded-$q$ Kober reduction does not.

## What this leaves open

The bounded-$q$ theorem does not imply a bound on $q$ from $D$. The
triangle-ring family refutes that possibility already at $D=3$. The
bounded-treewidth theorem likewise does not cover the private-witness
Escher-wall family, whose graph core can have large treewidth; Kober's
two-sparse-most algorithm handles that case because $q=0$ and the
determinant controls the signed-graph packing parameter.

The general fixed-$D$ target suggested by these two successful cases is a
constructive decomposition of the private-witness reduction into pieces
with either a bounded number of core-triangle factors or bounded
interaction width, with bounded interfaces between pieces. The examples
above show why neither a global transversal bound nor a single global
treewidth bound can supply that decomposition. Proving such a decomposition
from $\Delta(A_T(G))\le D$, or finding a counterexample, remains open.

The independent evaluator, verifier, and reference solver were not
modified. No test suite or census was run for this theorem note; the proof
uses exact reductions and the cited bounded-subdeterminant algorithm.

References: Kober, [Totally $\Delta$-modular IPs with two non-zeros in most
rows](https://arxiv.org/abs/2411.15282), especially Theorems 1.2 and
Proposition 2 (the v2 paper is preserved in the shared
[research reference archive](../../geometric/references/kober-two-nonzeros-most-rows-arxiv-2411.15282v2.pdf));
Bodlaender, [A linear-time algorithm for finding
tree-decompositions of small treewidth](https://epubs.siam.org/doi/10.1137/S0097539793251219).
