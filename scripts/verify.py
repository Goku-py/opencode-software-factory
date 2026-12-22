#!/usr/bin/env python3
"""Reusable deterministic verification entrypoint for this installer repository.

Runs the factory gates (parallel by default, `--sequential` to force serial) and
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
 15  docs-claims     python scripts/check_docs_claims.py
Exit 1 if any gate fails. Director/operator-executed; specialists never self-run gates.
Usage: python scripts/verify.py [--skip-live] [--sequential] [--report json|json:<path>|<path>] [--json]
  --report json       print a machine-readable report (gate label, exit code, status,
                      duration, summary) instead of the human lines.
  --report json:<path> write that report to the file (first colon splits the form).
  --report <path>     write that report to the file.
  A timeout is reported as "timeout", never "passed".
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Per-gate headroom. The toolkit suite has taken 117-918 s depending on load:
# 918.2 s standalone at its slowest, ~117 s in the captured V22 runs. The 1800 s
# budget covers the worst case; every other gate keeps 600 s. A timeout is
# still a failure.
GATE_TIMEOUTS = {
    "portable toolkit (installer/merge/backup/restore/rollback regressions)": 1800,
}
DEFAULT_TIMEOUT = 600


def run(label, argv, timeout=None):
    """Run one gate; return (ok, formatted_text, record). Never prints."""
    if timeout is None:
        timeout = GATE_TIMEOUTS.get(label, DEFAULT_TIMEOUT)
    started = time.monotonic()
    try:
        result = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        duration = round(time.monotonic() - started, 1)
        return False, f"FAIL  {label} (timeout>{timeout}s)\n", {
            "label": label, "command": " ".join(argv), "exit_code": None,
            "status": "timeout", "duration_s": duration}
    duration = round(time.monotonic() - started, 1)
    tail = "\n".join((result.stdout + result.stderr).splitlines()[-3:])
    ok = result.returncode == 0
    return ok, f"{'PASS' if ok else 'FAIL'}  {label} (exit={result.returncode})\n{tail}\n", {
        "label": label, "command": " ".join(argv), "exit_code": result.returncode,
        "status": "passed" if ok else "failed", "duration_s": duration}


def report_target(argv):
    """None = human output; "json" = stdout JSON; anything else = a file path.

    Accepted forms: ``--json``, ``--report json``, ``--report json:<path>``,
    ``--report <path>``.
    """
    if "--json" in argv:
        return "json"
    if "--report" not in argv:
        return None
    index = argv.index("--report")
    value = argv[index + 1] if index + 1 < len(argv) else "json"
    if value.startswith("json:"):
        # "json:<path>" - split on the FIRST colon only, so a Windows drive
        # letter in the path survives.
        return value.split(":", 1)[1] or "json"
    return value


def main():
    argv = sys.argv
    live = "--skip-live" not in argv
    parallel = "--sequential" not in argv
    target = report_target(argv)
    v = [sys.executable, "scripts/validate.py"] + (["--agents-live"] if live else [])
    gates = [
        ("validate (33-role roster, effective permissions, discovery, hygiene)", v),
        ("generate-agents (catalog matches committed agent files)", [sys.executable, "scripts/generate-agents.py", "--check"]),
        ("roster (33 roles, one primary, 32 subagents, V21 -> V22 mapping, disjoint ownership)", [sys.executable, "tests/roster_regression.py"]),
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
        ("docs claims (README/CHANGELOG/active docs match config)", [sys.executable, "scripts/check_docs_claims.py"]),
    ]
    records = []
    ok_flags = []

    def collect(ok, text, record):
        ok_flags.append(ok)
        records.append(record)
        if target is None:
            print(text, end="")

    if parallel:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=len(gates)) as executor:
            for ok, text, record in executor.map(lambda gate: run(gate[0], gate[1]), gates):
                collect(ok, text, record)
    else:
        for label, gate_argv in gates:
            collect(*run(label, gate_argv))

    passed = sum(1 for record in records if record["status"] == "passed")
    summary = {
        "total": len(records),
        "passed": passed,
        "failed": sum(1 for record in records if record["status"] == "failed"),
        "blocked": sum(1 for record in records if record["status"] == "blocked"),
        "timeout": sum(1 for record in records if record["status"] == "timeout"),
        "gates_passed": f"{passed}/{len(records)}",
    }
    if target is None:
        print(f"{passed}/{len(records)} gates passed")
    else:
        blob = json.dumps({"gates": records, "summary": summary}, indent=2)
        if target == "json":
            print(blob)
        else:
            Path(target).write_text(blob + "\n", encoding="utf-8")
    return 0 if all(ok_flags) else 1


if __name__ == "__main__":
    sys.exit(main())
