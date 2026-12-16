#!/usr/bin/env python3
"""Validate the V19 factory repo structure, agent permissions, and hygiene. Stdlib only.

Usage: python scripts/validate.py [--agents-live]   (--agents-live also runs `opencode debug agents` in the repo)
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
    lines = [l for l in text.splitlines() if not l.strip().startswith("//")]
    return "\n".join(lines)

def read(p): return (ROOT / p).read_text(encoding="utf-8", errors="replace")

# --- required files ---
for p in ["AGENTS.md", "README.md", "VERSION", ".opencode/opencode.jsonc",
          ".opencode/agents/factory-director.md", ".opencode/agents/frontend-specialist.md",
          ".opencode/agents/backend-specialist.md", ".opencode/skills/factory-delegation/SKILL.md",
          "fixtures/fullstack-todo/CONTRACT.md", "tests/integration_test.py",
          "scripts/install.py", "scripts/rollback.py", "scripts/backup-config.py",
          "docs/ARCHITECTURE.md", "docs/RECOVERY.md", "docs/BASELINE.md",
          ".github/workflows/ci.yml", "PHASE_0_2_REPORT.md"]:
    check(f"exists: {p}", (ROOT / p).is_file())

# --- project config: parses, no model override, default_agent sane ---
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

# --- agent permission contracts (runtime delegation backstop, not just prose) ---
def agent_text(name): return read(f".opencode/agents/{name}.md")

fd = agent_text("factory-director")
check("factory-director mode primary", "mode: primary" in fd)
check("factory-director may launch frontend-specialist", 'resource: "frontend-specialist"' in fd and "action: subagent" in fd)
check("factory-director may launch backend-specialist", 'resource: "backend-specialist"' in fd)
check("factory-director denied specialist fixture trees",
      "fixtures/fullstack-todo/frontend/*" in fd and "fixtures/fullstack-todo/backend/*" in fd and "effect: deny" in fd)
for name, own, other in [("frontend-specialist", "fixtures/fullstack-todo/frontend/*", "fixtures/fullstack-todo/backend/*"),
                          ("backend-specialist", "fixtures/fullstack-todo/backend/*", "fixtures/fullstack-todo/frontend/*")]:
    t = agent_text(name)
    check(f"{name} mode subagent", "mode: subagent" in t)
    check(f"{name} scoped to own tree, denied other tree", own in t and other in t)
    check(f"{name} cannot delegate further", "action: subagent" in t)

sk = read(".opencode/skills/factory-delegation/SKILL.md")
check("factory-delegation skill is lazy (autoinvoke false)", "opencode/autoinvoke: false" in sk)

# --- secret hygiene scan (skip backups/ and this script's own patterns) ---
pat = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,})")
hits = []
for p in ROOT.rglob("*"):
    if p.is_file() and p.suffix.lower() in {".md", ".py", ".json", ".jsonc", ".yml", ".mjs", ".html", ".ps1", ".sh"} \
       and "backups" not in p.parts and p.name != "validate.py":
        if pat.search(p.read_text(encoding="utf-8", errors="replace")):
            hits.append(str(p.relative_to(ROOT)))
check("no secret-shaped strings in repo text files", not hits, ", ".join(hits))

# --- live agent discovery (opt-in; needs opencode on PATH) ---
if "--agents-live" in sys.argv:
    import shutil
    def run_opencode(args):
        exe = shutil.which("opencode") or "opencode"
        # Windows npm shims (.cmd/.ps1) cannot be exec'd directly by CreateProcess; go through cmd.
        if Path(exe).suffix.lower() in {".cmd", ".bat", ".ps1"}:
            return subprocess.run(["cmd", "/c", exe, *args], cwd=ROOT, capture_output=True, text=True, timeout=60)
        return subprocess.run([exe, *args], cwd=ROOT, capture_output=True, text=True, timeout=60)
    try:
        out = run_opencode(["debug", "agents"])
        for aid in ["factory-director", "frontend-specialist", "backend-specialist"]:
            check(f"opencode discovers agent: {aid}", aid in out.stdout)
    except Exception as e:
        check("opencode debug agents runs", False, repr(e))

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
