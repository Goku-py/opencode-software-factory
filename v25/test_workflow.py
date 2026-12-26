import json
import contextlib
import fnmatch
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import workflow
from handoffs import review_loop
from scope import overlay, restrict_tools


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / "source"
        self.source.mkdir()
        (self.source / "service.py").write_text("value = 1\n", encoding="utf8")
        (self.source / "notes.txt").write_text("Read only\n", encoding="utf8")
        self.spec = {"task": "Update local service", "files": ["service.py", "notes.txt"],
                     "assignments": {"backend-engineer": ["service.py"]}}

    def init(self):
        return workflow.initialize(self.base / "store", "task-1", self.source,
                                   self.spec, "backend-service")

    def fake_dispatch(self, command, **kwargs):
        task = Path(command[command.index("--manifest") + 1]).parent
        state = workflow.read_json(task / "state.json")
        revision = workflow.current_revision(task / "work", state)
        artifact = task / "work" / "simulated-tests.txt"
        artifact.write_text("Simulated test output", encoding="utf8")
        report = {"outcome": {"action": "complete"},
                  "events": [{"stage": "review", "reviewer": state["plan"]["reviewer"],
                              "revision": revision, "approved": True,
                              "evidence": "Independent review", "findings": []},
                             {"stage": "tests", "revision": revision, "exit_code": 0,
                              "artifact": {"path": artifact.name, "sha256": workflow.digest(artifact)}}]}
        return SimpleNamespace(returncode=0, stdout=json.dumps(report))

    def receipt(self, task):
        state = workflow.read_json(task / "state.json")
        artifact = task / "work" / "test-output.txt"
        artifact.write_text("Local checks passed\n", encoding="utf8")
        receipt = {"reviewer": "backend-qa", "revision": workflow.current_revision(task / "work", state),
                   "criteria": {key: {"status": "pass", "artifacts": [
                       {"path": artifact.name, "sha256": workflow.digest(artifact)}]}
                       for key in state["plan"]["criteria"]}}
        path = self.base / "receipt.json"
        path.write_text(json.dumps(receipt), encoding="utf8")
        return path

    def test_copy_and_gate(self):
        task = self.init()
        (task / "work/service.py").write_text("value = 2\n", encoding="utf8")
        self.assertEqual((self.source / "service.py").read_text(), "value = 1\n")
        with patch.object(workflow.subprocess, "run", side_effect=self.fake_dispatch):
            self.assertTrue(workflow.run(task))
            receipt = self.receipt(task)
            self.assertTrue(workflow.run(task, review_only=True, evidence=["test-output.txt"]))
        workflow.gate(task, receipt)
        self.assertEqual(workflow.read_json(task / "state.json")["phase"], "complete")

    def test_stale_revision_and_artifact_rejected(self):
        task = self.init()
        with patch.object(workflow.subprocess, "run", side_effect=self.fake_dispatch):
            workflow.run(task)
            receipt = self.receipt(task)
            workflow.run(task, review_only=True, evidence=["test-output.txt"])
        artifact = task / "work/test-output.txt"
        artifact.write_text("changed", encoding="utf8")
        with self.assertRaises(ValueError):
            workflow.gate(task, receipt)
        self.receipt(task)
        (task / "work/service.py").write_text("changed", encoding="utf8")
        with self.assertRaises(ValueError):
            workflow.gate(task, receipt)

    def test_readonly_inputs_and_resume(self):
        task = self.init()
        with patch.object(workflow.subprocess, "run", side_effect=OSError()):
            self.assertFalse(workflow.run(task))
        self.assertEqual(workflow.read_json(task / "state.json")["phase"], "blocked")
        with self.assertRaises(ValueError):
            workflow.run(task)
        with patch.object(workflow.subprocess, "run", side_effect=self.fake_dispatch):
            self.assertTrue(workflow.run(task, resume=True))
        (task / "work/notes.txt").write_text("changed", encoding="utf8")
        with self.assertRaises(ValueError):
            workflow.gate(task, self.receipt(task))

    def test_unsafe_paths_and_existing_tasks(self):
        for name in ("../escape", ".env", "a/../b", ".npmrc", "secrets/key", "a//b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                workflow.plain_path(self.source, name)
        self.init()
        with self.assertRaises(FileExistsError):
            self.init()
        with self.assertRaises(ValueError):
            workflow.initialize(self.source / "inside", "x", self.source, self.spec, "backend-service")

    def test_visual_approval_and_unique_ownership(self):
        spec = {"task": "Web", "files": [], "assignments": {"frontend-engineer": ["index.html"]}}
        with self.assertRaises(ValueError):
            workflow.initialize(self.base / "store", "web", self.source, spec, "web-experience")
        spec["host_approved_direction"] = True
        task = workflow.initialize(self.base / "store", "web", self.source, spec, "web-experience")
        self.assertTrue((task / "work").is_dir())
        with self.assertRaises(ValueError):
            overlay(self.source, {"backend-engineer": ["same.py"], "test-engineer": ["same.py"]})

    def test_reviewer_cannot_approve_direction_change(self):
        result = review_loop("visual", lambda rev: {"snapshot": rev, "evidence": "review",
                              "approved": True, "findings": [{"direction_change": True}]},
                             lambda *_: self.fail("must not repair"), lambda: "rev")
        self.assertEqual(result["action"], "approval")

    def test_restricted_tools(self):
        config = restrict_tools(overlay(self.source, {"backend-engineer": ["service.py"]}))
        rules = config["agents"]["backend-engineer"]["permissions"]
        self.assertEqual(rules[0], {"action": "*", "resource": "*", "effect": "deny"})
        self.assertTrue(any(r["action"] == "edit" and r["resource"] == "service.py"
                            and r["effect"] == "allow" for r in rules))
        self.assertTrue(any(r["action"] == "shell" and r["effect"] == "deny" for r in rules))

    def test_opencode_restricted_discovery(self):
        exe = (shutil.which("opencode.cmd") if os.name == "nt" else None) or shutil.which("opencode")
        if not exe:
            self.skipTest("OpenCode unavailable")
        import factory
        profile, home = self.base / "profile", self.base / "home"
        home.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(factory.install(profile, True), 0)
        cfg = self.base / "overlay.json"
        cfg.write_text(json.dumps(restrict_tools(overlay(self.source, {"backend-engineer": ["service.py"]}))),
                       encoding="utf8")
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP")
               if k in os.environ}
        for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                    "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
            env[key] = str(home)
        env.update(OPENCODE_CONFIG_DIR=str(profile), OPENCODE_CONFIG=str(cfg))
        result = subprocess.run([exe, "--standalone", "--log-level", "none", "debug", "agents"],
                                cwd=self.source, env=env, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0)
        agents = {a["id"]: a for a in json.loads(result.stdout)}
        rules = agents["backend-engineer"]["permissions"]
        def effect(action, resource):
            matches = [r["effect"] for r in rules if fnmatch.fnmatchcase(action, r["action"])
                       and fnmatch.fnmatchcase(resource, r["resource"])]
            return matches[-1] if matches else "deny"
        self.assertEqual(effect("edit", "service.py"), "allow")
        self.assertEqual(effect("edit", "other.py"), "deny")
        self.assertEqual(effect("shell", "npm test"), "deny")
        self.assertEqual(effect("webfetch", "*"), "deny")


if __name__ == "__main__":
    unittest.main()
