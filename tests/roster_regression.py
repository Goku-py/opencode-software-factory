#!/usr/bin/env python3
"""V21 roster regression: 36 agents, one primary, catalog-generated, no ownership overlap."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from factory_policy import catalog_agents, load_catalog, ownership_conflicts  # noqa: E402

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok:
        fails.append(name)


catalog = load_catalog()
agents = catalog_agents()
ordered = catalog["agents"]
check("catalog has exactly 36 agents", len(ordered) == 36, str(len(ordered)))
check("exactly one primary agent", [a["id"] for a in ordered if a["mode"] == "primary"] == ["factory-director"])
check("agent IDs are unique", len({a["id"] for a in ordered}) == 36)
check("every agent has a distinct description", len({a["description"] for a in ordered}) == 36)
check("every agent has a distinct owned responsibility", len({a["owns"] for a in ordered}) == 36)
check("all 36 specialized roles are represented", {
    "research-triager", "domain-analyst", "solution-architect", "frontend-engineer",
    "backend-engineer", "data-engineer", "ai-workflow-engineer", "platform-engineer",
    "performance-engineer", "design-reviewer", "qa-verifier", "security-reviewer",
    "code-reviewer", "factory-maintainer", "requirements-analyst", "bug-reproducer",
    "api-contract-reviewer", "accessibility-reviewer", "ui-state-engineer",
    "design-researcher", "integration-engineer", "test-engineer", "migration-reviewer",
    "dependency-reviewer", "observability-engineer", "model-evaluator", "prompt-engineer",
    "skill-maintainer", "routing-evaluator", "policy-auditor", "run-analyst",
    "benchmark-engineer", "reliability-reviewer", "release-reviewer",
    "documentation-engineer"} <= set(agents))

old_ids = {"ai-systems-architect", "backend-specialist", "chief-architect", "creative-director",
           "data-pipeline-engineer", "frontend-specialist", "intelligence-analyst", "ml-scientist",
           "platform-ops", "principal-reviewer", "qa-lead", "research-scientist", "security-officer"}
mapped = {src.strip() for a in ordered for src in a.get("v20_source", "").split(",") if src.strip()}
missing = sorted(old_ids - mapped)
check("every superseded V20 ID is mapped to a V21 owner", not missing, str(missing))
check("no superseded V20 agent file is still active",
      not any((ROOT / ".opencode" / "agents" / f"{old}.md").exists() for old in old_ids))
check("mapped V20 IDs are archived", all((ROOT / "archive" / "v20-agents" / f"{old}.md").is_file() for old in old_ids))

check("no writable ownership overlaps", not ownership_conflicts(agents), str(ownership_conflicts(agents)))
check("only the Director is primary", all(a["mode"] == "subagent" for a in ordered if a["id"] != "factory-director"))
check("the Director has no writable paths", agents["factory-director"]["write_paths"] == [])

gen = subprocess.run([sys.executable, "scripts/generate-agents.py", "--check"],
                     cwd=ROOT, capture_output=True, text=True)
check("generated agent files match the catalog", gen.returncode == 0, (gen.stdout + gen.stderr).strip()[-300:])

routing = subprocess.run([sys.executable, "scripts/export-routing.py", "--check"],
                         cwd=ROOT, capture_output=True, text=True)
check("routing manifest matches the agent files", routing.returncode == 0,
      (routing.stdout + routing.stderr).strip()[-300:])

print(f"\n{'ALL ROSTER CHECKS PASSED' if not fails else str(len(fails)) + ' ROSTER CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
