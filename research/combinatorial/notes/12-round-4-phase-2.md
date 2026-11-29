# Round 4 phase 2 - the C8d attack

Phase 2 continues round 4 with one goal: replace conjecture C8d by a
proof, or failing that, by a provable substitute. Theorem 9.8 shows
that any bound tau(G) <= f(Delta) with any computable f settles
conjecture C8 (polynomial-time TVD for every fixed Delta), because
the branching certifier enumerates candidate transversals of size up
to the budget and certifies each residual by an integral covering
LP. Phase 2 therefore hunts for any f, not only f = identity.

## Proven in phase 2

Theorem 9.9 (obstruction composition)
    Let M be a 0/1 matrix containing two disjoint row sets R1, R2
    and disjoint column sets C1, C2 such that the submatrices B1 =
    M[R1, C1] and B2 = M[R2, C2] have determinants d1 and d2, and
    every row of R2 is zero on the columns C1. Then the submatrix
    M[R1 union R2, C1 union C2] has block form

        [ B1  C ]
        [ 0  B2 ]

    with an arbitrary upper block C, so its determinant is d1 d2.
    The lemma extends to any number of blocks ordered so that later
    blocks have zero entries in earlier columns. Verified in the
    test suite on random instances.

    Graph-level consequence: obstruction witnesses (special cycles
    with determinant 2, K_4 blocks with determinant 3, ring blocks
    with determinant 3, clique witnesses) compose multiplicatively
    whenever they can be ordered along the graph so that the later
    witness's triangles avoid the earlier witness's columns. This
    is exactly the mechanism behind the chain computations below.

## Chain experiments (decisive for C8d)

The sharpest adversarial family for C8d is chains of C_6^2 blocks,
the tightest known configuration (Delta = 2, tau = 2, with two
special cycles whose shared witnesses collapse the joint matrix to
rank 5). For t blocks of C_6^2 sharing two vertices with the next
block:

    t = 2: n = 10, tau = 3, Delta = 4 (exact). The overlap of the
    two blocks creates a 6 x 6 determinant-4 submatrix spanning
    both blocks; the two individual det-2 witnesses alone cannot
    compose block-diagonally because witness vertices interlock.
    t = 3: n = 14, tau = 4, Delta >= 4 (two disjoint blocks compose
    to 2 x 2), so tau <= Delta with equality if Delta = 4.
    t = 4: n = 18, tau = 6, Delta >= 16: two translated copies of
    the t = 2 det-4 witness have disjoint rows and columns, and the
    later copy's rows are zero on the earlier copy's columns, so
    Theorem 9.9 composes them to a 12 x 12 submatrix of determinant
    16. The transversal is 6 and the determinant lower bound grows
    exponentially in t (4^k witnesses for 2k blocks).

The chain family, the most plausible counterexample to C8d,
satisfies it with an exponential margin. The corresponding
universal statement is recorded as C8i below.

## Tight-core classification (census, n <= 6)

All 52 graphs with tau = Delta (tight graphs) on at most 6 vertices
fall into two cores:

    (Delta = 2, tau = 2): the octahedron K_{2,2,2} or C_6^2, plus
    pendant decorations that add no new special cycles. Each core
    has exactly 8 special cycles, all of length 3.
    (Delta = 3, tau = 3): a K_5 core (all ten triples are special
    cycles) plus pendant decorations; 37 graphs.

For n = 7 the census adds the single tau = 5 graph K_7 (Delta 24).
No tight configuration beyond these cores appears through n = 7,
and the t = 3 chain at n = 14 is the first candidate for a (4, 4)
tight graph, pending its exact determinant.

## Refuted conjectures (preserved with witnesses)

Each of the following was tested and refuted with an explicit
counterexample during phase 2.

R1 (fractional triangle cover <= Delta)
    tau*_triangle <= Delta is false: two vertex-disjoint triangles
    have fractional cover 2 and Delta = 1. The n <= 5 census and
    the first 3000 n = 6 graphs miss the counterexample because the
    edge mask of the disjoint-triangle graph lies beyond the
    sample. A connected variant is equally false: 1305 connected
    graphs on at most 6 vertices have tau*_triangle > Delta (for
    example four triangles arranged as two edge-sharing pairs with
    a shared vertex, tau* = 2 and Delta = 1). All violating graphs
    are totally unimodular with tau_special = 0, so C8d itself is
    untouched by these refutations.

R2 (matrix form of R1)
    For a nonsingular 0/1 matrix D with at most 3 ones per column,
    1^T D^{-1} 1 <= max subdeterminant is false: the permutation
    matrix [[0,1],[1,0]] has 1^T D^{-1} 1 = 2 and maximum
    subdeterminant 1.

R3 (long special cycles force Delta >= 3)
    False: among 300,000 graphs on 7 vertices, 8,948 have a special
    5-cycle and 1,034 of those have Delta = 2, for example the
    graph with edges (0,1),(0,2),(0,3),(0,4),(0,5),(1,4),(1,5),
    (2,3),(2,5),(3,4), whose special cycles include a 5-cycle
    through the hub while tau = 1 and Delta = 2.

R4 (packing controls the transversal)
    tau >= k does not force a triangle-disjoint special-cycle
    packing of size floor(k/2): K_6 has tau = 4 and packing 1
    while Delta = 9. The determinant witness in K_6 is a 6 x 6
    matrix built from three pairs of triangles on disjoint vertex
    pairs, not from packed cycles. High transversals are therefore
    certified by mixed structures, not only by packed obstructions.

## Surviving conjectures (verified, open)

C8g (fractional special-cycle cover <= Delta)
    For every graph, the fractional covering number of the special
    cycles satisfies tau*_spec <= Delta. Verified exhaustively on
    all 5,956 graphs with special cycles on at most 6 vertices and
    on 51,693 sampled graphs on 7 vertices, with zero violations.

C8h (integrality gap <= 3)
    For every graph, tau <= 3 tau*_spec. Verified exhaustively on
    the same sets (zero violations). For graphs whose special
    cycles all have length at most 7 the bound is classical:
    the Lovasz greedy gives tau <= (1 + ln 7) tau*_spec < 3 tau*_spec.
    The open case is graphs with special cycles of length >= 9,
    which cannot even occur below n = 9.

C8i (exponential determinant growth)
    Delta >= 2^floor(tau/2), equivalently tau <= 2 log_2 Delta + 2.
    Verified on the full n <= 7 census (tau = 4 implies Delta >= 4
    on all 420 graphs, tau = 5 only for K_7 with Delta 24) and on
    the chain family, where the bound is attained in order of
    magnitude (tau = 2 ceil(t/2), Delta >= 4^floor(t/2)). Combined
    with Theorem 9.8, C8i proves C8 with budget 2 log_2 Delta + 2.

Any one of C8g together with C8h, or C8i alone, settles C8:
    tau <= 3 tau*_spec <= 3 Delta, respectively
    tau <= 2 log_2 Delta + 2.

## Status

Phase 2 converts the C8d question into three sharper conjectures,
each with exhaustive small-graph evidence and each sufficient for
the algorithmic conclusion. The composition theorem 9.9 provides
the mechanism by which ordered obstructions multiply determinants,
which is the tool the chain data suggest a proof of C8i should
use: an induction that orders obstruction witnesses along the
graph and composes their determinants. The refutations R1-R4
delimit the naive routes and are preserved here so no negative
result is lost. The workspace directory was renamed externally
from penp to intprog during the phase; all work and git history
are intact and the commits carry over unchanged.
