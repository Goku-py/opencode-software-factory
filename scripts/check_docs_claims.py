#!/usr/bin/env python3
"""Check factual claims in the active documentation against config/.

Expected values are read from config/source/versions.json and
config/source/agent-catalog.json - never hardcoded here.

Active docs: docs/**/*.md (excluding docs/history/, docs/architecture/v21.md
and docs/getting-started/migration-v20-v21.md), plus README.md and CHANGELOG.md.

Checks per line:
  * agent counts ("36 agents", "32 subagents"/"specialists", "N primary"),
  * configuration/installer version claims and the release artifact name,
  * old flat configuration paths,
  * retired agent IDs presented as current (allowed in mapping/history prose).

Prints ``file:line: message`` for every mismatch. Exit 0 = clean, 1 = mismatch,
2 = unreadable source.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = ROOT / "config" / "source" / "versions.json"
CATALOG = ROOT / "config" / "source" / "agent-catalog.json"
EXCLUDED = {Path("docs/architecture/v21.md"), Path("docs/architecture/v20.md"),
            Path("docs/getting-started/migration-v20-v21.md")}
OLD_PATH_NAMES = [
    "versions.json",
    "agent-catalog.json",
    "opencode.template.json",
    "agent-routing.json",
    "component-manifest.json",
    "dependencies.json",
]
CURRENT_PARENTS = ("config/source/", "config/generated/")
RETIRED = ["domain-analyst", "prompt-engineer", "benchmark-engineer", "model-evaluator",
           "skill-maintainer", "run-analyst", "design-researcher"]
# A retired ID is allowed when the line is clearly mapping or history prose.
HISTORY = re.compile(
    r"->|→|merged|merge|retired|retire|absorbed|superseded|replaced|mapping|mapped|"
    r"archive|archived|was |former|formerly|history|historical|no longer|renamed|"
    r"v20|v21|origin|absorb|source|moved|move|migrated|migration", re.I)


def load_expected() -> dict:
    versions = json.loads(VERSIONS.read_text(encoding="utf-8"))
    agents = json.loads(CATALOG.read_text(encoding="utf-8"))["agents"]
    return {
        "agents": len(agents),
        "subagents": sum(1 for a in agents if a.get("mode") == "subagent"),
        "primary": sum(1 for a in agents if a.get("mode") == "primary"),
        "configuration": versions["configuration"],
        "installer": versions["installer"],
        "artifact": versions["artifact"],
        "ids": [a["id"] for a in agents],
    }


def active_docs() -> list[Path]:
    docs = []
    for path in sorted((ROOT / "docs").rglob("*.md")):
        rel = path.relative_to(ROOT)
        if "history" in rel.parts or rel in EXCLUDED:
            continue
        docs.append(path)
    for name in ("README.md", "CHANGELOG.md"):
        path = ROOT / name
        if path.is_file():
            docs.append(path)
    return docs


COUNTERFACTUAL = re.compile(r"\bwould\b|rejected|counterfactual|hypothetical|alternative", re.I)


def _old_path_problems(line: str) -> list[str]:
    """Flag only the old flat locations, never config/source/ or config/generated/."""
    text = line.replace("\\", "/")
    problems = []
    for name in OLD_PATH_NAMES:
        for match in re.finditer(rf"(?<![\w.-]){re.escape(name)}", text):
            directory = text[:match.start()].rsplit("/", 1)[0] + "/" if "/" in text[:match.start()] else ""
            if any(directory.endswith(parent) for parent in CURRENT_PARENTS):
                continue
            if directory == "config/" or (name == "dependencies.json" and directory == ""):
                problems.append(f"old flat config path {directory}{name}")
    return problems


def claims(line: str, expected: dict, changelog: bool = False) -> list[str]:
    problems = []
    if not COUNTERFACTUAL.search(line):
        for match in re.finditer(r"\b(\d+)\s+agents\b", line, re.I):
            if int(match.group(1)) != expected["agents"]:
                problems.append(f"agent count {match.group(1)} != {expected['agents']}")
        for match in re.finditer(r"\b(\d+)\s+(?:specialists|subagents)\b", line, re.I):
            if int(match.group(1)) != expected["subagents"]:
                problems.append(f"specialist/subagent count {match.group(1)} != {expected['subagents']}")
        for match in re.finditer(r"\b(\d+)\s+primary\b", line, re.I):
            if int(match.group(1)) != expected["primary"]:
                problems.append(f"primary count {match.group(1)} != {expected['primary']}")
    for match in re.finditer(r"opencode-software-factory-V\d+-\d+\.\d+\.\d+", line):
        if match.group(0) != expected["artifact"]:
            problems.append(f"artifact {match.group(0)} != {expected['artifact']}")
    for match in re.finditer(r"configuration[^\n]{0,60}?\bV\d+\b", line, re.I):
        found = re.search(r"V\d+", match.group(0))
        if found and found.group(0) != expected["configuration"]:
            problems.append(f"configuration {found.group(0)} != {expected['configuration']}")
    # Only the factory installer counts: dependency tables also say "installer".
    if re.search(r"factory|configuration|release|artifact|\bVERSION\b", line, re.I):
        for match in re.finditer(r"installer[^\n]{0,60}?(\d+\.\d+\.\d+)", line, re.I):
            if match.group(1) != expected["installer"]:
                problems.append(f"installer {match.group(1)} != {expected['installer']}")
    if not (changelog and HISTORY.search(line)):
        problems += _old_path_problems(line)
    for rid in RETIRED:
        if not re.search(rf"\b{re.escape(rid)}\b", line):
            continue
        # Mapping rows name a retired ID next to a current one; history prose
        # names the transition explicitly. Only a lone retired ID is "current".
        others = [other for other in RETIRED + expected["ids"] if other != rid]
        mapped = any(re.search(rf"\b{re.escape(other)}\b", line) for other in others)
        if not mapped and not HISTORY.search(line):
            problems.append(f"retired agent id {rid} presented as current")
    return problems


def current_changelog_section(lines: list[str]) -> list[str]:
    """Only the newest CHANGELOG section can make current claims; older entries are history."""
    seen = 0
    for index, line in enumerate(lines):
        if line.startswith("## "):
            seen += 1
            if seen == 2:
                return lines[:index]
    return lines


def main() -> int:
    try:
        expected = load_expected()
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"FAIL  cannot read config sources: {exc}")
        return 2
    mismatches = 0
    for path in active_docs():
        rel = path.relative_to(ROOT).as_posix()
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        if path.name == "CHANGELOG.md":
            lines = current_changelog_section(lines)
        for number, line in enumerate(lines, 1):
            for problem in claims(line, expected, changelog=path.name == "CHANGELOG.md"):
                print(f"{rel}:{number}: {problem}")
                mismatches += 1
    print(f"\n{'PASS docs claims match config' if not mismatches else str(mismatches) + ' doc claim mismatch(es)'}"
          f"  expected: {expected['agents']} agents / {expected['subagents']} subagents / "
          f"{expected['configuration']} / {expected['installer']}")
    return 0 if not mismatches else 1


if __name__ == "__main__":
    sys.exit(main())
