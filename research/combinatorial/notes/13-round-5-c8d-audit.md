# Round 5 - auditing the C8d refutation

Round 5 opens with an external claim to check. A parallel worktree
(`research/codex-c8d`) reports that C8d is false: triangle incidence
matrices with maximum subdeterminant 2 can have arbitrarily large
special odd-cycle transversals. This document records an independent
verification of that claim, extends it, and states what survives.

The verification below was implemented from scratch in
`iplp/c8d_audit.py` without importing the claiming worktree. Every
number quoted here is produced by that module and pinned by
`tests/test_c8d_audit.py` (22 tests, 2 seconds).

## Verdict

The refutation is correct. C8d fails, and it fails for an elementary
reason that also destroys the two remaining determinant-only
conjectures C8g and C8i. The programme's route to polynomial-time
tractability through a bounded transversal is closed.

    C8d  transversal(G) <= Delta(G)                        REFUTED
    C8g  tau*_spec <= Delta                                REFUTED
    C8i  Delta >= 2^floor(tau/2)                           REFUTED
    C8h  tau_spec <= 3 tau*_spec                           survives

C8h is the only one of the three that survives, and it survives with
room to spare: the worst ratio observed is 25/16.

## The penalty construction

Let H be triangle-free and let B_H be its edge-by-vertex incidence
matrix. Form G_H by adding one private vertex z_e for each edge e = uv
of H, joined to u and v. Because every z_e has degree two and H has no
triangle, the triangles of G_H are exactly {u, v, z_e}. Ordering rows
by E(H) and columns as V(H) then Z gives

    A_T(G_H) = [ B_H | I ].

Three identities hold.

Lemma 12.3 (determinants are preserved)
    Delta([B | I]) = Delta(B) for every 0/1 matrix B.
    Proof: a square minor either omits all identity columns, so it is a
    minor of B, or selects identity column j while omitting row j, which
    forces a zero row, so the minor vanishes. Expanding along the
    selected identity columns therefore yields a square minor of B of
    the same value. The other inclusion is immediate.
    Consequently Delta(A_T(G_H)) = Delta(B_H) = 2^ocp(H) by the
    incidence-minor theorem of Grossman, Kulkarni and Schochetman.

Lemma 12.4 (special cycles are odd cycles)
    The special cycle supports of T(G_H) are exactly the vertex sets of
    odd cycles of H, so tau_spec(G_H) = oct(H).
    Proof: a private z_e lies in exactly one triangle row, whereas a
    special vertex lies in exactly two distinct cycle rows, so no z_e can
    be special. Each triangle row T_e therefore contributes exactly its
    two H-endpoints to the support, and a special cycle traces a simple
    odd cycle of H. Conversely an odd cycle of H, using T_e for each of
    its edges, is a special cycle because every z_e lies outside its
    support. Hitting all special supports is then exactly an odd cycle
    transversal of H.

Lemma 12.5 (the optimum is vertex cover)
    The covering minimum on A_T(G_H) equals the minimum vertex cover of
    H.
    Proof: by Lemma 12.4 the supports are the H-cycles; a triangle row
    {u, v, z_e} is hit by a vertex set S exactly when S meets it, and
    since z_e is private a minimum solution never selects witnesses. The
    residual problem is "hit every edge", that is, vertex cover of H,
    because every edge e = uv lies on some odd cycle exactly when it lies
    on a cycle, and a minimum cover restricted to cycle edges is
    unchanged. The identity was checked exactly on both instances below:
    8 = 8 and 10 = 10.

These three lemmas are the whole mechanism. Anything true of oct(H) is
true of tau_spec(G_H), and anything true of mvc(H) is true of the
covering optimum, while Delta stays at 2^ocp(H).

## C8d fails

Instance A (from the claiming worktree, re-derived here). Take K_5 on
vertices 0..4, keep the six edges between {0,1} and {2,3,4}, and
subdivide each of 01, 23, 24, 34 into a path of length three. The
result H has 13 vertices, 18 edges, is triangle-free, has ocp = 1
(every cycle uses at least three of the five branch vertices) and
oct = 3. Then G_H has 31 vertices, 54 edges and exactly 18 triangles,
and

    Delta(A_T(G_H)) = 2^1 = 2 < 3 = tau_spec(G_H).

