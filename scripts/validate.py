#!/usr/bin/env python3
"""Validate the V19 factory repo: structure, SEMANTIC agent permission contracts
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
          "fixtures/fullstack-todo/CONTRACT.md", "tests/integration_test.py",
          "scripts/install.py", "scripts/rollback.py", "scripts/backup-config.py",
          "docs/ARCHITECTURE.md", "docs/RECOVERY.md", "docs/BASELINE.md", "docs/ORCHESTRATION.md",
          "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md",
          ".github/workflows/ci.yml", "PHASE_0_2_REPORT.md"]:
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
    norm = lambda s: s.strip().strip('"')
    return fm, [(norm(a), norm(r), norm(e)) for a, r, e in RULE.findall(fm)]

FE, BE = "fixtures/fullstack-todo/frontend/", "fixtures/fullstack-todo/backend/"
fm, R = rules("factory-director")
check("factory-director parses >=1 permission rule", len(R) >= 1, f"{len(R)} rules")
check("factory-director mode primary", "mode: primary" in fm)
check("factory-director: subagent * deny", ("subagent", "*", "deny") in R)
check("factory-director: subagent allowlist", ("subagent", "frontend-specialist", "allow") in R and ("subagent", "backend-specialist", "allow") in R and ("subagent", "senior-reviewer", "allow") in R)
director_body = read(".opencode/agents/factory-director.md")
check("factory-director: domain classification + exceptions log + session tracking in body",
      "domain" in director_body and "DELEGATION_EXCEPTIONS.md" in director_body and "Track child sessions" in director_body)
check("factory-director: edit deny both specialist trees (relative + prefixed)",
      all(x in R for x in [("edit", FE + "*", "deny"), ("edit", "*/" + FE + "*", "deny"),
                            ("edit", BE + "*", "deny"), ("edit", "*/" + BE + "*", "deny")]))
check("factory-director: shell deny git push + specialist-tree refs + nested opencode run",
      ("shell", "git push *", "deny") in R and ("shell", "opencode run *", "deny") in R
      and any(r == f"*{FE.rstrip('/')}*" and e == "deny" for _, r, e in R) and any(r == f"*{BE.rstrip('/')}*" and e == "deny" for _, r, e in R))
check("factory-director: no model in agent file", not re.search(r"(?m)^model:", fm))

for name, own, other in [("frontend-specialist", FE, BE), ("backend-specialist", BE, FE)]:
    fm, R = rules(name)
    check(f"{name}: mode subagent + catch-all deny", "mode: subagent" in fm and ("*", "*", "deny") in R)
    check(f"{name}: subagent deny", ("subagent", "*", "deny") in R)
    check(f"{name}: edit allow own / deny other (relative + prefixed)",
          all(x in R for x in [("edit", own + "*", "allow"), ("edit", "*/" + own + "*", "allow"),
                                ("edit", other + "*", "deny"), ("edit", "*/" + other + "*", "deny")]))
    idx_read_allow = next((i for i, x in enumerate(R) if x == ("read", "*", "allow")), -1)
    idx_env_deny = next((i for i, x in enumerate(R) if x == ("read", "*.env", "deny")), -1)
    check(f"{name}: .env read deny AFTER read allow (last-match wins)", 0 <= idx_read_allow < idx_env_deny)
    check(f"{name}: shell deny-by-default", ("shell", "*", "deny") in R)
    shell_allows = sorted(r for a, r, e in R if a == "shell" and e == "allow")
    check(f"{name}: shell allows are narrow", all(r.startswith("node --check") or "server.mjs" in r for r in shell_allows), str(shell_allows))
    check(f"{name}: no model in agent file", not re.search(r"(?m)^model:", fm))

# --- consolidation: exactly one primary in V19, no engineering-manager in repo ---
agent_files = sorted((ROOT / ".opencode" / "agents").glob("*.md"))
primaries = []
for af in agent_files:
    txt = af.read_text(encoding="utf-8", errors="replace")
    fm2 = txt.split("---")[1] if txt.startswith("---") else ""
    m = re.search(r"(?m)^mode:\s*(\S+)", fm2)
    if m and m.group(1) == "primary":
        primaries.append(af.name)
check("exactly one primary agent in V19 repo (factory-director)", primaries == ["factory-director.md"], str(primaries))
check("no engineering-manager agent in V19 repo", not (ROOT / ".opencode" / "agents" / "engineering-manager.md").exists())
check("project default_agent resolves to sole primary", cfg is not None and cfg.get("default_agent") == "factory-director")

check("factory-delegation skill is lazy (autoinvoke false)", "opencode/autoinvoke: false" in read(".opencode/skills/factory-delegation/SKILL.md"))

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
        if Path(exe).suffix.lower() in {".cmd", ".bat", ".ps1"}:  # Windows npm shim needs cmd
            return subprocess.run(["cmd", "/c", exe, *args], cwd=ROOT, capture_output=True, text=True, timeout=60)
        return subprocess.run([exe, *args], cwd=ROOT, capture_output=True, text=True, timeout=60)
    try:
        out = run_opencode(["debug", "agents"])
        check("opencode debug agents exit 0", out.returncode == 0, f"exit={out.returncode}")
        for aid in ["factory-director", "frontend-specialist", "backend-specialist"]:
            check(f"opencode discovers agent: {aid}", aid in out.stdout)
    except Exception as e:
        check("opencode debug agents runs", False, repr(e))

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
