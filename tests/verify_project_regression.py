#!/usr/bin/env python3
"""Regression tests for scripts/verify_project.py (structured, honest statuses).

Run: python tests/verify_project_regression.py
Exit 0 only when every check passes. Uses disposable Temp directories only.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "verify_project.py"
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())


def run(args, cwd):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120)


def project(base, name, checks):
    root = base / name
    root.mkdir()
    (root / "verification.json").write_text(json.dumps({"schema": 1, "checks": checks}),
                                           encoding="utf-8")
    return root


PY = sys.executable


def main():
    base = Path(tempfile.mkdtemp(prefix="verify-project-"))
    try:
        # 1. --list never executes anything.
        root = project(base, "list", [
            {"name": "marker", "command": f'"{PY}" -c "open(\'ran.txt\',\'w\').write(\'x\')"'}])
        r = run(["--root", str(root), "--list"], base)
        check("--list prints planned checks and runs none",
              r.returncode == 0 and "marker" in r.stdout and not (root / "ran.txt").exists(),
              f"rc={r.returncode}")

        # 2. All checks pass.
        root = project(base, "pass", [
            {"name": "ok", "command": f'"{PY}" -c "print(1)"'},
            {"name": "ok2", "command": [PY, "-c", "print(2)"], "stage": "full"}])
        r = run(["--root", str(root)], base)
        check("all passing checks -> exit 0 and passed statuses",
              r.returncode == 0 and r.stdout.count("PASSED") == 2 and "overall=passed" in r.stdout,
              f"rc={r.returncode}")

        # 3. A required failure fails the run.
        root = project(base, "required-fail", [
            {"name": "bad", "command": f'"{PY}" -c "import sys; sys.exit(3)"'}])
        r = run(["--root", str(root)], base)
        check("required failure -> exit 1, failed status, exit code recorded",
              r.returncode == 1 and "FAILED" in r.stdout and "exit=3" in r.stdout
              and "overall=failed" in r.stdout,
              f"rc={r.returncode}")

        # 4. An optional failure is reported but does not fail the run.
        root = project(base, "optional-fail", [
            {"name": "bad", "command": f'"{PY}" -c "import sys; sys.exit(1)"', "required": False}])
        r = run(["--root", str(root)], base)
        check("optional failure -> exit 0, still reported failed",
              r.returncode == 0 and "FAILED" in r.stdout and "overall=passed" in r.stdout,
              f"rc={r.returncode}")

        # 5. --fast skips full-stage checks and counts exactly the skipped ones.
        root = project(base, "fast", [
            {"name": "quick1", "command": f'"{PY}" -c "print(1)"', "stage": "fast"},
            {"name": "quick2", "command": f'"{PY}" -c "print(2)"', "stage": "fast"},
            {"name": "slow", "command": f'"{PY}" -c "print(3)"', "stage": "full"}])
        r = run(["--root", str(root), "--fast"], base)
        check("--fast runs fast stage and counts only the skipped full stage",
              r.returncode == 0 and "PASSED quick1" in r.stdout and "PASSED quick2" in r.stdout
              and "SKIP  slow" in r.stdout and "passed=2" in r.stdout and "skipped=1" in r.stdout,
              f"rc={r.returncode}")

        # 5b. --fast with nothing in the fast stage must not claim success.
        root = project(base, "fast-empty", [
            {"name": "slow1", "command": f'"{PY}" -c "print(1)"', "stage": "full"},
            {"name": "slow2", "command": f'"{PY}" -c "print(2)"', "stage": "full"}])
        r = run(["--root", str(root), "--fast"], base)
        check("--fast with no fast checks -> overall=skipped, never passed",
              r.returncode == 0 and "overall=skipped" in r.stdout
              and "overall=passed" not in r.stdout and "PASSED" not in r.stdout,
              f"rc={r.returncode}")

        # 5c. Secret-shaped output is redacted in the human tail and in JSON.
        root = project(base, "redaction", [
            {"name": "leaky", "required": False,
             "command": [PY, "-c", "import sys; print('api_key=' + 'SUPERSECRET' + '123456789', file=sys.stderr); sys.exit(1)"]}])
        out = base / "redaction.json"
        r = run(["--root", str(root), "--json", str(out)], base)
        blob = out.read_text(encoding="utf-8") if out.is_file() else ""
        secret = "SUPERSECRET" + "123456789"
        check("secret-shaped output is redacted (stdout and JSON)",
              r.returncode == 0 and secret not in r.stdout and secret not in blob
              and "[REDACTED]" in r.stdout,
              f"rc={r.returncode} leaked_stdout={secret in r.stdout} leaked_json={secret in blob}")

        # 6. A missing command is blocked, not passed; required blocked fails the run.
        root = project(base, "blocked", [
            {"name": "missing", "command": "definitely-not-a-real-command-xyz"}])
        r = run(["--root", str(root)], base)
        check("missing command -> blocked and nonzero",
              r.returncode == 1 and "BLOCKED" in r.stdout and "overall=failed" in r.stdout,
              f"rc={r.returncode}")

        # 6b. MISSING_COMMAND recognizes a missing command from every shell's
        # message, including a path-prefixed shell name (Ubuntu /bin/sh is dash),
        # and does not mistake unrelated "not found" errors for it.
        spec = importlib.util.spec_from_file_location("verify_project_under_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        missing_msgs = [
            "/bin/sh: 1: definitely-not-a-real-command-xyz: not found",
            "sh: 1: definitely-not-a-real-command-xyz: not found",
            "/usr/bin/dash: 1: nope: not found",
            "bash: line 1: nope: command not found",
        ]
        unrelated_msgs = [
            "error: config file not found",
            "make: *** No rule to make target 'x'. Stop.",
        ]
        missed = [m for m in missing_msgs if not module.MISSING_COMMAND.search(m)]
        false_hits = [m for m in unrelated_msgs if module.MISSING_COMMAND.search(m)]
        check("MISSING_COMMAND recognizes path-prefixed shells, ignores unrelated errors",
              not missed and not false_hits,
              f"missed={missed} false_hits={false_hits}")

        # 7. Timeout is a failure with explicit evidence.
        root = project(base, "timeout", [
            {"name": "slow", "command": f'"{PY}" -c "import time; time.sleep(10)"', "timeout": 1}])
        r = run(["--root", str(root)], base)
        check("timeout -> failed with timeout evidence",
              r.returncode == 1 and "FAILED slow" in r.stdout and "timeout after 1s" in r.stdout,
              f"rc={r.returncode}")

        # 8. JSON output is structured and statuses are from the supported set.
        root = project(base, "json", [
            {"name": "ok", "command": f'"{PY}" -c "print(1)"'},
            {"name": "bad", "command": f'"{PY}" -c "import sys; sys.exit(2)"', "required": False}])
        out = base / "out.json"
        r = run(["--root", str(root), "--json", str(out)], base)
        data = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
        statuses = {c.get("status") for c in data.get("checks", [])}
        check("--json writes structured results with supported statuses",
              r.returncode == 0 and data.get("summary", {}).get("failed") == 1
              and statuses <= {"passed", "failed", "skipped", "blocked", "not_applicable"},
              f"rc={r.returncode} statuses={sorted(s for s in statuses if s)}")

        # 9. An empty project is not_applicable, not passed.
        empty = base / "empty"
        empty.mkdir()
        r = run(["--root", str(empty)], base)
        check("empty project -> not_applicable overall, exit 0",
              r.returncode == 0 and "overall=not_applicable" in r.stdout,
              f"rc={r.returncode}")

        # 10. Malformed configuration is refused before running anything.
        root = base / "malformed"
        root.mkdir()
        (root / "verification.json").write_text('{"checks": [{"name": "x"}]}', encoding="utf-8")
        r = run(["--root", str(root)], base)
        check("check without a command is refused (exit 2)",
              r.returncode == 2 and "command must be" in r.stdout,
              f"rc={r.returncode}")

        # 11. Auto-detection: a package.json with declared scripts is discovered.
        root = base / "autodetect"
        root.mkdir()
        (root / "package.json").write_text(json.dumps({"scripts": {"test": "echo ok"}}),
                                          encoding="utf-8")
        r = run(["--root", str(root), "--list"], base)
        check("auto-detection lists only declared package scripts",
              r.returncode == 0 and "unit tests" in r.stdout and "build" not in r.stdout,
              f"rc={r.returncode}")
    finally:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    passed = sum(1 for _, ok in results if ok)
    failed = [n for n, ok in results if not ok]
    print(f"summary: {passed}/{len(results)} checks passed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