Instance B (disjoint unions). Lemma 12.6: let G1 and G2 have disjoint
vertex sets. The triangle matrix of the union is block diagonal, the
special cycle supports are the supports of the blocks, so tau is the
sum, and Delta is the *product* by the block diagonal determinant rule.
Taking k disjoint copies of G_H therefore gives

    Delta = 2^k and tau_spec = 3k,

not Delta = 2. An earlier version of this document used the maximum
instead of the product and drew a stronger conclusion than the data
support; the correction is recorded in 14-round-5-reductions.md and
pinned by `check_block_multiplicativity`. With the correct values the
union refutes the linear bound tau <= Delta only for k <= 3 (6 > 4 and
9 > 8) and refutes C8i for k >= 3, since 3k > 2k + 2 exactly when
k > 2. It does not refute a general bound tau <= f(Delta), because
tau / Delta = 3k / 2^k tends to zero. The unbounded refutation is the
Escher wall argument below, which is unaffected.

The disjoint union does not require connectivity, and a connected
variant is immediate. Join consecutive copies by a path of two fresh
vertices. Each fresh vertex has degree two and no two fresh vertices
share a neighbour, so no triangle meets a fresh vertex and the
triangle matrix is the block diagonal one extended by isolated columns,
which changes no subdeterminant. Verified for k = 3: 97 vertices,
54 triangles, no triangle touching a fresh vertex, graph connected.
Connectivity is therefore not a refuge.

## C8g fails

The fractional statement is also false, and this is new. Take the
twisted wall H of order (h, L) = (3, 4): the cylinder grid with 4 rows
and 8 columns modulo the identification (i, j) ~ (h - i, j + 4). It has
16 vertices, 28 edges, is triangle-free, and has ocp = 1 with oct = 4.
Its penalty graph G_H has 44 vertices, 84 edges and 28 triangles, and
568 special cycle supports.

An explicit dual certificate refutes the bound. Assign weight 3/25 to
each of eight 5-sets and weight 1/5 to each of eight 7-sets listed in
`C8G_CERTIFICATE`. Every one of the sixteen supports is a genuine
special cycle of the instance, every vertex load is at most one, and
the total weight is

    8 * 3/25 + 8 * 1/5 = 24/25 + 8/5 = 64/25 = 2.56.

Consequently tau*_spec >= 64/25 > 2 = Delta. The certificate is a
rational feasible point, so this is a proof and not a numeric
artefact; it is re-verified exactly in the test suite by recomputing
each load in rational arithmetic.

## C8i fails

The 44 vertex twisted wall refutes it directly: Delta = 2 with
tau_spec = 4 asserts 2 >= 2^2 = 4. The 31 vertex instance also refutes
every bound of the form tau <= c log_2 Delta, since Delta = 2 and
tau = 3. The disjoint union does not add anything here beyond what the
single graphs already give; see the correction above.

## C8h survives

On the 44 vertex instance tau_spec = 4 and tau*_spec = 64/25, a ratio
of 25/16 = 1.5625, comfortably below 3. The classical greedy bound
tau <= (1 + ln L) tau* for maximum support size L gives, with L <= 15,
a ratio below 3.71, so the observed value is consistent with the
C8g-independent analysis. No violation of C8h was found anywhere. It
remains open and it is now the only surviving member of the group, but
it is useless on its own: it bounds tau by tau*_spec, and C8g is the
claim that tau*_spec is bounded by Delta, which is now false.

## Two further routes that fail

Treewidth. For the feedback vertex set and odd cycle transversal
formulations the papers bound treewidth by excluding large grid minors.
That fails here. Take a k x k grid, which is bipartite, and add the
single chord between (0,0) and (1,3). The endpoints have equal parity
and distance four, so no triangle is created and every odd cycle uses
both endpoints. Hence ocp = 1, Delta = 2, and the instance contains a
k x k grid as a subgraph, so its treewidth is at least k. Bounded Delta
therefore does not bound treewidth, and no dynamic program over a
tree decomposition can be the answer. Verified for k = 4 and k = 5:
119 and 3562 odd cycle supports, every one containing the chord.

