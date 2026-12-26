"""Exercise the task ledger and installer in disposable directories."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorkflowTests(unittest.TestCase):
    def test_task_ownership_and_review(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            project.mkdir()
            shutil.copytree(ROOT / "scripts", project / "scripts")
            shutil.copytree(ROOT / "config", project / "config")
            ledger = project / ".opencode" / "tasks" / "ledger.json"

            def task(*args, succeeds=True):
                result = subprocess.run(
                    [sys.executable, str(project / "scripts/tasks.py"),
                     "--ledger", ".opencode/tasks/ledger.json", *args],
                    cwd=project, capture_output=True, text=True, check=False,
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
            task("retry", "T1", "--failure", "missing-label", "--evidence", "Reproduction narrowed to label", "--progress")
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
            # Acceptance requires actual current gate and independent review evidence.
            def run_local(argv):
                proc = subprocess.run(argv, cwd=project, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)
            run_local(["git", "init"])
            (project / "seed.txt").write_text("fixture", encoding="utf-8")
            run_local(["git", "add", "seed.txt"])
            run_local(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                       "-c", "commit.gpgsign=false", "commit", "-m", "fixture"])
            (project / ".opencode/factory.json").write_text(json.dumps({
                "gates": [{"name": "test", "command": [sys.executable, "-c", "pass"], "mandatory": True}],
                "required_reviewers": ["security-reviewer"]
            }), encoding="utf-8")
            service = [sys.executable, str(project / "scripts/factory.py")]
            run_local([*service, "gates", "T1"])
            for role in ("reviewer", "security-reviewer"):
                run_local([*service, "review", "T1", "--owner", "frontend-coder",
                           "--reviewer", role, "--result", "PASS", "--session", "independent-" + role,
                           "--evidence", "Inspected current diff", "--resolution", "resolved"])
            task("review", "T1", "--result", "accept", "--evidence", "Confirmed")
            task("start", "T3")
            self.assertEqual(json.loads(ledger.read_text())["tasks"]["T3"]["status"], "active")
            self.assertEqual(json.loads(ledger.read_text())["tasks"]["T1"]["owner"], "frontend-coder")

    def _task_script(self, project, ledger, *args):
        return subprocess.run(
            [sys.executable, str(project / "scripts/tasks.py"), "--ledger", str(ledger), *args],
            cwd=project, capture_output=True, text=True, check=False,
        )

    def _assert_no_ledger_artifacts(self, directory):
        self.assertFalse(directory.joinpath("ledger.json").exists())
        self.assertFalse(directory.joinpath("ledger.json.lock").exists())
        self.assertEqual(list(directory.glob("tmp*")), [])

    def _make_project(self, parent):
        project = parent / "project"
        project.mkdir()
        shutil.copytree(ROOT / "scripts", project / "scripts")
        shutil.copytree(ROOT / "config", project / "config")
        (project / ".opencode" / "tasks").mkdir(parents=True)
        return project

    def test_task_ledger_rejects_external_and_out_of_root_paths_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project = self._make_project(base)
            outside = base / "outside"
            outside.mkdir()

            external_ledger = outside / "ledger.json"
            result = self._task_script(project, external_ledger, "init")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self._assert_no_ledger_artifacts(outside)

            traversing_ledger = project / ".opencode" / "tasks" / ".." / ".." / ".." / "outside" / "ledger.json"
            result = self._task_script(project, traversing_ledger, "init")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self._assert_no_ledger_artifacts(outside)
            self.assertEqual(list(project.rglob("*.lock")), [])
            self.assertEqual(list(project.rglob("tmp*")), [])

    def test_task_ledger_rejects_symlink_escape_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project = self._make_project(base)
            outside = base / "outside"
            outside.mkdir()
            task_dir = project / ".opencode" / "tasks"
            task_dir.rmdir()
            try:
                task_dir.symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError) as error:
                self.skipTest(f"Directory symlinks unavailable: {error}")

            result = self._task_script(
                project, Path(".opencode/tasks/ledger.json"), "init"
            )
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self._assert_no_ledger_artifacts(outside)
            self.assertEqual(list(project.rglob("*.lock")), [])
            self.assertEqual(list(project.rglob("tmp*")), [])

    def test_installer_preserves_provider_and_detects_conflict(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as home:
            target = Path(directory).resolve()
            home = str(Path(home).resolve())
            config = target / "opencode.json"
            config.write_text(json.dumps({"model": "example/model"}), encoding="utf-8")

            def install(*args):
                return subprocess.run(
                    [sys.executable, str(ROOT / "scripts/install.py"), str(target), *args],
                    capture_output=True, text=True, check=False,
                    env={**os.environ, "HOME": home, "USERPROFILE": home, "TEMP": home, "TMP": home},
                )

            self.assertEqual(install().returncode, 0)
            self.assertFalse((target / ".opencode").exists())
            result = install("--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(config.read_text())["model"], "example/model")
            self.assertTrue((target / ".opencode/plugins/v24-dispatch.js").is_file())
            self.assertTrue((target / ".opencode/factory-runtime/scripts/v24_dispatch.mjs").is_file())
            self.assertEqual(install("--apply").returncode, 0)
            (target / ".opencode/agents/coder.md").write_text("local change", encoding="utf-8")
            self.assertNotEqual(install("--apply").returncode, 0)
            self.assertEqual((target / ".opencode/agents/coder.md").read_text(), "local change")

    def test_read_only_assignment_and_sensitive_scopes(self):
        with tempfile.TemporaryDirectory() as directory:
            project = self._make_project(Path(directory))
            ledger = Path(".opencode/tasks/ledger.json")
            def run(*args):
                return self._task_script(project, ledger, *args)
            self.assertEqual(run("init").returncode, 0)
            for name in ("api-token.txt", "credentials.json", "secret.txt", ".env"):
                self.assertNotEqual(run("add", "BAD", "--outcome", "Bad", "--files", name,
                                        "--check", "Check").returncode, 0)
            result = run("add-read", "R1", "--owner", "reviewer", "--outcome", "Review",
                         "--files", "src/example.py", "--check", "Inspect")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(run("start", "R1", "--role-fit", "Independent review").returncode, 0)
            self.assertEqual(run("finish", "R1", "--evidence", "Review reported").returncode, 0)
            self.assertEqual(json.loads((project / ledger).read_text())["tasks"]["R1"]["status"], "accepted")


if __name__ == "__main__":
    unittest.main()
