#!/usr/bin/env python3
"""Small, bounded command-line tools for np2p research sessions."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import selectors
import shlex
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKTREE_ROOT = ".worktrees"
MAX_ITERATIONS = 100
MAX_SESSION_SECONDS = 86_400
MAX_OUTPUT_BYTES = 16 * 1024 * 1024
MAX_EXPERIMENT_VARIABLES = 20
MAX_EXPERIMENT_INSTANCES = 2_000

DEFAULT_MAX_RETRIES = 8
MAX_RETRIES = 50
RETRY_BASE_SECONDS = 2.0
RETRY_MAX_SECONDS = 60.0

EXIT_TRANSIENT = 75
EXIT_TIMEOUT = 124
EXIT_OUTPUT = 125
EXIT_INTERRUPT = 130

# Transport-level failure markers emitted by the agent CLIs or their providers.
# Only these are retried; a genuine research failure is never retried, because
# repeating it cannot change its outcome and would spend budget for nothing.
TRANSIENT_MARKERS = (
    "connection failed before dispatch",
    "connection failed before request dispatch",
    "stream connection dropped",
    "stream read error",
    "error sending request",
    "transport request stopped",
    "retry exhaustion",
    "provider stream connection dropped",
    "connection reset by peer",
    "unexpected eof",
    "temporarily unavailable",
)


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def git(repo: Path, *args, check=True, capture=True):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=check,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def repo_root(path: Path) -> Path:
    result = git(path.resolve(), "rev-parse", "--show-toplevel")
    return Path(result.stdout.strip()).resolve()


def validate_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug or len(slug) > 48:
        raise ValueError("slug must contain 1–48 letters or digits")
    return slug


def bounded_int(value, name, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


def parse_budget(value):
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError):
        raise argparse.ArgumentTypeError("budget must be a positive dollar amount")
    if not amount.is_finite() or amount <= 0:
        raise argparse.ArgumentTypeError("budget must be a positive dollar amount")
    return str(amount.quantize(Decimal("0.01")))


def list_worktrees(repo: Path):
    result = git(repo, "worktree", "list", "--porcelain")
    found = []
    for block in result.stdout.strip().split("\n\n"):
        for line in block.splitlines():
            if line.startswith("worktree "):
                found.append(Path(line[len("worktree "):]).resolve())
                break
    return found


def find_session(repo: Path, session_id: str):
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-z0-9-]+", session_id):
        raise ValueError("invalid session id")
    for worktree in list_worktrees(repo):
        session_dir = worktree / "research" / "sessions" / session_id
        metadata_path = session_dir / "session.json"
        if metadata_path.is_file():
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if metadata.get("id") != session_id:
                raise ValueError("session metadata id does not match its directory")
            return worktree, session_dir, metadata
    raise FileNotFoundError(f"no checked-out research session {session_id!r}")


def commit_worktree(worktree: Path, message: str):
    """Commit all changes, refusing to commit an unresolved merge.

    Staging with `git add -A` during a conflicted merge would silently commit
    conflict markers. That happened once, on session
    20261129T141710Z-compact-bip-circuit-certificates-v2, so the check comes
    before staging and raises rather than returning, because continuing would
    write markers into a research record.
    """
    unmerged = git(worktree, "diff", "--name-only", "--diff-filter=U", check=False)
    if unmerged.returncode != 0:
        raise RuntimeError(f"cannot inspect merge state in {worktree}: {unmerged.stderr.strip()}")
    if unmerged.stdout.strip():
        raise RuntimeError(
            "refusing to commit: unresolved merge conflicts in "
            + ", ".join(unmerged.stdout.split())
            + "; resolve them before checkpointing")
    git(worktree, "add", "-A")
    check = git(worktree, "diff", "--cached", "--quiet", check=False)
    if check.returncode == 0:
        return None
    git(worktree, "commit", "-m", message)
    return git(worktree, "rev-parse", "HEAD").stdout.strip()


def write_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")


def create_session(repo: Path, slug: str, objective: str, budgets: dict,
                   worktree_root: Path | None = None):
    repo = repo_root(repo)
    if not objective.strip():
        raise ValueError("objective must be non-empty")
    if git(repo, "status", "--porcelain", "--untracked-files=all").stdout.strip():
        raise RuntimeError("start from a clean worktree so the session has a reproducible base")
    slug = validate_slug(slug)
    session_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + slug
    branch = "research/session/" + session_id
    root = (worktree_root or (repo / DEFAULT_WORKTREE_ROOT)).resolve()
    worktree = root / session_id
    if worktree.exists():
        raise FileExistsError(worktree)
    root.mkdir(parents=True, exist_ok=True)
    base_commit = git(repo, "rev-parse", "HEAD").stdout.strip()
    base_branch = git(repo, "symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.strip() or "DETACHED"
    git(repo, "worktree", "add", "-b", branch, str(worktree), base_commit)

    session_dir = worktree / "research" / "sessions" / session_id
    (session_dir / "runs").mkdir(parents=True)
    metadata = {
        "schema_version": 1,
        "id": session_id,
        "title": slug.replace("-", " ").title(),
        "objective": objective.strip(),
        "status": "active",
        "outcome": None,
        "created_utc": utc_now(),
        "updated_utc": utc_now(),
        "base_branch": base_branch,
        "base_commit": base_commit,
        "branch": branch,
        "worktree": str(worktree),
        "budgets": budgets,
        "iterations_completed": 0,
        "wall_seconds_used": 0.0,
        "provider_budget_usd": budgets.get("provider_budget_usd"),
        "provider_budget_attested_utc": None,
    }
    write_json(session_dir / "session.json", metadata)
    (session_dir / "objective.md").write_text(
        "# Research objective\n\n" + objective.strip() + "\n",
        encoding="utf-8",
    )
    (session_dir / "progress.md").write_text(
        "# Session log\n\n"
        f"- {utc_now()}: session created from `{base_commit}` on `{base_branch}`.\n"
        "- Next: read the shared result, barrier, and open-problem registers; "
        "record the initial hypothesis and falsification test.\n",
        encoding="utf-8",
    )
    (session_dir / "checkpoint.md").write_text(
        "# Resume checkpoint\n\n"
        "No research iteration has completed. Read `progress.md`, "
        "`report.md`, and the shared research registers before continuing.\n",
        encoding="utf-8",
    )
    (session_dir / "report.md").write_text(
        "# Final report\n\n"
        "## Question and claim\nTODO\n\n"
        "## Classification\nTODO: proved / externally established / conditional / "
        "conjectural / empirical / refuted / unresolved\n\n"
        "## Correctness argument or counterexample\nTODO\n\n"
        "## Worst-case bit complexity\nTODO\n\n"
        "## Computational checks and limitations\nTODO\n\n"
        "## Literature and provenance\nTODO\n\n"
        "## Remaining questions\nTODO\n",
        encoding="utf-8",
    )
    commit_worktree(worktree, f"Start research session: {session_id}")
    return session_id, worktree, session_dir


def append_progress(session_dir: Path, text: str):
    with (session_dir / "progress.md").open("a", encoding="utf-8") as stream:
        stream.write(f"\n- {utc_now()}: {text.strip()}\n")


def candidate_prompt(repo: Path, session_dir: Path, metadata: dict,
                     iteration: int, seconds: int, attempt: int = 1):
    objective = (session_dir / "objective.md").read_text(encoding="utf-8")
    progress = (session_dir / "progress.md").read_text(encoding="utf-8")[-20_000:]
    retry_note = "" if attempt == 1 else f"""
