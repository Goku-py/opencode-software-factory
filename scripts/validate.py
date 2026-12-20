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
exact_check("factory-director", R, [
    ("*", "*", "deny"), ("external_directory", "*", "ask"), ("read", "*", "allow"),
    ("glob", "*", "allow"), ("grep", "*", "allow"), ("edit", "*", "allow"),
    ("question", "*", "allow"), ("execute", "*", "allow"), ("webfetch", "*", "allow"),
    ("websearch", "*", "allow"),
    ("subagent", "*", "deny"), ("subagent", "frontend-specialist", "allow"),
    ("subagent", "backend-specialist", "allow"), ("subagent", "principal-reviewer", "allow"),
    ("subagent", "chief-architect", "allow"), ("subagent", "research-scientist", "allow"),
    ("subagent", "qa-lead", "allow"), ("subagent", "creative-director", "allow"),
    ("subagent", "security-officer", "allow"), ("subagent", "platform-ops", "allow"),
    ("subagent", "performance-engineer", "allow"), ("subagent", "ml-scientist", "allow"),
    ("subagent", "ai-systems-architect", "allow"), ("subagent", "data-pipeline-engineer", "allow"),
    ("subagent", "intelligence-analyst", "allow"),
    ("edit", FE + "*", "deny"), ("edit", "*/" + FE + "*", "deny"),
    ("edit", BE + "*", "deny"), ("edit", "*/" + BE + "*", "deny"),
    ("edit", "fixtures/phase4/*", "deny"), ("edit", "*/fixtures/phase4/*", "deny"),
    ("edit", "*.env", "deny"), ("edit", "*.env.*", "deny"),
    ("edit", "fixtures/post-release-app/frontend/*", "deny"), ("edit", "*/fixtures/post-release-app/frontend/*", "deny"),
    ("edit", "fixtures/post-release-app/backend/*", "deny"), ("edit", "*/fixtures/post-release-app/backend/*", "deny"),
    ("edit", "frontend/*", "deny"), ("edit", "*/frontend/*", "deny"),
    ("edit", "backend/*", "deny"), ("edit", "*/backend/*", "deny"),
    ("edit", "src/*", "deny"), ("edit", "*/src/*", "deny"),
    ("edit", "styles/*", "deny"), ("edit", "*/styles/*", "deny"),
    ("edit", "app/*", "deny"), ("edit", "*/app/*", "deny"),
    ("edit", "components/*", "deny"), ("edit", "*/components/*", "deny"),
    ("edit", "lib/*", "deny"), ("edit", "*/lib/*", "deny"),
    ("shell", "*", "deny"), ("shell", "git push *", "deny"), ("shell", "opencode run *", "deny"),
    ("shell", f"*{FES}*", "deny"), ("shell", f"*{BES}*", "deny"),
    ("shell", r"*fixtures\fullstack-todo\frontend*", "deny"), ("shell", r"*fixtures\fullstack-todo\backend*", "deny"),
    ("shell", "git -C * push *", "deny"),
    ("shell", "*fixtures/phase4*", "deny"), ("shell", r"*fixtures\phase4*", "deny"),
    ("shell", "*fixtures/post-release-app/frontend*", "deny"), ("shell", "*fixtures/post-release-app/backend*", "deny"),
    ("shell", r"*fixtures\post-release-app\frontend*", "deny"), ("shell", r"*fixtures\post-release-app\backend*", "deny"),
    ("shell", "*.env*", "deny"),
    ("shell", "git status", "allow"), ("shell", "git diff", "allow"), ("shell", "git log", "allow"),
    ("shell", "git show", "allow"), ("shell", "git branch", "allow"), ("shell", "git worktree list", "allow"),
    ("shell", "opencode debug agents", "allow"),
    ("read", "*.env", "deny"), ("read", "*.env.*", "deny"),
    ("skill", "*", "deny"), ("skill", "factory-delegation", "allow"), ("skill", "engineering-workflow", "allow"),
    ("skill", "git-worktree-isolation", "allow"), ("skill", "prove-it-works", "allow"), ("skill", "recall", "allow"),
    ("github_get_me", "*", "allow"), ("github_search_repositories", "*", "allow"), ("github_list_commits", "*", "allow"),
    ("github_get_commit", "*", "allow"), ("github_get_file_contents", "*", "allow"),
    ("context7_resolve-library-id", "*", "allow"), ("context7_query-docs", "*", "allow"),
    ("codegraph_codegraph_explore", "*", "allow"),
    ("firecrawl_firecrawl_scrape", "*", "allow"), ("firecrawl_firecrawl_search", "*", "allow"),
    ("supermemory_recall", "*", "allow"), ("markitdown_convert_to_markdown", "*", "allow"),
])
director_body = read(".opencode/agents/factory-director.md")
check("factory-director: domain classification + exceptions log + session tracking in body",
      "domain" in director_body and "DELEGATION_EXCEPTIONS.md" in director_body and "Track child sessions" in director_body)

