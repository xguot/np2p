# Bounded subdeterminants cannot capture NP-hardness

Session 20261129T134900Z-bounded-delta-cannot-capture-np-hardness. Every claim
is labeled at first use with the vocabulary of `research/PROTOCOL.md`.

## Summary

The repository's fixed-`Delta` programme asks whether binary integer programs
with bounded maximum absolute subdeterminant are polynomial-time solvable.
This note proves two things about that programme's relationship to the primary
objective.

First (proved, verified), the standard vertex-cover integer program has
UNBOUNDED maximum absolute subdeterminant: it is at least `2^m` when the graph
contains `m` vertex-disjoint triangles, so it is exponential in the number of
vertices. Vertex cover is therefore not a bounded-`Delta` family at all.

Second (proved), this means a full proof of the Shevchenko conjecture would
NOT prove `P = NP`. Proving that every fixed `Delta` admits a polynomial
algorithm is compatible with vertex cover being NP-hard, because the running
time may depend arbitrarily on `Delta`, and vertex cover's `Delta` is not
bounded. The programme bears on `P` versus `NP` only if some NP-hard problem
admits a polynomial-size formulation with bounded subdeterminant, and
producing such a formulation would itself refute the conjecture being proved.

No `P = NP` claim is made, and none is implied.

## The question

Two facts were recorded earlier in this repository and are used here without
reproof.

- **Externally established / proved (Theorem 16.1 of
  `geometric/notes/16-log-delta-and-the-unrestricted-objective.md`).** A
  uniform exact deterministic BIP algorithm running in time polynomial in the
  encoding length `L` and `log Delta` exists if and only if `P = NP`.
- **Recorded frontier (round-4 plan,
  `combinatorial/notes/08-round-4-plan.md`).** The Shevchenko conjecture
  asserts that integer programs with every square subdeterminant bounded by
  `Delta` in absolute value are solvable in polynomial time for every fixed
  `Delta`. It is recorded as known for `Delta = 1` (total unimodularity) and
  `Delta = 2` (Artmann, Weismantel, Zenklusen 2017), and open for
  `Delta >= 3`.

The `Delta = 2` attribution was checked against the primary source in this
session. The published abstract states, verbatim:

> We present a strongly polynomial algorithm to solve integer programs of the
> form max{cT x: Ax <= b, x in Z^n}, for A in Z^{m x n} with rank(A) = n,
> b in Z^m, c in Z^n, and where all determinants of (n x n)-sub-matrices of A
> are bounded by 2 in absolute value. In particular, this implies that integer
> programs max{cT x : Q x <= b, x in Z^n_{>=0}}, where Q in Z^{m x n} has the
> property that all subdeterminants are bounded by 2 in absolute value, can be
> solved in strongly polynomial time.

Reference: S. Artmann, R. Weismantel, R. Zenklusen, *A strongly polynomial
algorithm for bimodular integer linear programming*, STOC 2017, pp. 1206-1219,
DOI `10.1145/3055399.3055473`. Bibliographic data verified through the
Crossref API; abstract text verified through the OpenAlex record for that DOI.

Note the shape of the theorem: a fixed numerical bound of 2, and strong
polynomiality in the input size only. There is no uniformity in `Delta` and no
`Delta >= 3` consequence. That is exactly the weak form the Shevchenko
conjecture generalizes, and it is why the next section's distinction matters.

Theorem 16.1 says the strong form, `poly(L, log Delta)`, is exactly the
target. The Shevchenko conjecture is the weak form: one algorithm per fixed
`Delta`, with no uniformity in `Delta` and no bound on how the running time
grows with it. The question of this note is whether the weak form still bears
on the primary objective.

## Result 1: the vertex-cover formulation has unbounded subdeterminant

Let `G = (V, E)` be a graph and let `M_G` be its `0/1` edge-vertex incidence
matrix: one row per edge, one column per vertex, entry `1` exactly when the
vertex is an endpoint of the edge. Each row has exactly two ones. The standard
integer program for minimum vertex cover is

    min  1^T x   subject to   M_G x >= 1,   x in {0,1}^V.

