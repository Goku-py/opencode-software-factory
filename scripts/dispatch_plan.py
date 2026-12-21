#!/usr/bin/env python3
"""Deterministic dependency-aware dispatch planner and ownership guard.

Reads a task plan (JSON), validates owners against the V21 catalog, rejects
overlapping writers from different owners, bounds retries, orders tasks by
dependency, and emits parallel rounds capped at the mode's concurrency
(Quick 1, Standard 2, Extended 4).

It is a planner, not a runtime executor: OpenCode's plugin API exposes no
trusted pre-execution interception for every tool, so the guard is enforced by
the Director following the plan, and its decisions are testable here.

Plan schema::

  {"mode": "standard",
   "tasks": [{"task_id": "T-1", "owner": "frontend-engineer", "goal": "...",
              "write_paths": ["frontend"], "depends_on": [],
              "acceptance": ["..."], "risk": "low", "max_attempts": 2}]}

Evidence schema (``--evidence``)::

  {"revision": "abc123", "verified_revision": "abc123",
   "checks": [{"name": "race test", "status": "passed", "revision": "abc123"}]}

Retry schema (``--retry``)::

  {"attempts": [{"check": "unit", "status": "failed", "evidence": "log-1"}],
   "new_evidence": false}

Usage:
  python scripts/dispatch_plan.py --plan plan.json [--json]
  python scripts/dispatch_plan.py --plan plan.json --evidence evidence.json
  python scripts/dispatch_plan.py --retry retry.json
Exit 0 = valid/ready, 1 = invalid/blocked.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from factory_policy import (catalog_agents, concurrency_limit, evidence_gate,
                            is_unsafe_relative_path, load_catalog, normalize_path,
                            path_contained_in, paths_overlap, retry_decision)


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate(plan: dict, agents: dict[str, dict] | None = None,
             catalog: dict | None = None) -> list[str]:
    agents = agents or catalog_agents()
    catalog = catalog or load_catalog()
    errors: list[str] = []
    mode = str(plan.get("mode", "")).lower()
    if mode not in {"quick", "standard", "extended"}:
        errors.append(f"unknown mode {plan.get('mode')!r}")
    tasks = plan.get("tasks") or []
    if not tasks:
        errors.append("plan has no tasks")
    ids = [t.get("task_id") for t in tasks]
    if len(ids) != len(set(ids)):
        errors.append("duplicate task_id")
    known = set(ids)
    max_attempts = int(catalog["retry"]["max_attempts"])
    by_id = {t.get("task_id"): t for t in tasks}
    for task in tasks:
        tid = task.get("task_id")
        owner = task.get("owner")
        if owner not in agents:
            errors.append(f"{tid}: unknown owner {owner!r}")
            continue
        if not task.get("acceptance"):
            errors.append(f"{tid}: no acceptance criteria")
        attempts = int(task.get("max_attempts", max_attempts))
        if attempts < 1 or attempts > max_attempts:
            errors.append(f"{tid}: max_attempts {attempts} outside 1..{max_attempts}")
        for dep in task.get("depends_on", []):
            if dep not in known:
                errors.append(f"{tid}: unknown dependency {dep!r}")
        owned = agents[owner].get("write_paths", [])
        for path in task.get("write_paths", []):
            norm = normalize_path(path)
            if not norm or is_unsafe_relative_path(path):
                errors.append(f"{tid}: unsafe write path {path!r}")
                continue
            if not any(path_contained_in(norm, area) for area in owned):
                errors.append(f"{tid}: {owner} does not own {path!r}")
    # cycles
    state: dict[str, int] = {}
    def visit(node: str, trail: list[str]) -> None:
        if state.get(node) == 1:
            errors.append("dependency cycle: " + " -> ".join(trail + [node]))
            return
        if state.get(node) == 2:
            return
        state[node] = 1
        for dep in by_id.get(node, {}).get("depends_on", []):
            visit(dep, trail + [node])
        state[node] = 2
    for tid in known:
        visit(tid, [])
    # conflicting writers from different owners
    for i, a in enumerate(tasks):
        for b in tasks[i + 1:]:
            if a.get("owner") == b.get("owner"):
                continue
            for pa in a.get("write_paths", []):
                for pb in b.get("write_paths", []):
                    if paths_overlap(pa, pb):
                        errors.append(f"{a['task_id']} and {b['task_id']} overlap on "
                                      f"{pa!r}/{pb!r} with different owners")
    return errors


def schedule(plan: dict, agents: dict[str, dict] | None = None,
             catalog: dict | None = None) -> dict:
    agents = agents or catalog_agents()
    catalog = catalog or load_catalog()
    mode = str(plan.get("mode", "quick")).lower()
    limit = concurrency_limit(mode, catalog)
    tasks = {t["task_id"]: t for t in plan.get("tasks", [])}
    done: set[str] = set()
    rounds: list[list[str]] = []
    serial_order: list[str] = []
    while len(done) < len(tasks):
        ready = [tid for tid, t in tasks.items() if tid not in done
                 and all(d in done for d in t.get("depends_on", []))]
        if not ready:
            raise ValueError("no ready task: dependency deadlock")
        ready.sort()
        wave: list[str] = []
        for tid in ready:
            if len(wave) >= limit:
                break
            paths = tasks[tid].get("write_paths", [])
            if any(paths_overlap(p, q) for other in wave for p in paths
                   for q in tasks[other].get("write_paths", [])):
                continue  # serialize overlapping writers
            wave.append(tid)
        if not wave:
            wave = [ready[0]]
        for tid in wave:
            done.add(tid)
            serial_order.append(tid)
        rounds.append(wave)
    return {"mode": mode, "concurrency": limit, "rounds": rounds,
            "serial_order": serial_order, "parallel_depth": len(rounds),
            "serial_baseline": len(tasks)}


def main(argv: list[str]) -> int:
    if "--retry" in argv:
        doc = load(argv[argv.index("--retry") + 1])
        decision = retry_decision(doc.get("attempts", []),
                                  int(doc.get("max_attempts", 2)),
                                  bool(doc.get("new_evidence", False)))
        print(json.dumps(decision, indent=2))
        return 0 if decision["retry"] else 1
    if "--plan" not in argv:
        print("usage: dispatch_plan.py --plan <file> [--evidence <file>] [--json]")
        return 2
    plan = load(argv[argv.index("--plan") + 1])
    errors = validate(plan)
    if errors:
        print("BLOCKED")
        for error in errors:
            print(f"  - {error}")
        return 1
    result = schedule(plan)
    if "--evidence" in argv:
        evidence = load(argv[argv.index("--evidence") + 1])
        gate = evidence_gate(evidence.get("checks", []), evidence.get("revision", ""),
                             evidence.get("verified_revision"))
        result["evidence_gate"] = gate
    if "--json" in argv:
        print(json.dumps(result, indent=2))
    else:
        for i, wave in enumerate(result["rounds"], 1):
            print(f"round {i} (max {result['concurrency']}): {', '.join(wave)}")
        print(f"parallel depth {result['parallel_depth']} vs serial {result['serial_baseline']}")
        if "evidence_gate" in result:
            gate = result["evidence_gate"]
            print(f"evidence gate: {'READY' if gate['ready'] else 'BLOCKED'}")
            for reason in gate["reasons"]:
                print(f"  - {reason}")
    return 0 if result.get("evidence_gate", {"ready": True})["ready"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