# --- V20 single-src ownership contract (regression gate) ---
DIRECTOR_DENIED_TREES = ["src/*", "*/src/*", "styles/*", "*/styles/*",
                         "app/*", "*/app/*", "components/*", "*/components/*", "lib/*", "*/lib/*"]
check("V20 layout ownership: director edit-denied on src/styles/app/components/lib",
      {("edit", t, "deny") for t in DIRECTOR_DENIED_TREES} <= set(R),
      str(sorted({r for a, r, e in R if a == "edit" and e == "deny" and ("src" in r or "styles" in r or "app" in r or "components" in r or "lib" in r)})))
for owner, trees in {
    "frontend-specialist": ["src/pages/*", "src/components/*", "src/data/*", "src/styles*", "app/*", "components/*", "lib/*"],
    "backend-specialist": ["src/api/*", "src/server/*", "src/services/*", "src/db/*"],
}.items():
    _, owner_rules = rules(owner)
    owned = {res for act, res, eff in owner_rules if act == "edit" and eff == "allow"}
    check(f"V20 single-src ownership: {owner} owns {', '.join(trees)}",
          all(t in owned for t in trees), f"present={sorted(owned & set(trees))}")

# --- V20 write-route contract: shell is deny-by-default with exact read-only allows ---
SHELL_EXACT_ALLOWS = {"git status", "git diff", "git log", "git show", "git branch",
                      "git worktree list", "opencode debug agents"}
shell_rules = [(r, e) for a, r, e in R if a == "shell"]
check("V20 write-route: director shell deny-by-default", shell_rules[0] == ("*", "deny"), str(shell_rules[:1]))
shell_allows = {r for r, e in shell_rules if e == "allow"}
check("V20 write-route: director shell allows are exact read-only commands (no wildcards)",
      shell_allows == SHELL_EXACT_ALLOWS and all("*" not in r for r in shell_allows), str(sorted(shell_allows)))

def base_rules():
    return [("*", "*", "deny"), ("external_directory", "*", "deny"), ("read", "*", "allow"),
            ("read", "*.env", "deny"), ("read", "*.env.*", "deny"), ("glob", "*", "allow"), ("grep", "*", "allow")]

def edit_pairs(trees):
    out = []
    for t in trees:
        out += [("edit", t + "*", "allow"), ("edit", "*/" + t + "*", "allow")]
    return out

def tail_rules(shell_allows, skills, web=False):
    out = [("subagent", "*", "deny"), ("shell", "*", "deny")]
    out += [("shell", s, "allow") for s in shell_allows]
    if web:
        out += [("webfetch", "*", "allow"), ("websearch", "*", "allow")]
    out += [("skill", s, "allow") for s in skills]
    return out

