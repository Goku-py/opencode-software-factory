#!/usr/bin/env python3
"""Validate the V20 factory repo: structure, SEMANTIC agent permission contracts
(parsed action/resource/effect triples, not substrings), hygiene. Stdlib only.

Usage: python scripts/validate.py [--agents-live]   (--agents-live also runs `opencode debug agents`)
Exit 0 = pass, 1 = fail. Prints one PASS/FAIL line per check.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []

def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok: fails.append(name)

def strip_jsonc(text):
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("//"))

def read(p): return (ROOT / p).read_text(encoding="utf-8", errors="replace")

for p in ["AGENTS.md", "README.md", "VERSION", ".opencode/opencode.jsonc",
          ".opencode/agents/factory-director.md", ".opencode/agents/frontend-specialist.md",
          ".opencode/agents/backend-specialist.md", ".opencode/skills/factory-delegation/SKILL.md",
          ".opencode/skills/database-migration-safety/SKILL.md", ".opencode/skills/git-worktree-isolation/SKILL.md",
          ".opencode/skills/system-design/SKILL.md", ".opencode/skills/reliability-engineering/SKILL.md",
          ".opencode/skills/database-engineering/SKILL.md", ".opencode/skills/feature-map-statechart/SKILL.md",
          ".opencode/skills/recall/SKILL.md", "scripts/verify.py",
          "docs/engineering/verification.md", "docs/architecture/autonomy-levels.md",
          "docs/reference/skill-catalog.md", "CHANGELOG.md", "docs/integrations/mcp-auth.md",
          "scripts/install.py", "scripts/rollback.py", "scripts/backup-config.py",
          "docs/architecture/overview.md", "docs/getting-started/recovery.md",
          "docs/architecture/orchestration.md", "docs/architecture/agent-capabilities.md",
          "docs/engineering/workflow.md", "docs/architecture/routing.md",
          "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md",
          ".github/workflows/ci.yml"]:
    check(f"exists: {p}", (ROOT / p).is_file())

cfg = None
try:
    cfg = json.loads(strip_jsonc(read(".opencode/opencode.jsonc")))
    check("project opencode.jsonc parses as JSONC", True)
except Exception as e:
    check("project opencode.jsonc parses as JSONC", False, repr(e))
if cfg is not None:
    check("no model field (user selection preserved)", "model" not in cfg)
    check("default_agent is factory-director", cfg.get("default_agent") == "factory-director")
    check("no mcp duplication in project config", "mcp" not in cfg)

RULE = re.compile(r'-\s+action:\s*(\S+)\s*\n\s+resource:\s*"?([^"\n]+?)"?\s*\n\s+effect:\s*(\S+)')
def rules(name):
    txt = read(f".opencode/agents/{name}.md")
    fm = txt.split("---")[1] if txt.startswith("---") else ""
    norm = lambda s: s.strip().strip('"').strip("'")
    return fm, [(norm(a), norm(r), norm(e)) for a, r, e in RULE.findall(fm)]

FE, BE = "fixtures/fullstack-todo/frontend/", "fixtures/fullstack-todo/backend/"
FES, BES = FE.rstrip("/"), BE.rstrip("/")

def exact_check(name, got, want):
    # Exact ordered-set equality (H3): any appended override or reordering fails.
    ok = got == want
    detail = "" if ok else f"missing={sorted(set(want)-set(got))} extra={sorted(set(got)-set(want))} order_ok={sorted(got)==sorted(want)}"
    check(f"{name}: EXACT permission set+order ({len(want)} rules)", ok, detail)

fm, R = rules("factory-director")
check("factory-director: all rules canonical 3-line format (M6)", len(re.findall(r"(?m)^\s+-\s+action:", fm)) == len(R))
check("factory-director mode primary", "mode: primary" in fm)
check("factory-director: no model/variant in agent file", not re.search(r"(?m)^(model|variant):", fm))
check("project config: no model/variant keys anywhere (text scan)", not re.search(r'"(model|variant)"\s*:', read(".opencode/opencode.jsonc")))

from fnmatch import fnmatchcase

def effective(rs, action, resource):
    result = None
    for a, r, e in rs:
        if fnmatchcase(action, a) and fnmatchcase(resource, r):
            result = e
    return result

agent_names = {
    "factory-director", "frontend-specialist", "backend-specialist", "chief-architect",
    "research-scientist", "qa-lead", "creative-director", "security-officer",
    "platform-ops", "performance-engineer", "ml-scientist", "ai-systems-architect",
    "data-pipeline-engineer", "intelligence-analyst", "principal-reviewer",
}
check("director primary", "mode: primary" in fm)
for name in sorted(agent_names):
    front, rs = rules(name)
    for action, resource, expected in [
        ("shell", "git push origin main", "ask"),
        ("shell", "Remove-Item test.txt", "ask"),
        ("shell", "npm run deploy", "ask"),
        ("skill", "example-skill", "allow"),
        ("github_get_me", "*", "allow"),
    ]:
        check(f"{name}: {action} {resource} = {expected}", effective(rs, action, resource) == expected)
    for command in ["cmd /c echo ok", "powershell -NoProfile -File build.ps1",
                    ".\\build.ps1", "git status --short", "npm test", "python -m pytest"]:
        check(f"{name}: shell {command}", effective(rs, "shell", command) == "allow")
    check(f"{name}: env read asks", effective(rs, "read", "project/.env") == "ask")
    if name not in {"factory-director", "principal-reviewer"}:
        check(f"{name}: flexible project edits", effective(rs, "edit", "packages/api/main.ts") == "allow")
    if name != "factory-director":
        check(f"{name}: subagent mode", "mode: subagent" in front)
        check(f"{name}: no recursive delegation", effective(rs, "subagent", "frontend-specialist") == "deny")
    else:
        for child in sorted(agent_names - {"factory-director"}):
            check(f"director can launch {child}", effective(rs, "subagent", child) == "allow")
    check(f"{name}: no fixed model", not re.search(r"(?m)^(model|variant):", front))
for name in sorted(agent_names):
    _, rs = rules(name)
    check(f"{name}: external-directory asks", effective(rs, "external_directory", "*") == "ask")
    body = read(f".opencode/agents/{name}.md")
    check(f"{name}: approval and repair instructions",
          "before deleting" in body and "plan approval" in body and "repeat verification" in body)
SPECIALISTS = agent_names - {"factory-director"}

ROSTER = {"factory-director.md"} | {f"{n}.md" for n in SPECIALISTS}

# --- consolidation: exactly one primary in V20, no engineering-manager in repo ---
agent_files = sorted((ROOT / ".opencode" / "agents").glob("*.md"))
primaries = []
for af in agent_files:
    txt = af.read_text(encoding="utf-8", errors="replace")
    fm2 = txt.split("---")[1] if txt.startswith("---") else ""
    m = re.search(r"(?m)^mode:\s*(\S+)", fm2)
    if m and m.group(1) == "primary":
        primaries.append(af.name)
check("exactly one primary agent in V20 repo (factory-director)", primaries == ["factory-director.md"], str(primaries))
check("15-agent roster files exactly as manifest", {p.name for p in agent_files} == ROSTER, str(sorted(p.name for p in agent_files)))
check("no engineering-manager agent in V20 repo", not (ROOT / ".opencode" / "agents" / "engineering-manager.md").exists())
check("project default_agent resolves to sole primary", cfg is not None and cfg.get("default_agent") == "factory-director")

for sk in ["factory-delegation", "database-migration-safety", "git-worktree-isolation",
           "system-design", "reliability-engineering", "database-engineering", "feature-map-statechart", "recall"]:
    txt = read(f".opencode/skills/{sk}/SKILL.md")
    check(f"{sk}: lazy (autoinvoke false) + name matches directory",
          "opencode/autoinvoke: false" in txt and re.search(rf"(?m)^name:\s*{sk}\s*$", txt) is not None)

pat = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,}|(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})", re.I)
hits = []
for p in ROOT.rglob("*"):
    if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".jsonc", ".yml", ".mjs", ".html", ".ps1", ".sh"} \
       and ".git" not in p.parts and p.name != "validate.py":
        if pat.search(p.read_text(encoding="utf-8", errors="replace")):
            hits.append(str(p.relative_to(ROOT)))
check("no secret-shaped strings in repo text files (incl. redacted backups/)", not hits, ", ".join(hits))

if "--agents-live" in sys.argv:
    import shutil
    def run_opencode(args):
        exe = shutil.which("opencode") or "opencode"
        # --standalone: private server honoring cwd project discovery (shared service is cwd-insensitive; Phase 9 lesson)
        if Path(exe).suffix.lower() in {".cmd", ".bat", ".ps1"}:  # Windows npm shim needs cmd
            return subprocess.run(["cmd", "/c", exe, "--standalone", *args], cwd=ROOT, capture_output=True, text=True, timeout=180)
        return subprocess.run([exe, "--standalone", *args], cwd=ROOT, capture_output=True, text=True, timeout=180)
    try:
        out = run_opencode(["debug", "agents"])
        check("opencode debug agents exit 0", out.returncode == 0, f"exit={out.returncode}")
        for aid in ["factory-director", "frontend-specialist", "backend-specialist", "principal-reviewer",
                    "chief-architect", "research-scientist", "qa-lead", "creative-director", "security-officer",
                    "platform-ops", "performance-engineer", "ml-scientist", "ai-systems-architect",
                    "data-pipeline-engineer", "intelligence-analyst"]:
            check(f"opencode discovers agent: {aid}", aid in out.stdout)
    except Exception as e:
        check("opencode debug agents runs", False, repr(e))

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
