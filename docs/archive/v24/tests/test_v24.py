"""Disposable tests for V24 installation and project services."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        # macOS temporary paths can start with the /var symlink.
        self.home = Path(self.temp.name).resolve()
        overrides = {"USERPROFILE": str(self.home), "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"), "OPENCODE_CONFIG_DIR": str(self.home / ".config/opencode")}
        for key, value in overrides.items():
            previous = os.environ.get(key)
            os.environ[key] = value
            def restore(name=key, old=previous):
                if old is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = old
            self.addCleanup(restore)

    def test_global_preview_apply_idempotence_rollback(self):
        target = self.home / ".config/opencode"
        writes = install.plan(target, True)
        self.assertFalse(target.exists())
        self.assertFalse(install.safety.key_directory().exists())
        target.mkdir(parents=True)
        (target / "opencode.jsonc").write_text('{ // preserve\n "model": "example/model"\n}', encoding="utf-8")
        writes = install.plan(target, True)
        archive = self.home / "private.zip"
        install.apply(target, True, writes, archive)
        self.assertFalse(install.plan(target, True))
        self.assertIn("// preserve", (target / "opencode.jsonc").read_text())
        changed = target / "agents/coder.md"
        changed.write_text("user edit", encoding="utf-8")
        install.rollback(archive, target, True, True)
        self.assertEqual(changed.read_text(), "user edit")
        self.assertIn("// preserve", (target / "opencode.jsonc").read_text())

    def test_project_conflict_and_failed_write(self):
        target = self.home / "project"
        target.mkdir()
        writes = install.plan(target, False)
        replace = os.replace
        calls = 0
        def fail_once(src, dst):
            nonlocal calls
            calls += 1
            if calls == 3:
                raise OSError("fixture failure")
            return replace(src, dst)
        with patch.object(install.os, "replace", side_effect=fail_once):
            with self.assertRaises(OSError):
                install.apply(target, False, writes, self.home / "backup.zip")
        self.assertFalse(any(p.is_file() for p in target.rglob("*")))
        (target / ".opencode/agents").mkdir(parents=True, exist_ok=True)
        (target / ".opencode/agents/coder.md").write_text("custom", encoding="utf-8")
        with self.assertRaises(ValueError):
            install.plan(target, False)

    def test_manifest_tampering_and_private_backup_failure(self):
        target = self.home / "project"
        target.mkdir()
        writes = install.plan(target, False)
        with patch.object(install.safety, "secure_file", side_effect=OSError("ACL failure")):
            with self.assertRaises(OSError):
                install.apply(target, False, writes, self.home / "failed.zip")
        self.assertFalse((self.home / "failed.zip").exists())
        self.assertFalse(any(target.rglob("*")))
        install.apply(target, False, install.plan(target, False), self.home / "good.zip")
        manifest = target / ".opencode/factory-runtime/install-manifest.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["files"][".opencode/agents/coder.md"] = "0" * 64
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            install.plan(target, False)

    def test_explicit_v23_migration(self):
        target = self.home / "project"
        (target / ".opencode/plugins").mkdir(parents=True)
        (target / ".opencode/agents").mkdir()
        (target / ".opencode/plugins/v23-dispatch.js").write_bytes(
            (ROOT / ".opencode/plugins/v23-dispatch.js").read_bytes())
        (target / ".opencode/agents/orchestrator.md").write_bytes(
            (ROOT / ".opencode/agents/orchestrator.md").read_bytes())
        (target / "opencode.json").write_bytes((ROOT / "opencode.json").read_bytes())
        with self.assertRaises(ValueError):
            install.plan(target, False)
        writes = install.plan(target, False, True)
        install.apply(target, False, writes, self.home / "migration.zip", True)
        config = json.loads((target / "opencode.json").read_text(encoding="utf-8"))
        self.assertIn("-v23-scoped-dispatch", config["plugins"])
        self.assertTrue((target / ".opencode/plugins/v23-dispatch.js").exists())
        self.assertFalse(install.plan(target, False))

    def test_jsonc_conflict_and_paths(self):
        value, _ = install.config_text('{"url":"https://example.test", /* note */ "a": [1,],}')
        self.assertEqual(value["a"], [1])
        with self.assertRaises(ValueError):
            install.safety.checked_chain(self.home / "missing" / ".." / "bad") if False else install.safety.project_target(str(ROOT))


if __name__ == "__main__":
    unittest.main()
