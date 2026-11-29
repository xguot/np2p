# Migration manifest

## Source snapshots and history

- Source: `/Users/xguo/Projects/intprog`; the source was not modified.
- Source `main` was clean at `552763bbc08e5fcfd510750a40fe8706ff2124ff`
  (`Record consolidation and redirect the program`).
- The relevant research branch was `research/codex-c8d` at
  `074fae03c83909547f277efef385459be8076765`; its merge base with `main` is
  `round4-phase2-base` at `9cde98379d363023db243640fde5e6fdd463d8ec`.
- [`provenance/intprog-history.bundle`](provenance/intprog-history.bundle)
  replaces the earlier main-only snapshot. `git bundle verify` confirms a
  complete history. It contains both branch tips, the base tag, both checked
  out HEADs, and every commit reachable from those refs. The source-main and
  research-branch tip objects are present unchanged. A bare clone contains
  all 21 distinct commits reachable from the source refs.

The source main worktree has no untracked files. The linked branch worktree
has one untracked file, `2411.15282v2.pdf`; it is byte-identical to the
main-tracked PDF and to the shared reference copy already in `np2p`. Ignored
Python caches are generated artifacts. The source's ignored `data/` contents,
including the persistent SQLite store, were compared by file hash and match
the migrated data.

## Final removal-safety audit (2026-11-29)

- The ignored `.codewhale` state contains a 75-record Round 1 independent
  reviewer transcript. Its final mathematical audit report is preserved
  [verbatim](provenance/round1-independent-audit.md). Its corrections are
  reflected in notes 01–03 and 06 and in the regression tests; the report
  also preserves its finite audit counts and counterexamples.
- `git fsck --full --no-reflogs --unreachable` found no unreachable commits
  and one unreachable 12,167-byte blob, `9ee563c4af5430d6abe44b5c06f732a5f016bc64`.
  It is the Kober two-sparse-most research note, whose content is preserved
  at [14-kober-reduction-and-core-triangles.md](notes/14-kober-reduction-and-core-triangles.md)
  with a theorem statement, a tree-decomposition clarification, and a local
  reference added. The full reachable history is in the verified bundle.
- The codex worktree is linked to the main worktree's Git directory. Removing
  `intprog` alone while leaving `intprog-codex` would break the link. The pair
  can be removed safely after first unregistering/removing the codex worktree;
  its untracked PDF is already preserved in `np2p`. Neither source worktree
  was changed during this audit.

## Imported inventory

| Source material | Destination and audit treatment |
|---|---|
| `docs/research/*.md` | `notes/`; latest `research/codex-c8d` versions imported for overlapping files, while source-main round-5 notes `12`–`18` remain present under their original names. Earlier branch-deleted material remains in the bundle. |
| `iplp/*.py` | `code/iplp/`; all source-main modules retained. Branch-only `c8d_refutation.py` added. `candidates.py` takes the branch's documentation-only clarifications; `generators.py` has a source-path-only docstring link fixed. |
| `tests/*.py` | `tests/`; source-main suite retained, including two composition tests removed on the research branch. No branch deletion of tests was propagated. |
| `data/` | `code/data/`; persistent store, census, and counterexamples hash-match source. |
| `docs/framework.md` | `FRAMEWORK.md`; paths updated for this repository layout. |
| Root PDFs | Reused without duplication from `research/geometric/references/`; all three source PDFs match those files byte-for-byte. This includes Kober's arXiv:2411.15282 v2 used by branch note 14. |
| `README.md`, `pyproject.toml`, `.gitignore` | Source README is adapted as this research index; `pyproject.toml` is retained at `code/pyproject.toml`; the source ignore rules cover only generated Python caches and runtime data. |

The branch replaces the program overview and revises notes 04–06 and 08–11.
The destination uses those latest versions and preserves the superseded main
objects in the bundle. The older main notes and code deleted by the research
branch were not deleted from `np2p`; they remain available in the working
tree. In particular, all earlier failed approaches, counterexamples, and
test evidence remain addressable.

The content comparison covered all 60 source-main tracked files: 58 have
research mappings, with 47 byte-identical and 11 intentionally adapted or
updated from the research branch. The other two are the source README (adapted
as the destination research index) and generated-file `.gitignore` rules. All
16 source-main test modules are byte-identical; all 60 persistent data files
match by hash; the three tracked source PDFs match the shared reference PDFs.

## Adaptations and corrections

- Research links were changed from the source layout (`docs/research/` and
  `iplp/`) to the local `notes/` and `code/iplp/` paths. The source-only
  reference in `generators.py` was also repaired. No code imports the source
  repository.
- The branch's fractional odd-cycle-transversal transfer said that a mapped
  cycle's weight is equal to that of its length-three subdivision. The
  correct relation is **at least**: cycle-edge weights are preserved, and
  incident off-cycle weights can add nonnegative mass. Together with unchanged
  total weight, this proves feasibility. This wording is corrected in note 13.
- Note 00 retains the source-main consolidation and redirect directive while
  incorporating the branch's later mathematical corrections and results.
- The new code script verifies the finite C8d witness and determinant-2
  minor. Its exact determinant upper bound uses the stated graph-incidence
  theorem; the script does not enumerate every minor of the full matrix.

The independent audit, mathematical status classifications, bundle checks,
trusted-file hashes, and test receipts are in [AUDIT.md](AUDIT.md) and
[VERIFICATION.md](VERIFICATION.md). The integration does not establish a
polynomial-time algorithm for unrestricted BIP or prove `P = NP`.

## Remaining open questions

- C8, fixed-Delta tractability for arbitrary triangle-incidence matrices,
  remains open; Kober's reduction only handles a fixed number of core rows
  and the other new algorithms require stated structural hypotheses.
- C0, exact deterministic polynomial-time optimization for unrestricted BIP
  (equivalently `P = NP`), remains open. The two-row subset-sum embedding is
  still the numeric hardness anchor.
- Structural questions `(S')` and `(R)` remain unresolved. C8h is only
  conditionally refuted under UGC-based OCT hardness together with `P != NP`.
