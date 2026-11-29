# Claim and migration audit

## Independent post-migration audit (2026-11-28)

This pass compared the source `main` snapshot, the linked
`research/codex-c8d` branch, their untracked/ignored material, and the
destination independently. The detailed file mapping and adaptations are in
[MIGRATION.md](MIGRATION.md); verification receipts and hashes are in
[VERIFICATION.md](VERIFICATION.md).

### Preservation and trust boundary

- The source-main research notes, implementation, tests, and persistent data
  are represented in the destination. Latest branch revisions of overlapping
  notes were imported, branch-only notes 12–17 and `c8d_refutation.py` were
  added, and source-main notes/code/tests deleted on the branch were retained.
- File-level comparison accounted for all 60 source-main tracked files: 58
  substantive mapped files (47 byte-identical, 11 intentionally adapted or
  updated), plus the source README adapted as the destination index and
  generated-file ignore rules. All 16 test modules are byte-identical; all
  60 persistent data files match by hash; all three source PDFs match the
  shared reference copies.
- The source-main untracked set is empty. The branch worktree's sole untracked
  PDF is a byte-identical copy of the main-tracked Kober paper and matches the
  copy already stored in the shared references area. An ignored `.codewhale`
  transcript contains a Round 1 independent audit; its final report is now
  preserved at [provenance/round1-independent-audit.md](provenance/round1-independent-audit.md),
  with its findings incorporated into the corrected notes and tests. Ignored
  Python caches are generated artifacts; ignored persistent data matches by
  hash.
- The history bundle includes source-main commit
  `552763bbc08e5fcfd510750a40fe8706ff2124ff`, branch tip
  `074fae03c83909547f277efef385459be8076765`, and the phase-2 base tag. Bundle
  verification succeeded.
- `evaluator.py`, `verifier.py`, and `solvers.py` match source-main byte for
  byte. The branch modifies only comments/docstrings in `candidates.py`; the
  source-main test suite, including tests deleted by the branch, remains
  intact. No code or test imports or resolves a path in the source repository.
- `/Users/xguo/Projects/intprog` is **not safe to remove** while
  `/Users/xguo/Projects/intprog-codex` remains a linked Git worktree. Its
  `.git` file points into `/Users/xguo/Projects/intprog/.git/worktrees/`, and
  `git rev-parse --git-common-dir` resolves to the source repository's common
  Git directory. Removing the source would break that worktree even though
  the history is bundled. The two source paths are safe to remove together
  after first unregistering/removing `intprog-codex`; see the final removal
  audit in [MIGRATION.md](MIGRATION.md). Neither source path was changed.

### Mathematical status audit

- **Proved with cited structural theorem:** the private-witness construction
  gives triangle matrix `[B_H | I]`, preserves the largest subdeterminant,
  and identifies special-cycle transversals with odd-cycle transversals.
  The finite K5-subdivision witness has `(Delta,tau)=(2,3)`; the unbounded
  Escher-wall family refutes every determinant-only transversal bound.
- **Refuted:** C8d, C8g, and C8i. The C8g fractional construction uses
  Reed's half-integral odd-cycle packing and LP duality. The mapped fractional
  weights on an original cycle are at least the weights on its expanded
  cycle, not necessarily equal; note 13 has been corrected accordingly.
- **C8f sharpened, still open.** The C8f conjecture is an equivalence, not an
  implication: total unimodularity implies odd-hole-freeness because odd cycles
  have determinant two. See
  [the C8f note](../investigations/c8f-special-odd-cycles-and-tu.md). Finite
  checks through n = 6 find no counterexample. The recorded n = 7 verification
  was not re-run here.
- **Conditional only:** C8h is ruled out only under the stated UGC-based
  OCT inapproximability assumption together with `P != NP`. It is not an
  unconditional refutation.
- **Proved for restricted classes, not general triangle deletion:** the
  private-witness reduction is polynomial for fixed determinant bound; Kober's
  theorem extends it to a fixed number of core triangle rows; private triples
  plus pair rows and supplied bounded-interface decompositions have the
  separately stated tractability results. Each theorem uses its structural
  hypotheses and does not derive them for every bounded-Delta instance.
- **Corrected:** the full Chvatal–Gomory rank of 0/1 polytopes is polynomial
  (with the cited quadratic upper bound), but optimizing over a closure may
  be hard. The earlier exponential-rank claim is withdrawn. Pudlak's lower
  bound concerns sequential cutting-plane proof length on a specified family;
  it is not a lower bound for unrestricted BIP algorithms.
- **Open:** C8 for general triangle-incidence matrices, structural questions
  `(S')` and `(R)`, and the unrestricted exact polynomial-time BIP target C0.
  The log-Delta equivalence sharpens C0 to the same `P = NP` question; it
  does not solve it.

The Kober reduction audit checked the block sizes, exceptional-row/column
parameters, determinant expansion bound `4^q D`, and the equality-to-two-
inequalities conversion. The finite C8d script's certificate was run; the
upper determinant claim depends on the cited unsigned-incidence theorem and
the verified odd-cycle packing value, rather than exhaustive enumeration of
all full-matrix minors.

## Earlier source-side claim audit

The section below is retained as a historical source-main audit. Its status
labels describe the earlier source snapshot and are superseded where they
conflict with the independent post-migration audit above and the later notes
12-c8d through 17-pudlak.

This audit classifies every substantive claim in the migrated
combinatorial record. It was performed before migration; the source
repository received the corresponding corrections in commit
`93f6729`. Classes: PROVED (analytic argument), COMPUTED (exact
computation, no proof), REFUTED (explicit counterexample),
CITED (rests on published literature), OPEN.

