#!/usr/bin/env python3
"""Reusable deterministic verification entrypoint for this installer repository.

Runs the installer/configuration gates (parallel by default, `--sequential` to force serial) and
prints per-gate verdicts in gate order:
  1 validate        python scripts/validate.py --agents-live
  2 toolkit         python tests/portable_toolkit_regression.py
  3 fetch-skills    python tests/fetch_skills_regression.py
  4 cli-path        python tests/cli_path_gate_test.py
  5 plugin-log      node tests/plugin_log_containment_test.mjs
Exit 1 if any gate fails. Director/operator-executed; specialists never self-run gates.
Usage: python scripts/verify.py [--skip-live] [--sequential]
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run(label, argv, timeout=600):
    """Run one gate; RETURN (ok, formatted_text). Never prints - thread-safe by construction."""
    try:
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"FAIL  {label} (timeout>{timeout}s)\n"
    tail = "\n".join((r.stdout + r.stderr).splitlines()[-3:])
    return r.returncode == 0, f"{'PASS' if r.returncode == 0 else 'FAIL'}  {label} (exit={r.returncode})\n{tail}\n"

def main():
    live = "--skip-live" not in sys.argv
    parallel = "--sequential" not in sys.argv
    v = [sys.executable, "scripts/validate.py"] + (["--agents-live"] if live else [])
    gates = [
        ("validate (structure, exact permission sets, discovery, hygiene)", v),
        ("portable toolkit (installer/merge/backup/restore/rollback regressions)", [sys.executable, "tests/portable_toolkit_regression.py"]),
        ("fetch-skills (pinned checkout, hash verify, idempotence, tamper)", [sys.executable, "tests/fetch_skills_regression.py"]),
        ("CLI path gate (isolated path form + rejecting mutation)", [sys.executable, "tests/cli_path_gate_test.py"]),
        ("plugin log containment", ["node", "tests/plugin_log_containment_test.mjs"]),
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
