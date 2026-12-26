import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import cli_checks
import factory
from permission_probe import permission_error


class CliChecksTests(unittest.TestCase):
    def test_readme_setup_prompt_matches_source(self):
        root = Path(__file__).resolve().parents[1]
        prompt = (root / "prompt.md").read_text(encoding="utf-8").split("\n", 1)[1].strip()
        readme = (root / "README.md").read_text(encoding="utf-8")
        start = readme.index("```text\n") + len("```text\n")
        end = readme.index("\n```", start)
        self.assertEqual(readme[start:end], prompt)

    def test_missing_key_strict_and_redacted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "opencode.json").write_text(json.dumps({
                "mcp": {"servers": {"example": {"type": "remote",
                "headers": {"Authorization": "Bearer {env:FIRECRAWL_API_KEY}"}}}}}))
            with patch.dict(os.environ, {}, clear=True), patch.object(Path, "cwd", return_value=root), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli_checks.check_configuration(root, factory.parse_jsonc, True), 1)
            self.assertIn("FIRECRAWL_API_KEY", out.getvalue())
            self.assertNotIn("Bearer", out.getvalue())

    def test_invalid_config_and_environment_are_actionable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "opencode.json").write_text('{"secret": "private-value",')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertGreater(cli_checks.check_configuration(root, factory.parse_jsonc), 0)
            self.assertIn("CONFIG_READ", out.getvalue())
            self.assertNotIn("private-value", out.getvalue())

    def test_invalid_cli_flags(self):
        result = subprocess.run([sys.executable, "-B", str(Path(factory.__file__)),
                                 "install", "--strict"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_stable_repository_entrypoint_preview(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "profile"
            result = subprocess.run(
                [sys.executable, "-B", str(root / "scripts/factory.py"),
                 "install", "--target", str(target)],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn("Preview only", result.stdout)
            self.assertFalse(target.exists())

    def test_runtime_rule_mismatch_fails(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertGreater(cli_checks.check_runtime_rules({}), 0)

    def test_permission_error_requires_tool_evidence(self):
        event = {"type": "tool_use", "part": {"tool": "patch", "state": {
            "status": "error", "error": "Permission denied: edit"}}}
        self.assertTrue(permission_error(json.dumps(event)))
        event["part"]["state"]["error"] = "Invalid patch"
        self.assertFalse(permission_error(json.dumps(event)))


if __name__ == "__main__":
    unittest.main()
