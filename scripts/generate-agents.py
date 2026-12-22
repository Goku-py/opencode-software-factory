#!/usr/bin/env python3
"""Generate the agent files from config/source/agent-catalog.json.

The catalog supplies the roster, ownership intents, skills, MCP grants and role
contracts. Every permission rule is emitted by factory_policy from
config/policy/*.json - this script holds no rule literals. The same emitter
fills the permissions section of config/generated/opencode.template.json from
config/policy/global.json, leaving the MCP and plugin sections untouched.

Ordered-rule discipline (last match wins) is implemented in
factory_policy.agent_permission_rules.

Usage: python scripts/generate-agents.py [--check]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from config_paths import generated, source
from factory_policy import (ROOT, agent_permission_rules, catalog_agents,
                            global_permission_rules, ownership_conflicts)
from version_info import configuration

AGENTS_DIR = ROOT / ".opencode" / "agents"
TEMPLATE = generated("opencode.template.json")
CATALOG = source("agent-catalog.json")
PERMISSIONS_BLOCK = re.compile(r'(?ms)^  "permissions": \[\n.*?^  \],\n')
CONFIGURATION_FIELD = re.compile(r'(?m)^(\s*"configuration":\s*)"[^"]*"')


def q(text: str) -> str:
    escaped = str(text).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def rule(action: str, resource: str, effect: str) -> list[str]:
    # Always quote: an unquoted YAML "*" is an alias token and breaks the whole
    # agents directory load (observed: project agents silently fell back to global).
    return [f"  - action: {q(action)}", f"    resource: {q(resource)}", f"    effect: {effect}"]


def permission_block(agent: dict) -> list[str]:
    """Every rule for one agent, emitted from config/policy by factory_policy."""
    lines: list[str] = []
    for action, resource, effect in agent_permission_rules(agent["id"]):
        lines.extend(rule(action, resource, effect))
    return lines


def render_permissions(rules: list[tuple[str, str, str]]) -> str:
    """The template's permissions array, formatted like the checked-in file."""
    lines = ['  "permissions": [']
    for index, (action, resource, effect) in enumerate(rules):
        comma = "," if index < len(rules) - 1 else ""
        lines.append(f'    {{ "action": {q(action)}, "resource": {q(resource)}, '
                     f'"effect": {q(effect)} }}{comma}')
    lines.append("  ],")
    return "\n".join(lines) + "\n"


def sync_catalog_version(check: bool) -> list[str]:
    """Keep the catalog's configuration field derived from config/source/versions.json."""
    text = CATALOG.read_text(encoding="utf-8")
    updated, count = CONFIGURATION_FIELD.subn(
        lambda match: match.group(1) + q(configuration()), text, count=1)
    if count != 1:
        return ["could not locate the configuration field in config/source/agent-catalog.json"]
    if check:
        return [] if updated == text else \
            ["config/source/agent-catalog.json configuration is not derived from config/source/versions.json"]
    if updated != text:
        CATALOG.write_text(updated, encoding="utf-8", newline="\n")
    return []


def sync_template(check: bool) -> list[str]:
    """Write (or, for --check, verify) template permissions from global.json.

    Only the permissions array is replaced; the MCP and plugin sections are
    left byte-for-byte untouched.
    """
    text = TEMPLATE.read_text(encoding="utf-8")
    updated, count = PERMISSIONS_BLOCK.subn(lambda _: render_permissions(global_permission_rules()),
                                           text, count=1)
    if count != 1:
        return ["could not locate the permissions block in config/generated/opencode.template.json"]
    if check:
        return [] if updated == text else \
            ["config/generated/opencode.template.json permissions drift from config/policy/global.json"]
    if updated != text:
        TEMPLATE.write_text(updated, encoding="utf-8", newline="\n")
    return []


