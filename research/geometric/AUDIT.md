# Geometric claim audit

This audit classifies the integrated claims and reconciles the parallel
geometric/Codex branch with the later combinatorial record. Detailed
source-branch proofs are in notes 12–17; the exact branch history is in the
provenance bundle.

## Proved in the research notes

- For a triangle-free graph H, the private-witness graph G_H has triangle
  incidence matrix [B_H | I], Delta = 2^ocp(H), and special-cycle
  transversal tau = oct(H). The objective is minimum vertex cover for
  unit costs and has an exact weighted stable-set formulation for arbitrary
  nonnegative costs.
- Length-three subdivision preserves odd-cycle parity, packing, integral
  transversal, and the fractional odd-cycle-transversal LP value. Escher
  walls therefore give Delta = 2 with unbounded integral and fractional
  special-cycle transversal, refuting C8d, C8g, and C8i. The destination's
  independent combinatorial audit also supplies explicit finite rational
  certificates for C8g and independently checks the construction.
- C8h, tau <= 3 tau*, implies a factor-three approximation for odd-cycle
  transversal under the exact reduction. Ghoshal–Louis UGC hardness makes
  that implication incompatible with UGC under the standard P != NP
  assumption. C8h remains unconditionally open.
- The Fulkerson–Hoffman–Oppenheim forward implication is valid: balanced
  0/1 matrices have integral covering polyhedra. The converse requires
  integrality for every submatrix; integrality of one full covering
  polyhedron is insufficient.
- The weighted private-witness TVD objective reduces exactly to weighted
  stable set on a length-three subdivision. Bounded Delta bounds the
  associated graph's odd-cycle packing, so the cited bounded-packing
  algorithm solves this restricted family in polynomial time for each
  fixed Delta.
- Kober's fixed-(D,q) reduction handles a fixed number q of core rows at
  fixed determinant; direct branching gives an explicit 3^q reduction to
  the private-witness solver. Neither is polynomial for unbounded q.
- Private triples with arbitrary pair rows have an exact stable-set
  reduction at fixed Delta; row-size-two covering and column-frequency-two
  covering reduce respectively to weighted vertex cover and maximum-weight
  matching. Supplied bounded interfaces and bounded interaction treewidth
  admit standard finite-state dynamic programs.
- For the triangle ring C_k^2, the number of core triangles is unbounded at
  Delta = 3, but a four-state cyclic dynamic program solves weighted TVD
  in linear arithmetic operations. The later general span-window theorem
  covers this family and chorded rings under its stated ordering
  hypothesis.
- In an integral system Ax <= b with integral slacks, the tableau
  Gomory fractional cut becomes the integer CG inequality
  floor(v^T A)x <= floor(v^T b), v in [0,1)^m. After T cuts, row bit
  length is O(B0 + T log(m+T+1)); this is conditional arithmetic growth,
  not a bound on T.
- A uniform exact deterministic BIP algorithm polynomial in input length
  and log Delta exists if and only if P = NP. This is a reduction theorem,
  not a claimed algorithm.

## Externally established results used

- Grossman–Kulkarni–Schochetman identify the maximum absolute minor of an
  unsigned graph incidence matrix as 2^ocp(H).
- Kober's theorem applies to fixed determinant and fixed exceptional-row/
  column parameters under its two-nonzero-most-rows hypothesis.
- Fiorini–Joret–Weltge–Yuditsky give a polynomial-time weighted stable-set
  algorithm when odd-cycle packing is bounded by a fixed constant.
- Balanced 0/1 matrices have integral covering polyhedra by
  Fulkerson–Hoffman–Oppenheim.
- 0/1 polytopes have polynomial CG rank, with quadratic worst-case order;
  rank is not proof length. Pudlak's coefficient-unrestricted lower bound
  applies to sequential CG proof length on the clique-coloring family.
  First-closure optimization is NP-hard for cube-contained polytopes.

## Conditional and open statements

- C8h remains unconditionally open. Its UGC implication is conditional.
- C8e remains open.
- C8f remains open, but its statement is sharpened in
  [the C8f note](../combinatorial/investigations/c8f-special-odd-cycles-and-tu.md):
  TU implies odd-hole-freeness (odd cycles have determinant two), so C8f is an
  equivalence and all content is in "no special odd cycle implies TU".
  "Special odd cycle" is exactly the odd-hole condition; witness vertices need
  not be distinct, so `K_4` satisfies the negation of the hypothesis and is not
  a counterexample. Exhaustive check through n = 6 finds no counterexample.
- General fixed-Delta TVD has no proved algorithm or hardness result here.
  Bounded determinant does not give bounded core count, transversal,
  treewidth, or natural-LP exactness.

## Refuted or corrected claims

- C8d, C8g, and C8i are false; no determinant-only bound on special-cycle
  transversal follows.
- The prior reverse balancedness argument was invalid because each triangle
  row also contains its outside witness variable; only the classical
  forward implication is used.
- Earlier claims that clique number is at most Delta+1, that
  vertex-disjoint special sets always yield determinant witnesses, or that
  one full covering polyhedron characterizes balancedness were corrected.
- For a block-diagonal matrix, maximum subdeterminant is the product of
  block maxima, not their maximum.
- The source census represents one cycle per special-vertex support; it is
  enough for transversal computations but not a full cycle-support or
  packing enumeration. Finite census counts are not universal proofs.
