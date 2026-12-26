"""Tests for project-local V24 services using disposable repositories."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import factory, triage


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.patch = patch.multiple(factory, ROOT=self.root, STATE=self.root / ".opencode",
                                    CONFIG=self.root / ".opencode/factory.json")
        self.patch.start()
        self.addCleanup(self.patch.stop)
        def git(*args):
            proc = subprocess.run(["git", *args], cwd=self.root, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr.decode(errors="replace"))
            return proc
        self.git = git
        git("init")
        (self.root / "app.py").write_text("import os\n", encoding="utf-8")
        git("add", "app.py")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-m", "fixture")
        (self.root / ".opencode").mkdir()

    def settings(self, value):
        factory.CONFIG.write_text(json.dumps(value), encoding="utf-8")

    def test_gates_and_invalidation(self):
        import sys
        self.settings({"gates": [{"name": "test", "command": [sys.executable, "-c", "pass"], "mandatory": True}]})
        self.assertTrue(factory.gates("T1")["valid"])
        self.assertFalse(factory.acceptance())
        factory.review_record("T1", "coder", "reviewer", "PASS", [])
        self.assertTrue(factory.acceptance())
        (self.root / "app.py").write_text("changed = True\n", encoding="utf-8")
        self.assertFalse(factory.acceptance())

    def test_boundaries_and_memory(self):
        self.settings({"boundaries": [{"path": "app.py", "forbid": ["os"]}]})
        self.assertEqual(factory.boundaries()["result"], "FAIL")
        self.assertEqual(factory.knowledge_add("fixture", "Uses os", ["app.py"], "Source inspection"), "stored")
        self.assertEqual(factory.knowledge_add("fixture", "Uses os", ["app.py"], "Source inspection"), "duplicate")
        (self.root / "app.py").write_text("pass\n", encoding="utf-8")
        self.assertTrue(factory.knowledge_list()[0]["stale"])
        self.assertEqual(factory.boundaries()["result"], "PASS")

    def test_worktrees_and_cycles(self):
        tasks = [{"id": "A", "files": ["a.py"]}, {"id": "B", "files": ["b.py"]}]
        self.assertEqual(factory.worktree_plan(tasks), [["A", "B"]])
        result = factory.worktree_create(tasks, 2, True)
        self.assertEqual(len(result["worktrees"]), 2)
        resumed = factory.worktree_create(tasks, 2, False)
        self.assertTrue(all(x["state"] == "existing" for x in resumed["worktrees"]))
        with self.assertRaises(ValueError):
            factory.worktree_plan([{"id": "A", "files": ["a"], "depends": ["B"]},
                                   {"id": "B", "files": ["b"], "depends": ["A"]}])
        with self.assertRaises(ValueError):
            factory.worktree_plan([{"id": "A", "files": ["a"]}, {"id": "B", "files": ["a"]}])

    def test_review_and_triage(self):
        with self.assertRaises(ValueError):
            factory.review_record("T1", "reviewer", "reviewer", "PASS", [])
        result = triage.summarize([{"shortId": "APP-1", "level": "error", "message": "private"},
                                   {"shortId": "APP-1", "level": "error"}], {"APP-1": "../escape"})
        self.assertEqual(len(result), 1)
        self.assertIsNone(result[0]["probable_source"])
        self.assertNotIn("private", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