This is attempt {attempt} of iteration {iteration}. A previous attempt ended in a
provider transport failure, which says nothing about the research question.
Inspect the worktree and the progress log first: keep and finish any work the
previous attempt already committed or left uncommitted, and do not restart the
iteration from scratch. Record what you found before adding new material.
"""
    return f"""You are conducting one bounded mathematical research iteration in this isolated Git worktree.

Session: {metadata['id']}
Iteration: {iteration} of at most {metadata['budgets']['max_iterations']}
Attempt: {attempt}
Wall-clock allowance for this invocation: {seconds} seconds
Declared total provider budget: ${metadata.get('provider_budget_usd') or 'not set'}
{retry_note}
Objective:
{objective}

Before proposing work, read AGENTS.md, research/ESTABLISHED-RESULTS.md,
research/KNOWN-BARRIERS.md, research/OPEN-PROBLEMS.md, and the relevant
direction's audited notes. Search for prior attempts and counterexamples.
Do not repeat a refuted approach without a materially new hypothesis.

For this iteration, pursue the mathematical objective. State a precise
conjecture or algorithm, try to falsify it, and attempt a universal proof and
worst-case bit-complexity analysis. Label every result as proved, externally
established, conditional, conjectural, empirical, refuted, or unresolved.
Computational success is evidence only. Do not change the trusted evaluator,
verifier, or reference solver. Keep candidate code separate from them.

