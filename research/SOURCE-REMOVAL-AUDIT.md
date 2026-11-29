# Source repository removal audit

Checked 2026-11-29 from the `np2p` checkout. No source directory was deleted
or modified during this check.

## Current path status

The following exact paths were checked and are absent from this filesystem:

- `/Users/xguo/Work/archive/ss`
- `/Users/xguo/Projects/intrporg` (the spelling supplied in the request)
- `/Users/xguo/Projects/intprog`
- `/Users/xguo/Projects/intprog-codex`

The `intprog` and `intprog-codex` paths were previously audited as linked Git
worktrees: the latter's `.git` pointer used the former's common Git storage.
Therefore, if those directories are present in another checkout or become
available again, do not remove `intprog` while leaving `intprog-codex` as a
live worktree. Unregister/remove the linked worktree first, then remove the
main repository. The exact paths checked here are both absent, so there is no
live worktree at either location to unregister in this environment. The
earlier audit also found no external linked worktree for the Subset Sum
archive.

## Preserved history and dependencies

All three imported history bundles were independently checked with
`git bundle verify`; each reports a complete history:

- Subset Sum: `research/algebraic/provenance/subset-sum-research.bundle`,
  including source `main` at `e3c285d890185efd96cb4897817ac5c3daf0661a`.
- `intprog`: `research/combinatorial/provenance/intprog-history.bundle`,
  including main `552763bbc08e5fcfd510750a40fe8706ff2124ff`, research branch
  `074fae03c83909547f277efef385459be8076765`, and the linked worktree HEAD.
- `intprog-codex`: `research/geometric/provenance/intprog-codex.bundle`,
  including branch tip `074fae03c83909547f277efef385459be8076765`.

`git worktree list` for `np2p` reports only this checkout. An executable and
configuration scan found no references to the original source paths; path
mentions remain only in migration and provenance documentation. These
archives and bundles do not depend on the source checkouts.

This audit can establish that the requested paths are absent and that the
destination bundles are intact. Because the source directories are absent,
it cannot freshly enumerate source-side untracked files or Git worktree
administrative records; the detailed source-side inventories and linked
worktree findings are preserved in the respective migration audits.
