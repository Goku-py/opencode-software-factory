#!/usr/bin/env python3
"""Validate the 33-role factory repo.

Checks structure, the catalog-to-agent generation contract, semantic permission
contracts resolved with last-match-wins, ownership disjointness, routing
completeness, version discipline, lazy skill discovery and secret hygiene.

Usage: python scripts/validate.py [--agents-live]
  --agents-live additionally reads `opencode debug agents` (the real merged
  policy incl. global rules and the runtime default allow) and probes effective
  decisions. It proves the loaded policy, not a live tool denial.
Exit 0 = pass, 1 = fail. One PASS/FAIL line per check.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from factory_policy import (ROOT, catalog_agents, classify_shell, classify_write_path,
                            effective, load_catalog, ownership_conflicts, parse_rules)
from version_info import configuration, installer

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok:
        fails.append(name)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


def strip_jsonc(text):
    return "\n".join(line for line in text.splitlines() if not line.strip().startswith("//"))


REQUIRED_FILES = [
    "AGENTS.md", "README.md", "VERSION", ".opencode/opencode.jsonc",
    "config/source/agent-catalog.json", "config/generated/agent-routing.json", "config/source/versions.json",
    "config/source/skills.inventory.json", "config/source/improvement-registry.json",
    "scripts/factory_policy.py", "scripts/generate-agents.py", "scripts/dispatch_plan.py",
    "scripts/improvement_registry.py", "scripts/verify.py", "scripts/verify_project.py",
    "scripts/install.py", "scripts/rollback.py", "scripts/backup-config.py",
    "tests/roster_regression.py", "tests/permission_regression.py",
    "tests/dispatch_regression.py", "tests/improvement_regression.py",
    "docs/architecture/v21.md", "docs/getting-started/migration-v20-v21.md",
    "docs/architecture/agent-catalog.md", "docs/architecture/dispatch-and-ownership.md",
    "docs/architecture/self-improvement.md", "docs/reference/skill-catalog.md",
    "docs/integrations/mcp-auth.md", "docs/architecture/routing.md",
    "docs/architecture/agent-capabilities.md", "docs/architecture/orchestration.md",
    "docs/architecture/overview.md", "docs/getting-started/recovery.md",
    "docs/engineering/verification.md", "docs/engineering/workflow.md",
    "CHANGELOG.md", "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md",
    ".github/workflows/ci.yml",
]
for rel in REQUIRED_FILES:
    check(f"exists: {rel}", (ROOT / rel).is_file())

# --- project config --------------------------------------------------------
cfg = None
try:
    cfg = json.loads(strip_jsonc(read(".opencode/opencode.jsonc")))
    check("project opencode.jsonc parses as JSONC", True)
except Exception as exc:
    check("project opencode.jsonc parses as JSONC", False, repr(exc))
if cfg is not None:
    check("no model field (user selection preserved)", "model" not in cfg)
    check("default_agent is factory-director", cfg.get("default_agent") == "factory-director")
    check("no mcp duplication in project config", "mcp" not in cfg)

# --- version discipline ----------------------------------------------------
versions, manifest = {}, {}
try:
    versions = json.loads(read("config/source/versions.json"))
    check("config/source/versions.json parses", True)
    check(f"configuration version is {configuration()}",
          versions.get("configuration") == configuration())
    check("VERSION mirrors the installer version",
          read("VERSION").strip() == installer(),
          f"VERSION={read('VERSION').strip()!r} installer={installer()!r}")
    check("release artifact name matches configuration + installer",
          versions.get("artifact") ==
          f"opencode-software-factory-{configuration()}-{installer()}")
except Exception as exc:
    check("config/source/versions.json parses", False, repr(exc))
try:
    manifest = json.loads(read("config/generated/component-manifest.json"))
    check("component manifest parses", True)
    check("component manifest configuration matches versions.json",
          manifest.get("configuration_version") == configuration())
except Exception as exc:
    check("component manifest parses", False, repr(exc))

# --- catalog and generated roster -----------------------------------------
catalog = {}
try:
    doc = load_catalog()
    agents = catalog_agents()
    catalog = agents
    ordered = doc["agents"]
    check("catalog agents are unique and non-empty",
          bool(ordered) and len(ordered) == len({a["id"] for a in ordered}), str(len(ordered)))
    check("catalog has exactly one primary (factory-director)",
          [a["id"] for a in ordered if a["mode"] == "primary"] == ["factory-director"])
    check("all agent IDs unique", len({a["id"] for a in ordered}) == len(ordered))
    check("all profiles known",
          {a["profile"] for a in ordered} <= {"director", "implementer", "reviewer", "verifier", "maintainer"})
    check("no writable ownership overlaps between different owners",
          not ownership_conflicts(agents), str(ownership_conflicts(agents)))
    required_contract = ["inputs", "owns", "output", "verification", "escalation",
                         "not_responsible", "decision_procedure", "acceptance_gate", "access", "handoff"]
    missing = [f"{a['id']}:{field}" for a in ordered for field in required_contract if not a.get(field)]
    check("every catalog entry has a complete role contract", not missing, str(missing[:6]))
    check("every non-director agent has a handoff target",
          all(a.get("handoff") for a in ordered if a["id"] != "factory-director"))
    check("factory-director has no writable paths",
          not agents["factory-director"]["write_paths"])
    check("write-capable agents are implementers or maintainers",
          all(a["profile"] in {"implementer", "maintainer"}
              for a in ordered if a["write_paths"]))
except Exception as exc:
    check("agent catalog parses", False, repr(exc))
    agents = {}

agent_files = sorted((ROOT / ".opencode" / "agents").glob("*.md"))
check(f"agent directory contains exactly the {len(catalog)} catalog files",
      {p.stem for p in agent_files} == set(catalog), str(sorted({p.stem for p in agent_files} ^ set(catalog))))
primaries = []
for path in agent_files:
    fm = path.read_text(encoding="utf-8", errors="replace").split("---")[1] if path.name else ""
    if re.search(r"(?m)^mode:\s*primary", fm):
        primaries.append(path.name)
check("exactly one primary agent file (factory-director)", primaries == ["factory-director.md"], str(primaries))
check("no model/variant in any agent frontmatter",
      not any(re.search(r"(?m)^(model|variant):", p.read_text(encoding="utf-8")) for p in agent_files))

# --- permission probes on the agent files ---------------------------------
def rules(agent_id):
    return parse_rules(read(f".opencode/agents/{agent_id}.md"))


director = rules("factory-director")
for action, resource in [("edit", "any/file.ts"), ("shell", "git status"),
                         ("execute", "console.log(1)"), ("subagent", "explore"),
                         ("skill", "unknown-skill"), ("github_create_issue", "*")]:
    check(f"factory-director: {action} {resource} denied",
          effective(director, action, resource) == "deny",
          f"got={effective(director, action, resource)}")
check("factory-director: push is an ask, never an allow",
      effective(director, "shell", "git push origin main") == "ask",
      f"got={effective(director, 'shell', 'git push origin main')}")
check("factory-director: other shell stays denied",
      effective(director, "shell", "git status") == "deny")
check("factory-director: read allowed", effective(director, "read", "src/a.ts") == "allow")
check("factory-director: env read asks", effective(director, "read", ".env") == "ask")
check("factory-director: env template read allowed",
      effective(director, "read", ".env.example") == "allow",
      f"got={effective(director, 'read', '.env.example')}")
check("factory-director: env template edit denied",
      effective(director, "edit", ".env.example") == "deny",
      f"got={effective(director, 'edit', '.env.example')}")
check("factory-director: every subagent launchable",
      all(effective(director, "subagent", aid) == "allow" for aid in catalog if aid != "factory-director"))

platform = rules("platform-engineer")
# Owner decision: specialists may run any git command; only actions that delete
# or discard work/history ask. platform-engineer now shares ask_with_git_allow,
# so a plain push is allowed (static rule and runtime classifier agree).
for label, command, expected in [
        ("plain push allowed", "git push origin main", "allow"),
        ("destructive push asks", "git push --force origin main", "ask"),
        ("hard reset asks", "git reset --hard HEAD~1", "ask"),
        ("clean asks", "git clean -fdx", "ask"),
        ("git option before push allowed", "git -c x push", "allow"),
        ("global config allowed", "git config --global core.pager x", "allow")]:
    got = effective(platform, "shell", command)
    check(f"platform-engineer static: {label}", got == expected, f"got={got}")
for label, command, expected in [
        ("plain push permits", "git push origin main", "allow"),
        ("destructive push asks", "git push --force origin main", "ask"),
        ("hard reset asks", "git reset --hard HEAD~1", "ask"),
        ("clean asks", "git clean -fdx", "ask"),
        ("sensitive redirect denied", "git push > .env", "deny")]:
    got = classify_shell(command, "platform-engineer")["effect"]
    check(f"platform-engineer runtime: {label}", got == expected, f"got={got}")

frontend = rules("frontend-engineer")
for label, command, expected in [
        ("plain push allowed", "git push origin main", "allow"),
        ("destructive push asks", "git push --force origin main", "ask"),
        ("hard reset asks", "git reset --hard HEAD~1", "ask"),
        ("clean asks", "git clean -fdx", "ask"),
        ("global config allowed", "git config --global core.pager x", "allow")]:
    got = effective(frontend, "shell", command)
    check(f"frontend-engineer static: {label}", got == expected, f"got={got}")
for label, command, expected in [
        ("plain push permits", "git push origin main", "allow"),
        ("hard reset asks", "git reset --hard HEAD~1", "ask"),
        ("clean asks", "git clean -fdx", "ask")]:
    got = classify_shell(command, "frontend-engineer")["effect"]
    check(f"frontend-engineer runtime: {label}", got == expected, f"got={got}")

for aid, meta in sorted(catalog.items()):
    rs = rules(aid)
    check(f"{aid}: external-directory asks", effective(rs, "external_directory", "*") == "ask")
    check(f"{aid}: env edit denied",
          effective(rs, "edit", ".env") == "deny" and effective(rs, "edit", "sub/.env.local") == "deny")
    check(f"{aid}: env template reads allowed",
          all(effective(rs, "read", t) == "allow"
              for t in (".env.example", ".env.sample", ".env.template")),
          f"got={[effective(rs, 'read', t) for t in ('.env.example', '.env.sample', '.env.template')]}")
    expected_tpl_edit = "ask" if meta["profile"] in {"implementer", "maintainer"} else "deny"
    check(f"{aid}: env template edit {expected_tpl_edit}",
          all(effective(rs, "edit", t) == expected_tpl_edit
              for t in (".env.example", ".env.sample", ".env.template")),
          f"got={[effective(rs, 'edit', t) for t in ('.env.example', '.env.sample', '.env.template')]}")
    check(f"{aid}: no skill wildcard allow",
          not any(a == "skill" and r == "*" and e == "allow" for a, r, e in rs))
    check(f"{aid}: no MCP wildcard allow",
          not any(a.endswith("_*") and e == "allow" for a, r, e in rs))
    check(f"{aid}: no broad edit allow",
          not any(a == "edit" and r == "*" and e == "allow" for a, r, e in rs))
    body = read(f".opencode/agents/{aid}.md")
    contract_fields = ["## Role contract", "**Inputs:**", "**Owns:**", "**Output:**",
                       "**Verification:**", "**Escalation:**", "**Not responsible for:**"]
    check(f"{aid}: role contract rendered",
          all(field in body for field in contract_fields))
    check(f"{aid}: approval and bounded-repair instructions",
          "before deleting" in body and "plan approval" in body and "repeat verification" in body)
    if aid != "factory-director":
        check(f"{aid}: subagent mode", "mode: subagent" in read(f".opencode/agents/{aid}.md"))
        check(f"{aid}: no recursive delegation", effective(rs, "subagent", "factory-director") == "deny")
        check(f"{aid}: no subagent allow of any kind",
              not any(a == "subagent" and e == "allow" for a, r, e in rs))
        if aid not in {"factory-maintainer", "skill-maintainer", "benchmark-engineer",
                       "documentation-engineer", "test-engineer", "integration-engineer",
                       "observability-engineer", "prompt-engineer", "performance-engineer",
                       "ui-state-engineer", "frontend-engineer", "backend-engineer",
                       "data-engineer", "ai-workflow-engineer", "platform-engineer"}:
            check(f"{aid}: no writable tree", effective(rs, "edit", "src/x.ts") == "deny")
    if meta.get("write_paths"):
        first = meta["write_paths"][0]
        probe = first if classify_write_path(first) == "file" else f"{first}/probe.txt"
        expected_own = "ask" if meta["profile"] == "maintainer" else "allow"
        check(f"{aid}: owns {first} ({expected_own})",
              effective(rs, "edit", probe) == expected_own,
              f"got={effective(rs, 'edit', probe)}")
        others = [p for owner, m in catalog.items() if owner != aid for p in m.get("write_paths", [])]
        other = next((p for p in others if not p.startswith(first)), None)
        if other:
            other_probe = other if classify_write_path(other) == "file" else f"{other}/probe.txt"
            check(f"{aid}: does not own {other}", effective(rs, "edit", other_probe) == "deny")
    # Owner decision: every specialist with shell may run git; only destructive
    # actions ask. Reviewers keep deny_all (no shell at all). The Director is
    # handled above (a push asks, everything else is denied).
    if aid != "factory-director":
        if effective(rs, "shell", "git status") == "deny":
            check(f"{aid}: no shell (deny_all)",
                  effective(rs, "shell", "git push origin main") == "deny")
        else:
            check(f"{aid}: plain git push allowed",
                  effective(rs, "shell", "git push origin main") == "allow")
            check(f"{aid}: destructive git asks",
                  effective(rs, "shell", "git reset --hard HEAD~1") == "ask")

# --- routing completeness --------------------------------------------------
try:
    routing = json.loads(read("config/generated/agent-routing.json"))
    routes = routing["agents"]
    check("routing covers exactly the catalog", set(routes) == set(catalog))
    director_route = routes.get("factory-director", {})
    check("only the Director can delegate",
          all(not v.get("can_delegate_to") for k, v in routes.items() if k != "factory-director"))
    check("Director reaches every specialist",
          set(director_route.get("can_delegate_to", [])) == set(catalog) - {"factory-director"})
    check("no route has recursive delegation", not any(v.get("recursive_delegation") for v in routes.values()))
except Exception as exc:
    check("routing manifest parses", False, repr(exc))

# --- skills ----------------------------------------------------------------
try:
    inv = json.loads(read("config/source/skills.inventory.json"))
    core = sorted(s["id"] for s in inv["skills"] if str(s.get("ownership", "")).startswith("CORE"))
    repo_total = inv["reference_environment"]["repo_owned_total"]
    check(f"inventory lists the {repo_total} repo-owned CORE skills", len(core) == repo_total, str(core))
    counted = {}
    for skill in inv["skills"]:
        counted[skill["ownership"]] = counted.get(skill["ownership"], 0) + 1
    check("inventory ownership totals reconcile with its entries",
          counted == inv["primary_ownership_totals"],
          f"counted={counted} declared={inv['primary_ownership_totals']}")
    check("inventory reference total equals its entries",
          sum(counted.values()) == inv["reference_environment"]["total"],
          f"entries={sum(counted.values())} declared={inv['reference_environment']['total']}")
    disk = sorted(p.name for p in (ROOT / ".opencode" / "skills").iterdir() if p.is_dir())
    check("repo skill directories exactly match inventory CORE entries", disk == core)
    known = {s["id"] for s in inv["skills"]}
    unknown = sorted({s for a in catalog.values() for s in a.get("skills", [])} - known)
    check("every granted skill exists in the inventory", not unknown, str(unknown))
    stale_owners = sorted({o for s in inv["skills"] for o in s.get("authorized_agents", [])} - set(catalog))
    check("inventory authorized_agents reference only catalog IDs", not stale_owners, str(stale_owners))
    for skill in core:
        text = read(f".opencode/skills/{skill}/SKILL.md")
        check(f"{skill}: lazy + name matches directory",
              "opencode/autoinvoke: false" in text and re.search(rf"(?m)^name:\s*{skill}\s*$", text) is not None)
    if manifest:
        check("component manifest bundled skills match the inventory",
              sorted(manifest.get("skills", {}).get("bundled", [])) == core)
        check("component manifest reports every catalog agent",
              manifest.get("agents", {}).get("total") == len(catalog),
              f"manifest={manifest.get('agents', {}).get('total')} catalog={len(catalog)}")
except Exception as exc:
    check("skill inventory parses", False, repr(exc))

# --- secret hygiene --------------------------------------------------------
PATTERN = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,}|(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})", re.I)
hits = []
for path in ROOT.rglob("*"):
    if (path.is_file() and path.suffix.lower() in {".md", ".py", ".json", ".jsonc", ".yml", ".mjs", ".html", ".ps1", ".sh"}
            and ".git" not in path.parts and path.name != "validate.py"):
        if PATTERN.search(path.read_text(encoding="utf-8", errors="replace")):
            hits.append(str(path.relative_to(ROOT)))
check("no secret-shaped strings in repo text files", not hits, ", ".join(hits))

# --- live merged policy ----------------------------------------------------
if "--agents-live" in sys.argv:
    import shutil
    try:
        exe = shutil.which("opencode") or "opencode"
        argv = ["cmd", "/c", exe, "--standalone", "debug", "agents"] if Path(exe).suffix.lower() in {".cmd", ".bat", ".ps1"} else [exe, "--standalone", "debug", "agents"]
        proc = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, timeout=180)
        check("opencode debug agents exit 0", proc.returncode == 0, f"exit={proc.returncode}")
        loaded = json.loads(proc.stdout)
        by_id = {a["id"]: a for a in loaded}
        for aid in catalog:
            check(f"opencode discovers agent: {aid}", aid in by_id)
        merged = {aid: [(r["action"], r["resource"], r["effect"]) for r in by_id[aid]["permissions"]]
                  for aid in by_id if aid in catalog}
        d = merged["factory-director"]
        for action, resource in [("edit", "src/x.ts"), ("shell", "git status"), ("execute", "x")]:
            check(f"LIVE factory-director: {action} denied", effective(d, action, resource) == "deny",
                  f"got={effective(d, action, resource)}")
        for aid in catalog:
            if aid == "factory-director":
                continue
            check(f"LIVE {aid}: subagent denied", effective(merged[aid], "subagent", "explore") == "deny")
            check(f"LIVE {aid}: env edit denied", effective(merged[aid], "edit", ".env") == "deny")
    except Exception as exc:
        check("opencode debug agents runs", False, repr(exc))

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
