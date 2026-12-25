"""Disposable tests for interview-selected workflow policies."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import workflow_policy as policy


class WorkflowPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.patch = patch.object(policy, "ROOT", self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_routing(self):
        result = policy.route(["ui", "security"], "high")
        self.assertIn("frontend-coder", result["implementers_and_research"])
        self.assertIn("security-reviewer", result["independent_reviewers"])
        self.assertTrue(result["review_required"])

    def test_repair_progress_and_pause(self):
        for i in range(5):
            self.assertEqual(policy.repair("T", str(i), "new evidence", True)["state"], "continue")
        self.assertEqual(policy.repair("T", "4", "same failure", True)["reason"], "repeated-failure")
        self.assertEqual(policy.repair("U", "x", "security finding", True, "security")["state"], "paused")
        self.assertEqual(policy.repair("V", "x", "no change", False)["reason"], "no-progress")

    def test_skill_review_and_fixture_binding(self):
        (self.root / "candidate.md").write_text("Example guidance", encoding="utf-8")
        target = ".opencode/skills/demo/examples/example.md"
        policy.propose("P1", target, "candidate.md", "coder")
        with self.assertRaises(ValueError):
            policy.activate("P1")
        with self.assertRaises(ValueError):
            policy.review_proposal("P1", "coder", "self review")
        command = [sys.executable, "-c", "import os,pathlib; assert pathlib.Path(os.environ['FACTORY_SKILL_CANDIDATE']).read_text() == 'Example guidance'"]
        self.assertEqual(policy.test_proposal("P1", command)["result"], "PASS")
        result = policy.review_proposal("P1", "reviewer", "Inspected example and fixture")
        self.assertIn("activation", result)
        self.assertEqual((self.root / target).read_text(), "Example guidance")
        with self.assertRaises(ValueError):
            policy.skill_target(".opencode/skills/demo/SKILL.md")
        with self.assertRaises(ValueError):
            policy.activate("P1")

    def test_concurrency_requires_evidence(self):
        self.assertEqual(policy.writer_limit(), 2)
        with self.assertRaises(ValueError):
            policy.promote(3, "measurement", "reviewer")
        policy.write(".opencode/evidence/worktree-runs.json", {"T": {"gates_passed": True, "dispatch_observed": True, "duration_seconds": 2},
                                                          "U": {"gates_passed": True, "dispatch_observed": True, "duration_seconds": 3}})
        self.assertEqual(policy.promote(3, "Measured successful run", "reviewer")["writers"], 3)
        self.assertEqual(policy.writer_limit(), 3)

    def test_context_deduplicates_and_ignores_stale(self):
        (self.root / "app.py").write_text("x = 1")
        h = hashlib.sha256(b"x = 1").hexdigest()
        item = {"finding": "API uses validation", "evidence": "test", "files": {"app.py": h},
                "verification": "source-hashed"}
        policy.write(".opencode/knowledge/a.json", item)
        policy.write(".opencode/knowledge/b.json", item)
        self.assertEqual(len(policy.context("API validation")), 1)
        (self.root / "app.py").write_text("x = 2")
        self.assertEqual(policy.context("API validation"), [])


if __name__ == "__main__":
    unittest.main()
