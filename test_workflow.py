"""Exercise the task ledger and installer in disposable directories."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class WorkflowTests(unittest.TestCase):
    def test_task_ownership_and_review(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / "ledger.json"

            def task(*args, succeeds=True):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "scripts/tasks.py"), "--ledger", str(ledger), *args],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(result.returncode == 0, succeeds, result.stderr)

            task("init")
            task("add", "T1", "--outcome", "Hero", "--files", "src/hero", "--check", "Hero renders",
                 "--owner", "frontend-coder",
                 "--reviewers", "reviewer", "security-reviewer")
            task("add", "INVALID", "--outcome", "Invalid", "--files", "src/invalid", "--check", "Check",
                 "--owner", "security-reviewer", succeeds=False)
            task("add", "T2", "--outcome", "Overlap", "--files", "src/hero/button.ts", "--check", "Button works")
            task("add", "T3", "--outcome", "Gallery", "--files", "src/gallery", "--check", "Gallery renders", "--depends", "T1")
            task("add", "T4", "--outcome", "Footer", "--files", "src/footer", "--check", "Footer renders")
            task("add", "T5", "--outcome", "Navigation", "--files", "src/nav", "--check", "Navigation works")
            task("add", "T6", "--outcome", "Contact", "--files", "src/contact", "--check", "Contact works")
            task("add", "T7", "--outcome", "Hero", "--files", "src/other", "--check", "Other works", succeeds=False)
            task("start", "T1")
            task("start", "T2", succeeds=False)
            task("start", "T3", succeeds=False)
            task("start", "T4", succeeds=False)
            task("start", "T5", succeeds=False)
            task("start", "T6", succeeds=False)
            task("finish", "T1", "--evidence", "Hero check passed")
            task("review", "T1", "--result", "reject", "--evidence", "Missing label")
            task("retry", "T1")
            task("start", "T1")
            task("finish", "T1", "--evidence", "Label check passed")
            task("review", "T1", "--result", "accept", "--evidence", "Missing review", succeeds=False)
            task("check", "T1", "--role", "reviewer", "--result", "accept", "--evidence", "Diff checked")
            task("review", "T1", "--result", "accept", "--evidence", "Missing security check", succeeds=False)
            task("check", "T1", "--role", "security-reviewer", "--result", "reject", "--evidence", "Unsafe input")
            task("review", "T1", "--result", "accept", "--evidence", "Unresolved finding", succeeds=False)
            task("check", "T1", "--role", "security-reviewer", "--result", "accept", "--evidence", "Fix verified")
            task("check", "T1", "--role", "reviewer", "--result", "accept", "--evidence", "High impact", "--requires-peer")
            task("review", "T1", "--result", "accept", "--evidence", "Missing peer", succeeds=False)
            task("check", "T1", "--role", "integration-reviewer", "--result", "accept",
                 "--evidence", "Independent trace", "--verifies", "reviewer")
            task("review", "T1", "--result", "accept", "--evidence", "Confirmed")
            task("start", "T3")
            self.assertEqual(json.loads(ledger.read_text())["tasks"]["T3"]["status"], "active")
            self.assertEqual(json.loads(ledger.read_text())["tasks"]["T1"]["owner"], "frontend-coder")

    def test_installer_preserves_provider_and_detects_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            config = target / "opencode.json"
            config.write_text(json.dumps({"model": "example/model"}), encoding="utf-8")

            def install(*args):
                return subprocess.run(
                    [sys.executable, str(ROOT / "scripts/install.py"), str(target), *args],
                    capture_output=True, text=True, check=False,
                )

            self.assertEqual(install().returncode, 0)
            self.assertFalse((target / ".opencode").exists())
            result = install("--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(config.read_text())["model"], "example/model")
            self.assertEqual(install("--apply").returncode, 0)
            (target / ".opencode/agents/coder.md").write_text("local change", encoding="utf-8")
            self.assertNotEqual(install("--apply").returncode, 0)
            self.assertEqual((target / ".opencode/agents/coder.md").read_text(), "local change")


if __name__ == "__main__":
    unittest.main()
