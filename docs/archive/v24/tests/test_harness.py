"""Offline tests for optional harness features. No provider or GitHub calls."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import subprocess
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import factory
import harness
import issue_runner as runner


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.root_patch = patch.object(factory, "ROOT", self.root)
        self.root_patch.start()
        self.cfg = {"concurrency": 2, "retries": 2, "backoff_seconds": 1, "stall_seconds": 10}

    def tearDown(self):
        self.root_patch.stop()
        self.tmp.cleanup()

    def test_claim_is_unique_and_interrupted_blocks_dispatch(self):
        with runner.database():
            pass
        with ThreadPoolExecutor(max_workers=8) as pool:
            claims = list(pool.map(lambda _: runner.claim("org/repo#1", self.cfg, "owner"), range(8)))
        run = next(x for x in claims if x)
        self.assertEqual(sum(bool(x) for x in claims), 1)
        with runner.database() as db:
            db.execute("UPDATE runs SET state='interrupted' WHERE id=?", (run,))
        self.assertIsNone(runner.claim("org/repo#1", self.cfg, "other"))
        with runner.database() as db:
            db.execute("UPDATE runs SET state='failed', next_at=0 WHERE id=?", (run,))
        self.assertTrue(runner.claim("org/repo#1", self.cfg, "other"))

    def test_retry_backoff_and_limit(self):
        for attempt in range(3):
            run = runner.claim("org/repo#2", self.cfg, "owner")
            self.assertTrue(run)
            runner.update(run, "owner", "failed", backoff=100)
            self.assertIsNone(runner.claim("org/repo#2", self.cfg, "owner"))
            with runner.database() as db:
                db.execute("UPDATE runs SET next_at=0 WHERE id=?", (run,))
        self.assertIsNone(runner.claim("org/repo#2", self.cfg, "owner"))

    def test_stale_issue_and_failed_worker(self):
        run = runner.claim("org/repo#3", self.cfg, "owner")
        with patch.object(runner, "github", return_value={"state": "closed"}):
            runner.execute(run, "owner", {"number": 3}, dict(self.cfg, repository="org/repo"))
        with runner.database() as db:
            self.assertEqual(db.execute("SELECT state FROM runs WHERE id=?", (run,)).fetchone()[0], "stale")
        run = runner.claim("org/repo#4", self.cfg, "owner")
        with patch.object(runner.subprocess, "run", side_effect=OSError()):
            runner.execute(run, "owner", {"number": 4}, self.cfg)
        with runner.database() as db:
            self.assertEqual(db.execute("SELECT state FROM runs WHERE id=?", (run,)).fetchone()[0], "failed")

    def test_mock_worker_and_usage(self):
        run = runner.claim("org/repo#5", self.cfg, "owner")
        event = json.dumps({"type": "step_finish", "part": {"tokens": {"input": 4, "output": 2}, "cost": 0.1}})
        backend = Mock()
        backend.start.return_value = Mock(stdout=io.StringIO(event + "\n"))
        backend.inspect.return_value = 0
        backend.collect.side_effect = harness.aggregate
        backend.evidence.return_value = {"diff": "mock"}
        def worktree(argv, **kwargs):
            Path(argv[4]).mkdir(parents=True)
        with patch.object(runner.subprocess, "run", side_effect=worktree):
            runner.execute(run, "owner", {"number": 5, "title": "do not execute", "body": "echo unsafe"}, self.cfg, backend)
        with runner.database() as db:
            self.assertEqual(db.execute("SELECT state FROM runs WHERE id=?", (run,)).fetchone()[0], "succeeded")
        self.assertEqual(json.loads((self.root / ".opencode/usage" / (run + ".json")).read_text())["tokens"]["input"], 4)

    def test_timeout_pauses_without_redispatch(self):
        run = runner.claim("org/repo#6", self.cfg, "owner")
        backend = Mock()
        backend.start.return_value = Mock(stdout=io.StringIO(""))
        backend.inspect.side_effect = lambda proc: 0 if backend.cancel.called else None
        backend.collect.side_effect = harness.aggregate
        backend.evidence.return_value = {"diff": "mock"}
        def worktree(argv, **kwargs):
            Path(argv[4]).mkdir(parents=True)
        with patch.object(runner.subprocess, "run", side_effect=worktree):
            runner.execute(run, "owner", {"number": 6}, dict(self.cfg, max_seconds=0.01), backend)
        backend.cancel.assert_called_once()
        with runner.database() as db:
            self.assertEqual(db.execute("SELECT state FROM runs WHERE id=?", (run,)).fetchone()[0], "interrupted")
        self.assertIsNone(runner.claim("org/repo#6", self.cfg, "owner"))

    def test_diagnostics_and_redaction(self):
        cfg = {"mcp": {"servers": {"example": {"env": {"TOKEN": "secret"}}, "off": {"disabled": True}}}}
        self.assertEqual(harness.mcp_report(cfg), {"example": "CONFIGURED", "off": "NOT_TESTED"})
        with patch.object(harness.shutil, "which", return_value="opencode"), patch.object(
                harness.subprocess, "run", return_value=Mock(stdout="example connected", stderr="")):
            self.assertEqual(harness.mcp_report(cfg, True)["example"], "CONNECTED")
        self.assertNotIn("secret", harness.sanitized_diff("diff --git a/.env b/.env\n+secret"))
        self.assertIn("security-reviewer", harness.review_roles(["security"]))
        self.assertIn("security-reviewer", harness.changed_path_review(["scripts/security.py"])["reviewers"])

    def test_budget_and_triage(self):
        harness.record_usage("r1", "coder", tokens={"input": 5, "output": 2}, cost=0.5)
        self.assertTrue(harness.budget_status("r1", {"cost": 0.4})["stop"])
        self.assertTrue(harness.budget_status("r1", {"duration": 30})["stop"])
        self.assertFalse(harness.budget_status("r1", {"tokens": 10})["stop"])
        rows = harness.triage([{"number": 1, "title": "Bug"}, {"number": 2, "title": "bug"}])
        self.assertIn("Similar title", rows[0]["recommendations"][0])

    def test_remote_and_review_require_authorization(self):
        with self.assertRaises(ValueError):
            harness.remote_verify(["test"], {"enabled": True, "lease_id": "box"})
        with self.assertRaises(ValueError):
            harness.second_review(self.root / "missing", "provider/model")
        cfg = {"enabled": True, "lease_id": "box", "timeout_seconds": 60, "max_cost_per_hour": 10, "cost_limit": 0.01}
        with self.assertRaises(ValueError):
            harness.remote_verify(["test"], cfg, True)

    def test_remote_timeout_and_second_review(self):
        cfg = {"enabled": True, "lease_id": "box", "timeout_seconds": 30,
               "max_cost_per_hour": 1, "cost_limit": 1}
        with patch.object(harness.shutil, "which", return_value="crabbox"), patch.object(
                harness.subprocess, "run", side_effect=subprocess.TimeoutExpired("crabbox", 30)):
            self.assertEqual(harness.remote_verify(["test"], cfg, True)["result"], "TIMEOUT")
        context = self.root / "diff.patch"
        context.write_text("diff --git a/a.py b/a.py\n+value = 1\n", encoding="utf-8")
        event = json.dumps({"type": "text", "part": {"text": "Review finding"}})
        with patch.object(harness.shutil, "which", return_value="opencode"), patch.object(
                harness.subprocess, "run", return_value=Mock(returncode=0, stdout=event)):
            result = harness.second_review(context, "provider/model", True)
            self.assertEqual(result["findings"], "Review finding")
        with patch.object(harness.shutil, "which", return_value="opencode"), patch.object(
                harness.subprocess, "run", side_effect=subprocess.TimeoutExpired("opencode", 30)):
            with self.assertRaises(subprocess.TimeoutExpired):
                harness.second_review(context, "provider/model", True)

    def test_review_evidence_binds_fingerprint(self):
        with patch.object(factory, "fingerprint", return_value="current"):
            row = harness.review_evidence("T1", "coder", "security-reviewer", ["Finding"],
                                          "Verified fix", "resolved", "session-2")
        self.assertEqual(row["fingerprint"], "current")
        self.assertEqual(row["session"], "session-2")
        with self.assertRaises(ValueError):
            harness.review_evidence("T1", "reviewer", "reviewer", [], "Evidence", "resolved", "session")


if __name__ == "__main__":
    unittest.main()
