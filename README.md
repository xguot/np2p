# np2p

`np2p` is a mathematical research repository seeking an exact deterministic
polynomial-time algorithm for unrestricted binary integer programming:

```text
minimize cᵀx subject to Ax ≤ b, x ∈ {0,1}ⁿ
```

The goal is to prove `P = NP`. The repository does not currently contain such
an algorithm or proof. Every proposed result must establish universal
correctness and polynomial worst-case **bit** complexity for unrestricted
inputs. See [AGENTS.md](AGENTS.md) and the [research protocol](research/PROTOCOL.md).

## Repository map

| Area | Canonical location | Role |
|---|---|---|
| Mathematical research | `research/algebraic/`, `research/geometric/`, `research/combinatorial/` | Proofs, literature, conjectures, retractions, and negative results |
| Current knowledge | `research/ESTABLISHED-RESULTS.md`, `research/KNOWN-BARRIERS.md`, `research/OPEN-PROBLEMS.md`, `research/CANDIDATES.md` | Authoritative shared status and candidate index |
| Candidate algorithms | `research/combinatorial/code/iplp/candidates.py` | Candidate API and executable registry |
| Trusted evaluation | `research/combinatorial/code/iplp/evaluator.py`, `verifier.py`, `solvers.py` | Candidate-independent verdict path and exact finite reference |
| Experiments and counterexamples | `research/experiments/`, `research/combinatorial/code/iplp/counterexamples.py` | Seeded configs, isolated run outputs, and preserved mismatches |
| Tests | `tests/`, `research/combinatorial/tests/` | Research-session tooling tests and BIP framework regression suite |
| Session records | `research/sessions/` on dedicated `research/session/*` branches | Objectives, budgets, progress, checkpoints, and reports |
| Session and experiment CLI | `tools/np2p_research.py` | Worktree lifecycle and bounded experiment runner |

Existing geometric, algebraic, and combinatorial archives and provenance are
retained in place. The SQLite record store is empirical history; the Markdown
result, barrier, and problem registers remain the authoritative mathematical
record.

## Quick start

List candidates and run a small evaluator-backed counterexample demonstration:

```sh
python3 tools/np2p_research.py candidates
python3 tools/np2p_research.py experiment run research/experiments/smoke.json
```

The demo deliberately evaluates a weak baseline. Its failure checks that the
existing trusted evaluator saves a counterexample; it is not evidence for or
against a mathematical conjecture.

Create an isolated research branch and worktree:

```sh
python3 tools/np2p_research.py session start algebraic-frontier \
  --objective "State and test a new exact algorithmic conjecture ..." \
  --max-iterations 4 --max-wall-seconds 3600
```

Inspect and resume sessions with `session list`, `session show ID`, and
`session resume ID --agent codex|codewhale`. Agent execution is dry-run by
default. See [the session guide](research/sessions/README.md) for budgets,
provider-side spending caps, checkpoints, and conclusion rules.

Run the existing BIP regression suite:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
```

The evaluator's exact reference is limited to small instances. An unverified
large run is not a correct verdict, and passing tests never proves universal
correctness or polynomial complexity.
