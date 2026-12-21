#!/usr/bin/env python3
"""Run the deterministic factory benchmark against a repository snapshot.

Usage:
  python benchmarks/run_benchmark.py [--repo <root>] [--label v21]
                                     [--tasks benchmarks/tasks.json]
                                     [--out dist/bench-v21.json]
                                     [--baseline dist/bench-v20.json]

Each task runs its command sequence in the target repository with a fresh
disposable {tmp} directory and a bounded timeout. Records real exit codes,
durations and output tails. Agent-execution tasks are listed as NOT RUN with
their reason - this harness never fabricates model results.

Exit 0 when every runnable required task passed (or was skipped because its
required component is absent from that snapshot), else 1.
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def opt(args, key, default=None):
    if key not in args:
        return default
    i = args.index(key)
    return args[i + 1] if i + 1 < len(args) else default


def tail(text, n=6):
    lines = [l for l in (text or "").replace("\r", "").splitlines() if l.strip()]
    return "\n".join(lines[-n:])[:800]


def run_task(task, repo):
    row = {"id": task["id"], "category": task["category"], "difficulty": task.get("difficulty"),
           "status": "passed", "steps": [], "duration_s": 0.0}
    requires = task.get("requires")
    if requires and not (repo / requires).is_file():
        row["status"] = "skipped"
        row["reason"] = f"component absent from this snapshot: {requires}"
        return row
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="factory-bench-") as tmp:
        for step in task["steps"]:
            command = step.replace("{tmp}", tmp.replace("\\", "/"))
            t0 = time.monotonic()
            try:
                proc = subprocess.run(command, cwd=repo, shell=True, capture_output=True,
                                      text=True, encoding="utf-8", errors="replace",
                                      timeout=task.get("timeout", 600))
                status = "passed" if proc.returncode == 0 else "failed"
                record = {"command": step, "status": status, "exit_code": proc.returncode,
                          "duration_s": round(time.monotonic() - t0, 2),
                          "tail": tail((proc.stdout or "") + (proc.stderr or ""))}
            except subprocess.TimeoutExpired:
                status = "failed"
                record = {"command": step, "status": status, "exit_code": None,
                          "duration_s": round(time.monotonic() - t0, 2),
                          "tail": f"timeout after {task.get('timeout', 600)}s"}
            row["steps"].append(record)
            if status != "passed":
                row["status"] = "failed"
                break
    row["duration_s"] = round(time.monotonic() - started, 2)
    return row


def summarize(rows):
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return counts


def main():
    args = sys.argv[1:]
    repo = Path(opt(args, "--repo", str(ROOT))).expanduser().resolve()
    label = opt(args, "--label", "current")
    tasks_path = Path(opt(args, "--tasks", str(ROOT / "benchmarks" / "tasks.json")))
    out_path = Path(opt(args, "--out", str(ROOT / "dist" / f"bench-{label}.json")))
    baseline_path = opt(args, "--baseline")
    if not (repo / "scripts" / "validate.py").is_file():
        print(f"FAIL not a factory snapshot: {repo}")
        return 2
    spec = json.loads(tasks_path.read_text(encoding="utf-8"))
    rows = []
    print(f"repo: {repo}\nlabel: {label}")
    for task in spec.get("tasks", []):
        row = run_task(task, repo)
        rows.append(row)
        print(f"{row['status'].upper():8} {row['id']:24} {row['duration_s']:6.2f}s")
        if row["status"] == "failed":
            bad = next(s for s in row["steps"] if s["status"] != "passed")
            print(f"         {bad['command']} -> exit={bad['exit_code']}\n         {tail(bad['tail'])}")
        elif row["status"] == "skipped":
            print(f"         {row['reason']}")
    agent_tasks = [{"id": t["id"], "status": "NOT_RUN", "reason": t.get("reason", "")}
                   for t in spec.get("agent_tasks", []) if not t.get("run", True)]
    for t in agent_tasks:
        print(f"NOT_RUN  {t['id']:24} {t['reason']}")
    counts = summarize(rows)
    result = {"schema": 1, "label": label, "repo": str(repo), "tasks": rows,
              "agent_tasks": agent_tasks, "summary": counts}
    if baseline_path and Path(baseline_path).is_file():
        base = json.loads(Path(baseline_path).read_text(encoding="utf-8"))
        base_ids = {t["id"]: t["status"] for t in base.get("tasks", [])}
        result["baseline"] = {"label": base.get("label"), "summary": base.get("summary"),
                              "delta": {r["id"]: {"before": base_ids.get(r["id"]),
                                                 "after": r["status"]} for r in rows}}
        changed = [k for k, v in result["baseline"]["delta"].items() if v["before"] != v["after"]]
        print(f"baseline {base.get('label')}: {len(changed)} task status change(s)"
              + (f" -> {[(k, result['baseline']['delta'][k]) for k in changed]}" if changed else ""))
    print("summary: " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"results: {out_path}")
    return 0 if counts.get("failed", 0) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
