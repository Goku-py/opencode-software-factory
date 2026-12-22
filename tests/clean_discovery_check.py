#!/usr/bin/env python3
"""Structural assertion for CI clean-environment agent discovery.

Reads the JSON emitted by ``opencode --standalone debug agents`` and validates
REGISTERED AGENT IDS against the V22 routing manifest - never against arbitrary
text. A historical name mentioned inside an agent's prompt or description is not
a registered agent and must not fail the check.

Usage: python tests/clean_discovery_check.py [agents.json]
With no argument it runs ``opencode --standalone debug agents`` itself.
Exit 0 = all 33 V22 agents registered, no engineering-manager id, sole V22 primary.
Exit 1 = a real discovery mismatch. Exit 2 = BLOCKED (binary/standalone/JSON
unavailable) - never a silent skip.
OpenCode's own built-in agents are preserved and reported, not rejected.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEGACY = "engineering-manager"
EXPECTED_COUNT = 33


def expected_agents():
    routing = ROOT / "config" / "generated" / "agent-routing.json"
    if routing.is_file():
        return sorted(json.loads(routing.read_text(encoding="utf-8"))["agents"])
    catalog = ROOT / "config" / "source" / "agent-catalog.json"
    return sorted(a["id"] for a in json.loads(catalog.read_text(encoding="utf-8"))["agents"])


def discovery_json(argv):
    """Return (data_text, error). Reads a file when given, else runs the CLI."""
    if len(argv) == 2:
        try:
            return Path(argv[1]).read_text(encoding="utf-8-sig"), None
        except OSError as exc:
            return None, f"cannot read {argv[1]}: {exc}"
    exe = shutil.which("opencode")
    if not exe:
        return None, "opencode executable not found on PATH"
    try:
        proc = subprocess.run([exe, "--standalone", "debug", "agents"],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"opencode --standalone debug agents could not run: {exc}"
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-3:])
        return None, f"opencode --standalone debug agents exited {proc.returncode}: {tail}"
    return proc.stdout, None


def main(argv):
    if len(argv) > 2:
        print("usage: python tests/clean_discovery_check.py [agents.json]")
        return 2
    text, error = discovery_json(argv)
    if error is not None:
        print(f"BLOCKED clean discovery: {error}")
        return 2
    try:
        data = json.loads(text)
    except ValueError as exc:
        # Tolerate a log preamble around the JSON array, but never invent rows.
        start, end = text.find("["), text.rfind("]")
        if start == -1 or end <= start:
            print(f"BLOCKED clean discovery: output is not JSON ({exc})")
            return 2
        try:
            data = json.loads(text[start:end + 1])
        except ValueError as inner:
            print(f"BLOCKED clean discovery: output is not JSON ({inner})")
            return 2
    if not isinstance(data, list) or not all(isinstance(a, dict) for a in data):
        print(f"FAIL discovery output is not a list of agent objects (got {type(data).__name__})")
        return 1
    ids = [a.get("id") for a in data]
    if not all(isinstance(i, str) for i in ids):
        print("FAIL an agent entry has no string id")
        return 1
    expected = expected_agents()
    if len(expected) != EXPECTED_COUNT:
        print(f"FAIL expected {EXPECTED_COUNT} V22 agents from the manifest, got {len(expected)}")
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
        print(f"FAIL sole V22 primary expected ['factory-director'], got {primaries}")
        return 1
    extras = sorted(set(ids) - set(expected))
    matched = len(set(expected) & set(ids))
    print(f"clean-env discovery OK: registered={len(ids)} expected={len(expected)} "
          f"matched={matched}, no {LEGACY} id, sole V22 primary; "
          f"OpenCode built-in/other ids preserved: {extras}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
