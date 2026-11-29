# Final report

Session 20261129T134900Z-bounded-delta-cannot-capture-np-hardness, on branch
`research/session/20261129T134900Z-bounded-delta-cannot-capture-np-hardness`.
Claims are labeled with the vocabulary of `research/PROTOCOL.md`. No `P = NP`
claim is made.

## Question and claim

The repository's fixed-`Delta` (Shevchenko) programme asks whether binary
integer programs with every square subdeterminant bounded by a fixed `Delta`
are polynomial-time solvable. Theorem 16.1 in
`geometric/notes/16-log-delta-and-the-unrestricted-objective.md` proves that
the strong form, time `poly(L, log Delta)`, is exactly equivalent to `P = NP`.
The question this session answers is whether the weak form, one polynomial
algorithm per fixed `Delta`, also bears on the primary objective.

Claim proved: it does not, unless an NP-hard problem admits a polynomial-size
integer-programming formulation with bounded maximum absolute subdeterminant.
That possibility is now the precise open question deciding the programme's
relevance, and it is in direct tension with the conjecture it would be used to
support.

## Classification

- Theorem 16.1 (`poly(L, log Delta)` iff `P = NP`): re-read and checked; its
  proof is correct and its two directions are both established. Not reproved
  here, cited as already proved in this repository.
- Lemma 1: if `G` contains `m` vertex-disjoint triangles then the edge-vertex
  incidence matrix `M_G` has a submatrix of absolute determinant `2^m`, so
  `Delta(M_G) >= 2^m`. Proved; verified exactly for `m = 1..6`.
- Corollary 1: `Delta(M_G)` is unbounded, at least `2^{floor(n/3)}`, hence
  exponential in the encoding length. Proved.
- Discrete refinements: connectedness does not restore boundedness (proved,
  checked `m = 2,3,4`); triangles are not the only source of growth, since
  the triangle-free Petersen graph has `Delta = 4` (proved, computed).
- Total-unimodularity criterion `Delta(M_G) = 1` iff `G` bipartite:
  externally established (classical); confirmed exhaustively on 33,864 graphs
  with 3 to 6 vertices.
- Lemma 2: `BIP(Delta_0)` is NP-hard iff the Shevchenko conjecture fails at
  `Delta_0`. Proved by definition.
- Theorem 1: if the conjecture holds, then either `P = NP` or no NP-hard
  language reduces to any `BIP(Delta_0)`. Proved.
- Corollary 2: a full proof of the conjecture implies `P = NP` iff some
  NP-hard problem admits a polynomial-size bounded-`Delta` formulation.
  Proved. The right-hand side is unresolved.
- Correction of a tempting fallacy (vertex cover has `Delta = 2`, so `P = NP`
  would follow): refuted, with the mechanism identified.
