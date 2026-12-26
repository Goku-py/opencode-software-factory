import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import dispatch
import opencode_client as client


class ClientTests(unittest.TestCase):
    def test_prompt_is_stdin_and_never_shell(self):
        prompt = 'a < b & echo "unsafe" | more %PATH%'
        with patch.object(client, "executable", return_value="opencode.exe"),              patch.object(client.subprocess, "run") as run:
            client.run_agent(".", {}, "backend-qa", prompt)
        args, kwargs = run.call_args
        self.assertNotIn(prompt, args[0])
        self.assertEqual(kwargs["input"], prompt)
        self.assertFalse(kwargs.get("shell", False))

    def test_review_requires_bound_evidence_and_consistent_approval(self):
        good = {"snapshot": "abc", "evidence": "Read source and tests",
                "findings": [], "approved": True}
        self.assertEqual(client.parse_review([json.dumps(good)], "abc"), good)
        for change in ({"snapshot": "old"}, {"evidence": ""}, {"approved": "true"},
                       {"findings": [{"finding": "bug"}]}, {"approved": False},
                       {"findings": ["bug"]}):
            self.assertIsNone(client.parse_review([json.dumps({**good, **change})], "abc"))
        self.assertIsNone(client.parse_review([], "abc"))

    def test_failure_routes_to_lead_then_retests_and_reviews(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "service.py").write_text("value = 0\n", encoding="utf8")
            (root / "test_service.py").write_text(
                "import unittest, service\nclass T(unittest.TestCase):\n"
                " def test_value(self): self.assertEqual(service.value, 1)\n", encoding="utf8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"area": "backend", "run_tests": True,
                "restricted_tools": True, "task": "Set value to 1",
                "assignments": {"backend-engineer": ["service.py"],
                                "test-engineer": ["test_service.py"]}}), encoding="utf8")
            calls = []
            def fake_agent(cwd, env, agent, prompt, **kwargs):
                calls.append(agent)
                if agent == "backend-lead":
                    (root / "service.py").write_text(
                        "value = 1\n" if "Findings:" in prompt else "value = 0\n", encoding="utf8")
                    return SimpleNamespace(returncode=0, stdout="")
                import re
                revision = re.search(r"Revision: ([a-f0-9]+)", prompt).group(1)
                review = {"snapshot": revision, "evidence": "Read source and passing tests",
                          "findings": [], "approved": True}
                return SimpleNamespace(returncode=0, stdout=json.dumps(
                    {"type": "text", "part": {"text": json.dumps(review)}}))
            import io
            import contextlib
            output = io.StringIO()
            with patch.object(dispatch, "run_agent", side_effect=fake_agent),                  patch.object(dispatch, "executable", return_value="native"),                  patch.object(sys, "argv", ["dispatch", "--root", str(root), "--manifest", str(manifest)]),                  contextlib.redirect_stdout(output):
                self.assertEqual(dispatch.main(), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(calls, ["backend-lead", "backend-lead", "backend-qa"])
            self.assertEqual([e["exit_code"] for e in report["events"] if e.get("stage") == "tests"], [1, 0])
            self.assertTrue(any(e.get("stage") == "repair" for e in report["events"]))

    def test_empty_qa_is_bounded_and_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "service.py").write_text("value = 1\n", encoding="utf8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"area": "backend", "restricted_tools": True,
                "assignments": {"backend-engineer": ["service.py"]}}), encoding="utf8")
            import io
            import contextlib
            output = io.StringIO()
            with patch.object(dispatch, "run_agent", return_value=SimpleNamespace(returncode=0, stdout="")) as run,                  patch.object(dispatch, "executable", return_value="native"),                  patch.object(sys, "argv", ["dispatch", "--root", str(root), "--manifest", str(manifest), "--review-only"]),                  contextlib.redirect_stdout(output):
                self.assertEqual(dispatch.main(), 1)
            self.assertEqual(run.call_count, 3)
            self.assertEqual(json.loads(output.getvalue())["outcome"]["action"], "blocked")


if __name__ == "__main__":
    unittest.main()