## The two corrections

### Theorem 5.16: the Erdos-Posa premise was false

The pre-audit record claimed that Reed's theorem gives the
Erdos-Posa property for odd cycles, i.e. that odd cycle packing at
most p forces an odd cycle transversal of bounded size, and derived
polynomial-time vertex cover from it.

That premise is REFUTED. Lovasz and Schrijver observed that there
are n-vertex graphs with odd cycle packing 1 and odd cycle
transversal Omega(sqrt n); these are the Escher walls, and the
source's own round 5 phase 1 audit had already recorded the family
(ocp = 1, oct arbitrarily large, from Fiorini, Joret, Weltge and
Yuditsky). The pre-audit Theorem 5.16 contradicted that earlier
record.

What Reed actually proved is the correct dichotomy: graphs with
ocp <= k and oct >= f(k, h) contain an Escher wall of height h for
some computable f. What makes the penalty family tractable is
CITED: Fiorini, Joret, Weltge and Yuditsky, arXiv:2106.05947,
Theorem 1 and its core, that weighted stable set (hence vertex
cover) on graphs with at most k vertex-disjoint odd cycles is
polynomial for every constant k, previously known only for k <= 1;
their small-oct case uses the Kawarabayashi-Reed OCT algorithm and
exactly the transversal identity below, and the Escher wall case is
handled by graph minor structure.

The transversal identity itself is PROVED and self-contained: for
any odd cycle transversal X of H, mvc(H) equals the minimum over
T subset of X with X - T independent of
|T| + |N(X-T) outside X| + bipartite mvc(H - X - N(X - T)), by
Konig. It is verified against brute force on all 33,861 graphs with
at most six vertices (zero failures), and the census shows ocp = 1
implies oct <= 3 at n <= 6 with K_5 the worst case; the census
constant does not extend, because Escher walls are large.

### The bandwidth claim: intervals were too strict

The pre-audit record claimed that no cyclic vertex order makes the
chorded ring C_k^2 + (0,3) a bounded-bandwidth instance, and
concluded Theorem 5.14 does not cover it. The exhaustive search
(no cyclic order makes every row a cyclic interval of length at
most 5, for k = 8, 9) is CORRECT as a statement about
cyclic-interval orders. But the DP never needed intervals: it is
exact whenever every row either has span at most the window width
or meets only the two boundary windows.

With the interleaved order 0, 1, k-1, 2, k-2, 3, k-3, ... every
edge of C_k^2 has span at most 4 and every chord (a, a+3) has span
at most 6, so every triangle of any chorded ring has span at most
6. The corrected window DP at span 6 therefore solves every
chorded ring directly and unconditionally: PROVED span bound,
COMPUTED exactness against brute force for k = 7..12 with one
chord and k = 12, 15, 16 with two chords (unit and random
weights, zero failures). The interval-only claim in the earlier
record is retracted as stated; it survives as a fact about
cyclic-interval orders. The guessed-deletion DP and the chord K_4
lower bound (Delta >= 3^c) remain true but are superseded for this
family.

## Classification of the main claims

- Ring determinants (Theorem 5.12a-d): PROVED (eigenvalues, null
  space, column differences, maximal minor factorization).
- Delta(C_k^2) values (5.12e): PROVED as lower bounds (special
  5-cycle determinant 2; full determinant 3); COMPUTED as upper
  bounds (exhaustive k <= 9; partial with all maximal minors and
  sampling through k = 18). The non-maximal minor bound is an open
  analytic gap, stated explicitly.
- Irreducibility of C_k^2 for k >= 7 (5.12f): PROVED.
- Peeling rules, block decomposition, edge cover, clique bound,
  span window DP, guessed-deletion DP, chord K_4 blocks: PROVED,
  with computational verification in the tests.
- Penalty family polynomial at fixed Delta (5.16): CITED (FJWH),
  with the identity PROVED and the EP premise REFUTED.
- C8d, C8g, C8i, bounded core size, bounded treewidth at Delta =
  2, LP exactness at Delta = 2, phase 2 union argument, Lemma 5.6
  line graph claim: REFUTED with certificates in the notes.
- C8h (tau_spec <= 3 tau*_spec): survives every instance tested,
  worst ratio 25/16; OPEN (no proof).
- C8, C0, condition (S'), representation question (R): OPEN.

## Verification scope

The evaluator, verifier, and reference solver are the arbiter for
every empirical statement and were never modified. The migrated
suite runs 202 tests, all passing; receipts are in
VERIFICATION.md. The bundle in provenance/ preserves the full
pre-correction history, including the retracted statements, so no
negative result is lost.

## Boolean-ideal candidate and block overlap

The registered `boolean_ideal_certifier` is an exact restricted candidate, not
an unrestricted solver. It uses candidate-side Boolean-ideal traces for exact
Farkas, bounded-treewidth, guarded modular-equality, and low-support carry
cases; it returns `unknown` outside those procedures. Its independent
mathematical and implementation review is in the
[consolidated Boolean-ideal audit](../algebraic/investigations/boolean-ideal-baseline.md).
The trace checker now rejects malformed local-lemma premise lists. The
candidate does not alter or get trusted by the evaluator, verifier, or
reference solver.

The overlap recurrence for a supplied partition into coefficient blocks is
mathematically exact by the Minkowski-sum identity. A small-window bound gives
constant branching when each lower-block coverage is below the next block's
minimum positive reachable-sum gap. The archived `overlap.py` certificate
checker can accept a noninitial local rejection leaf and its witness routine
does not enforce its budget, so that implementation remains unregistered
until repaired and retested.
