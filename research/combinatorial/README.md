# Combinatorial research

This branch of `np2p` holds the combinatorial attack on unrestricted
binary integer programming: graph transformations, dynamic
programming, structural decomposition, and objective-preserving
reductions, together with the exact evaluation framework used to
falsify or verify every claim. It contains a completed five-round
research record (rounds 1-5), its proofs, refutations, and
counterexamples, the independent evaluator, and a post-migration
audit of the source `main` snapshot and `research/codex-c8d` branch.
The audit records the branch's mathematical corrections and fixes one
inequality in its fractional odd-cycle-transversal transfer. It does
**not** contain a deterministic polynomial-time BIP algorithm.

## The standing target and the redirect

The standing target is C0 (see [notes/00-program.md](notes/00-program.md)):
an exact deterministic polynomial-time algorithm for unrestricted
binary integer programming, equivalently P = NP. Rounds 1-5 ran
toward C0 through a chain of reductions that ended in triangle
vertex deletion with bounded subdeterminants (conjecture C8). That
chain is now archived with its exact boundaries:

- C8d, C8g, C8i are refuted with explicit certificates; the
  determinant-only route to C8 is closed.
- The penalty family (the refuter of those conjectures) is
  polynomial at every fixed Delta through Fiorini, Joret, Weltge
  and Yuditsky, arXiv:2106.05947.
- The ring and chorded-ring obstructions are solved directly and
  unconditionally by the span window DP with the interleaved order;
  no determinant bound is used there.

Per the post-consolidation directive, the combinatorial
investigation is redirected toward **unrestricted binary integer
programming with universal correctness and polynomial worst-case
bit complexity**, and away from increasingly specialized
bounded-determinant families. The two constraints the redirect
honours are the barrier map of [notes/00-program.md](notes/00-program.md)
(knapsack anchor, extension complexity, LP rounding) and the
program protocol: every candidate is falsified by the independent
evaluator, every counterexample is preserved, and empirical success
is never treated as proof.

## Main results and boundaries

- **Proved (determinants of rings):** for `M_k = I + P + P^2`, the
  determinant, rank, null space, the `(I-P) M_k = I - P^3` oriented
  incidence identity, and the exact factorization of all maximal
  minors through 2x2 null-basis minors.
- **Computed, not proved:** the upper bound on non-maximal minors of
  `M_k` (exhaustive for k <= 9, partial through k = 18). The exact
  values `Delta(C_k^2) = 2` (3 | k) and `3` (gcd(k,3) = 1) are
  proved as lower bounds and computed as upper bounds.
- **Proved (decompositions):** the objective-preserving peeling
  rules, block decomposition with subdeterminant multiplicativity
  corrections, the edge-cover theorem, the clique bound, the span
  window DP (exact for any covering program whose rows fit the
  window condition), the guessed-deletion DP, and the chord K_4
  block lower bound `Delta >= 3^c`.
- **Proved (identity), cited (tractability):** the transversal
  identity for vertex cover given an odd cycle transversal is
  self-contained; the tractability of vertex cover at bounded odd
  cycle packing rests on FJWH, arXiv:2106.05947, after the false
  Erdos-Posa premise was retracted (Lovasz-Schrijver Escher walls).
- **Refuted with certificates:** C8d, C8g, C8i, the bounded-core
  hypothesis, bounded-Delta treewidth, LP exactness at Delta = 2,
  and several earlier conjectures recorded in the notes.
- **Conditional only:** C8h is ruled out only under the stated
  UGC-based OCT inapproximability assumption together with `P != NP`.
- **Proved for restricted classes:** the private-witness reduction, its
  fixed-number-of-core-rows extension using Kober's theorem, private triples
  with arbitrary pair rows at fixed Delta, and the stated ring and supplied
  bounded-interface algorithms. These results do not solve general triangle
  matrices.
- **Unresolved:** C8 and C0 remain open. Condition (S') (is every
  irreducible bounded-Delta core a ring with O(log Delta) local
  perturbations or a bounded clique-like core?) and the
  representation question (R) are stated precisely in the notes.

The [claim and migration audit](AUDIT.md) separates proofs, computed
observations, refutations, conditional results, and open questions. The
[migration manifest](MIGRATION.md) records source snapshots, file mapping,
adaptations, and preserved history. Branch additions are in notes 12-c8d
through 17-pudlak; earlier mainline notes 12-round-4 through 18-round-5
remain alongside them.
[VERIFICATION.md](VERIFICATION.md) records the current test receipts.

## Layout

- `notes/`: the research record, rounds 1-5, with proved and
  computed statements labelled.
- `code/iplp/`: the analysis package (model, solvers, generators,
  candidates, the independent evaluator, verifier, counterexample
  archive, records, and the round 3-5 machinery).
- `code/data/`: the persistent record store and counterexample
  archive copied from the source.
- `tests/`: the unit and verification suite; 202 tests.
- `provenance/`: the verified Git bundle containing the final source-main
  commit and research-branch history.
- `FRAMEWORK.md`: evaluator architecture, trust boundaries, and extension guide.
- `AUDIT.md`, `MIGRATION.md`, `VERIFICATION.md`: claim
  classifications, import inventory, and receipts.

## The evaluator

`code/iplp/evaluator.py` is the trusted candidate-independent BIP evaluator.
It is never imported by candidate implementations, verifies every claim
against the exact brute-force reference, and preserves counterexamples with
full provenance. The migration reuses this framework; it introduces no
second evaluator or replacement verdict path.

## Running the suite

From the repository root:

```sh
PYTHONPATH=research/combinatorial/code \
    python3 -m unittest discover -s research/combinatorial/tests
```

See [VERIFICATION.md](VERIFICATION.md) for the latest receipts.

## Framework commands

The source package's command-line entry point remains available without
installing the package:

```sh
PYTHONPATH=research/combinatorial/code python3 -m iplp selftest
PYTHONPATH=research/combinatorial/code python3 -m iplp evaluate \
    --candidate zero_point --family knapsack --n 8 --seed 1 --trials 10
PYTHONPATH=research/combinatorial/code python3 -m iplp records
```

No dependency is required for the exact reference path. SciPy is optional;
its floating-point LP/MILP backend is advisory and cannot decide evaluator
verdicts.
