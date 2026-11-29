# Geometric research migration record

## Audited repositories and provenance

- Source worktree: /Users/xguo/Projects/intprog-codex, branch
  research/codex-c8d, HEAD
  074fae03c83909547f277efef385459be8076765.
- It was clean for tracked files. Its only untracked research artifact was
  2411.15282v2.pdf; ignored Python cache files were present. It had no
  data directory, raw census, or SQLite record database.
- Source inventory: 49 tracked files (18 research notes, 15 Python
  modules, 10 test modules, and six project/configuration/literature files),
  plus the one untracked Kober v2 PDF. The source branch has seven unique
  continuation commits after the common base:
  5b6030c (C8d refutation), aa1d4ee (C8g-C8i and private witnesses),
  e8b068b (incidence-cycle interpretation), c4edbe5 (Kober reduction),
  a351086 (constructive TVD results), e039ab6 (log-Delta equivalence and
  CG audit), and 074fae0 (Pudlak proof-length audit).
- The Codex worktree is linked to /Users/xguo/Projects/intprog and shares
  Git storage. The adjacent main worktree was read-only audited at
  552763bbc08e5fcfd510750a40fe8706ff2124ff. The branches diverged from
  common commit 9cde98379d363023db243640fde5e6fdd463d8ec. The parent main
  worktree and its ignored runtime data were not changed.
- Destination before this migration: /Users/xguo/Projects/np2p, branch
  main at b772149fafaa0744a51c6a954f6b4837301cc919, clean. It already
  contained the algebraic archive and a later combinatorial import,
  including the candidate-independent evaluator, 202-test suite, and
  intprog-main history bundle. This migration preserves that material.
- The destination's existing combinatorial bundle records intprog main at
  93f67299dc3b2afb81cf55a6437a4e365b65304f. The linked main worktree has
  one later redirect-document commit; the destination README already
  states that redirect. No main branch was merged into the Codex history.

## Integrated material

- Six Codex continuation notes, 12–17, are placed under geometric/notes.
  They contain the explicit C8d construction, unbounded fractional
  transversal and UGC-conditional C8h analysis, private-witness
  objective-preserving stable-set formulation, Kober fixed-(D,q) reduction,
  explicit 3^q branching, ring/matching/private-triple and interface
  algorithms, the log-Delta iff P=NP theorem, the Gomory coefficient-growth
  bound, and the Pudlak proof-system audit.
- The branch's three PDFs are preserved in references/ with exact SHA-256
  hashes. The Kober v2 PDF was untracked at source and was separately copied.
- The full source Git branch, ancestry, tracked notes, code, tests, and
  tracked PDFs are in provenance/intprog-codex.bundle. The bundle is
  verified at migration time. The untracked Kober PDF is included directly.
- The source's corrected Gomory/CG and balancedness qualifications are
  integrated into the destination's combinatorial round-2 theorem note.
  The evaluator itself is not changed.

## Duplication and exclusions

- Codex notes 00–11 overlap with the canonical later combinatorial round
  notes. Exact-identical files and earlier divergent drafts were not copied
  as parallel current documents; their exact source versions remain in the
  branch bundle. Codex note 04's corrected tableau-cut identity and
  coefficient-growth proof were integrated into the canonical round-2 note.
- Codex candidates.py differs from the destination candidate module only in
  two corrected docstrings. Those qualifications were integrated. The
  evaluator, verifier, exact reference solver, and common modules have
  identical source/destination contents. The source c8d_refutation.py is
  superseded by the later, independently audited c8d_audit.py; its
  construction and findings are retained in notes 12–13 and the source
  bundle. Codex's test_subdet.py removed two composition tests that remain
  in the fuller destination suite; no source test was used to replace a
  destination test.
- The source framework guide was adapted as
  research/combinatorial/FRAMEWORK.md, and its package metadata was moved
  to research/combinatorial/code/pyproject.toml so it describes the
  existing package root rather than creating a second root package. The
  source root README was superseded by the unified project README. The
  source .gitignore was not copied because the destination already has its
  own repository-wide rules. No source data was omitted because this
  worktree had none.
- The source repository was not edited or cleaned.

## Removal scope

At the time of this migration, only the path
/Users/xguo/Projects/intprog-codex was preserved here; its linked main
repository was not yet fully migrated. This historical removal scope is
superseded by the later complete combinatorial migration and the joint
removal-safety audit in
[research/combinatorial/MIGRATION.md](../combinatorial/MIGRATION.md).
The linked codex worktree must be unregistered/removed before removing its
main repository.
