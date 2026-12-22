#!/usr/bin/env python3
"""V22 self-improvement regression: evidence, review, rollback, no self-granted power."""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from improvement_registry import errors_for, load, promotable, save  # noqa: E402

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok:
        fails.append(name)


BASE = {
    "proposal_id": "IMP-T1",
    "failure_class": "missing-delegation",
    "evidence": ["run-21", "run-24"],
    "candidate": "factory-delegation revision 2",
    "baseline": "factory-delegation revision 1",
    "changed_files": [".opencode/skills/factory-delegation/SKILL.md"],
    "checks": ["small edit", "missing specialist", "no director write"],
    "held_out_result": {"status": "passed", "baseline_pass_rate": 0.8, "candidate_pass_rate": 0.9},
    "review": "approved",
    "reviewed_by": "human:factory-owner",
    "rollback": "restore revision 1",
    "permission_expansion": False,
    "weakens_tests": False,
}

check("complete candidate is structurally valid", errors_for(BASE) == [], str(errors_for(BASE)))
check("permission expansion is rejected",
      any("permissions" in e for e in errors_for({**BASE, "permission_expansion": True})))
check("test weakening is rejected",
      any("weakens" in e for e in errors_for({**BASE, "weakens_tests": True})))
check("candidate without evidence is rejected",
      any("evidence" in e for e in errors_for({**BASE, "evidence": []})))
check("candidate without rollback is rejected",
      any("rollback" in e for e in errors_for({**BASE, "rollback": ""})))
check("candidate without checks is rejected",
      any("checks" in e for e in errors_for({**BASE, "checks": []})))
check("candidate without changed files is rejected",
      any("changed files" in e for e in errors_for({**BASE, "changed_files": []})))
check("promotion requires the human approval flag", any("human approval" in e
      for e in promotable(BASE, human_approved=False)))
check("approved, held-out candidate is promotable with human approval",
      promotable(BASE, human_approved=True) == [], str(promotable(BASE, human_approved=True)))
check("pending review cannot be promoted",
      any("review" in e for e in promotable({**BASE, "review": "pending"}, human_approved=True)))
check("held-out pending cannot be promoted",
      any("held-out" in e for e in promotable(
          {**BASE, "held_out_result": {"status": "pending"}}, human_approved=True)))
check("held-out pass without numeric rates cannot be promoted",
      any("numeric" in e for e in promotable(
          {**BASE, "held_out_result": {"status": "passed"}}, human_approved=True)))
check("held-out regression cannot be promoted",
      any("regressed" in e for e in promotable(
          {**BASE, "held_out_result": {"status": "passed", "baseline_pass_rate": 0.9,
                                       "candidate_pass_rate": 0.7}}, human_approved=True)))
check("non-boolean permission attestation is rejected",
      any("boolean" in e for e in errors_for({**BASE, "permission_expansion": {}})))
check("non-boolean test attestation is rejected",
      any("boolean" in e for e in errors_for({**BASE, "weakens_tests": []})))
check("a candidate that changes its own judge is rejected",
      any("own evaluation" in e for e in errors_for(
          {**BASE, "changed_files": ["tests/improvement_regression.py"]})))
check("an approved review without a reviewer identity is rejected",
      any("reviewer" in e for e in promotable({**BASE, "reviewed_by": ""}, human_approved=True)))

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "registry.json"
    doc = {"schema": 1, "proposals": [copy.deepcopy(BASE)]}
    save(doc, path)
    loaded = load(path)
    check("registry round-trips without losing evidence",
          json.dumps(loaded, sort_keys=True) == json.dumps(doc, sort_keys=True))

print(f"\n{'ALL IMPROVEMENT CHECKS PASSED' if not fails else str(len(fails)) + ' IMPROVEMENT CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
