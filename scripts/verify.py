#!/usr/bin/env python3
"""Reusable deterministic verification entrypoint (Trust Ladder §2).

Runs the project's gates (parallel by default, `--sequential` to force serial) and prints per-gate verdicts in gate order:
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
    """Run one gate; RETURN (ok, formatted_text). Never prints — thread-safe by construction (H1 cure)."""
    try:
        r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        return False, f"FAIL  {label} (timeout>300s)\n"
    tail = "\n".join((r.stdout + r.stderr).splitlines()[-3:])
    ok = (parse(r.stdout + r.stderr) if parse else r.returncode == 0)
    return ok, f"{'PASS' if ok else 'FAIL'}  {label} (exit={r.returncode})\n{tail}\n"

def contrast_ok(out):
    import re
    m = re.search(r"summary:\s*(\d+) PASS, (\d+) FAIL, (\d+) MISSING", out)
    return bool(m) and int(m.group(1)) >= 14 and int(m.group(2)) == 0 and int(m.group(3)) == 0

def main():
    live = "--skip-live" not in sys.argv
    parallel = "--sequential" not in sys.argv  # default parallel (Phase 8 attested single-pair timing, not an interleaved rate); --sequential forces serial
    v = [sys.executable, "scripts/validate.py"] + (["--agents-live"] if live else [])
    gates = [
        ("validate (exact permission sets, discovery, hygiene)", v, None),
        ("architecture enforcement", [sys.executable, "scripts/architecture_check.py"], None),
        ("integration suite (23 checks incl /api/stats)", [sys.executable, "tests/integration_test.py"], None),
        ("property checks (seeded P1-P5)", [sys.executable, "scripts/property_checks.py"], None),
        ("contrast measurement (stdout-parsed)", [sys.executable, "tests/contrast_check.py"], contrast_ok),
    ]
    if parallel:
        # Gates are independent subprocesses (own free ports / read-only): run concurrently.
        # Workers RETURN text; only the main thread prints, in gate order (thread-safe, H1 cure).
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=len(gates)) as ex:
            outs = list(ex.map(lambda g: run(g[0], g[1], parse=g[2]), gates))
        results = []
        for ok, text in outs:
            print(text, end="")
            results.append(ok)
    else:
        results = []
        for label, argv, parse in gates:
            ok, text = run(label, argv, parse=parse)
            print(text, end="")
            results.append(ok)
    print(f"{sum(results)}/{len(results)} gates passed")
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(main())
