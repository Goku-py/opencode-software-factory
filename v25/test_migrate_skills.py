import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import factory
import migrate_skills


class MigrateSkillsTests(unittest.TestCase):
    def test_preserves_conflicting_skill_and_copies_other_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source, target = root / "legacy", root / "standard"
            source.mkdir()
            target.mkdir()
            (root / "external-skills.json").write_text(json.dumps({
                "one": {"id": "one"}, "two": {"id": "two"}}))
            entries = {}
            for skill in ("one", "two"):
                name = f"skills/{skill}/SKILL.md"
                path = source / name
                path.parent.mkdir(parents=True)
                path.write_text(skill)
                entries[name] = factory.digest(path.read_bytes())
            manifest = source / "factory-v25/external-manifest.json"
            manifest.parent.mkdir()
            manifest.write_text(json.dumps(entries))
            custom = target / "skills/one/SKILL.md"
            custom.parent.mkdir(parents=True)
            custom.write_text("user")
            with patch.object(factory, "ROOT", root), contextlib.redirect_stdout(io.StringIO()):
                migrate_skills.migrate(source, target)
                self.assertFalse((target / "skills/two/SKILL.md").exists())
                migrate_skills.migrate(source, target, True)
                migrate_skills.migrate(source, target, True)
            self.assertEqual(custom.read_text(), "user")
            self.assertEqual((target / "skills/two/SKILL.md").read_text(), "two")
            self.assertEqual(set(json.loads((target / "factory-v25/external-manifest.json").read_text())),
                             {"skills/two/SKILL.md"})
