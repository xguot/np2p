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


if __name__ == "__main__":
    unittest.main()