- Correction of a second tempting shortcut ("every row has two ones, so every
  determinant is even"): refuted; order-one minors are the entries.
- The `Delta = 2` attribution to Artmann-Weismantel-Zenklusen: verified
  against the primary abstract.
- Whether any NP-hard problem admits a bounded-`Delta` polynomial-size
  formulation: unresolved.

## Correctness argument or counterexample

Lemma 1. Restrict `M_G` to the `3m` edges and `3m` vertices of `m` disjoint
triangles. Each chosen edge lies inside one chosen triangle, so the submatrix
is block diagonal with `m` blocks, each the triangle incidence matrix
`[[1,1,0],[1,0,1],[0,1,1]]` of determinant `-2`. A block-diagonal determinant
is the product of block determinants, giving `(-2)^m`. Hence
`Delta(M_G) >= 2^m`. Taking `m = floor(n/3)` gives the exponential lower
bound.

Theorem 1. Assume the conjecture. If some NP-hard `L` reduced in polynomial
time to `BIP(Delta_0)`, the conjectured algorithm for `Delta_0` would decide
`L` in polynomial time, so `L` is in `P` and `P = NP`. Otherwise no NP-hard
language reduces to any such family, which is the second alternative.

The two canonical hardness witnesses used in this repository both lie outside
every bounded-`Delta` class, which is the substance of Corollary 2:

- the two-row SUBSET-SUM encoding of Theorem 16.1 has `Delta = max_i a_i`,
  exponential in the bit length of the weights;
- vertex cover has `Delta(M_G) >= 2^{floor(n/3)}` by Corollary 1.

So a `poly(L, Delta)` algorithm is useless on them (Delta is exponential in
`L`), a `poly(L, log Delta)` algorithm would prove `P = NP`, and a per-Delta
polynomial algorithm says nothing about them because neither family is
fixed-`Delta`. The three tiers are separated and only the middle one is the
target.

## Worst-case bit complexity

No algorithm is proposed, so there is no algorithmic complexity claim. The
relevant complexity facts are the three tiers just described, and the
quantitative content of Lemma 1: `Delta(M_G) >= 2^{floor(n/3)}` for an
`n`-vertex graph, which is exponential in `n` and hence in the encoding
length `L`, since `M_G` has `O(n^2)` entries. A `poly(L, log Delta)` bound
would therefore be exponential in `L` on those instances, which is precisely
why the strong form cannot be reached through this family.

## Computational checks and limitations

`verify_bounded_delta_limit.py`, exact integer arithmetic, determinants by
fraction-free (Bareiss) elimination cross-checked against known values
(`K3 -> -2`, a `3x3` case `-> 8`, identity `-> 1`). Exit status 0. It checks:

- witness determinants `2^m` for `m = 1..6` on disjoint-triangle graphs;
- connected variants at `m = 2,3,4` retaining the same determinant;
- Petersen graph: 15 edges, triangle-free, `Delta = 4`;
- `Delta = 1` for `P4`, `K_{3,3}`, `C6`; `Delta = 2` for `K3`, `C5`, `K5`;
- an exhaustive sweep of 33,864 graphs on 3 to 6 vertices, of which 28,263 are
  non-bipartite and each has an odd-cycle minor of absolute determinant 2.

Limitations. The sweep is finite and supports the classical criterion rather
than proving it; Lemma 1 is proved directly and does not depend on the sweep.
The verifier computes determinants exactly, so no floating-point tolerance is
involved. Nothing here was evaluated against the trusted BIP evaluator,
because no candidate algorithm is proposed; the evaluator, verifier, and
reference solver were not modified.

A delegated literature search exhausted its budget without returning findings,
and the automated search summaries it had read supplied arXiv identifiers that
resolved to unrelated papers. Every citation below was therefore re-verified
directly through Crossref (bibliographic fields) and OpenAlex (abstract text).

## Literature and provenance

- S. Artmann, R. Weismantel, R. Zenklusen, *A strongly polynomial algorithm
  for bimodular integer linear programming*, STOC 2017, pp. 1206-1219, DOI
  `10.1145/3055399.3055473`. Verified by DOI through Crossref and OpenAlex.
  Its abstract gives a strongly polynomial algorithm for all-subdeterminants-
  at-most-2 matrices, which is the `Delta = 2` case recorded in this
  repository. The theorem is a fixed bound of 2; it says nothing about
  `Delta >= 3` and has no uniformity in `Delta`.
- S. Fiorini, J. P. Gollin, T. Huynh, S. Keil, O. Kwon, S. Oum,
  *Combinatorial optimization with bounded subdeterminants*,
  arXiv:2611.13065 (2026). Verified by DOI through OpenAlex. Its abstract
  frames the known results as holding "for every fixed `Delta`" and "on
  instances for which the coefficient matrix of the natural formulation is
  totally `Delta`-modular", and lists maximum clique, maximum stable set, and
  minimum vertex cover as already covered in that restricted sense. This is
  exactly the conditional structure Theorem 1 analyzes.
- S. Fiorini, G. Joret, S. Weltge, Y. Yuditsky, *Integer programs with bounded
  subdeterminants and two nonzeros per row*, J. ACM (2025), DOI
  `10.1145/3695985`. Verified by DOI through OpenAlex. Strongly polynomial for
  constant subdeterminants plus at most two nonzeros per row. Vertex cover has
  two nonzeros per row but unbounded `Delta`, so it is not covered.
- Total unimodularity of bipartite-graph incidence matrices: classical; no
  primary source was fetched in this session, so it is labeled externally
  established rather than verified here.
- Theorem 16.1: proved earlier in this repository, cited.

## Remaining questions

- Does any NP-hard problem admit a polynomial-size integer-programming
  formulation with bounded maximum absolute subdeterminant? A "yes" would
  refute the Shevchenko conjecture and prove `P = NP`. A "no" would show the
  fixed-`Delta` programme is a genuine tractability boundary that excludes
  NP-hardness, which is a structural separation and still not `P = NP`.
- Is `Delta <= 2` the largest fixed bound with a known polynomial algorithm?
  The repository records `Delta >= 3` as open; this session verified the
  `Delta = 2` result but did not attempt to survey the `Delta >= 3` frontier
  beyond the two papers above.
- The complementary question, which is where the research effort belongs: what
  exact deterministic polynomial-time algorithms exist for unrestricted BIP
  that read the raw instance, given that every bounded-`Delta` route provably
  excludes the hard families?

## Integrate before trusting

This is a session branch and does not merge automatically. To integrate, a
reviewer should re-run `verify_bounded_delta_limit.py`, check Lemmas 1 and 2
and Theorem 1 against `research/PROTOCOL.md`, and then record the result in
`research/KNOWN-BARRIERS.md` under the determinant section, together with the
one-line form: bounding `Delta` excludes the repository's two hardness
families, so the fixed-`Delta` programme cannot prove `P = NP` unless an
NP-hard bounded-`Delta` formulation exists.
