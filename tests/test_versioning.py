"""Local release checks using a disposable Git repository."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import versioning


class VersionTests(unittest.TestCase):
    def test_release_requires_matching_clean_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            def git(*args):
                subprocess.run(["git", *args], cwd=root, capture_output=True, check=True)
            git("init")
            (root / "VERSION").write_text("1.2.3\n", encoding="utf-8")
            git("add", "VERSION")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-m", "Fixture")
            git("tag", "v1.2.3")
            with self.assertRaises(ValueError):
                versioning.release_tag(root, "v1.2.4")
            archive = versioning.package(root, "v1.2.3", root / "artifacts")
            checksum = archive.with_suffix(".zip.sha256").read_text().split()[0]
            self.assertEqual(checksum, hashlib.sha256(archive.read_bytes()).hexdigest())
            with zipfile.ZipFile(archive) as z:
                self.assertIn("opencode-software-factory-1.2.3/VERSION", z.namelist())
            with self.assertRaises(ValueError):
                versioning.package(root, "v1.2.3", root / "artifacts")
            (root / "VERSION").write_text("1.2.4-dev\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                versioning.release_tag(root, "v1.2.4-dev")

    def test_invalid_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for value in ("01.2.3", "1.2", "1.2.3-..", "latest"):
                (root / "VERSION").write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    versioning.version(root)
