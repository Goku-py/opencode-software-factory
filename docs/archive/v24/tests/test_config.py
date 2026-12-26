"""Structural checks for the project-local V23 profile. No network or credentials required."""

import json
import re
import subprocess
import sys
import unittest
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEAM = json.loads((ROOT / "config/team.json").read_text(encoding="utf-8"))
REVIEWERS = [entry for entry in TEAM if entry["kind"] == "review"]
ROLES = {"orchestrator"} | {entry["id"] for entry in TEAM}
WRITERS = {entry["id"] for entry in TEAM if entry["kind"] in {"code", "documents"}}
LEGACY_SPECIALISTS = {
    "coder", "frontend-coder", "editor", "researcher", "web-researcher", "designer",
    "architect", "debugger", "test-engineer", "reviewer", "integration-reviewer",
    "regression-reviewer", "security-reviewer", "data-reviewer", "performance-checker",
    "accessibility-reviewer", "visual-reviewer", "api-reviewer", "reliability-reviewer",
    "dependency-reviewer",
}
SKILLS = {
    "task-planning", "parallel-work", "product-spec", "architecture-design",
    "tdd", "project-verification", "code-review", "visual-design", "motion-design",
    "performance-baseline", "security-review", "instruction-evaluation", "find-skills",
}
SENSITIVE_PATHS = (
    ".env", ".env.production", "nested/.env", "nested/.env.production",
    ".git/config", "nested/.git/config", ".ssh/id_rsa", "nested/.ssh/id_rsa",
    ".aws/credentials", "nested/.aws/credentials",
    ".azure/accessTokens.json", "nested/.azure/accessTokens.json",
    ".config/gcloud/credentials.db", "nested/.config/gcloud/credentials.db",
    ".gnupg/private-keys-v1.d", "nested/.gnupg/private-keys-v1.d",
    ".docker/config.json", "nested/.docker/config.json",
    ".kube/config", "nested/.kube/config",
    "secrets/app.json", "nested/secrets/app.json",
    "credential-store", "nested/credential-store",
    "client-secret.txt", "nested/client-secret.txt",
    "api_token.json", "nested/api_token.json", "service-account.json",
    "nested/oauth.json", ".token", "nested/client.credentials",
    "id_rsa", "nested/id_rsa-prod", "id_ed25519", "nested/id_ed25519_sk",
    "id_ecdsa", "nested/id_ecdsa_sk", "id_dsa", "nested/id_dsa_sk",
    "kubeconfig", "nested/kubeconfig-prod", "nested/.kube/config",
    "server.pem", "nested/server.pem", "private.key", "nested/private.key",
    "identity.p12", "nested/identity.p12", "identity.pfx", "nested/identity.pfx",
    ".npmrc", "nested/.npmrc", ".pypirc", "nested/.pypirc",
    ".netrc", "nested/.netrc",
    ".docker/config.json", "nested/.docker/config.json",
    ".config/gh/hosts.yml", "nested/.config/gh/hosts.yml",
    ".config/helm/registry/config.json", "nested/.config/helm/registry/config.json",
    ".config/containers/auth.json", "nested/.config/containers/auth.json",
    "client.crt", "nested/client.crt", "server.cer", "nested/server.cer",
    "truststore.jks", "nested/truststore.jks", "identity.p8", "nested/identity.p8",
    "vault-token", "nested/vault-token", ".vault-token", "nested/.vault-token",
    "authorized_keys", "nested/authorized_keys",
    "known_hosts", "nested/known_hosts",
    ".secret", "nested/.secret", ".api_token", "nested/.api_token",
    "client.secret.json", "nested/client.secret.json",
    "app.secret.json", "nested/app_secret.json", "my-api-token.txt",
    "nested/client.oauth.json", ".service-account.json",
    "nested/service-account-prod.json",
    "oauth-client.json", "nested/client_credentials.json",
    "server.pem", "nested/server.key", "nested/identity.p12",
    "nested/identity.pfx", "nested/client.crt", "nested/server.cer",
    "nested/truststore.jks", "nested/identity.p8",
    ".config/app.json", "nested/.config/app.json", "nested/.aws/profile",
)
READABLE_CREDENTIAL_WORD_NEIGHBORS = (
    "tokenizer.ts", "secretary-handbook.md", "production.env.example", "foo.env",
    "auth.json", "registry.json", "nested/auth.json", "nested/registry.json", "nested/service-tokenizer.ts",
    "nested/secretary-handbook.md",
    "nested/mysecretary.md", "nested/authors.json", "nested/registry-notes.json",
)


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


