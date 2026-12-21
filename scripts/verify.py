#!/usr/bin/env python3
"""Reusable deterministic verification entrypoint for this installer repository.

Runs the V21 gates (parallel by default, `--sequential` to force serial) and
prints per-gate verdicts in gate order:
  1  validate        python scripts/validate.py --agents-live
  2  generate-agents python scripts/generate-agents.py --check
  3  roster          python tests/roster_regression.py
  4  permissions     python tests/permission_regression.py
  5  dispatch        python tests/dispatch_regression.py
  6  improvement     python tests/improvement_regression.py
  7  toolkit         python tests/portable_toolkit_regression.py
  8  fetch-skills    python tests/fetch_skills_regression.py
  9  cli-path        python tests/cli_path_gate_test.py
 10  plugin-log      node tests/plugin_log_containment_test.mjs
 11  project-verify  python tests/verify_project_regression.py
 12  release         python tests/release_artifact_check.py
 13  manifest        python scripts/export-manifest.py --check
 14  routing         python scripts/export-routing.py --check
Exit 1 if any gate fails. Director/operator-executed; specialists never self-run gates.
Usage: python scripts/verify.py [--skip-live] [--sequential]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(label, argv, timeout=600):
    """Run one gate; RETURN (ok, formatted_text). Never prints - thread-safe by construction."""
    try:
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"FAIL  {label} (timeout>{timeout}s)\n"
    tail = "\n".join((r.stdout + r.stderr).splitlines()[-3:])
    return r.returncode == 0, f"{'PASS' if r.returncode == 0 else 'FAIL'}  {label} (exit={r.returncode})\n{tail}\n"


def main():
    live = "--skip-live" not in sys.argv
    parallel = "--sequential" not in sys.argv
    v = [sys.executable, "scripts/validate.py"] + (["--agents-live"] if live else [])
    gates = [
        ("validate (36-agent roster, effective permissions, discovery, hygiene)", v),
        ("generate-agents (catalog matches committed agent files)", [sys.executable, "scripts/generate-agents.py", "--check"]),
        ("roster (36 agents, one primary, V20 mapping, disjoint ownership)", [sys.executable, "tests/roster_regression.py"]),
        ("permissions (last-match-wins, Director read-only, ownership, path equivalence)", [sys.executable, "tests/permission_regression.py"]),
        ("dispatch (dependencies, concurrency caps, retries, evidence gate)", [sys.executable, "tests/dispatch_regression.py"]),
        ("improvement (evidence, review, rollback, no self-granted power)", [sys.executable, "tests/improvement_regression.py"]),
        ("portable toolkit (installer/merge/backup/restore/rollback regressions)", [sys.executable, "tests/portable_toolkit_regression.py"]),
        ("fetch-skills (pinned checkout, hash verify, idempotence, tamper)", [sys.executable, "tests/fetch_skills_regression.py"]),
        ("CLI path gate (isolated path form + rejecting mutation)", [sys.executable, "tests/cli_path_gate_test.py"]),
        ("plugin log containment", ["node", "tests/plugin_log_containment_test.mjs"]),
        ("project verifier (structured statuses, timeouts, redaction)", [sys.executable, "tests/verify_project_regression.py"]),
        ("release artifact (extract + shipped validator)", [sys.executable, "tests/release_artifact_check.py"]),
        ("manifest (exported component manifest matches sources)", [sys.executable, "scripts/export-manifest.py", "--check"]),
        ("routing (exported routing matches agent files)", [sys.executable, "scripts/export-routing.py", "--check"]),
    ]
    if parallel:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=len(gates)) as ex:
            outs = list(ex.map(lambda g: run(g[0], g[1]), gates))
        results = []
        for ok, text in outs:
            print(text, end="")
            results.append(ok)
    else:
        results = []
        for label, argv in gates:
            ok, text = run(label, argv)
            print(text, end="")
            results.append(ok)
    print(f"{sum(results)}/{len(results)} gates passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
