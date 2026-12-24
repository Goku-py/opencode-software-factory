"""Check task skill staging without network access."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import task_skills as skills


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class TaskSkillTests(unittest.TestCase):
    def test_stage_and_clean_preserve_modified_files(self):
        body = b"---\nname: sample\ndescription: Example skill\n---\n"
        license_text = b"Example license"
        tree = [
            {"type": "blob", "mode": "100644", "path": "skills/sample/SKILL.md", "sha": blob(body), "size": len(body)},
            {"type": "blob", "mode": "100644", "path": "LICENSE", "sha": blob(license_text)},
        ]

        def api(path):
            return {"sha": "a" * 40} if "/commits/" in path else {"tree": tree, "truncated": False}

        def request(url, limit):
            return license_text if url.endswith("/LICENSE") else body

        with tempfile.TemporaryDirectory() as temporary, patch.object(skills, "ROOT", Path(temporary)), \
                patch.object(skills, "api", side_effect=api), patch.object(skills, "request", side_effect=request):
            manifest = skills.stage("T1", "example/repo", "sample")
            folder = Path(manifest["path"])
            self.assertEqual((folder / "SKILL.md").read_bytes(), body)
            self.assertTrue((folder / "V23-UPSTREAM-LICENSE.txt").exists())
            (folder / "SKILL.md").write_text("changed", encoding="utf-8")
            with self.assertRaises(ValueError):
                skills.clean("T1", "sample")
            (folder / "SKILL.md").write_bytes(body)
            skills.clean("T1", "sample")
            self.assertFalse(folder.exists())

    def test_rejects_unsafe_names_and_symlinks(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(skills, "ROOT", Path(temporary)):
            with self.assertRaises(ValueError):
                skills.cache_path("../outside", "sample")
            tree = [{"type": "blob", "mode": "120000", "path": "skills/sample/SKILL.md"}]
            with patch.object(skills, "api", side_effect=[{"sha": "a" * 40}, {"tree": tree}]):
                with self.assertRaises(ValueError):
                    skills.stage("T1", "example/repo", "sample")


if __name__ == "__main__":
    unittest.main()
