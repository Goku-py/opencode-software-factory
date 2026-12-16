#!/usr/bin/env python3
"""Reusable deterministic verification entrypoint (Trust Ladder §2).

Runs the project's gates in order and prints a per-gate verdict:
  1 validate        python scripts/validate.py --agents-live
  2 architecture    python scripts/architecture_check.py
  3 integration     python tests/integration_test.py
  4 property        python scripts/property_checks.py
  5 contrast        python tests/contrast_check.py  (stdout-parsed: exit 0 by design even on FAIL — see L3 note in docs/VERIFICATION_CONTRACT.md)
Exit 1 if any gate fails. Director/operator-executed; specialists never self-run gates (H1 separation).
Usage: python scripts/verify.py [--skip-live]
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run(label, argv, parse=None):
    r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = "\n".join((r.stdout + r.stderr).splitlines()[-3:])
    ok = (parse(r.stdout + r.stderr) if parse else r.returncode == 0)
    print(f"{'PASS' if ok else 'FAIL'}  {label} (exit={r.returncode})\n{tail}\n")
    return ok

def main():
    live = "--skip-live" not in sys.argv
    results = []
    v = [sys.executable, "scripts/validate.py"] + (["--agents-live"] if live else [])
    results.append(run("validate (exact permission sets, discovery, hygiene)", v))
    results.append(run("architecture enforcement", [sys.executable, "scripts/architecture_check.py"]))
    results.append(run("integration suite (23 checks incl /api/stats)", [sys.executable, "tests/integration_test.py"]))
    results.append(run("property checks (seeded P1-P5)", [sys.executable, "scripts/property_checks.py"]))
    def contrast_ok(out):
        import re
        m = re.search(r"summary:\s*(\d+) PASS, (\d+) FAIL, (\d+) MISSING", out)
        return bool(m) and int(m.group(1)) >= 14 and int(m.group(2)) == 0 and int(m.group(3)) == 0
    results.append(run("contrast measurement (stdout-parsed)", [sys.executable, "tests/contrast_check.py"],
                       parse=contrast_ok))
    print(f"{sum(results)}/{len(results)} gates passed")
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(main())