def body(agent: dict) -> str:
    aid, title, profile = agent["id"], agent["title"], agent["profile"]
    skills = agent.get("skills", [])
    out = [f"# {title}", "", agent["description"], "", "## Role contract", "",
           f"- **Inputs:** {agent['inputs']}.",
           f"- **Owns:** {agent['owns']}.",
           f"- **Output:** {agent['output']}.",
           f"- **Verification:** {agent['verification']}.",
           f"- **Escalation:** {agent['escalation']}.",
           f"- **Not responsible for:** {agent['not_responsible']}.", "",
           "## Decision procedure", ""]
    out += [f"{i}. {step}" for i, step in enumerate(agent["decision_procedure"], 1)]
    out += ["", "## Acceptance gate", "", agent["acceptance_gate"], "",
            "## Access and skills", "", f"Access: {agent['access']}",
            "Skills are lazy: load only what the current task needs"
            + (": " + ", ".join(f"`{s}`" for s in skills) + "." if skills else "; none are declared."),
            "", "## Handoff", "", f"Hand off to: {agent['handoff']}.", "",
            "## Execution", ""]
    if profile == "director":
        out += [
            "Coordinate only. This role never edits a file, runs a shell command or uses Code",
            "Mode execute. Every requested change is assigned to an owner, launched through the",
            "native `subagent` tool, and integrated from the child's verified result. If no",
            "permitted specialist can take the work, report a blocker instead of implementing it",
            "yourself. Keep one integration owner and non-overlapping writable areas.",
            "Bound retries: stop an identical failure without new evidence and reassess.",
            "Report actual child session IDs, outputs and check statuses; never invent a result.",
            "",
            "## Execution modes",
            "",
            "Classify before acting and reclassify when evidence changes; never downgrade to skip a gate.",
            "",
            "- **QUICK** - one owner, clear and reversible: inspect, assign, run a targeted check, report.",
            "- **STANDARD** - ordinary feature or fix: resolve material uncertainty, write acceptance",
            "  criteria, assign scoped work, verify, review when warranted, integrate, report.",
            "- **EXTENDED** - cross-service, ambiguous or high-risk: specification, dependency-ordered",
            "  tickets, scoped implementation, independent review, integration, retrospective.",
            "",
            "Permission, security, global-config and installer changes are never QUICK.",
            "",
            "## Task contract",
            "",
            "For STANDARD and EXTENDED work record before implementation: objective, scope,",
            "acceptance criteria, dependencies, risk, owner, verification and stop conditions.",
            "Keep it proportionate - a short list for STANDARD, a checked-in document for EXTENDED.",
            "Group related failures by root cause, keep one integration owner, and start at most",
            "one worker for QUICK, two for STANDARD and four for EXTENDED until measurements justify more.",
            "",
            "## Dispatch",
            "",
            "1. Inspect the request and repository with read-only tools; identify independent work,",
            "   dependencies, acceptance checks and non-overlapping write scopes.",
            "2. Launch each independent ready task immediately with the native `subagent` tool and",
            "   retain its session ID; never wait for one child before launching the next.",
            "3. Continue coordination while children run: consume completions, inspect artifacts,",
            "   unblock dependents and route valid findings back to their owner.",
            "4. Retry a failed child at most once with new evidence or a changed condition; stop an",
            "   identical failure and reassess. Report unresolved failures as blockers.",
            "5. Report actual child session IDs, outputs and check statuses. Claim parallelism only",
            "   from timing evidence; never invent a delegation result.",
        ]
    elif profile == "implementer":
        out += [
            "Edit only the paths assigned by the Director. Ask the Director to resolve overlapping",
            "ownership before writing. Shell execution asks for approval per command; a shell can",
            "modify files even when edit is denied, so treat an approved command as a write.",
            "Report changed files, commands, exit codes and blockers. Do not launch subagents.",
            "Do not weaken a check to make a failure disappear.",
        ]
    elif profile == "verifier":
        out += [
            "Do not edit files. Reproduce the behavior, run only approved checks, and record the",
            "actual command, revision and result. Use `passed`, `failed`, `skipped`, `blocked` or",
            "`not_applicable` distinctly; a skipped check is never passed. Report defects to the",
            "Director and never fabricate a runtime result from a static check.",
        ]
    elif profile == "maintainer":
        out += [
            "Factory edits require an explicit assignment and ask for approval. Keep the baseline",
            "and the candidate, evaluate on held-out cases, and never grant yourself permissions or",
            "weaken a test to obtain a passing result. A human reviews every promoted change.",
        ]
    else:
        out += [
            "Read-only review. Do not edit files. Run only approved checks when they are needed and",
            "report findings with locations, impact and evidence. Request fixes through the",
            "Director; never rewrite the implementation yourself.",
        ]
    if profile == "director":
        autonomy = [
            "Evaluate the request, assign every change to an owner, inspect child evidence and run",
            "only coordination checks. Route failures back to the responsible owner and",
            "repeat verification until the acceptance criteria pass on the integrated revision",
            "or a real blocker remains. Use judgment for routine decisions without requesting",
            "supervision. Report unresolved failures accurately.",
        ]
    else:
        autonomy = [
            "Evaluate the code, implement the assigned change, run relevant checks, fix failures and",
            "repeat verification until the acceptance criteria pass or a real blocker remains. Use",
            "judgment for routine decisions without requesting supervision. Report unresolved failures",
            "accurately.",
        ]
    out += [
        "", "## Autonomous work and approvals", "",
        *autonomy, "",
        "Obtain explicit user approval before deleting files, data, branches or other resources,",
        "including deletions through shell commands or scripts. Describe the exact deletion scope",
        "and wait for a reply. Auto-accept is never user approval. For plan approval, present a",
        "formal plan and wait for explicit approval before implementation. For routine tasks",
        "without a formal plan, proceed independently. External publication and deployment remain",
        "outside the default task scope.", "",
        "For push, deployment, deletion and sensitive environment-file access, obtain explicit user",
        "approval before acting. Auto-accept does not count as approval.",
    ]
    return "\n".join(out) + "\n"


