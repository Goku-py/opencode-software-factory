#!/usr/bin/env python3
"""Structural assertion for the CI clean-environment agent discovery.

Reads the JSON emitted by ``opencode --standalone debug agents`` and validates
REGISTERED AGENT IDS - never arbitrary text. A historical name mentioned inside
an agent's prompt or description (e.g. factory-director's retirement note) is
not a registered agent and must not fail the check.

Usage: python tests/clean_discovery_check.py <agents.json>
Exit 0 = all 15 V19 agents registered, no engineering-manager id, sole V19 primary.
OpenCode's own built-in agents are preserved and reported, not rejected.
"""
import json
import sys
from pathlib import Path

V19_AGENTS = [
    "factory-director", "frontend-specialist", "backend-specialist", "principal-reviewer",
    "chief-architect", "research-scientist", "qa-lead", "creative-director",
    "security-officer", "platform-ops", "performance-engineer", "ml-scientist",
    "ai-systems-architect", "data-pipeline-engineer", "intelligence-analyst",
]
LEGACY = "engineering-manager"


def main(argv):
    if len(argv) != 2:
        print("usage: python tests/clean_discovery_check.py <agents.json>")
        return 2
    try:
        data = json.loads(Path(argv[1]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"FAIL discovery output unreadable ({type(exc).__name__})")
        return 1
    if not isinstance(data, list) or not all(isinstance(a, dict) for a in data):
        print(f"FAIL discovery output is not a list of agent objects (got {type(data).__name__})")
        return 1
    ids = [a.get("id") for a in data]
    if not all(isinstance(i, str) for i in ids):
        print("FAIL an agent entry has no string id")
        return 1
    missing = sorted(set(V19_AGENTS) - set(ids))
    if missing:
        print(f"FAIL missing in clean discovery: {missing}")
        return 1
    if LEGACY in ids:
        print(f"FAIL legacy manager registered in clean env: {LEGACY}")
        return 1
    primaries = sorted(a["id"] for a in data if a.get("mode") == "primary" and a.get("id") in V19_AGENTS)
    if primaries != ["factory-director"]:
        print(f"FAIL sole V19 primary expected ['factory-director'], got {primaries}")
        return 1
    extras = sorted(set(ids) - set(V19_AGENTS))
    print(f"clean-env discovery OK: {len(V19_AGENTS)} V19 ids registered, no {LEGACY} id, "
          f"sole V19 primary; OpenCode built-in/other ids preserved: {extras}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
