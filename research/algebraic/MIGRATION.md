# Migration manifest

## Source and provenance

- Source: `/Users/xguo/Work/archive/ss` (left untouched).
- Source Git metadata: `/Users/xguo/Work/archive/ss/.research-git/.git`.
- Source branch and HEAD: `main`, `e3c285d890185efd96cb4897817ac5c3daf0661a`
  (`Add exact algebraic BIP transfer research`).
- Parent checkpoint: `b037e96fbbe2786c1f214cf6d3ad529db6b2d20c`
  (`Checkpoint existing subset sum research`).
- The full two-commit history is preserved as
  [`provenance/subset-sum-research.bundle`](provenance/subset-sum-research.bundle).
  `git bundle verify` succeeded and the bundle contains the source `main`
  ref. Its original commit objects and file paths are unchanged.

## Imported inventory

The source HEAD contains 29 tracked files: four research notes, 24 Python
scripts, and one ignore file. The source had no root `.git`; its history was
stored under `.research-git/.git`.

| Source artifacts | Destination |
|---|---|
| `theory.org`, `number_theory_reopening.md`, `binary_integer_programming_transfer.md`, `attack_prompt.md` | `notes/` (same basenames) |
| `candidate_solvers.py`, `carry_dag_demo.py`, `harness.py`, `prune_receipts.py` | `experiments/` |
| `scratch_sign_split.py`, `scratch_sort_heuristics.py`, `scratch_two_pointer.py`, `sweep_density_higher_n.py` | `experiments/` |
| `test_lattice_gauntlet.py`, `test_lll.py` | `experiments/` |
| `verify_bip_algebra.py`, `verify_certificate_geometry.py`, `verify_cvp_frontier.py`, `verify_cvp_gap.py`, `verify_degree.py`, `verify_filter_tradeoff.py`, `verify_generating_function.py`, `verify_lattice_separation.py`, `verify_monotone_closure.py`, `verify_permutation_invariance.py`, `verify_phase_transition.py`, `verify_rank.py`, `verify_sufficiency.py` | `experiments/` |
| `patch_demo.py` | `experiments/archival_tools/patch_demo.py` |
| `.gitignore` | `provenance/archive.gitignore` |

The 513-bound slack encoding and center-distance investigation added during
the migration is new project work, not a source artifact:
[`investigations/coset-gap.md`](investigations/coset-gap.md) and
[`investigations/verify_coset_gap.py`](investigations/verify_coset_gap.py).
The later homogeneous gap-SVP embedding in the same note is a follow-up
research result developed after the import.

The patch utility is isolated because running it edits `carry_dag_demo.py` in
place. It was not run. The other scripts remain together so their existing
local imports continue to work.

## Adaptations and integration boundary

The source archive remains byte-for-byte untouched. Of the 29 migrated source
files, 10 are byte-identical, six differ only by whitespace normalization,
and 13 contain reviewed wording, safety, or reporting adaptations. The bundle
preserves the exact originals. The mathematical content, counterexamples,
old approaches, and failed experiments remain available in the imported files
and history.

## Removal-safety audit (2026-11-29)

- `git fsck --full --no-reflogs --unreachable` found no unreachable objects;
  the verified bundle contains the source `main` tip. The source has no
  untracked files or external linked Git worktrees. Git's configured
  worktree path is the in-archive `.research-git` directory; no other
  worktree depends on it. Its ignored `.codewhale` state contains empty agent
  records and lock/cache state, with no research transcript. The source was
  not modified.
- The migrated code and tests do not depend on the source path. The source
  directory, including its nested `.research-git/.git` metadata, is safe to
  remove as a unit without affecting the bundle or any `np2p` worktree.

The `np2p` checkout was empty apart from Git metadata. It contained no trusted
BIP evaluator or evaluation framework to integrate with. The exact algebra
verifier therefore stays in `experiments/` as a research-only checker. No
production evaluator was added or changed, and no duplicate general-purpose
evaluation infrastructure was introduced.

## Remaining work

- Build an established `np2p` BIP evaluator before connecting research
  verifiers to it; define the interface first and keep the evaluator's trusted
  path isolated.
- Replace floating-point LLL/CVP experiments with exact-arithmetic checks if
  their numerical outputs are to support stronger claims.
- Prove a polynomial worst-case bit bound for any proposed coefficient
  extractor or compressed state representation. None is currently known.
- Resolve the exact hypothesis needed by the arbitrary-degree
  Adleman–Lenstra construction before extending the Dirichlet-GRH result.
