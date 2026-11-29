# Migration manifest

## Source and provenance

- Source: `/Users/xguo/Projects/intprog` (left untouched).
- Source branch and HEAD at migration time: `main`,
  `93f67299dc3b2afb81cf55a6437a4e365b65304f`
  (`Correct penalty citation and bandwidth hypothesis`).
- The complete source history (13 commits, from `442cf9c`
  `Checkpoint framework before round 4 research` through `93f6729`)
  is preserved as
  [`provenance/intprog-main.bundle`](provenance/intprog-main.bundle).
  `git bundle verify` succeeded; the bundle contains the source
  `main` ref with unchanged commit objects and file paths.
- The source working tree was clean at migration time, so the bundle
  covers everything in the repository.

## Imported inventory

| Source artifacts | Destination |
|---|---|
| `docs/research/*.md` (18 research documents) | `notes/` (same basenames) |
| `iplp/*.py` (17 modules including the evaluator, verifier, and reference solver) | `code/iplp/` |
| `data/` (records.sqlite, census, counterexamples) | `code/data/` |
| `tests/*.py` (16 test modules, 202 tests) | `tests/` |

Not imported: `README.md` and `pyproject.toml` (repository-level
packaging of the source; the destination has its own root README and
no packaging layer), the top-level PDFs (round reading material
already digested into the notes), and `data/` scratch output beyond
the persistent store. The source remains available in full.

## Adaptations and integration boundary

One textual adaptation: in `notes/00-program.md`, references of the
form `docs/research/NNN.md` were rewritten to `notes/NNN.md`. All
cross-references between notes are by basename and resolve
unchanged. The code, data, and tests are byte-for-byte copies.

The source's evaluation framework is the only BIP evaluation
infrastructure present in either repository at migration time, so
there is no duplicate infrastructure to consolidate: the evaluator,
verifier, and reference solver migrate as the trusted, read-only
arbiter, exactly as in the source. The algebraic branch of this
repository ships a research-only verifier and does not duplicate the
evaluator; no second evaluation stack is introduced.

The framework stores its runtime database next to the package, so
`code/data/` plays the role the source's `data/` played. The test
suite runs unchanged from `tests/` with the code directory on
`PYTHONPATH`; see VERIFICATION.md.

## Pre-migration mathematical corrections

The audit in AUDIT.md was applied to the source repository before
the copy was made, so the migrated notes already contain the
corrected record:

1. Theorem 5.16 no longer cites a false Erdos-Posa premise; the
   tractability rests on FJWH, arXiv:2106.05947, with the
   Lovasz-Schrijver Escher wall counterexamples accounted for and
   Reed's actual dichotomy stated.
2. The bandwidth claim for `C_k^2 + (0,3)` was re-examined with the
   interleaved order `0, 1, k-1, 2, k-2, ...`; the window DP
   hypothesis was relaxed from cyclic intervals to span, and every
   chorded ring is now solved directly at span 6 with no guessing.
3. The intermediate-minor bound in Theorem 5.12 is marked
   COMPUTED, with the proved lower bounds stated separately.
4. PROVED and COMPUTED labels were added throughout the notes.

The corresponding source commits are `93f6729` in the bundle.

## Remaining work

- The redirect toward unrestricted BIP (README.md) is the active
  direction; the archived bounded-determinant thread is closed with
  its boundaries recorded.
