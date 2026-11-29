import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tools import np2p_research as research


REPO = Path(__file__).resolve().parents[1]


class ResearchToolTests(unittest.TestCase):
    def test_agent_commands_use_restricted_workspace_modes(self):
        worktree = Path("/tmp/session worktree")
        codex = research.agent_argv("codex", worktree, 5)
        codewhale = research.agent_argv("codewhale", worktree, 5)
        self.assertIn("workspace-write", codex)
        self.assertIn(str(worktree), codex)
        self.assertIn("workspace-write", codewhale)
        self.assertIn("accept-edits", codewhale)
        self.assertEqual(codewhale[codewhale.index("--max-turns") + 1], "5")
        self.assertEqual(codewhale[codewhale.index("--max-subagents") + 1], "1")
        self.assertNotIn("--auto", codewhale)
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", codex)

    def test_output_limit_terminates_process_group(self):
        result = research.run_bounded(
            [sys.executable, "-c", "print('x' * 100000)"],
            REPO, timeout_seconds=5, max_output_bytes=1024)
        self.assertTrue(result["output_limited"])
        self.assertLessEqual(len(result["output"]), 1024)

    def test_wall_limit_terminates_process_group(self):
        result = research.run_bounded(
            [sys.executable, "-c", "import time; time.sleep(5)"],
            REPO, timeout_seconds=0.1, max_output_bytes=1024)
        self.assertTrue(result["timed_out"])
        self.assertLess(result["elapsed_seconds"], 3)

    def test_large_prompt_does_not_block_output_capture(self):
        prompt = "p" * 1_000_000
        result = research.run_bounded(
            [sys.executable, "-c",
             "import sys; sys.stdout.write('x' * 200000); sys.stdout.flush(); "
             "print(len(sys.stdin.read()))"],
            REPO, timeout_seconds=5, max_output_bytes=256_000,
            input_text=prompt)
        self.assertEqual(result["returncode"], 0)
        self.assertFalse(result["timed_out"])
        self.assertFalse(result["output_limited"])
        self.assertIn(b"1000000", result["output"])

    def test_session_branch_checkpoint_resume_and_conclude(self):
        with tempfile.TemporaryDirectory(prefix="np2p-session-test-") as tmp:
            base = Path(tmp) / "repo"
            base.mkdir()
            subprocess.run(["git", "init", "-b", "main", str(base)],
                           check=True, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(base), "config", "user.name",
                            "Research Test"], check=True)
            subprocess.run(["git", "-C", str(base), "config", "user.email",
                            "research-test@example.invalid"], check=True)
            (base / ".gitignore").write_text(".worktrees/\n", encoding="utf-8")
            (base / "README.md").write_text("test repository\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(base), "add", "."], check=True)
            subprocess.run(["git", "-C", str(base), "commit", "-m", "base"],
                           check=True, capture_output=True, text=True)
            base_commit = subprocess.check_output(
                ["git", "-C", str(base), "rev-parse", "HEAD"], text=True).strip()
            budgets = {
                "max_iterations": 2,
                "max_wall_seconds": 30,
                "max_agent_turns": 2,
                "max_output_bytes_per_iteration": 1024,
                "provider_budget_usd": None,
            }
            session_id, worktree, session_dir = research.create_session(
                base, "proof-check", "Test resumable session lifecycle.",
                budgets, Path(tmp) / "worktrees")
            found, found_dir, metadata = research.find_session(base, session_id)
            self.assertEqual(found, worktree)
            self.assertEqual(found_dir, session_dir)
            self.assertEqual(metadata["status"], "active")
            self.assertEqual(metadata["base_commit"], base_commit)
            self.assertEqual(research.session_status(base, session_id)[3], "")

            with self.assertRaisesRegex(RuntimeError, "max-provider-budget-usd"):
                research.run_session(base, session_id, "codex", 1, 5,
                                     execute=True, confirm_provider_cap=True)

            dry_run = io.StringIO()
            with redirect_stdout(dry_run):
                research.run_session(base, session_id, "codex", 1, 5,
                                     execute=False, confirm_provider_cap=False)
            self.assertIn("DRY RUN", dry_run.getvalue())

            research.checkpoint_session(base, session_id, "Resume from this theorem attempt.")
            report = (
                "# Final report\n\n## Claim\nA test session.\n\n"
                "## Classification\nUnresolved.\n\n"
                "## Proof or counterexample\nNo mathematical claim was tested.\n\n"
                "## Complexity\nNot applicable.\n\n"
                "## Evidence\nLifecycle test only.\n\n"
                "## References\nNone.\n\n## Next\nContinue research.\n"
            )
            (session_dir / "report.md").write_text(report, encoding="utf-8")
            research.finish_session(base, session_id, "unresolved")
            _, _, concluded = research.find_session(base, session_id)
            self.assertEqual(concluded["status"], "concluded")
            self.assertEqual(concluded["outcome"], "unresolved")
            self.assertEqual(
                subprocess.check_output(["git", "-C", str(base), "rev-parse", "HEAD"],
                                        text=True).strip(), base_commit)
            self.assertNotEqual(
                subprocess.check_output(["git", "-C", str(worktree), "rev-parse", "HEAD"],
                                        text=True).strip(), base_commit)

    def test_commit_refuses_unresolved_merge(self):
        """A checkpoint must not commit conflict markers.

        Session 20261129T141710Z did exactly that: a merge conflicted, the
        checkpoint helper staged the conflicted tree, and the markers landed
        in a committed file.
        """
        with tempfile.TemporaryDirectory(prefix="np2p-merge-test-") as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main", str(repo)],
                           check=True, capture_output=True, text=True)
            for key, value in (("user.name", "Research Test"),
                               ("user.email", "research-test@example.invalid")):
                subprocess.run(["git", "-C", str(repo), "config", key, value],
                               check=True)
            (repo / "file.txt").write_text("base\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "base"],
                           check=True, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(repo), "checkout", "-b", "other"],
                           check=True, capture_output=True, text=True)
            (repo / "file.txt").write_text("other\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-am", "other"],
                           check=True, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(repo), "checkout", "main"],
                           check=True, capture_output=True, text=True)
            (repo / "file.txt").write_text("main\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-am", "main"],
                           check=True, capture_output=True, text=True)
            before = subprocess.check_output(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            subprocess.run(["git", "-C", str(repo), "merge", "other"],
                           check=False, capture_output=True, text=True)

            with self.assertRaisesRegex(RuntimeError, "unresolved merge"):
                research.commit_worktree(repo, "should not happen")

            after = subprocess.check_output(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            self.assertEqual(before, after)
            # The working tree still holds markers, which is correct until the
            # merge is resolved; what matters is that none were committed.
            committed = subprocess.check_output(
                ["git", "-C", str(repo), "show", "HEAD:file.txt"], text=True)
            self.assertNotIn("<<<<<<<", committed)

    def test_experiment_demo_uses_trusted_evaluator_and_archives_failures(self):
        config = REPO / "research" / "experiments" / "smoke.json"
        with tempfile.TemporaryDirectory(prefix="np2p-experiment-test-") as tmp:
            output = Path(tmp) / "run"
            result = subprocess.run(
                [sys.executable, str(REPO / "tools" / "np2p_research.py"),
                 "experiment", "run", str(config), "--output", str(output)],
                cwd=REPO, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            verdicts = {row["candidate"]: row["verdicts"] for row in summary["results"]}
            self.assertEqual(verdicts["brute_force"], {"correct": 2})
            self.assertEqual(verdicts["zero_point"], {"wrong_optimum": 2})
            self.assertEqual(len(list((output / "counterexamples").glob("*.meta.json"))), 2)
            self.assertTrue((output / "records.sqlite").is_file())


# Exact lines captured from the real runs of session
# 20261129T060748Z-p-np-overnight, which ended two iterations early because
# the runner treated these as fatal.
REAL_TRANSPORT_LINES = (
    "Retry exhaustion: transport request stopped after 3 retries; "
    "connection failed before dispatch",
    "Retry exhaustion: stream-open stopped after 3 retries; "
    "connection failed before request dispatch",
    "error: exec turn failed: Provider stream connection dropped while reading "
    "the response body. Details: Stream read error: error decoding response body",
    "error: exec turn failed: Connection failed before request dispatch: "
    "error sending request",
)


class RetryPolicyTests(unittest.TestCase):
    """Transport failures must not consume iterations or end a session."""

    def make_session(self, tmp, budgets):
        base = Path(tmp) / "repo"
        base.mkdir()
        subprocess.run(["git", "init", "-b", "main", str(base)],
                       check=True, capture_output=True, text=True)
        subprocess.run(["git", "-C", str(base), "config", "user.name",
                        "Research Test"], check=True)
        subprocess.run(["git", "-C", str(base), "config", "user.email",
                        "research-test@example.invalid"], check=True)
        (base / ".gitignore").write_text(".worktrees/\n", encoding="utf-8")
        (base / "README.md").write_text("test repository\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(base), "add", "."], check=True)
        subprocess.run(["git", "-C", str(base), "commit", "-m", "base"],
                       check=True, capture_output=True, text=True)
        session_id, worktree, session_dir = research.create_session(
            base, "retry-check", "Test transport retry policy.", budgets,
            Path(tmp) / "worktrees")
        return base, session_id, worktree, session_dir

    @staticmethod
    def fake_runner(outcomes):
        calls = []

        def run(argv, cwd, timeout_seconds, max_output_bytes, input_text=None):
            calls.append(input_text)
            index = min(len(calls) - 1, len(outcomes) - 1)
            returncode, output, elapsed = outcomes[index]
            return {"returncode": returncode, "elapsed_seconds": elapsed,
                    "timed_out": False, "output_limited": False,
                    "interrupted": False, "output": output.encode()}

        return run, calls

    def test_classify_invocation_separates_transport_from_research_failure(self):
        transport = (b"Retry exhaustion: transport request stopped after 3 retries; "
                     b"connection failed before dispatch")
        self.assertEqual(research.classify_invocation(1, transport), "transient")
        self.assertEqual(
            research.classify_invocation(
                1, b"error: Provider stream connection dropped while reading"),
            "transient")
        self.assertEqual(research.classify_invocation(0, b"fine"), "ok")
        self.assertEqual(
            research.classify_invocation(1, b"error: proof step 3 is invalid"),
            "fatal")

    def test_real_session_failures_are_classified_transient(self):
        """Every transport line observed in the real session must retry.

        These are the failures that ended two iterations of session
        20261129T060748Z-p-np-overnight prematurely.
        """
        for line in REAL_TRANSPORT_LINES:
            self.assertEqual(research.classify_invocation(1, line.encode()),
                             "transient", line)

    def test_backoff_is_exponential_and_capped(self):
        self.assertEqual(research.backoff_delay(1, base=2.0, cap=60.0), 2.0)
        self.assertEqual(research.backoff_delay(2, base=2.0, cap=60.0), 4.0)
        self.assertEqual(research.backoff_delay(3, base=2.0, cap=60.0), 8.0)
        self.assertEqual(research.backoff_delay(9, base=2.0, cap=60.0), 60.0)

    def test_transport_failure_is_retried_without_consuming_an_iteration(self):
        budgets = {"max_iterations": 2, "max_wall_seconds": 60,
                   "max_agent_turns": 2, "max_output_bytes_per_iteration": 4096,
                   "max_retries": 4, "provider_budget_usd": "1.00"}
        with tempfile.TemporaryDirectory(prefix="np2p-retry-test-") as tmp:
            base, session_id, worktree, session_dir = self.make_session(tmp, budgets)
            runner, calls = self.fake_runner([
                (1, "Retry exhaustion: connection failed before dispatch", 0.5),
                (1, "Provider stream connection dropped while reading the body", 0.5),
                (0, "iteration finished", 0.5),
            ])
            code = research.run_session(
                base, session_id, "codex", 1, 10, execute=True,
                confirm_provider_cap=True, runner=runner,
                backoff=lambda attempt: 0.0)
            self.assertEqual(code, 0)
            self.assertEqual(len(calls), 3)
            self.assertIn("attempt 2 of iteration 1", calls[1])
            self.assertIn("do not restart", calls[1])
            _, _, metadata = research.find_session(base, session_id)
            self.assertEqual(metadata["iterations_completed"], 1)
            self.assertEqual(metadata["retries_used"], 2)
            self.assertEqual(metadata["transient_failures"], 2)
            self.assertEqual(metadata["status"], "active")
            self.assertAlmostEqual(metadata["wall_seconds_used"], 1.5, places=3)
            logs = sorted(path.name for path in (session_dir / "runs").iterdir())
            self.assertEqual(logs, ["iteration-001-retry-1.log",
                                    "iteration-001-retry-2.log",
                                    "iteration-001.log"])
            self.assertEqual(
                research.session_status(base, session_id)[3], "",
                "the failed attempts must be committed so the retry can continue")

    def test_retry_exhaustion_preserves_work_and_keeps_session_active(self):
        budgets = {"max_iterations": 3, "max_wall_seconds": 60,
                   "max_agent_turns": 2, "max_output_bytes_per_iteration": 4096,
                   "max_retries": 2, "provider_budget_usd": "1.00"}
        with tempfile.TemporaryDirectory(prefix="np2p-retry-test-") as tmp:
            base, session_id, worktree, session_dir = self.make_session(tmp, budgets)
            (worktree / "partial-note.md").write_text("agent progress\n",
                                                      encoding="utf-8")
            runner, calls = self.fake_runner([
                (1, "stream read error: connection reset by peer", 0.4)])
            code = research.run_session(
                base, session_id, "codex", 1, 10, execute=True,
                confirm_provider_cap=True, runner=runner,
                backoff=lambda attempt: 0.0)
            self.assertEqual(code, research.EXIT_TRANSIENT)
            self.assertEqual(len(calls), 3)
            _, _, metadata = research.find_session(base, session_id)
            self.assertEqual(metadata["status"], "active")
            self.assertEqual(metadata["iterations_completed"], 0)
            self.assertEqual(metadata["retries_used"], 2)
            self.assertEqual(metadata["transient_failures"], 3)
            self.assertEqual(research.session_status(base, session_id)[3], "")
            tracked = subprocess.check_output(
                ["git", "-C", str(worktree), "ls-files"], text=True)
            self.assertIn("partial-note.md", tracked)

    def test_fatal_failure_is_not_retried(self):
        budgets = {"max_iterations": 2, "max_wall_seconds": 60,
                   "max_agent_turns": 2, "max_output_bytes_per_iteration": 4096,
                   "max_retries": 5, "provider_budget_usd": "1.00"}
        with tempfile.TemporaryDirectory(prefix="np2p-retry-test-") as tmp:
            base, session_id, _, _ = self.make_session(tmp, budgets)
            runner, calls = self.fake_runner([
                (1, "assertion failed: the claimed bound is not proven", 0.2)])
            code = research.run_session(
                base, session_id, "codex", 1, 10, execute=True,
                confirm_provider_cap=True, runner=runner,
                backoff=lambda attempt: 0.0)
            self.assertEqual(len(calls), 1)
            self.assertEqual(code, 1)
            _, _, metadata = research.find_session(base, session_id)
            self.assertEqual(metadata["iterations_completed"], 0)
            self.assertEqual(metadata.get("retries_used", 0), 0)

    def test_exhausted_session_resumes_and_completes(self):
        """A transport outage must not conclude the session.

        Exhaust the retry ceiling, then resume: the same iteration completes
        once the transport recovers.
        """
        budgets = {"max_iterations": 2, "max_wall_seconds": 60,
                   "max_agent_turns": 2, "max_output_bytes_per_iteration": 4096,
                   "max_retries": 2, "provider_budget_usd": "1.00"}
        with tempfile.TemporaryDirectory(prefix="np2p-retry-test-") as tmp:
            base, session_id, worktree, session_dir = self.make_session(tmp, budgets)
            outage, _ = self.fake_runner([
                (1, "Retry exhaustion: connection failed before dispatch", 0.1)])
            first = research.run_session(
                base, session_id, "codex", 1, 10, execute=True,
                confirm_provider_cap=True, runner=outage,
                backoff=lambda attempt: 0.0)
            self.assertEqual(first, research.EXIT_TRANSIENT)
            _, _, metadata = research.find_session(base, session_id)
            self.assertEqual(metadata["status"], "active")
            self.assertEqual(metadata["iterations_completed"], 0)
            self.assertEqual(metadata["retries_used"], 2)

            recovery, calls = self.fake_runner([(0, "iteration finished", 0.1)])
            second = research.run_session(
                base, session_id, "codex", 1, 10, execute=True,
                confirm_provider_cap=True, runner=recovery,
                backoff=lambda attempt: 0.0)
            self.assertEqual(second, 0)
            self.assertEqual(len(calls), 1)
            _, _, metadata = research.find_session(base, session_id)
            self.assertEqual(metadata["status"], "active")
            self.assertEqual(metadata["iterations_completed"], 1)
            self.assertIn("iteration 1", (session_dir / "progress.md").read_text())
            self.assertIn("Last completed invocation: 1",
                          (session_dir / "checkpoint.md").read_text())

    def test_retries_never_exceed_the_session_wall_budget(self):
        budgets = {"max_iterations": 2, "max_wall_seconds": 4,
                   "max_agent_turns": 2, "max_output_bytes_per_iteration": 4096,
                   "max_retries": 50, "provider_budget_usd": "1.00"}
        with tempfile.TemporaryDirectory(prefix="np2p-retry-test-") as tmp:
            base, session_id, _, _ = self.make_session(tmp, budgets)
            runner, calls = self.fake_runner([
                (1, "transport request stopped; error sending request", 2.0)])
            code = research.run_session(
                base, session_id, "codex", 1, 4, execute=True,
                confirm_provider_cap=True, runner=runner,
                backoff=lambda attempt: 0.0)
            self.assertIn(code, (research.EXIT_TRANSIENT, research.EXIT_TIMEOUT))
            self.assertLessEqual(len(calls), 3)
            _, _, metadata = research.find_session(base, session_id)
            self.assertLessEqual(metadata["wall_seconds_used"], 4.0)
            self.assertEqual(metadata["status"], "active")


if __name__ == "__main__":
    unittest.main()