def rules_for(path):
    header, _ = frontmatter(path)
    return permission_rules(header)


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
        # Static base-policy source check only; OpenCode matching and permission
        # precedence are NOT_TESTED.
        for resource in SENSITIVE_PATHS:
            with self.subTest(policy="base", sensitive_path=resource):
                self.assertEqual(effect_for(baseline, "read", resource), "deny")
        for resource in READABLE_CREDENTIAL_WORD_NEIGHBORS:
            with self.subTest(policy="base", readable_neighbor=resource):
                self.assertNotEqual(effect_for(baseline, "read", resource), "deny")
        for role in ROLES:
            header, _ = frontmatter(ROOT / ".opencode" / "agents" / f"{role}.md")
            rules = baseline + permission_rules(header)
            with self.subTest(role=role):
                for resource in SENSITIVE_PATHS:
                    with self.subTest(role=role, sensitive_path=resource):
                        self.assertEqual(effect_for(rules, "read", resource), "deny")
                for resource in READABLE_CREDENTIAL_WORD_NEIGHBORS:
                    with self.subTest(role=role, readable_neighbor=resource):
                        self.assertNotEqual(effect_for(rules, "read", resource), "deny")
                self.assertEqual(effect_for(rules, "external_directory", "/outside"), "deny")
                if role not in WRITERS | {"orchestrator"}:
                    self.assertEqual(effect_for(rules, "edit", "src/example.ts"), "deny")
                if role == "coder":
                    for path in ("AGENTS.md", "scripts/tasks.py", "scripts/install.py", "opencode.json"):
                        self.assertEqual(effect_for(rules, "edit", path), "deny")

    def test_builtin_plan_build_remain_available(self):
        for builtin in ("plan", "build"):
            with self.subTest(agent=builtin):
                self.assertFalse(self.config.get("agents", {}).get(builtin, {}).get("disabled", False))

    def test_only_orchestrator_has_scoped_dispatch_route(self):
        baseline = [(r["action"], r["resource"], r["effect"]) for r in self.config["permissions"]]
        orchestrator_rules = baseline + rules_for(ROOT / ".opencode/agents/orchestrator.md")
        self.assertEqual(effect_for(orchestrator_rules, "subagent", "unknown"), "deny")
        self.assertEqual(effect_for(orchestrator_rules, "v23_dispatch", "*"), "allow")

        for role in ROLES - {"orchestrator"}:
            with self.subTest(role=role):
                rules = baseline + rules_for(ROOT / ".opencode" / "agents" / f"{role}.md")
                self.assertEqual(effect_for(rules, "subagent", "unknown"), "deny")
                self.assertNotEqual(effect_for(rules, "v23_dispatch", "*"), "allow")
        # Structural policy only: runtime child-session permission semantics are NOT_TESTED.

    def test_child_read_deny_patterns_cover_sensitive_credentials(self):
        # Executes the project helper to inspect its generated policy data only.
        # This is not an OpenCode permission-engine test; runtime semantics are NOT_TESTED.
        result = subprocess.run(
            ["node", "--input-type=module", "-e",
             "import {childPermissions} from './scripts/v23_dispatch.mjs'; "
             "console.log(JSON.stringify(childPermissions([], null)))"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        child_rules = json.loads(result.stdout)
        patterns = [rule["resource"] for rule in child_rules
                    if rule["action"] == "read" and rule["effect"] == "deny"]
        self.assertTrue(patterns, "No generated child read-deny patterns found")
        for resource in SENSITIVE_PATHS:
            with self.subTest(action="child read", resource=resource):
                self.assertTrue(any(fnmatchcase(resource, pattern) for pattern in patterns),
                                f"No child read deny glob covers {resource}")
        for resource in READABLE_CREDENTIAL_WORD_NEIGHBORS:
            with self.subTest(action="child readable neighbor", resource=resource):
                self.assertFalse(any(fnmatchcase(resource, pattern) for pattern in patterns),
                                 f"Child deny glob overblocks ordinary file {resource}")
        for action in ("read", "glob", "grep"):
            self.assertTrue(any(rule["action"] == action and rule["effect"] == "deny"
                                and fnmatchcase("client.oauth.json", rule["resource"])
                                for rule in child_rules),
                            f"No generated {action} deny covers dot-delimited credential name")

    def test_writer_edit_is_deny_by_default_and_reviewers_maintainers_are_read_only(self):
        baseline = [(r["action"], r["resource"], r["effect"]) for r in self.config["permissions"]]
        writers = {entry["id"] for entry in TEAM if entry["kind"] in {"code", "documents"}}
        reviewers = {entry["id"] for entry in TEAM if entry["kind"] == "review"}
        maintainers = {entry["id"] for entry in TEAM if entry["kind"] in {"research", "design", "planning", "diagnosis"}}
        self.assertTrue(writers)
        self.assertTrue(reviewers)
        self.assertTrue(maintainers)
        by_id = {entry["id"]: entry for entry in TEAM}
        for role in writers:
            with self.subTest(writer=role):
                rules = baseline + rules_for(ROOT / ".opencode" / "agents" / f"{role}.md")
                self.assertEqual(effect_for(rules, "edit", "src/example.py"), "deny")
                kind = by_id[role]["kind"]
                self.assertEqual(effect_for(rules, "edit", "src/assigned.py"), "deny")
        for role in reviewers | maintainers:
            with self.subTest(read_only=role):
                rules = baseline + rules_for(ROOT / ".opencode" / "agents" / f"{role}.md")
                self.assertEqual(effect_for(rules, "edit", "src/example.py"), "deny")

    def test_agent_discovery_and_child_boundary(self):
        ids = [entry["id"] for entry in TEAM]
        specialist_ids = set(ids)
        self.assertEqual(len(TEAM), 24, "Expected 24 specialists plus orchestrator")
        self.assertEqual(len(set(ids)), 24)
        self.assertTrue(LEGACY_SPECIALISTS <= specialist_ids)
        self.assertEqual(len(specialist_ids - LEGACY_SPECIALISTS), 4, "Expected four added role IDs")
        self.assertEqual(len(ROLES), 25)
        files = list((ROOT / ".opencode" / "agents").glob("*.md"))
        self.assertEqual({p.stem for p in files}, ROLES)
        self.assertEqual(len(WRITERS & set(ids)), sum(entry["kind"] in {"code", "documents"} for entry in TEAM))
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
                    self.assertEqual(effect_for(rules, "subagent", role), "deny", role)

    def test_generated_agent_definitions_match_catalog(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/sync_team.py")],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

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
