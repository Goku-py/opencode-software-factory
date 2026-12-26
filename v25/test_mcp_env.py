import tempfile
from pathlib import Path
import unittest
from mcp_env import child_environment, key_status, config_directory, standard_config_directory


class EnvironmentTests(unittest.TestCase):
    def test_legacy_override_uses_standard_profile_without_copying_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            standard, legacy = base / "opencode", base / "opencode-v24"
            standard.mkdir()
            legacy.mkdir()
            (standard / ".env").write_text("GITHUB_TOKEN=standard-fake\n", encoding="utf8")
            (legacy / ".env").write_text("GITHUB_TOKEN=legacy-fake\n", encoding="utf8")
            env = {"XDG_CONFIG_HOME": str(base), "OPENCODE_CONFIG_DIR": str(legacy)}
            self.assertEqual(standard_config_directory(env), standard)
            self.assertEqual(config_directory(env), standard)
            child = child_environment(base / "project", env)
            self.assertEqual(child["OPENCODE_CONFIG_DIR"], str(standard))
            self.assertEqual(child["GITHUB_TOKEN"], "standard-fake")
            self.assertEqual((legacy / ".env").read_text(), "GITHUB_TOKEN=legacy-fake\n")
            env["OPENCODE_CONFIG_DIR"] = str(base / "custom")
            self.assertEqual(config_directory(env), base / "custom")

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