**Lemma 1 (proved).** If `G` contains `m` pairwise vertex-disjoint triangles,
then `M_G` has a square submatrix with determinant of absolute value `2^m`.
Hence `Delta(M_G) >= 2^m`.

Proof. Restrict to the `3m` vertices lying in those triangles and the `3m`
edges of those triangles. Every selected edge is wholly inside one selected
triangle, so the resulting `3m x 3m` submatrix is block diagonal with `m`
blocks, each the incidence matrix of a single triangle. The incidence matrix of
a triangle is, up to row order,

    1 1 0
    0 1 1
    1 0 1

with determinant `2` for the edge order `(0,1), (1,2), (0,2)`; any row order
gives `+-2`. The determinant of a block-diagonal matrix is the
product of the block determinants, so the submatrix has determinant
`(+-2)^m`, of absolute value `2^m`. `Delta(M_G)` is the maximum over all square
submatrices, so it is at least `2^m`. Square.

**Corollary 1 (proved).** `Delta(M_G)` is unbounded over graphs. Taking
`m = floor(n/3)` disjoint triangles gives `Delta >= 2^{floor(n/3)}`, which is
exponential in the number of vertices and therefore exponential in the encoding
length.

The bound is attained, not merely a lower bound on a loose quantity: for the
witness submatrix the determinant is exactly `2^m`, and the verifier records
`2, 4, 8, 16, 32, 64` for `m = 1..6` with exact integer arithmetic.

Two refinements, both checked.

- Connectedness does not help. Chain the triangles with one extra edge each;
  the same submatrix can still be selected, so the determinant is unchanged.
  Verified for `m = 2, 3, 4`.
- Triangles are not the only source of growth. The Petersen graph is
  triangle-free, and `Delta(M_Petersen) = 4`. So `Delta` is not simply a
  function of the triangle packing number, and enumerating triangles does not
  bound it.

**Remark (externally established, classical).** `Delta(M_G) = 1` exactly when
`G` is bipartite; equivalently the unoriented incidence matrix is totally
unimodular iff the graph is bipartite. This is the standard
total-unimodularity criterion for incidence matrices. For non-bipartite `G` an
odd cycle gives a minor of `+-2`. The verifier confirms the criterion
exhaustively over all 33,864 graphs on 3 to 6 vertices: each of the 28,263
non-bipartite cases has an odd-cycle minor of absolute determinant 2. The
sweep is a check, not the proof; the classical theorem is the proof.

## Correction of a tempting fallacy

It is easy to argue as follows, and it is wrong:

> Vertex cover is NP-hard, and its constraint matrix has maximum
> subdeterminant 2 because an odd cycle gives a minor of `+-2`. Since
> `Delta <= 2` integer programs are polynomial-time solvable, vertex cover is
> in `P`, hence `P = NP`.

Both premises about the graph are false in general. `Delta(M_G)` is 2 for a
triangle, for `C5`, and for `K5`, but it is 4 for the Petersen graph and
`2^m` for `m` disjoint triangles, by Lemma 1. The error is a confusion between
two different matrices:

- the **oriented node-arc incidence matrix**, with one `+1` and one `-1` per
  column, which is totally unimodular and has `Delta = 1`; and
- the **unoriented `0/1` edge-vertex incidence matrix** used by vertex cover,
  which is totally unimodular only for bipartite graphs and otherwise has
  unbounded `Delta`.

A second tempting shortcut is also false and is recorded here because it was
entertained while writing this note: "each row has exactly two ones, so every
determinant is even". Determinants of order one are the matrix entries, which
are odd, and `[[1,1],[1,0]]` has determinant `-1`. Parity is not used anywhere
in the argument.

This correction matters in both directions. It rescues the `Delta = 2`
tractability result from a spurious refutation, and it removes the only
apparent route by which the fixed-`Delta` programme could have implied
`P = NP` through vertex cover.

## Result 2: the fixed-Delta programme cannot prove P = NP

Write `BIP(Delta_0)` for the family of binary integer programs whose
constraint matrix satisfies `Delta(A) <= Delta_0`.

