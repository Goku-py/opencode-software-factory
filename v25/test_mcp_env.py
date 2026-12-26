import tempfile
from pathlib import Path
import unittest
from mcp_env import child_environment, key_status


class EnvironmentTests(unittest.TestCase):
    def test_precedence_and_no_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, ".env").write_text(
                "GITHUB_TOKEN=local\nFIRECRAWL_API_KEY=$(echo unsafe)\n", encoding="utf8")
            env = child_environment(directory, {"GITHUB_TOKEN": "existing"}, config_dir=directory)
            self.assertEqual(env["GITHUB_TOKEN"], "existing")
            self.assertEqual(key_status(env)["FIRECRAWL_API_KEY"], "unresolved")
            self.assertEqual(key_status(env)["CONTEXT7_API_KEY"], "missing")

    def test_profile_is_independent_of_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile, project = root / "profile", root / "project"
            profile.mkdir()
            project.mkdir()
            (profile / ".env").write_text("GITHUB_TOKEN=profile-fake\n", encoding="utf8")
            (project / ".env").write_text("GITHUB_TOKEN=project-fake\n", encoding="utf8")
            env = child_environment(project, {"OPENCODE_CONFIG_DIR": str(profile)})
            self.assertEqual(env["GITHUB_TOKEN"], "profile-fake")
            self.assertEqual((project / ".env").read_text(encoding="utf8"), "GITHUB_TOKEN=project-fake\n")
            env = child_environment(project, {"OPENCODE_CONFIG_DIR": str(profile), "GITHUB_TOKEN": "process-fake"})
            self.assertEqual(env["GITHUB_TOKEN"], "process-fake")
