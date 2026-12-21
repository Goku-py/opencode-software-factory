#!/usr/bin/env python3
"""Structural assertion for CI clean-environment agent discovery.

Reads the JSON emitted by ``opencode --standalone debug agents`` and validates
REGISTERED AGENT IDS against the V21 routing manifest - never against arbitrary
text. A historical name mentioned inside an agent's prompt or description is not
a registered agent and must not fail the check.

Usage: python tests/clean_discovery_check.py <agents.json>
Exit 0 = all 36 V21 agents registered, no engineering-manager id, sole V21 primary.
OpenCode's own built-in agents are preserved and reported, not rejected.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEGACY = "engineering-manager"


def expected_agents():
    routing = ROOT / "config" / "agent-routing.json"
    if routing.is_file():
        return sorted(json.loads(routing.read_text(encoding="utf-8"))["agents"])
    catalog = ROOT / "config" / "agent-catalog.json"
    return sorted(a["id"] for a in json.loads(catalog.read_text(encoding="utf-8"))["agents"])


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
    expected = expected_agents()
    if len(expected) != 36:
        print(f"FAIL expected 36 V21 agents from the manifest, got {len(expected)}")
        return 1
    missing = sorted(set(expected) - set(ids))
    if missing:
        print(f"FAIL missing in clean discovery: {missing}")
        return 1
    if LEGACY in ids:
        print(f"FAIL legacy manager registered in clean env: {LEGACY}")
        return 1
    primaries = sorted(a["id"] for a in data if a.get("mode") == "primary" and a.get("id") in expected)
    if primaries != ["factory-director"]:
        print(f"FAIL sole V21 primary expected ['factory-director'], got {primaries}")
        return 1
    extras = sorted(set(ids) - set(expected))
    print(f"clean-env discovery OK: {len(expected)} V21 ids registered, no {LEGACY} id, "
          f"sole V21 primary; OpenCode built-in/other ids preserved: {extras}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
