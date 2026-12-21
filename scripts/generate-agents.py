#!/usr/bin/env python3
"""Generate the V21 agent files from config/agent-catalog.json.

The catalog is the single source of truth for the roster, ownership, skills,
MCP grants and role contracts. Permissions are composed from an explicit
profile so a role cannot silently gain a broad grant:

  director    read-only coordination; edit, shell, execute and unlisted tools denied
  implementer assigned writable paths only; shell asks; subagents denied
  reviewer    read-only; no writable tree; subagents denied
  verifier    read-only; approved test commands ask; no edits
  maintainer  factory edits ask and require assignment; no self-grants

Ordered-rule discipline (last match wins): the catch-all deny is first, then
read access, then tool grants, then broad shell ask, then narrow shell denials,
then edit ownership allows, and finally the sensitive-path denies.

Usage: python scripts/generate-agents.py [--check]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from factory_policy import (ROOT, catalog_agents, expand_write_pattern,
                            ownership_conflicts)

AGENTS_DIR = ROOT / ".opencode" / "agents"

# Pure analysis roles get no shell at all; everything else asks per command.
SHELL_DENY = {
    "research-triager", "domain-analyst", "solution-architect", "design-reviewer",
    "requirements-analyst", "api-contract-reviewer", "accessibility-reviewer",
    "design-researcher", "migration-reviewer", "dependency-reviewer",
    "routing-evaluator", "policy-auditor", "run-analyst", "release-reviewer",
}

PUSH_DENIES = ["git push*", "git -C * push*", "git -c * push*", "git --* push*"]
DESTRUCTIVE_ASKS = ["Remove-Item *", "rm *", "rmdir *", "del *", "erase *",
                    "git rm *", "git clean *", "git branch -D *",
                    "*Remove-Item *", "* rm *"]


def q(text: str) -> str:
    escaped = str(text).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def rule(action: str, resource: str, effect: str) -> list[str]:
    # Always quote: an unquoted YAML "*" is an alias token and breaks the whole
    # agents directory load (observed: project agents silently fell back to global).
    return [f"  - action: {q(action)}", f"    resource: {q(resource)}", f"    effect: {effect}"]


def permission_block(agent: dict, all_agents: list[dict]) -> list[str]:
    aid, profile = agent["id"], agent["profile"]
    lines: list[str] = []
    add = lambda *r: lines.extend(rule(*r))

    add("*", "*", "deny")
    add("read", "*", "allow")
    add("glob", "*", "allow")
    add("grep", "*", "allow")
    add("read", "*.env", "ask")
    add("read", "*.env.*", "ask")

    add("subagent", "*", "deny")
    if profile == "director":
        for child in sorted(a["id"] for a in all_agents if a["id"] != aid):
            add("subagent", child, "allow")
        add("question", "*", "allow")
        add("webfetch", "*", "allow")
        add("websearch", "*", "allow")
        add("todowrite", "*", "allow")
        add("todoread", "*", "allow")

    add("skill", "*", "deny")
    for skill in agent.get("skills", []):
        add("skill", skill, "allow")
    for tool in agent.get("mcp_tools", []):
        add(tool, "*", "allow")

    add("external_directory", "*", "ask")

    if profile == "director":
        add("edit", "*", "deny")
        add("shell", "*", "deny")
        # Owner decision: publishing is the one shell action the Director may
        # REQUEST. It stays an interactive ask (never allow) and every other
        # shell command remains denied.
        for command in PUSH_DENIES:
            add("shell", command, "ask")
        add("execute", "*", "deny")
        return lines

    if aid in SHELL_DENY:
        add("shell", "*", "deny")
    else:
        add("shell", "*", "ask")
        for command in PUSH_DENIES:
            add("shell", command, "deny")
        add("shell", "*deploy*", "ask")
        add("shell", "* deploy*", "ask")
        add("shell", "deploy*", "ask")
        add("shell", "terraform apply*", "ask")
        add("shell", "kubectl apply*", "ask")
        add("shell", "docker push*", "ask")
        add("shell", "npm publish*", "ask")
        add("shell", "vercel --prod*", "ask")
        for command in DESTRUCTIVE_ASKS:
            add("shell", command, "ask")

    add("edit", "*", "deny")
    for path in agent.get("write_paths", []):
        effect = "ask" if profile == "maintainer" else "allow"
        for pattern in expand_write_pattern(path):
            add("edit", pattern, effect)
    for pattern in ["*.env", "*.env.*", ".git/*", "*/.git/*",
                    ".opencode/opencode.jsonc", "*/.opencode/opencode.jsonc",
                    # Dot segments could otherwise resolve into another owner's tree.
                    "*..*"]:
        add("edit", pattern, "deny")
    return lines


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
    lines += permission_block(agent, all_agents)
    lines += ["---", body(agent)]
    return "\n".join(lines)


def main() -> int:
    agents = catalog_agents()
    ordered = [a for a in json.loads((ROOT / "config" / "agent-catalog.json").read_text(encoding="utf-8"))["agents"]]
    problems = []
    if len(ordered) != 36 or len(agents) != 36:
        problems.append(f"catalog must contain exactly 36 agents, got {len(ordered)}")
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
        if stale or extras:
            print(f"FAIL  stale={stale} unexpected={extras}")
            return 1
        print(f"PASS  {len(ordered)} generated agent files match the catalog")
        return 0
    print(f"wrote {len(ordered)} agent files from config/agent-catalog.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
