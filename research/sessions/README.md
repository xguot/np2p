# Research sessions

Every session gets a dedicated Git branch and linked worktree. Its objective,
budget, progress log, resume checkpoint, final report, invocation logs, and any
session-owned artifacts live under `research/sessions/<session-id>/` on that
branch. Worktrees live under the ignored repository-local `.worktrees/`.

## Start and resume

```sh
python3 tools/np2p_research.py session start subset-sum-frontier \
  --objective "Find a universally correct polynomial-bit algorithm for ..." \
  --max-iterations 4 \
  --max-wall-seconds 3600 \
  --max-agent-turns 8 \
  --max-output-bytes 1000000 \
  --max-provider-budget-usd 1.00
```

The start command requires a clean base worktree. It creates
`research/session/<timestamp>-<slug>` from the current commit, writes the
session record, and commits that record on the new branch.

Inspect or resume a session:

```sh
python3 tools/np2p_research.py session list
python3 tools/np2p_research.py session show SESSION_ID
python3 tools/np2p_research.py session resume SESSION_ID --agent codex
python3 tools/np2p_research.py session resume SESSION_ID --agent codewhale \
  --iterations 1 --seconds 600
```

`run` and `resume` are dry runs by default. They print the command and enforce
the session's iteration, time, turn (where supported), and output limits when
executed. To start a provider process, add `--execute`. Execution also requires
`--confirm-provider-cap` and a budget recorded at session creation. Set a
provider-side hard cap at or below that recorded total first. The installed
Codex and CodeWhale CLIs do not expose a machine-enforceable USD cap; this tool
records the operator's cap attestation but cannot verify provider billing.
Without a provider-side cap, keep the session in dry-run mode. No agent is
launched implicitly, and no network or spending action is performed by
`start`, `show`, `list`, `checkpoint`, or `finish`.

The adapters were checked against Codex CLI 0.172.0 and CodeWhale 0.10.4 on
2026-11-29. Codex exposes `exec --sandbox`, `--cd`, and `--json`, but no
max-turn or USD-budget option. CodeWhale exposes workspace-write sandboxing,
`--max-turns`, and a maximum-subagent setting, but no USD-budget option.

Codex is invoked with its workspace-write sandbox and the session worktree as
its root. CodeWhale uses `accept-edits`, its workspace-write sandbox, the
configured `--max-turns`, and at most one subagent. Neither adapter requests
full access. The runner starts one process per iteration, kills the process
group at the wall or output limit, and commits a checkpoint after each
completed invocation.

After an interruption, rerun `session resume SESSION_ID --agent ...`; the
session log and last completed checkpoint are on the session branch. You can
also update the checkpoint manually:

```sh
python3 tools/np2p_research.py session checkpoint SESSION_ID \
  --note "Counterexample rules out the proposed invariant; next test ..."
```

## Conclude

Complete `report.md` with a result classification, correctness proof or
counterexample, worst-case bit-complexity analysis, computational evidence,
references, and unresolved questions. Then conclude the research session:

```sh
python3 tools/np2p_research.py session finish SESSION_ID --outcome unresolved
```

Allowed outcomes are `proved`, `refuted`, `restricted`, `unresolved`, and
`inconclusive`. `proved` describes the reported mathematical claim and still
requires human review. The command never merges a branch. Review, verify, and
integrate session work explicitly; retain the branch or worktree while it is
still useful.

The session report is not a proof certificate by virtue of passing a test or
being marked `proved`. Apply the evidence labels and proof obligations in
[`research/PROTOCOL.md`](../PROTOCOL.md).
