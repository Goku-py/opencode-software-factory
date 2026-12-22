#!/usr/bin/env python3
"""V22 roster regression: 33 agents, one primary, V21->V22 mapping, capability diff.

The roster mapping authority is docs/architecture/v22-roster.md. IDs are read
from config/source/agent-catalog.json; only the historical V21 roster and the approved
merge capability lists are literals (they no longer exist in the catalog once a
merge lands).
"""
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


# --- the approved V22 roster (docs/architecture/v22-roster.md) -------------
V21_ROSTER = {
    "factory-director", "research-triager", "domain-analyst", "solution-architect",
    "frontend-engineer", "backend-engineer", "data-engineer", "ai-workflow-engineer",
    "platform-engineer", "performance-engineer", "design-reviewer", "qa-verifier",
    "security-reviewer", "code-reviewer", "factory-maintainer", "requirements-analyst",
    "bug-reproducer", "api-contract-reviewer", "accessibility-reviewer", "ui-state-engineer",
    "design-researcher", "integration-engineer", "test-engineer", "migration-reviewer",
    "dependency-reviewer", "observability-engineer", "model-evaluator", "prompt-engineer",
    "skill-maintainer", "routing-evaluator", "policy-auditor", "run-analyst",
    "benchmark-engineer", "reliability-reviewer", "release-reviewer", "documentation-engineer",
}

# V21 id -> V22 id. A value equal to the key is carried; a different value is a merge.
V21_TO_V22 = {
    "factory-director": "factory-director",
    "research-triager": "research-triager",
    "domain-analyst": "requirements-analyst",
    "solution-architect": "solution-architect",
    "frontend-engineer": "frontend-engineer",
    "backend-engineer": "backend-engineer",
    "data-engineer": "data-engineer",
    "ai-workflow-engineer": "ai-workflow-engineer",
    "platform-engineer": "platform-engineer",
    "performance-engineer": "performance-engineer",
    "design-reviewer": "design-reviewer",
    "qa-verifier": "qa-verifier",
    "security-reviewer": "security-reviewer",
    "code-reviewer": "code-reviewer",
    "factory-maintainer": "factory-maintainer",
    "requirements-analyst": "requirements-analyst",
    "bug-reproducer": "bug-reproducer",
    "api-contract-reviewer": "api-contract-reviewer",
    "accessibility-reviewer": "accessibility-reviewer",
    "ui-state-engineer": "ui-state-engineer",
    "design-researcher": "design-reviewer",
    "integration-engineer": "integration-engineer",
    "test-engineer": "test-engineer",
    "migration-reviewer": "migration-reviewer",
    "dependency-reviewer": "dependency-reviewer",
    "observability-engineer": "observability-engineer",
    "model-evaluator": "evaluation-engineer",
    "prompt-engineer": "ai-workflow-engineer",
    "skill-maintainer": "factory-maintainer",
    "routing-evaluator": "routing-evaluator",
    "policy-auditor": "policy-auditor",
    "run-analyst": "research-triager",
    "benchmark-engineer": "evaluation-engineer",
    "reliability-reviewer": "reliability-reviewer",
    "release-reviewer": "release-reviewer",
    "documentation-engineer": "documentation-engineer",
}

NEW_ROLES = {"client-delivery-reviewer", "privacy-reviewer", "mobile-desktop-engineer"}
TARGET_IDS = set(V21_TO_V22.values()) | NEW_ROLES

# Capability diff: each merge must keep every skill and acceptance gate of the
# absorbed role(s) in the survivor (docs/architecture/v22-roster.md).
MERGES = [
    {"survivor": "requirements-analyst", "absorbed": ["domain-analyst"],
     "skills": ["feature-map-statechart", "product-specification", "domain-modeling"],
     "gates": ["Observable acceptance and exclusions are recorded."]},
    {"survivor": "ai-workflow-engineer", "absorbed": ["prompt-engineer"],
     "skills": ["enhance-prompt"],
     "gates": ["Quality improves without boundary regression."]},
    {"survivor": "evaluation-engineer", "absorbed": ["benchmark-engineer", "model-evaluator"],
     "skills": ["benchmark-checklist", "reliability-engineering"],
     "gates": ["Results are reproducible and scope compliance is measured.",
               "Held-out results and limitations are recorded."]},
    {"survivor": "factory-maintainer", "absorbed": ["skill-maintainer"],
     "skills": ["recall", "skill-manager", "writing-for-agents"],
     "gates": ["The candidate has measurable benefit and no permission expansion."]},
    {"survivor": "research-triager", "absorbed": ["run-analyst"],
     "skills": ["recall"],
     "gates": ["Each pattern cites run IDs and evidence."]},
    {"survivor": "design-reviewer", "absorbed": ["design-researcher"],
     "skills": ["emil-design-eng", "ui-research", "design-system-audit"],
     "gates": ["References support the brief and provenance is recorded."]},
]

