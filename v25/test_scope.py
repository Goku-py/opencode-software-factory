import tempfile
from pathlib import Path
import unittest

from scope import overlay


class ScopeTests(unittest.TestCase):
    def test_exact_assignment_and_denied_shell(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rules = overlay(root, {"frontend-engineer": ["src/page.tsx"]})["agents"]["frontend-engineer"]["permissions"]
            self.assertEqual(rules[0], {"action": "edit", "resource": "*", "effect": "deny"})
            self.assertTrue(any(r["resource"] == "src/page.tsx" and r["effect"] == "allow" for r in rules))
            self.assertTrue(any(r["action"] == "shell" and r["effect"] == "deny" for r in rules))

    def test_rejects_unsafe_and_overlapping_files(self):
        with tempfile.TemporaryDirectory() as directory:
            for path in ("../outside", ".env", "src/*.ts", "private.key", "/absolute"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    overlay(directory, {"frontend-engineer": [path]})
            with self.assertRaises(ValueError):
                overlay(directory, {"frontend-engineer": ["a.ts"], "backend-engineer": ["a.ts"]})

    def test_reviewers_cannot_receive_write_grants(self):
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            overlay(directory, {"visual-qa": ["report.md"]})
