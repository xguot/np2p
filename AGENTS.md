# Research and implementation rules

## Objective

The goal is to prove `P = NP` by finding an exact deterministic
polynomial-time algorithm for unrestricted binary integer programming:

```text
minimize cᵀx subject to Ax ≤ b, x ∈ {0,1}ⁿ
```

No such algorithm or proof is currently established. A result meets the goal
only with universal correctness and a polynomial worst-case bit-operation
bound in the complete binary input length. State every restriction and every
parameter dependence.

## Before researching

Read `research/PROTOCOL.md`, `research/ESTABLISHED-RESULTS.md`,
`research/KNOWN-BARRIERS.md`, `research/OPEN-PROBLEMS.md`, and
`research/CANDIDATES.md`. Read the relevant direction audit and prior notes.
Search counterexamples, tests, and session reports before proposing a repeat
of an earlier approach. Preserve failed approaches and explain what a new
argument changes.

Classify claims as proved, externally established, conditional, conjectural,
empirical, refuted, or unresolved. Keep literature hypotheses attached to the
claims they support. Computational tests can falsify code and check examples;
they cannot prove universal correctness or polynomial complexity.

## Candidate and evaluator boundary

Candidate code is registered through
`research/combinatorial/code/iplp/candidates.py`. The candidate-independent
evaluator is `research/combinatorial/code/iplp/evaluator.py`; the exact
verifier and reference solver are in `verifier.py` and `solvers.py` beside it.

Do not change the trusted evaluator, verifier, reference solver, or verdict
criteria to make a candidate pass. The evaluator must not import candidate
implementations or trust candidate names. Keep new algorithms on the candidate
side and use the existing evaluator, generator, counterexample, and record
interfaces rather than building duplicate infrastructure.

The exact reference path is finite-range. Above its limit, record results as
unverified unless an independent exact reference is available. Optional
floating-point solver output cannot decide verdicts.

## Research sessions

Use `python3 tools/np2p_research.py session start ...` to create a dedicated
`research/session/*` branch and worktree. The start command requires a clean
base. Keep progress, proof attempts, exact experiment configs, counterexamples,
checkpoints, and the final report under `research/sessions/<id>/` on that
branch. Checkpoint before stopping. A concluded session does not merge into
the base branch; review mathematical claims and code independently before any
integration.

Agent runs are dry-run by default. Never request full access. Before a
billable Codex or CodeWhale run, set and verify a provider-side hard cap and
record its total in the session. The installed agent CLIs do not expose a
machine-enforceable USD cap, so the runner requires an explicit cap
attestation and separately enforces process time, iteration, turn where
available, and output limits. Do not claim the runner measured provider
spending. Do not run external commands, cloud jobs, purchases, or network
experiments beyond the recorded authorization and limits.

## Reproducible experiments

Use JSON configurations with fixed seeds and explicit instance, wall-time,
and output bounds. The runner stores the exact config hash, source commit,
verdicts, record database, and counterexamples together. Keep finite evidence
separate from proof statements. Record failures and unresolved cases.

Run regression checks when code changes:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
```

The algebraic verifier remains a separate research checker:

```sh
python3 -B research/algebraic/experiments/verify_bip_algebra.py
```

## Change discipline

- Preserve existing substantive research, provenance, counterexamples,
  retractions, and failed approaches.
- When consolidating concurrent research, use a dedicated baseline worktree
  from `main` when requested. Audit branch tips and reports independently;
  do not merge branches wholesale. Preserve source session artifacts and branch
  provenance, summarize disagreements in one authoritative audit, and leave
  original research refs intact unless deletion is explicitly requested.
- Attribute contributions by recorded session and commit. If a session
  manifest does not record its provider or model, do not infer that identity
  from commit authorship.
- Treat Boolean-ideal membership as a certificate characterization only:
  compact predicate or quotient circuits do not provide a zero test, and
  restricted trace compilers must state their class, construction bound, and
  verifier boundary. Keep division-gate rational inverses separate from
  division-free polynomial certificates.
- Add citations and state exact theorem hypotheses.
- Prefer standard-library Python and small composable functions.
- Never auto-merge a session branch or call an empirical result a proof.
- Make descriptive commits that explain the verified change.