def render(agent: dict, all_agents: list[dict]) -> str:
    lines = ["---", f"description: {q(agent['description'])}", f"mode: {agent['mode']}",
             "permissions:"]
    lines += permission_block(agent)
    lines += ["---", body(agent)]
    return "\n".join(lines)


def main() -> int:
    agents = catalog_agents()
    ordered = [a for a in json.loads(CATALOG.read_text(encoding="utf-8"))["agents"]]
    problems = []
    if not ordered or len(ordered) != len(agents):
        problems.append(f"catalog agents must be unique and non-empty, got {len(ordered)} entries / {len(agents)} ids")
    if sum(1 for a in ordered if a["mode"] == "primary") != 1:
        problems.append("catalog must contain exactly one primary agent")
    conflicts = ownership_conflicts(agents)
    if conflicts:
        problems.append(f"overlapping writable ownership: {conflicts}")
    if problems:
        print("FAIL  " + "; ".join(problems))
        return 1
    stale = []
    for agent in ordered:
        path = AGENTS_DIR / f"{agent['id']}.md"
        text = render(agent, ordered)
        if "--check" in sys.argv:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        else:
            AGENTS_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    if "--check" in sys.argv:
        extras = sorted(p.name for p in AGENTS_DIR.glob("*.md")
                        if p.stem not in agents)
        derived_problems = sync_template(check=True) + sync_catalog_version(check=True)
        if stale or extras or derived_problems:
            print(f"FAIL  stale={stale} unexpected={extras} {derived_problems}")
            return 1
        print(f"PASS  {len(ordered)} generated agent files match the catalog")
        return 0
    derived_problems = sync_template(check=False) + sync_catalog_version(check=False)
    if derived_problems:
        print("FAIL  " + "; ".join(derived_problems))
        return 1
    print(f"wrote {len(ordered)} agent files from config/source/agent-catalog.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
