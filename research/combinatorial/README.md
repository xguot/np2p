# Combinatorial research

This branch of `np2p` holds the combinatorial attack on unrestricted
binary integer programming: graph transformations, dynamic
programming, structural decomposition, and objective-preserving
reductions, together with the exact evaluation framework used to
falsify or verify every claim. It contains a completed five-round
research record (rounds 1-5), its proofs, refutations, and
counterexamples, the independent evaluator, and a post-migration
audit that corrects two mathematical errors found in the source
record. It does **not** contain a deterministic polynomial-time BIP
algorithm.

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
- **Unresolved:** C8 and C0 remain open. Condition (S') (is every
  irreducible bounded-Delta core a ring with O(log Delta) local
  perturbations or a bounded clique-like core?) and the
  representation question (R) are stated precisely in the notes.

The [claim audit](AUDIT.md) separates proofs, computed observations,
refutations, and open questions. The [migration manifest](MIGRATION.md)
records the source repository, file mapping, and preserved history.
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
- `provenance/`: the Git bundle of the complete source history.
- `FRAMEWORK.md`: evaluator architecture, trust boundaries, and extension guide.
- `AUDIT.md`, `MIGRATION.md`, `VERIFICATION.md`: claim
  classifications, import inventory, and receipts.

## The evaluator

`code/iplp/evaluator.py` is the trusted independent evaluator. It is
never imported by candidate implementations, verifies every claim
against the exact brute-force reference, and preserves
counterexamples with full provenance. The source repository's
evaluation framework is the only evaluation infrastructure present
in either repository; no duplicate or replacement evaluator is
introduced, and the consolidated copy is the one preserved here.

## Running the suite

From the repository root:

```sh
PYTHONPATH=research/combinatorial/code \
    python3 -m unittest discover -s research/combinatorial/tests
```

See [VERIFICATION.md](VERIFICATION.md) for the latest receipts.