P4 = "fixtures/phase4/"
SPECIALISTS = {
    # name: (edit trees in file order, extra explicit edit denies, shell allows, skills, web?)
    "frontend-specialist": ([FE, P4 + "frontend/", "fixtures/design-studio/", "fixtures/post-release-app/frontend/", "frontend/",
                             "src/pages/", "src/components/", "src/data/", "src/styles", "app/", "components/", "lib/"], [(BE, "deny"), ("backend/", "deny")], ["node --check *"],
                            ["tdd", "accessibility-audit", "browser-verification", "modern-web-guidance"], False),
    "backend-specialist": ([BE, P4 + "backend/", "fixtures/post-release-app/backend/", "backend/",
                            "src/api/", "src/server/", "src/services/", "src/db/"], [(FE, "deny"), ("frontend/", "deny")], ["node --check *"],
                           ["tdd", "domain-modeling", "blast-radius", "database-migration-safety", "database-engineering"], False),
    "chief-architect": (["docs/architecture/", P4 + "architecture/"], [], [],
                        ["architecture-improvement", "codebase-design", "domain-modeling", "system-design", "feature-map-statechart"], False),
    "research-scientist": (["research/", P4 + "research/"], [], [],
                           ["research", "source-audit"], True),
    "qa-lead": (["tests/", P4 + "qa/"], [], ["node --check *"],
                ["tdd", "test-audit", "browser-verification", "diagnosing-bugs", "feature-map-statechart",
                 "prove-it-works", "checklist-design", "break-ui", "interrupt-ui"], False),
    "creative-director": (["design/", P4 + "design/", "fixtures/design-studio/"], [], ["node --check *"],
                          ["design-system-audit", "visual-parity", "modern-web-guidance"], False),
    "security-officer": (["security/", P4 + "security/"], [], [],
                         ["threat-model", "security-review", "privacy-review"], False),
    "platform-ops": (["infra/", ".github/workflows/", P4 + "infra/"], [], ["python scripts/validate.py *", "python scripts/verify.py *"],
                     ["release-checklist", "blast-radius", "reliability-engineering"], False),
    "performance-engineer": (["perf/", P4 + "perf/"], [], ["node --check *"],
                             ["benchmark-checklist", "diagnosing-bugs", "prove-it-works", "animation-performance"], False),
    "ml-scientist": (["ml/", P4 + "ml/"], [], [],
                     ["domain-modeling", "tdd"], False),
    "ai-systems-architect": (["ai/", P4 + "ai/"], [], ["node --check *"],
                             ["codebase-design", "architecture-improvement"], False),
    "data-pipeline-engineer": (["data/", P4 + "data/"], [], [],
                               ["domain-modeling", "tdd", "database-engineering"], False),
    "intelligence-analyst": (["analytics/", P4 + "analytics/"], [], [],
                             ["domain-modeling"], False),
    "principal-reviewer": ([], [], [], ["code-review", "security-review"], False),
}
# frontend/backend keep explicit other-tree denies between allow pairs and subagent deny (Phase 2/3 shape)
GH_READ = ["github_get_me", "github_search_repositories", "github_list_commits", "github_get_commit", "github_get_file_contents"]
CTX2 = ["context7_resolve-library-id", "context7_query-docs"]
PW = [f"playwright_browser_{t}" for t in ["navigate", "snapshot", "click", "type", "take_screenshot", "resize", "wait_for", "find"]]
MCP_EXPECTED = {
    "frontend-specialist": PW + CTX2,
    "backend-specialist": CTX2 + GH_READ,
    "chief-architect": CTX2 + GH_READ + ["codegraph_codegraph_explore"],
    "research-scientist": ["firecrawl_firecrawl_scrape", "firecrawl_firecrawl_search"] + CTX2 + ["markitdown_convert_to_markdown"],
    "qa-lead": PW,
    "creative-director": ["playwright_browser_navigate", "playwright_browser_snapshot", "playwright_browser_take_screenshot"] + CTX2,
    "security-officer": GH_READ,
    "platform-ops": GH_READ,
    "performance-engineer": [],
    "ml-scientist": CTX2,
    "ai-systems-architect": CTX2,
    "data-pipeline-engineer": CTX2,
    "intelligence-analyst": ["context7_query-docs"],
    "principal-reviewer": ["github_get_file_contents", "github_list_commits", "github_get_commit", "github_search_repositories",
                           "playwright_browser_navigate", "playwright_browser_snapshot", "playwright_browser_take_screenshot"],
}

# Skill grants appended after the MCP tool grants in the agent file (approved global order).
POST_MCP_SKILLS = {
    "frontend-specialist": ["visual-parity", "prototype", "animate", "gestures", "choreograph",
                            "interrupt-ui", "fix-layout-shift", "break-ui"],
    "creative-director": ["accessibility-audit", "design-md", "extract-design-md", "checklist-design",
                          "review-animations", "improve-animations", "emil-design-eng", "learn-taste"],
    "principal-reviewer": ["review-animations"],
}


# opencode-browse (native browser tool) is granted only to these roles; Playwright MCP stays separate.
BROWSER_AGENTS = {
    "frontend-specialist", "qa-lead", "creative-director", "performance-engineer",
}


def expected_for(name):
    trees, denies, shells, skills, web = SPECIALISTS[name]
    # File order: first tree allow-pair, explicit other-tree denies (frontend/backend only), remaining allow-pairs.
    r = base_rules() + edit_pairs(trees[:1])
    for t, e in denies:
        r += [("edit", t + "*", e), ("edit", "*/" + t + "*", e)]
    r += edit_pairs(trees[1:])
    # post-release-app cross-tree denies after allow pairs in frontend/backend files (Phase 11 H3 cure)
    if name == "frontend-specialist":
        r += [("edit", "fixtures/post-release-app/backend/*", "deny"), ("edit", "*/fixtures/post-release-app/backend/*", "deny")]
    if name == "backend-specialist":
        r += [("edit", "fixtures/post-release-app/frontend/*", "deny"), ("edit", "*/fixtures/post-release-app/frontend/*", "deny")]
    r += tail_rules(shells, skills, web)
    r += [(a, "*", "allow") for a in MCP_EXPECTED[name]]
    r += [("skill", s, "allow") for s in POST_MCP_SKILLS.get(name, [])]
    if name in BROWSER_AGENTS:
        r += [("browser", "*", "allow")]
    return r

for name in SPECIALISTS:
    fm, R = rules(name)
    check(f"{name}: all rules canonical 3-line format (M6)", len(re.findall(r"(?m)^\s+-\s+action:", fm)) == len(R))
    check(f"{name}: mode subagent", "mode: subagent" in fm)
    check(f"{name}: no model/variant in agent file", not re.search(r"(?m)^(model|variant):", fm))
    exact_check(name, R, expected_for(name))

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
