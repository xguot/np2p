# Round 4 plan

Round 4 attacks the fixed-Delta tractability conjecture for integer
programs with bounded subdeterminants. The two supplied papers
([Naegele, Nöbel, Santiago, and Zenklusen 2023, arXiv:2302.07029](../../geometric/references/advances-strictly-delta-modular-ips-arxiv-2302.07029.pdf);
[Fiorini et al. 2026, arXiv:2611.13065](../../geometric/references/combinatorial-optimization-bounded-subdeterminants-arxiv-2611.13065v1.pdf))
define the frontier:

Shevchenko conjecture (the round target)
    Integer programs with a totally Delta-modular constraint matrix
    (every square subdeterminant bounded by Delta in absolute value)
    can be solved in polynomial time for every fixed Delta. Known for
    Delta = 1 (TU) and Delta = 2 (Artmann, Weismantel, Zenklusen
    2017); open for every Delta >= 3.

    Scope warning, added after this plan was written. A proof of this
    conjecture would NOT prove P = NP: the standard vertex-cover
    formulation has unbounded Delta (at least 2^{floor(n/3)}), so
    polynomial solvability at each fixed Delta is compatible with
    vertex cover being NP-hard. The programme reaches P = NP only if
    some NP-hard problem admits a polynomial-size bounded-Delta
    formulation, and that would refute the conjecture. See
    [geometric note 18](../../geometric/notes/18-bounded-delta-cannot-capture-np-hardness.md).
    The Delta = 2 attribution is correct; the theorem is a fixed bound
    of 2 with no uniformity in Delta.

Strictly Delta-modular variants (paper 1)
    Feasibility of strictly Delta-modular IPs is randomized strongly
    polynomial for Delta <= 4; the general conjecture (Conjectures 1
    and 2 of the paper) remains open, as does the optimization
    version and the depth d >= 4 case of the R-GCTUF hierarchy.

Problem-oriented structure theory (paper 2)
    For natural formulations of specific NP-hard problems, total
    Delta-modularity forces strong combinatorial structure (bounded
    treewidth, bounded mim-width, small vertex counts, bounded
    obstruction packings), and the problems become polynomial time
    solvable. The paper explicitly flags the extension to rows with
    three nonzeros as open and names hitting all triangles of a graph
    as a promising first case.

## Round 4 target problem

Triangle vertex deletion (TVD), the 3-uniform vertex cover problem.
Given a graph G = (V, E) and nonnegative weights w: V -> Q, find a
minimum-weight vertex set S such that G - S is triangle-free. The
natural integer programming formulation is

    min  w^T x  subject to  A_T(G) x >= 1,  x in {0,1}^V

where A_T(G) is the 0/1 incidence matrix between the triangles of G
and its vertices. TVD is NP-hard in general (it contains vertex
cover); the coefficient matrix has exactly three nonzeros per row, so
this is precisely the three-nonzeros-per-row case the papers leave
open.

## Conjecture register (round 4)

C8 (the round target)
    Triangle vertex deletion is polynomial-time solvable for every
    fixed Delta on graphs whose triangle incidence matrix A_T(G) is
    totally Delta-modular.

C8a (clique bound, corrected)
    The four triangles of a K_4 yield the submatrix J_4 - I_4 with
    determinant +-3, so a totally Delta-modular triangle matrix with
    Delta <= 2 forces omega(G) <= 3. For larger cliques the face
    argument does not apply (faces are no longer triangles); the
    census shows maxdet grows with the clique size (K_5: 3, K_6: 9,
    K_7: 24) and vertex-disjoint K_4s contribute 3^t.

C8b (obstruction packing bound, corrected)
    A special odd cycle of the triangle hypergraph T(G) (distinct
    triangles T_1..T_k, distinct vertices x_1..x_k with
    T_j cap {x_1..x_k} = {x_j, x_{j+1}}, k odd) yields an odd-cycle
    submatrix with determinant 2. Special odd cycles whose full
    triangle vertex sets are pairwise disjoint combine
    block-diagonally, so that packing number is at most log_2 Delta
    whenever A_T(G) is totally Delta-modular. Note that witness
    vertices may repeat across a single cycle (K_5 has ten special
    cycles on its ten vertex triples), and cycles sharing witnesses
    do not multiply determinants (C_6^2 has maxdet 2 although two
    of its special cycles have disjoint special vertex sets).

C8c (classical implication, restated for the round)
    Balanced triangle hypergraphs (no special odd cycle, Berge) have
    integral covering polyhedra (Fulkerson, Hoffman, Oppenheim 1974),
    so the LP relaxation proves the TVD optimum there. The classical
    characterization requires integrality for every submatrix; the
    round's attempted converse for the full covering polyhedron is
    audited in 12-c8d-refutation.md.

C8d (transversal conjecture, refuted after round 4)
    The proposed bound f(Delta) = Delta is false. In fact, no
    determinant-only bound f(Delta) exists for special odd-cycle
    transversals of triangle incidence matrices. The conditional
    branching statement remains valid when a transversal X is given;
    the counterexample and LP proof audit are in
    12-c8d-refutation.md.

C8e (determinant structure)
    The maximum subdeterminant of A_T(G) is governed by packings of
    the det-2 obstructions (special odd cycles) together with
    clique-face blocks J_k - I_k and a catalogue of irreducible
    configurations to be completed from the census data.

## Algorithm plan

triangle_lp_certifier
    Solve the covering LP exactly; if the returned vertex is integral
    the point is optimal (soundness is unconditional). This solves
    every balanced instance by the FHO integrality theorem.

triangle_transversal_solver
    For each vertex set X up to a budget, branch on Y = S cap X and
    solve the residual covering LP exactly for every guess Y. If the
    minimizing guess has an integral LP optimum, the combined
    solution is optimal; otherwise decline with unknown. Sound by
    construction; complete whenever a special-cycle transversal is
    within the budget. The determinant-only completeness claim is
    refuted by round 5.

## Status update (round 5)

The C8d structural bound and the broader existence of any function
f(Delta) are refuted by the construction in 12-c8d-refutation.md.
The round 4 census remains finite-range evidence only; the raw census
JSON and SQLite store are ignored runtime artifacts and are absent from
this checkout.

## Verification plan

The historical round 4 census of all graphs on at most 6 vertices, and of all graphs on 7
vertices through the bitmask pipeline, computing for every graph the
maximum subdeterminant, the special odd cycles, their packing and
transversal numbers, and the clique number. The census tests C8a,
C8b, and searches for counterexamples to C8d and C8e. The
independent evaluator runs both candidates on the new triangles
family against the exact brute force reference. No evaluator,
verifier, or reference code is modified.

## Literature boundary

Classical material used without re-derivation: Berge's balanced
hypergraphs and the Fulkerson-Hoffman-Oppenheim integrality theorem,
the determinant of odd-cycle matrices, Hadamard-type facts about 0/1
determinants. Novel material claimed in this round: the C8 register,
the census, the determinant formula for the triangle rings C_k^2,
and the branching LP certifier for TVD. The audit document records
which is which and checks the claims against the two papers.