**Lemma 2 (proved).** `BIP(Delta_0)` is NP-hard for some fixed `Delta_0` if and
only if the Shevchenko conjecture fails at `Delta_0`.

Proof. If `BIP(Delta_0)` is NP-hard then no polynomial algorithm solves it
unless `P = NP`, so the conjecture's conclusion fails at `Delta_0`. Conversely
if the conjecture fails at `Delta_0`, some instance of `BIP(Delta_0)` has no
polynomial-time decision procedure unless `P = NP`, which is NP-hardness of
the family. Square.

**Theorem 1 (proved).** Suppose the Shevchenko conjecture holds: for every
fixed `Delta_0` there is a deterministic algorithm deciding every instance of
`BIP(Delta_0)` in time polynomial in the encoding length, where the polynomial
and its constants may depend on `Delta_0`. Then

    P = NP   or   no NP-hard language reduces in polynomial time to
                  BIP(Delta_0) for any fixed Delta_0.

Proof. Suppose some NP-hard language `L` has a polynomial-time reduction to
`BIP(Delta_0)` for a fixed `Delta_0`. Then the assumed algorithm for
`BIP(Delta_0)` decides `L` in polynomial time, so `L` is in `P`, and since `L`
is NP-hard, `P = NP`. Otherwise no NP-hard language reduces to any such
family, which is the second alternative. Square.

**Corollary 2 (proved).** Theorem 16.1 and Theorem 1 together give:

    a full proof of the Shevchenko conjecture implies P = NP
      if and only if some NP-hard problem admits a polynomial-size
      integer-programming formulation with bounded maximum subdeterminant.

Since no such formulation is known, and the formulations the repository itself
uses are unbounded, the programme's bearing on the primary objective is
currently unestablished. Concretely, the two hardness witnesses recorded in
Theorem 16.1 both lie outside every bounded-`Delta` class:

- **Two-row SUBSET-SUM.** `Delta(A) = max_i a_i`, exponential in the bit
  length of the weights. This is the repository's own reduction, and it is the
  reason Theorem 16.1 holds.
- **Vertex cover.** `Delta(M_G) >= 2^{floor(n/3)}` by Corollary 1.

So both canonical NP-hard formulations available here have exponential
`Delta`. Consequently:

- A `poly(L, Delta)` algorithm is useless on them, because `Delta` is
  exponential in `L`.
- A `poly(L, log Delta)` algorithm would prove `P = NP`, by Theorem 16.1.
- A separate polynomial algorithm for each fixed `Delta` says nothing about
  them, because neither is a fixed-`Delta` family.

The three tiers are separated, and only the middle one is the target.

## What would make the programme relevant

The actionable form of Corollary 2 is a search target, and it is sharply
defined: exhibit `Delta_0` and a polynomial-time reduction from a known
NP-hard problem to instances of `BIP(Delta_0)` with polynomial encoding
length. By Lemma 2 this would simultaneously refute the Shevchenko conjecture
at `Delta_0`. The two aims are in direct tension, and this is the precise sense
in which the programme cannot have it both ways:

- If the conjecture survives at every `Delta_0`, then bounded subdeterminant
  is a tractability boundary that provably excludes NP-hardness, which is a
  structural separation result and not `P = NP`.
- If the conjecture fails at some `Delta_0`, then the failure is witnessed by
  exactly such a reduction.

Either outcome is worth knowing. Neither is `P = NP`.

## Compatibility with the recorded C8d refutation

The repository records that `Delta = 2` families exist with unbounded special
odd-cycle transversal (the C8d counterexample), and infers that determinant
packing cannot yield a determinant-only transversal budget. That inference
stands and is unaffected here. It refutes one route to a polynomial algorithm,
namely transversal packing, and it does not refute the existence of some other
polynomial algorithm for `Delta = 2`. The two results are consistent: at
`Delta = 2` the transversal route fails while the Artmann-Weismantel-Zenklusen
route succeeds. Recording the distinction prevents a later session from
reading C8d as evidence that `Delta = 2` is hard, which it is not.

## What this note does not say