catalog = load_catalog()
agents = catalog_agents()
ordered = catalog["agents"]
ids = {a["id"] for a in ordered}
count = len(ordered)

check("catalog has exactly 33 agents (V22 roster)", count == len(TARGET_IDS), str(count))
check("exactly one primary agent",
      [a["id"] for a in ordered if a["mode"] == "primary"] == ["factory-director"])
check("agent IDs are unique", len(ids) == count)
check("every agent has a distinct description", len({a["description"] for a in ordered}) == count)
check("every agent has a distinct owned responsibility", len({a["owns"] for a in ordered}) == count)
check("catalog IDs match the approved V22 roster", ids == TARGET_IDS,
      f"missing={sorted(TARGET_IDS - ids)} unexpected={sorted(ids - TARGET_IDS)}")

# --- V21 -> V22 mapping -----------------------------------------------------
check("the mapping covers every V21 id", set(V21_TO_V22) == V21_ROSTER,
      f"missing={sorted(V21_ROSTER - set(V21_TO_V22))}")
unmapped = sorted(src for src, dst in V21_TO_V22.items() if dst not in ids)
check("every V21 id resolves to a V22 id in the catalog", not unmapped, str(unmapped))
retired = sorted(src for src, dst in V21_TO_V22.items() if src != dst)
check("every merged V21 id is retired (not also present)", all(r not in ids for r in retired),
      str([r for r in retired if r in ids]))
check("evaluation-engineer is the new merged ID",
      "evaluation-engineer" in ids and "evaluation-engineer" not in V21_ROSTER)

# --- capability diff -------------------------------------------------------
for merge in MERGES:
    survivor = merge["survivor"]
    entry = agents.get(survivor)
    check(f"capability diff: {survivor} exists", entry is not None)
    if entry is None:
        continue
    for absorbed in merge["absorbed"]:
        check(f"capability diff: {absorbed} is retired", absorbed not in ids)
    missing_skills = sorted(set(merge["skills"]) - set(entry.get("skills", [])))
    check(f"capability diff: {survivor} keeps {len(merge['skills'])} absorbed skill(s)",
          not missing_skills, f"missing={missing_skills}")
    gate = entry.get("acceptance_gate", "")
    missing_gates = [g for g in merge["gates"] if g not in gate]
    check(f"capability diff: {survivor} keeps {len(merge['gates'])} absorbed gate(s)",
          not missing_gates, f"missing={missing_gates}")

# --- V20 provenance (kept from the V21 roster regression) ------------------
V20_IDS = {"ai-systems-architect", "backend-specialist", "chief-architect", "creative-director",
           "data-pipeline-engineer", "frontend-specialist", "intelligence-analyst", "ml-scientist",
           "platform-ops", "principal-reviewer", "qa-lead", "research-scientist", "security-officer"}
mapped_v20 = {src.strip() for a in ordered for src in a.get("v20_source", "").split(",") if src.strip()}
missing_v20 = sorted(V20_IDS - mapped_v20)
check("every superseded V20 ID is mapped to a current owner", not missing_v20, str(missing_v20))
check("no superseded V20 agent file is still active",
      not any((ROOT / ".opencode" / "agents" / f"{old}.md").exists() for old in V20_IDS))
check("mapped V20 IDs are archived",
      all((ROOT / "archive" / "v20-agents" / f"{old}.md").is_file() for old in V20_IDS))

# --- ownership and generation ----------------------------------------------
check("no writable ownership overlaps", not ownership_conflicts(agents), str(ownership_conflicts(agents)))
check("only the Director is primary",
      all(a["mode"] == "subagent" for a in ordered if a["id"] != "factory-director"))
check("the Director has no writable paths", agents["factory-director"]["write_paths"] == [])

gen = subprocess.run([sys.executable, "scripts/generate-agents.py", "--check"],
                     cwd=ROOT, capture_output=True, text=True)
check("generated agent files match the catalog", gen.returncode == 0,
      (gen.stdout + gen.stderr).strip()[-300:])

routing = subprocess.run([sys.executable, "scripts/export-routing.py", "--check"],
                         cwd=ROOT, capture_output=True, text=True)
check("routing manifest matches the agent files", routing.returncode == 0,
      (routing.stdout + routing.stderr).strip()[-300:])

print(f"\n{'ALL ROSTER CHECKS PASSED' if not fails else str(len(fails)) + ' ROSTER CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
