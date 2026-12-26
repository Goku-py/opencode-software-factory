"""Disposable V25 installer tests; never target the user's profile."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import factory
from catalog import ROLES, SKILLS


class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name) / "profile"

    def quiet(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def test_inventory_and_skill_references(self):
        self.assertEqual(len(ROLES), len({r[0] for r in ROLES}))
        for _, _, skills, _ in ROLES:
            self.assertTrue(set(skills) <= SKILLS.keys())

    def test_preview_install_doctor_repeat(self):
        self.assertEqual(self.quiet(factory.install, self.target), 0)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.quiet(factory.install, self.target, True), 0)
        config = json.loads((self.target / "opencode.json").read_text(encoding="utf8"))
        self.assertIn(str((self.target / "skills").resolve()), config["skills"])
        self.assertEqual(self.quiet(factory.doctor, self.target), 0)
        changes, conflicts = factory.plan(self.target)
        self.assertFalse(changes)
        self.assertFalse(conflicts)
        self.assertEqual(self.quiet(factory.install, self.target, True), 0)

    def test_custom_files_and_settings_preserved(self):
        self.target.mkdir()
        config = self.target / "opencode.jsonc"
        config.write_text('{ // comment\n "model": "user-choice",\n}', encoding="utf-8")
        self.assertEqual(self.quiet(factory.install, self.target, True), 0)
        self.assertEqual(factory.parse_jsonc(config.read_text())["model"], "user-choice")
        agent = self.target / "agents/creative-director.md"
        agent.write_text("user customization", encoding="utf-8")
        self.assertEqual(self.quiet(factory.install, self.target, True), 1)
        self.assertEqual(agent.read_text(), "user customization")
        self.assertEqual(self.quiet(factory.doctor, self.target), 1)

    def test_existing_key_file_is_never_overwritten(self):
        self.target.mkdir()
        key_file = self.target / ".env"
        key_file.write_text("GITHUB_TOKEN=disposable-test\n", encoding="utf8")
        self.assertEqual(self.quiet(factory.install, self.target, True), 0)
        self.assertEqual(key_file.read_text(encoding="utf8"), "GITHUB_TOKEN=disposable-test\n")

    def test_failure_restores_previous_files(self):
        real_write = factory.write_atomic
        def fail_once(path, data):
            if path == self.target / "agents/frontend-engineer.md":
                raise OSError("simulated write failure")
            return real_write(path, data)
        with patch.object(factory, "write_atomic", side_effect=fail_once):
            with self.assertRaises(OSError):
                self.quiet(factory.install, self.target, True)
        self.assertFalse((self.target / "agents/orchestrator.md").exists())

    def test_rejects_source_overlap(self):
        with self.assertRaises(ValueError):
            factory.plan(factory.ROOT)

    def test_default_target_ignores_legacy_override(self):
        base = Path(self.tmp.name).resolve()
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": str(base),
                                    "OPENCODE_CONFIG_DIR": str(base / "opencode-v24")}):
            self.assertEqual(factory.target_path(), base / "opencode")
            self.assertEqual(factory.target_path(self.target), self.target.absolute())

    def test_canonical_temporary_path(self):
        root = Path(self.tmp.name).resolve()
        factory.safe_path(root / "new" / "file.txt")
        with self.assertRaises(ValueError):
            factory.safe_path(root / "new" / ".." / "file.txt")

    @unittest.skipUnless(sys.platform == "darwin", "macOS system aliases")
    def test_macos_system_temp_aliases(self):
        for alias, canonical in ((Path("/var"), Path("/private/var")),
                                 (Path("/tmp"), Path("/private/tmp"))):
            with self.subTest(alias=alias):
                temp_parent = alias / "tmp" if alias.name == "var" else alias
                with tempfile.TemporaryDirectory(dir=temp_parent) as directory:
                    original = Path(directory)
                    expected = canonical / original.relative_to(alias)
                    self.assertEqual(factory.canonical_system_path(original), expected)
                    factory.safe_path(original / "new.txt")
                    factory.safe_path(expected / "new.txt")
                    with patch.object(factory, "ROOT", expected):
                        with self.assertRaisesRegex(ValueError, "overlaps source"):
                            factory.plan(original / "child")

    def test_rejects_user_symlinks_and_hardlinks(self):
        root = Path(self.tmp.name).resolve()
        outside = root / "outside"
        outside.mkdir()
        (outside / "file.txt").write_text("original", encoding="utf8")
        link = root / "linked"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Directory symlinks unavailable")
        with self.assertRaises(ValueError):
            factory.safe_path(link / "file.txt")
        with self.assertRaises(ValueError):
            factory.safe_path(link / "new.txt")
        dangling = root / "dangling"
        dangling.symlink_to(root / "missing")
        with self.assertRaises(ValueError):
            factory.safe_path(dangling)

    def test_rejects_hardlinked_file(self):
        root = Path(self.tmp.name).resolve()
        source = root / "original"
        source.write_text("original", encoding="utf8")
        link = root / "hardlink"
        try:
            os.link(source, link)
        except (OSError, NotImplementedError):
            self.skipTest("Hard links unavailable")
        with self.assertRaises(ValueError):
            factory.safe_path(link)

    def test_link_skills_preserves_configuration(self):
        self.target.mkdir()
        config = self.target / "opencode.json"
        config.write_text(json.dumps({"model": "chosen", "skills": ["existing"]}), encoding="utf8")
        self.assertEqual(self.quiet(factory.link_skills, self.target, True), 0)
        data = json.loads(config.read_text(encoding="utf8"))
        self.assertEqual(data["model"], "chosen")
        self.assertEqual(data["skills"], ["existing", str((self.target / "skills").resolve())])
        self.assertEqual(self.quiet(factory.link_skills, self.target, True), 0)

    def test_opencode_discovery_when_available(self):
        exe = shutil.which("opencode.cmd") if os.name == "nt" else None
        exe = exe or shutil.which("opencode")
        if not exe:
            self.skipTest("OpenCode unavailable")
        self.quiet(factory.install, self.target, True)
        home = Path(self.tmp.name) / "home"
        home.mkdir()
        project = Path(self.tmp.name) / "project"
        project.mkdir()
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP")
               if k in os.environ}
        for k in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                  "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
            env[k] = str(home)
        env["OPENCODE_CONFIG_DIR"] = str(self.target)
        result = subprocess.run([exe, "--standalone", "--log-level", "none", "debug", "agents"],
                                cwd=project, env=env, capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr[:1000])
        agents = {a["id"]: a for a in json.loads(result.stdout)}
        self.assertTrue({r[0] for r in ROLES} <= agents.keys())
        self.assertEqual(agents["orchestrator"]["mode"], "primary")
        self.assertEqual(self.quiet(factory.doctor, self.target, True), 0)


if __name__ == "__main__":
    unittest.main()