LP exactness. The natural covering LP is not exact at Delta = 2. Of the
747 graphs with Delta = 2 on at most six vertices, 120 have LP optimum
strictly below the integral optimum; the smallest is the 5-cycle
penalty graph on 10 vertices with optimum 5/2 against an integral
optimum of 3, and K_4 itself has LP 4/3 against 2. On the twisted wall
the gap persists: the wall of order (1,4) gives 5 against 4 and the wall
of order (3,4) gives 10 against 8. Every Delta = 2 fractional vertex
observed on six vertices was half-integral, and the Delta = 3 sample
used denominators 1, 2, 3 only, so a bounded-denominator or
half-integrality route is not excluded by this data; an exactness route
is.

A tempting sharper statement is false and worth recording. One might
hope that the odd cycle packing number controls the LP gap, since
Delta = 2^ocp. It does not: on both walls ocp = 1 while the LP gap is
strictly positive, so ocp does not control the covering LP.

## What survives, and what it means for C8

The round 4 reduction is dead in the form stated. It is important to be
precise about which part dies.

What dies: the claim that bounded Delta supplies a vertex set X of
bounded size hitting all special cycles. The refutation shows the
required X does not exist at Delta = 2, so the branching certifier has
no budget to enumerate.

What survives unconditionally:
    - Theorem 9.6 (soundness of the LP certifier), unchanged.
    - Theorem 9.7 (soundness of the branching certifier), unchanged:
      it never answers incorrectly, it only fails to answer.
    - Theorem 9.2 (packing bound Delta >= 2^t), unchanged.
    - The Fulkerson-Hoffman-Oppenheim forward direction, unchanged, and
      still the exact completeness condition for any fixed transversal.

What is now known to be false:
    - C8d, C8g, C8i, and with them every determinant-only transversal
      bound.
    - Any argument that routes through bounded treewidth of the
      triangle hypergraph, by the grid-plus-chord family.
    - Exactness of the covering LP at bounded Delta.

The honest summary is that C8 remains open and the round 4 plan no
longer reaches it. Triangle vertex deletion with bounded subdeterminants
is exactly as hard as minimum vertex cover on triangle-free graphs,
because Lemma 12.5 turns every such instance into one, and nothing in
bounded Delta restricts that reduction: the penalty graph of any
triangle-free H has Delta = 2^ocp(H), so graphs with ocp = 1 and
unbounded vertex cover number are all Delta = 2.

That last sentence is the real finding of this round. The family is not
a pathological corner. It is the whole of triangle-free graph vertex
cover at ocp = 1, embedded at Delta = 2. Since vertex cover on
triangle-free graphs is NP-hard in general but polynomial on graphs
with bounded ocp, and Delta = 2^ocp, the reduction says:

    TVD at Delta = 2 contains vertex cover on every triangle-free
    graph with ocp = 1.

This is not a hardness result, because vertex cover with ocp = 1 may
well be tractable. It is a precise statement of where the difficulty
now lives.

## Corrections to the earlier record

Two corrections are owed to round 4, both independent of the refutation.

Theorem 9.5's converse argument is invalid. It claims that a special
odd cycle T_j = {x_j, x_{j+1}, z_j} yields the inequality
x_{x_j} + x_{x_{j+1}} >= 1. It does not: the row also contains x_{z_j}.
Setting all witnesses to 1 and all special vertices to 0 satisfies every
cycle row with objective 0, so the claimed gap does not follow. Only the
classical forward direction (balanced implies integral covering
polyhedron, Fulkerson-Hoffman-Oppenheim) is used anywhere in the
programme, and that direction is correct.

The census packing statistic is a lower bound, not an exact packing
enumeration. The special cycle routine keeps one representative per
special vertex set, which is enough for the transversal number because
hitting depends only on the support, but the resulting packing counts
are lower bounds on the true packing number and should not be described
as exact enumerations of all cycle supports.

Both corrections are recorded here so the earlier documents are not
read as establishing more than they do.

## Status

C8d, C8g and C8i are refuted with explicit certificates, and the
refutations are re-derived independently in `iplp/c8d_audit.py`. C8h
survives but is no longer sufficient for anything. The determinant-only
route to C8 is closed. The next target is the structure of the penalty
family itself: Delta = 2 instances are exactly vertex cover instances on
triangle-free graphs, so progress on C8 for Delta = 2 requires an
algorithm for vertex cover on triangle-free graphs with bounded odd
cycle packing, and the honest question is whether bounded ocp is enough.
