#!/usr/bin/env python3
"""V22 dispatcher regression: dependencies, concurrency caps, ownership, retries, evidence."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from dispatch_plan import schedule, validate  # noqa: E402
from factory_policy import evidence_gate, retry_decision  # noqa: E402

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok:
        fails.append(name)


def task(tid, owner, paths, deps=None, acceptance=None):
    return {"task_id": tid, "owner": owner, "goal": f"goal {tid}", "write_paths": paths,
            "depends_on": deps or [], "acceptance": acceptance or ["observable result"],
            "risk": "low", "max_attempts": 2}


quick = {"mode": "quick", "tasks": [task("T-1", "frontend-engineer", ["frontend"])]}
check("quick plan valid", not validate(quick), str(validate(quick)))
result = schedule(quick)
check("quick uses one worker", result["concurrency"] == 1 and result["rounds"] == [["T-1"]])

standard = {"mode": "standard", "tasks": [
    task("T-1", "frontend-engineer", ["frontend"]),
    task("T-2", "backend-engineer", ["backend"]),
    task("T-3", "documentation-engineer", ["docs"]),
]}
result = schedule(standard)
check("standard caps at two workers", result["concurrency"] == 2)
check("standard runs independent work in parallel", result["rounds"] == [["T-1", "T-2"], ["T-3"]],
      str(result["rounds"]))

extended = {"mode": "extended", "tasks": [
    task("T-1", "frontend-engineer", ["frontend"]),
    task("T-2", "backend-engineer", ["backend"]),
    task("T-3", "documentation-engineer", ["docs"]),
    task("T-4", "test-engineer", ["tests"]),
    task("T-5", "evaluation-engineer", ["benchmarks"]),
]}
result = schedule(extended)
check("extended caps at four workers", result["concurrency"] == 4)
check("extended schedules five tasks in two rounds", [len(r) for r in result["rounds"]] == [4, 1],
      str(result["rounds"]))

dependent = {"mode": "standard", "tasks": [
    task("T-2", "backend-engineer", ["backend"], deps=["T-1"]),
    task("T-1", "solution-architect", [], acceptance=["contract agreed"]),
]}
result = schedule(dependent)
check("dependency runs before its owner", result["rounds"][0] == ["T-1"] and result["rounds"][1] == ["T-2"])

cyclic = {"mode": "standard", "tasks": [
    task("T-1", "frontend-engineer", ["frontend"], deps=["T-2"]),
    task("T-2", "ui-state-engineer", ["src/state"], deps=["T-1"]),
]}
check("dependency cycle rejected", any("cycle" in e for e in validate(cyclic)))

unknown = {"mode": "quick", "tasks": [task("T-1", "wizard", [])]}
check("unknown owner rejected", any("unknown owner" in e for e in validate(unknown)))

wrong_owner = {"mode": "quick", "tasks": [task("T-1", "frontend-engineer", ["backend"])]}
check("owner cannot write another owner's tree", any("does not own" in e for e in validate(wrong_owner)))

ancestor = {"mode": "quick", "tasks": [task("T-1", "frontend-engineer", ["src"])]}
check("owner cannot be assigned an ancestor of its area",
      any("does not own" in e for e in validate(ancestor)), str(validate(ancestor)))

for unsafe in ["../outside", "../frontend", "frontend/../../outside", "/etc/passwd", "C:\\Windows"]:
    traversal = {"mode": "quick", "tasks": [task("T-1", "frontend-engineer", [unsafe])]}
    check(f"unsafe write path rejected: {unsafe}",
          any("unsafe write path" in e for e in validate(traversal)), str(validate(traversal)))

fake_agents = {
    "owner-a": {"profile": "implementer", "write_paths": ["shared"]},
    "owner-b": {"profile": "implementer", "write_paths": ["shared/sub"]},
}
conflicting = {"mode": "standard", "tasks": [
    task("T-1", "owner-a", ["shared"]),
    task("T-2", "owner-b", ["shared/sub"]),
]}
check("overlapping writers from different owners rejected",
      any("overlap" in e for e in validate(conflicting, agents=fake_agents)))

same_owner = {"mode": "standard", "tasks": [
    task("T-1", "frontend-engineer", ["frontend"]),
    task("T-2", "frontend-engineer", ["frontend"]),
]}
result = schedule(same_owner)
check("overlapping writers from one owner are serialized",
      result["rounds"] == [["T-1"], ["T-2"]], str(result["rounds"]))

no_acceptance = {"mode": "quick", "tasks": [{**task("T-1", "frontend-engineer", ["frontend"]), "acceptance": []}]}
check("task without acceptance criteria rejected", any("acceptance" in e for e in validate(no_acceptance)))

bad_budget = {"mode": "quick", "tasks": [{**task("T-1", "frontend-engineer", ["frontend"]), "max_attempts": 9}]}
check("unbounded retry budget rejected", any("max_attempts" in e for e in validate(bad_budget)))

failed = {"check": "unit", "status": "failed", "evidence": "log-1"}
check("identical failure without new evidence stops",
      retry_decision([failed, failed], 3)["retry"] is False)
check("changed evidence permits one retry",
      retry_decision([failed, failed], 3, new_evidence=True)["retry"] is True)
check("attempt budget bounds retries", retry_decision([failed, failed, failed], 3)["retry"] is False)

ok_checks = [{"name": "unit", "status": "passed", "revision": "abc"},
             {"name": "auth", "status": "passed", "revision": "abc"}]
check("evidence gate ready on one passing revision",
      evidence_gate(ok_checks, "abc", "abc")["ready"])
check("evidence gate blocks an empty check set",
      not evidence_gate([], "abc", None)["ready"])
check("evidence gate blocks a required check without a revision",
      not evidence_gate([{"name": "unit", "status": "passed"}], "abc", None)["ready"])
check("skipped check blocks readiness",
      not evidence_gate([{"name": "auth", "status": "skipped", "revision": "abc"}], "abc", "abc")["ready"])
check("stale revision blocks readiness",
      not evidence_gate(ok_checks, "def", "abc")["ready"])
check("failed required check blocks readiness",
      not evidence_gate([{"name": "auth", "status": "failed", "revision": "abc"}], "abc", "abc")["ready"])
check("optional failure does not block when required evidence passes",
      evidence_gate([{"name": "unit", "status": "passed", "revision": "abc"},
                     {"name": "lint", "status": "failed", "revision": "abc", "required": False}],
                    "abc", "abc")["ready"])
check("not_applicable is not a failure",
      evidence_gate([{"name": "browser", "status": "not_applicable", "revision": "abc"}],
                    "abc", "abc")["ready"])
check("unknown check status blocks readiness",
      not evidence_gate([{"name": "x", "status": "weird", "revision": "abc"}], "abc", "abc")["ready"])

# Representative task fixtures: QUICK, STANDARD and EXTENDED.
import json  # noqa: E402
FIXTURES = ROOT / "fixtures" / "v21" / "plans"
EXPECTED = {
    "quick-spacing": {"workers": 1, "rounds": 1},
    "standard-progress": {"workers": 2, "rounds": 3},
    "extended-authorization-migration": {"workers": 4, "rounds": 5},
}
for name, expected in EXPECTED.items():
    plan = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
    check(f"fixture {name} is a valid plan", not validate(plan), str(validate(plan)))
    result = schedule(plan)
    check(f"fixture {name} uses {expected['workers']} workers over {expected['rounds']} rounds",
          result["concurrency"] == expected["workers"] and len(result["rounds"]) == expected["rounds"],
          f"concurrency={result['concurrency']} rounds={len(result['rounds'])}")

V22_FIXTURES = ROOT / "tests" / "fixtures" / "v22" / "plans"
for name, expected in EXPECTED.items():
    path = V22_FIXTURES / f"{name}.json"
    check(f"V22 fixture {name} exists", path.is_file(), str(path))
    if not path.is_file():
        continue
    plan = json.loads(path.read_text(encoding="utf-8"))
    check(f"V22 fixture {name} is a valid plan", not validate(plan), str(validate(plan)))
    result = schedule(plan)
    check(f"V22 fixture {name} uses {expected['workers']} workers over {expected['rounds']} rounds",
          result["concurrency"] == expected["workers"] and len(result["rounds"]) == expected["rounds"],
          f"concurrency={result['concurrency']} rounds={len(result['rounds'])}")

print(f"\n{'ALL DISPATCH CHECKS PASSED' if not fails else str(len(fails)) + ' DISPATCH CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
