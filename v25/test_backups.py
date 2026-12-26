import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

import factory
from backups import MARKER, retention


class BackupTests(unittest.TestCase):
    def test_preview_and_explicit_cleanup_preserve_legacy_and_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            allowed = {"factory-v25/factory.py"}
            paths = []
            for i in range(4):
                path = root / (" .factory-v25-backup-" + str(i)).strip()
                path.mkdir()
                (path / "index.json").write_text(json.dumps({"factory-v25/factory.py": False}))
                if i < 3:
                    (path / MARKER).write_text(json.dumps({"format": 25, "state": "complete"}))
                os.utime(path, (100 + i, 100 + i))
                paths.append(path)
            unknown = root / ".factory-v25-backup-unknown"
            unknown.mkdir()
            (unknown / "index.json").write_text('{"unexpected": true}')
            with contextlib.redirect_stdout(io.StringIO()):
                retention(root, allowed, factory.safe_path, keep=2)
                self.assertTrue(all(p.exists() for p in paths))
                retention(root, allowed, factory.safe_path, keep=2, apply=True)
            self.assertFalse(paths[0].exists())
            self.assertTrue(all(p.exists() for p in paths[1:]))
            self.assertTrue(unknown.exists())
            with self.assertRaises(ValueError):
                retention(root, allowed, factory.safe_path, keep=1)

    def test_repeat_install_creates_no_backup(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(tmp).resolve() / "profile"
            factory.install(root, True)
            before = set(root.glob(".factory-v25-backup-*"))
            factory.install(root, True)
            self.assertEqual(before, set(root.glob(".factory-v25-backup-*")))


if __name__ == "__main__":
    unittest.main()