Update this session's progress.md, checkpoint.md, and report.md. Record exact
commands, seeds, counterexamples, literature sources, failures, and open proof
gaps. Keep generated data in this session directory. Do not merge, publish,
contact anyone, or make purchases. Stop within the stated time and iteration
limits. Do not claim P=NP unless the unrestricted correctness and polynomial
worst-case bit bound are both proved.

Current progress log:
{progress}
"""


def agent_argv(agent: str, worktree: Path, max_turns: int):
    if agent == "codex":
        return ["codex", "exec", "--sandbox", "workspace-write",
                "--cd", str(worktree), "--json", "-"]
    if agent == "codewhale":
        return ["codewhale", "--workspace", str(worktree),
                "--max-subagents", "1", "exec",
                "--permission-mode", "accept-edits", "--sandbox",
                "workspace-write", "--max-turns", str(max_turns),
                "--output-format", "text"]
    raise ValueError(f"unsupported agent {agent!r}")


def terminate_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        proc.terminate()
    try:
        proc.wait(timeout=1.0)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
        proc.wait()


def run_bounded(command, cwd: Path, timeout_seconds: float,
                max_output_bytes: int, input_text: str | None = None,
                env=None):
    """Run a process group with wall-time and captured-output limits."""
    start = time.monotonic()
    prompt_file = None
    if input_text is not None:
        prompt_file = tempfile.TemporaryFile()
        prompt_file.write(input_text.encode("utf-8"))
        prompt_file.seek(0)
    try:
        proc = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdin=prompt_file if prompt_file is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    finally:
        if prompt_file is not None:
            prompt_file.close()

    output = bytearray()
    timed_out = False
    output_limited = False
    interrupted = False
    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)
    os.set_blocking(proc.stdout.fileno(), False)
    deadline = start + timeout_seconds
    try:
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                timed_out = True
                terminate_group(proc)
                break
            events = selector.select(min(0.2, remaining))
            for key, _ in events:
                allowance = max_output_bytes - len(output)
                chunk = os.read(key.fd, min(65_536, max(1, allowance + 1)))
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                if len(chunk) > allowance:
                    output.extend(chunk[:max(0, allowance)])
                    output_limited = True
                    terminate_group(proc)
                    break
                output.extend(chunk)
            if timed_out or output_limited:
                break
    except KeyboardInterrupt:
        interrupted = True
        terminate_group(proc)
    selector.close()
    if proc.poll() is None:
        proc.wait()
    if proc.stdin is not None and not proc.stdin.closed:
        proc.stdin.close()
    proc.stdout.close()
    return {
        "returncode": proc.returncode,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "timed_out": timed_out,
        "output_limited": output_limited,
        "interrupted": interrupted,
        "output": bytes(output),
    }


def classify_invocation(returncode: int, output: bytes) -> str:
    """Classify a finished agent process as ok, transient, or fatal.

    Transient means a transport failure that may succeed unchanged. Fatal
    means the agent ran and failed on its own terms, including wall-time and
    output-limit termination, which retrying would only repeat.
    """
    if returncode == 0:
        return "ok"
    text = output.decode("utf-8", "replace").lower()
    return "transient" if any(marker in text for marker in TRANSIENT_MARKERS) else "fatal"


def backoff_delay(attempt: int, base: float = RETRY_BASE_SECONDS,
                  cap: float = RETRY_MAX_SECONDS) -> float:
    """Return the deterministic exponential backoff before retry `attempt`."""
    if attempt < 1:
        raise ValueError("attempt must be at least 1")
    return min(cap, base * (2 ** (attempt - 1)))


def checkpoint_text(summary: str) -> str:
    return (
        "# Resume checkpoint\n\n" + summary.strip() + "\n\n"
        "Read the latest progress entry and report before continuing. "
        "No result is accepted as proved without a written proof.\n"
    )


def update_metadata(session_dir: Path, metadata: dict):
    metadata["updated_utc"] = utc_now()
    write_json(session_dir / "session.json", metadata)


def session_status(repo: Path, session_id: str):
    worktree, session_dir, metadata = find_session(repo, session_id)
    changes = git(worktree, "status", "--porcelain", "--untracked-files=all").stdout.strip()
    return worktree, session_dir, metadata, changes


def run_session(repo: Path, session_id: str, agent: str, iterations: int | None,
                seconds: int | None, execute: bool, confirm_provider_cap: bool,
                max_retries: int | None = None, runner=None, backoff=None):
    """Run bounded iterations, retrying transport failures without losing work.

    `runner` and `backoff` exist so tests can drive the loop deterministically;
    production callers leave them unset.
    """
    worktree, session_dir, metadata = find_session(repo, session_id)
    if metadata["status"] != "active":
        raise RuntimeError("only an active session can run or resume")
    budgets = metadata["budgets"]
    remaining_iterations = budgets["max_iterations"] - metadata["iterations_completed"]
    remaining_seconds = budgets["max_wall_seconds"] - metadata["wall_seconds_used"]
    if remaining_iterations <= 0 or remaining_seconds <= 0:
        raise RuntimeError("session execution budget is exhausted")
    count = iterations if iterations is not None else remaining_iterations
    bounded_int(count, "iterations", 1, remaining_iterations)
    time_limit = seconds if seconds is not None else min(300, int(remaining_seconds))
    bounded_int(time_limit, "seconds", 1, int(remaining_seconds))

    retry_ceiling = budgets.get("max_retries", DEFAULT_MAX_RETRIES)
    retries_used = metadata.get("retries_used", 0)
    retries_left = max(0, retry_ceiling - retries_used)
    if max_retries is not None:
        bounded_int(max_retries, "max_retries", 0, MAX_RETRIES)
        retries_left = min(max_retries, retries_left)
    if execute:
        if not metadata.get("provider_budget_usd"):
            raise RuntimeError("set --max-provider-budget-usd when creating the session before billable execution")
        if not confirm_provider_cap:
            raise RuntimeError("execution requires --confirm-provider-cap after configuring a provider-side hard cap")
        metadata["provider_budget_attested_utc"] = utc_now()

    turns = budgets["max_agent_turns"]
    argv = agent_argv(agent, worktree, turns)
    if not execute:
        print("DRY RUN — no agent process started and no provider charges incurred.")
        print("command:", shlex.join(argv))
        print("iterations:", count, "wall_seconds:", time_limit,
              "max_output_bytes_per_iteration:", budgets["max_output_bytes_per_iteration"])
        print("retries_available:", retries_left, "of", retry_ceiling)
        print("provider_budget_usd:", metadata.get("provider_budget_usd"))
        print("worktree:", worktree)
        return 0

    attempt_runner = runner or run_bounded
    delay_for = backoff or backoff_delay
    print(f"Running {agent} in {worktree}; provider-side cap attested at "
          f"${metadata['provider_budget_usd']} for the full session.")
    exit_status = 0
    for offset in range(count):
        current = metadata["iterations_completed"] + 1
        attempt = 0
        completed = False
        while True:
            remaining_seconds = budgets["max_wall_seconds"] - metadata["wall_seconds_used"]
            if remaining_seconds <= 0:
                append_progress(session_dir, "wall budget exhausted before an iteration could start")
                exit_status = EXIT_TIMEOUT
                return exit_status
            calls_left = max(1, count - offset)
            slice_seconds = min(remaining_seconds / calls_left, time_limit)
            if slice_seconds <= 0:
                exit_status = EXIT_TIMEOUT
                return exit_status
            attempt += 1
            prompt = candidate_prompt(repo, session_dir, metadata, current,
                                      int(slice_seconds), attempt=attempt)
            log_name = (f"iteration-{current:03d}.log" if attempt == 1
                        else f"iteration-{current:03d}-retry-{attempt - 1}.log")
            log_path = session_dir / "runs" / log_name
            result = attempt_runner(
                argv, worktree, slice_seconds,
                budgets["max_output_bytes_per_iteration"],
                input_text=prompt,
            )
            log_path.write_bytes(result["output"])
            kind = classify_invocation(result["returncode"], result["output"])
            metadata["wall_seconds_used"] = round(
                metadata["wall_seconds_used"] + result["elapsed_seconds"], 3)
            label = f"iteration {current}" + ("" if attempt == 1 else f" attempt {attempt}")
            detail = (f"{agent}, exit={result['returncode']}, "
                      f"elapsed={result['elapsed_seconds']}s, "
                      f"timeout={result['timed_out']}, "
                      f"interrupted={result['interrupted']}, "
                      f"output_limit={result['output_limited']}, kind={kind}; "
                      f"log={log_path.relative_to(worktree)}")

            if kind == "ok":
                metadata["iterations_completed"] += 1
                append_progress(session_dir, f"{label}: {detail}")
                (session_dir / "checkpoint.md").write_text(
                    checkpoint_text(f"Last completed invocation: {current}."),
                    encoding="utf-8")
                update_metadata(session_dir, metadata)
                commit_worktree(worktree, f"Research session {session_id}: checkpoint {current}")
                completed = True
                break

            append_progress(session_dir, f"{label}: {detail}")
            if kind == "transient":
                metadata["transient_failures"] = metadata.get("transient_failures", 0) + 1
            retryable = (kind == "transient" and retries_left > 0
                         and not result["timed_out"] and not result["output_limited"]
                         and not result["interrupted"])
            if not retryable:
                reason = "transient failure; retries exhausted" if kind == "transient" else f"{kind} failure"
                (session_dir / "checkpoint.md").write_text(
                    checkpoint_text(
                        f"Iteration {current} did not complete: {reason}. "
                        "Work is preserved. Resume with `session resume` to continue."),
                    encoding="utf-8")
                update_metadata(session_dir, metadata)
                commit_worktree(worktree,
                                f"Research session {session_id}: preserve work after failed iteration {current}")
                exit_status = (EXIT_TRANSIENT if kind == "transient" else
                               EXIT_INTERRUPT if result["interrupted"] else
                               EXIT_TIMEOUT if result["timed_out"] else
                               EXIT_OUTPUT if result["output_limited"] else
                               result["returncode"] or 1)
                break

            delay = delay_for(attempt)
            retries_left -= 1
            metadata["retries_used"] = metadata.get("retries_used", 0) + 1
            append_progress(
                session_dir,
                f"{label}: transport failure, retrying in {delay:.1f}s "
                f"({retries_left} retries left in this session)")
            (session_dir / "checkpoint.md").write_text(
                checkpoint_text(
                    f"Iteration {current} was interrupted by a provider transport "
                    f"failure on attempt {attempt}. Partial work is committed. "
                    "The next attempt must inspect the worktree and continue, "
                    "not restart."),
                encoding="utf-8")
            update_metadata(session_dir, metadata)
            commit_worktree(worktree,
                            f"Research session {session_id}: preserve work after transport failure in iteration {current}")
            if delay > 0:
                time.sleep(delay)
        if not completed:
            break
    return exit_status


def checkpoint_session(repo: Path, session_id: str, note: str):
    worktree, session_dir, metadata = find_session(repo, session_id)
    if metadata["status"] != "active":
        raise RuntimeError("only an active session can be checkpointed")
    append_progress(session_dir, "checkpoint: " + note)
    (session_dir / "checkpoint.md").write_text(
        "# Resume checkpoint\n\n" + note.strip() + "\n",
        encoding="utf-8",
    )
    update_metadata(session_dir, metadata)
    commit = commit_worktree(worktree, f"Research session {session_id}: checkpoint")
    print(commit or "No changes to checkpoint.")


def finish_session(repo: Path, session_id: str, outcome: str):
    worktree, session_dir, metadata = find_session(repo, session_id)
    if metadata["status"] != "active":
        raise RuntimeError("session is already concluded")
    report = (session_dir / "report.md").read_text(encoding="utf-8")
    if "TODO" in report:
        raise RuntimeError("complete report.md, including claim classification, before concluding")
    metadata["status"] = "concluded"
    metadata["outcome"] = outcome
    metadata["concluded_utc"] = utc_now()
    update_metadata(session_dir, metadata)
    append_progress(session_dir, f"session concluded with outcome `{outcome}`")
    commit = commit_worktree(worktree, f"Conclude research session {session_id}: {outcome}")
    print(commit or "Session concluded; no new Git commit was needed.")
    print("No changes were merged into the base branch.")


def experiment_limits(config):
    if config.get("schema_version") != 1:
        raise ValueError("experiment config schema_version must be 1")
    limits = config.get("limits", {})
    max_n = bounded_int(limits.get("max_variables"), "max_variables", 1,
                        MAX_EXPERIMENT_VARIABLES)
    max_instances = bounded_int(limits.get("max_instances"), "max_instances",
                                1, MAX_EXPERIMENT_INSTANCES)
    timeout = bounded_int(limits.get("wall_seconds"), "wall_seconds", 1,
                          MAX_SESSION_SECONDS)
    output_bytes = bounded_int(limits.get("max_output_bytes"),
                               "max_output_bytes", 1_024, MAX_OUTPUT_BYTES)
    max_input_bits = bounded_int(limits.get("max_input_bits"),
                                  "max_input_bits", 1, 1_000_000)
    if not config.get("candidates") or not config.get("cases"):
        raise ValueError("experiment config needs candidates and cases")
    return {"max_variables": max_n, "max_input_bits": max_input_bits,
            "max_instances": max_instances,
            "wall_seconds": timeout, "max_output_bytes": output_bytes}


def experiment_worker(repo: Path, config_path: Path, output: Path):
    repo = repo_root(repo)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    limits = experiment_limits(config)
    sys.path.insert(0, str(repo / "research" / "combinatorial" / "code"))
    from iplp.candidates import get_candidate, list_candidates
    from iplp.evaluator import batch, verdict_counts
    from iplp.generators import generate
    from iplp.records import RecordStore

    unknown = sorted(set(config["candidates"]) - set(list_candidates()))
    if unknown:
        raise ValueError("unknown candidates: " + ", ".join(unknown))
    instances = []
    case_records = []
    started_utc = utc_now()
    for case in config["cases"]:
        params = case.get("params", {})
        family = case["family"]
        if family in {"random", "planted", "knapsack", "3sat", "matching"} and "seed" not in params:
            raise ValueError(f"case {family!r} must declare an explicit seed")
        generated = generate(family, **params)
        if not generated:
            raise ValueError(f"case {family!r} generated no instances")
        for instance in generated:
            if instance.n > limits["max_variables"]:
                raise ValueError(f"instance {instance.name!r} exceeds max_variables")
            if instance.encoding_length() > limits["max_input_bits"]:
                raise ValueError(f"instance {instance.name!r} exceeds max_input_bits")
        instances.extend(generated)
        case_records.append({"family": family, "params": params,
                             "instance_names": [i.name for i in generated]})
        if len(instances) > limits["max_instances"]:
            raise ValueError("generated instance count exceeds max_instances")

    output.mkdir(parents=True, exist_ok=True)
    store = RecordStore(db_path=output / "records.sqlite")
    experiment_id = store.start_experiment(
        config["name"], config.get("description", ""))
    rows = []
    try:
        for name in config["candidates"]:
            candidate = get_candidate(name)
            evaluations = batch(
                candidate, instances, preserve=True,
                preserve_dir=output / "counterexamples", store=store)
            for evaluation, instance in zip(evaluations, instances):
                store.add_run(
                    experiment_id, instance, candidate=evaluation.candidate,
                    verdict=evaluation.verdict,
                    candidate_status=evaluation.candidate_status,
                    reference_status=evaluation.reference_status,
                    candidate_objective=evaluation.candidate_objective,
                    reference_objective=evaluation.reference_objective,
                    candidate_time_ns=evaluation.candidate_time_ns,
                    reference_time_ns=evaluation.reference_time_ns,
                    size=evaluation.size, formulations=evaluation.formulations,
                    note=evaluation.note)
            rows.append({"candidate": name,
                         "verdicts": verdict_counts(evaluations),
                         "instances": len(evaluations)})
        summary = {
            "schema_version": 1,
            "status": "complete",
            "name": config["name"],
            "started_utc": started_utc,
            "repo_commit": git(repo, "rev-parse", "HEAD").stdout.strip(),
            "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
            "cases": case_records,
            "results": rows,
            "records": store.summarize(),
            "interpretation": "Finite evaluation detects errors; it does not prove universal correctness or polynomial complexity.",
        }
        write_json(output / "summary.json", summary)
    finally:
        store.close()
    print(json.dumps(summary, indent=2))


def command_experiment(args, repo: Path):
    config_path = Path(args.config).resolve()
    config = json.loads(config_path.read_text(encoding="utf-8"))
    limits = experiment_limits(config)
    output = Path(args.output).resolve() if args.output else (
        repo / "research" / "experiments" / "runs" /
        (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" +
         validate_slug(config["name"])))
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}")
    output.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(Path(__file__).resolve()),
               "--repo", str(repo), "_experiment-worker",
               str(config_path), str(output)]
    result = run_bounded(command, repo, limits["wall_seconds"],
                         limits["max_output_bytes"])
    (output / "runner.log").write_bytes(result["output"])
    status = {"returncode": result["returncode"],
              "elapsed_seconds": result["elapsed_seconds"],
              "timed_out": result["timed_out"],
              "output_limited": result["output_limited"]}
    write_json(output / "runner-status.json", status)
    if result["output"]:
        sys.stdout.buffer.write(result["output"])
    if result["timed_out"]:
        print(f"Experiment exceeded {limits['wall_seconds']} seconds; partial records are retained.", file=sys.stderr)
        return 124
    if result["output_limited"]:
        print("Experiment output limit reached; partial records are retained.", file=sys.stderr)
        return 125
    return result["returncode"] or 0


def command_list_candidates(repo: Path):
    sys.path.insert(0, str(repo / "research" / "combinatorial" / "code"))
    from iplp.candidates import get_candidate, list_candidates
    for name in list_candidates():
        print(f"{name}\t{get_candidate(name).description}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Bounded session and experiment tools for mathematical BIP research.")
    parser.add_argument("--repo", type=Path, default=REPO_ROOT,
                        help=argparse.SUPPRESS)
    sub = parser.add_subparsers(
        dest="command", required=True,
        metavar="{candidates,experiment,session}")

    candidate = sub.add_parser("candidates", help="list registered candidates")

    experiment = sub.add_parser("experiment", help="run a reproducible JSON experiment")
    experiment_sub = experiment.add_subparsers(dest="experiment_command", required=True)
    run = experiment_sub.add_parser("run")
    run.add_argument("config")
    run.add_argument("--output")

    sessions = sub.add_parser("session", help="manage isolated research sessions")
    session_sub = sessions.add_subparsers(dest="session_command", required=True)
    start = session_sub.add_parser("start")
    start.add_argument("slug")
    start.add_argument("--objective", required=True)
    start.add_argument("--max-iterations", type=int, default=4)
    start.add_argument("--max-wall-seconds", type=int, default=3_600)
    start.add_argument("--max-agent-turns", type=int, default=8)
    start.add_argument("--max-output-bytes", type=int, default=1_000_000)
    start.add_argument("--max-retries", type=int, default=DEFAULT_MAX_RETRIES,
                       help="provider transport retries allowed across the whole session")
    start.add_argument("--max-provider-budget-usd", type=parse_budget)
    start.add_argument("--worktree-root", type=Path)

    for name in ("run", "resume"):
        runner = session_sub.add_parser(name)
        runner.add_argument("session_id")
        runner.add_argument("--agent", choices=("codex", "codewhale"))
        runner.add_argument("--iterations", type=int)
        runner.add_argument("--seconds", type=int)
        runner.add_argument("--execute", action="store_true",
                            help="start the selected agent; default is a no-cost dry run")
        runner.add_argument("--max-retries", type=int,
                            help="override the retries available for this call")
        runner.add_argument("--confirm-provider-cap", action="store_true",
                            help="attest that a provider-side hard cap is set to the recorded session budget")

    checkpoint = session_sub.add_parser("checkpoint")
    checkpoint.add_argument("session_id")
    checkpoint.add_argument("--note", required=True)

    finish = session_sub.add_parser("finish")
    finish.add_argument("session_id")
    finish.add_argument("--outcome", required=True,
                        choices=("proved", "refuted", "restricted", "unresolved", "inconclusive"))

    show = session_sub.add_parser("show")
    show.add_argument("session_id")
    session_sub.add_parser("list")

    worker = sub.add_parser("_experiment-worker", help=argparse.SUPPRESS)
    worker.add_argument("config")
    worker.add_argument("output")
    sub._choices_actions[:] = [
        action for action in sub._choices_actions
        if action.dest != "_experiment-worker"
    ]
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    repo = repo_root(args.repo)
    if args.command == "candidates":
        command_list_candidates(repo)
        return 0
    if args.command == "experiment":
        return command_experiment(args, repo)
    if args.command == "_experiment-worker":
        experiment_worker(repo, Path(args.config), Path(args.output))
        return 0
    if args.command == "session":
        if args.session_command == "start":
            budgets = {
                "max_iterations": bounded_int(args.max_iterations,
                                               "max_iterations", 1, MAX_ITERATIONS),
                "max_wall_seconds": bounded_int(args.max_wall_seconds,
                                                 "max_wall_seconds", 1,
                                                 MAX_SESSION_SECONDS),
                "max_agent_turns": bounded_int(args.max_agent_turns,
                                               "max_agent_turns", 1, 128),
                "max_output_bytes_per_iteration": bounded_int(
                    args.max_output_bytes, "max_output_bytes", 1_024,
                    MAX_OUTPUT_BYTES),
                "max_retries": bounded_int(args.max_retries, "max_retries",
                                           0, MAX_RETRIES),
                "provider_budget_usd": args.max_provider_budget_usd,
            }
            session_id, worktree, session_dir = create_session(
                repo, args.slug, args.objective, budgets, args.worktree_root)
            print(f"session: {session_id}\nbranch: research/session/{session_id}\nworktree: {worktree}\nrecord: {session_dir}")
            return 0
        if args.session_command in ("run", "resume"):
            if args.agent is None:
                worktree, _, metadata, changes = session_status(repo, args.session_id)
                print(json.dumps({"session": metadata, "worktree": str(worktree),
                                  "dirty": bool(changes)}, indent=2))
                if args.session_command == "resume":
                    print("Continue with: session resume ID --agent codex|codewhale (dry run by default).")
                return 0
            return run_session(
                repo, args.session_id, args.agent, args.iterations,
                args.seconds, args.execute, args.confirm_provider_cap,
                max_retries=args.max_retries)
        if args.session_command == "checkpoint":
            checkpoint_session(repo, args.session_id, args.note)
            return 0
        if args.session_command == "finish":
            finish_session(repo, args.session_id, args.outcome)
            return 0
        if args.session_command == "show":
            worktree, session_dir, metadata, changes = session_status(repo, args.session_id)
            print(json.dumps({"session": metadata, "worktree": str(worktree),
                              "session_dir": str(session_dir), "dirty": bool(changes)}, indent=2))
            return 0
        if args.session_command == "list":
            seen = set()
            for worktree in list_worktrees(repo):
                base = worktree / "research" / "sessions"
                for metadata_path in sorted(base.glob("*/session.json")):
                    data = json.loads(metadata_path.read_text(encoding="utf-8"))
                    if data["id"] not in seen:
                        seen.add(data["id"])
                        print(f"{data['id']}\t{data['status']}\t{data['outcome'] or '-'}\t{worktree}")
            return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
