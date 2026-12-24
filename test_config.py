"""Structural checks for the project-local V23 profile. No network or credentials required."""

import json
import re
import unittest
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEAM = json.loads((ROOT / "config/team.json").read_text(encoding="utf-8"))
REVIEWERS = [entry for entry in TEAM if entry["kind"] == "review"]
ROLES = {"orchestrator"} | {entry["id"] for entry in TEAM}
WRITERS = {entry["id"] for entry in TEAM if entry["kind"] in {"code", "documents"}}
SKILLS = {
    "task-planning", "parallel-work", "product-spec", "architecture-design",
    "tdd", "project-verification", "code-review", "visual-design", "motion-design",
    "performance-baseline", "security-review", "instruction-evaluation", "find-skills",
}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    if not match:
        raise AssertionError(f"Missing frontmatter: {path}")
    return match.group(1), text[match.end():]


def permission_rules(header):
    """Read the restricted action/resource/effect format used by these agent files."""
    pattern = (
        r'(?m)^\s*- action:\s*["\']?([^"\'\r\n]+)["\']?\s*\r?\n'
        r'\s*resource:\s*["\']?([^"\'\r\n]+)["\']?\s*\r?\n'
        r'\s*effect:\s*(allow|ask|deny)\s*$'
    )
    return [(action.strip(), resource.strip(), effect) for action, resource, effect in re.findall(pattern, header)]


def effect_for(rules, action, resource):
    effect = None
    for action_pattern, resource_pattern, candidate in rules:
        if fnmatchcase(action, action_pattern) and fnmatchcase(resource, resource_pattern):
            effect = candidate
    return effect


class ConfigurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "opencode.json").read_text(encoding="utf-8"))

    def test_integrations(self):
        servers = self.config["mcp"]["servers"]
        self.assertEqual(set(servers), {"github", "context7", "firecrawl", "markitdown", "supermemory"})
        for name, server in servers.items():
            with self.subTest(server=name):
                self.assertIn(server["type"], {"local", "remote"})
                if server["type"] == "remote":
                    self.assertTrue(server["url"].startswith("https://"))
                else:
                    self.assertTrue(isinstance(server["command"], list) and server["command"])
                for value in server.get("headers", {}).values():
                    self.assertRegex(value, r"^(?:Bearer )?\{env:[A-Z0-9_]+\}$")

    def test_provider_is_not_overridden(self):
        for key in ("model", "provider", "providers"):
            self.assertNotIn(key, self.config)
        self.assertEqual(self.config.get("default_agent"), "orchestrator")

    def test_default_and_role_boundaries(self):
        baseline = [(r["action"], r["resource"], r["effect"]) for r in self.config["permissions"]]
        self.assertEqual(self.config["subagent_depth"], 1)
        self.assertEqual(effect_for(baseline, "subagent", "unknown"), "deny")
        self.assertEqual(effect_for(baseline, "shell", "anything"), "deny")
        self.assertEqual(effect_for(baseline, "read", ".env"), "deny")
        for role in ROLES:
            header, _ = frontmatter(ROOT / ".opencode" / "agents" / f"{role}.md")
            rules = baseline + permission_rules(header)
            with self.subTest(role=role):
                self.assertEqual(effect_for(rules, "read", ".env"), "deny")
                self.assertEqual(effect_for(rules, "external_directory", "/outside"), "deny")
                if role not in WRITERS | {"orchestrator"}:
                    self.assertEqual(effect_for(rules, "edit", "src/example.ts"), "deny")
                if role == "coder":
                    for path in ("AGENTS.md", "scripts/tasks.py", "scripts/install.py", "opencode.json"):
                        self.assertEqual(effect_for(rules, "edit", path), "deny")

    def test_agent_discovery_and_child_boundary(self):
        self.assertEqual(len(TEAM), 20)
        self.assertEqual(len(ROLES), 21)
        self.assertGreaterEqual(len(REVIEWERS), 10)
        files = list((ROOT / ".opencode" / "agents").glob("*.md"))
        self.assertEqual({p.stem for p in files}, ROLES)
        for path in files:
            with self.subTest(role=path.stem):
                header, body = frontmatter(path)
                self.assertIn("description:", header)
                self.assertTrue(body.strip())
                self.assertIn("find-skills", body)
                rules = permission_rules(header)
                self.assertTrue(rules, "Missing permission rules")
                self.assertIn("mode: primary" if path.stem == "orchestrator" else "mode: subagent", header)
                for role in ROLES | {"general", "explore", "unknown"}:
                    expected = "allow" if path.stem == "orchestrator" and role in ROLES - {"orchestrator"} else "deny"
                    self.assertEqual(effect_for(rules, "subagent", role), expected, role)

    def test_skill_discovery(self):
        files = list((ROOT / ".opencode" / "skills").glob("*/SKILL.md"))
        self.assertEqual({p.parent.name for p in files}, SKILLS)
        for path in files:
            with self.subTest(skill=path.parent.name):
                header, body = frontmatter(path)
                self.assertRegex(header, rf"(?m)^name:\s*{re.escape(path.parent.name)}\s*$")
                self.assertIn("description:", header)
                self.assertTrue(body.strip())


if __name__ == "__main__":
    unittest.main()