- It does not say the Shevchenko conjecture is false. It is open.
- It does not say the fixed-`Delta` results are wrong or uninteresting. They
  are correct statements about a genuinely restricted class, and Theorem 1
  shows that if the conjecture holds they amount to a clean separation.
- It does not bound `Delta` for general NP-hard problems. It exhibits two
  unbounded families, which is what Theorem 1 needs.
- It says nothing about `P` versus `NP` beyond the conditional in Corollary 2.

## Relation to recent literature

Two recent papers confirm the framing and place this note precisely.

- Fiorini, Gollin, Huynh, Keil, Kwon and Oum, *Combinatorial optimization
  with bounded subdeterminants*, arXiv:2611.13065 (2026). Their abstract
  describes the programme as extending tractability "for every fixed `Delta`"
  and "on instances for which the coefficient matrix of the natural
  formulation is totally `Delta`-modular", listing maximum clique, maximum
  stable set, and minimum vertex cover among the problems already covered.
  The conditional structure is exactly what Theorem 1 analyzes: the guarantee
  is over a restricted instance class, not over all instances of the problem.
- Fiorini, Joret, Weltge and Yuditsky, *Integer programs with bounded
  subdeterminants and two nonzeros per row*, J. ACM (2025), DOI
  `10.1145/3695985`. They give a strongly polynomial algorithm for matrices
  with constant subdeterminants and at most two nonzeros per row.

Vertex cover has exactly two nonzeros per row, so at first sight the 2025
result seems to settle it. It does not, and Lemma 1 is the reason: its
hypothesis is a CONSTANT subdeterminant bound, while `Delta(M_G)` is at least
`2^{floor(n/3)}` for the graphs that matter. The two-nonzeros-per-row
condition and a bounded `Delta` are jointly restrictive, and the hard
vertex-cover instances satisfy only the first.

Neither paper contradicts this note, and neither states the point this note
makes: for the natural vertex-cover formulation `Delta` is unbounded, so no
extension of the fixed-`Delta` programme, however far it reaches in `Delta`,
can cover NP-hard vertex cover in general.

## Verified computation

`verify_bounded_delta_limit.py`, exact integer arithmetic throughout, with
determinants by fraction-free (Bareiss) elimination cross-checked against known
values:

    python3 -B verify_bounded_delta_limit.py     # exit 0

Checks: witness determinants `2^m` for `m = 1..6`; connected variants at
`m = 2,3,4`; Petersen `Delta = 4` and triangle-free; `Delta = 1` for `P4`,
`K_{3,3}`, `C6`; `Delta = 2` for `K3`, `C5`, `K5`; and an exhaustive sweep of
33,864 graphs on 3 to 6 vertices confirming that every non-bipartite graph has
an odd-cycle minor of absolute determinant 2.

The finite sweep supports the classical total-unimodularity criterion; it does
not prove it, and Lemma 1 is proved directly rather than inferred from the
sweep.

## Status

- Lemma 1 (`Delta(M_G) >= 2^m`): proved, verified exactly for `m <= 6`.
- Corollary 1 (unboundedness): proved.
- Lemma 2 (NP-hardness iff the conjecture fails): proved by definition.
- Theorem 1 and Corollary 2: proved.
- The fallacy correction and the C8d compatibility note: proved.
- The `Delta = 2` attribution: verified against the primary abstract.
- Whether some NP-hard problem admits a bounded-`Delta` polynomial-size
  formulation: unresolved, and now recorded as the precise question that
  decides the programme's relevance.

## Record of a failed literature check

A delegated literature search for this note exhausted its budget without
returning findings, and the automated search summaries it had read supplied
arXiv identifiers that resolved to unrelated papers (one to an association-rule
paper, one to a LiDAR tracking paper). Those identifiers were wrong. Every
citation in this note was therefore re-verified directly: Crossref for
bibliographic fields and OpenAlex for abstract text. The failed search is
recorded here because an unverified citation is worse than no citation, and
because the same failure mode produced a correction earlier in this repository
(`CORRECTIONS.md`, the Coppersmith citation).
