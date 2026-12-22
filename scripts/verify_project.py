#!/usr/bin/env python3
"""Reusable verification runner for applications built with this factory.

Runs a project's declared checks (verification.json) or auto-detected ones, with
bounded timeouts, redacted output tails and structured statuses:
passed | failed | skipped | blocked | not_applicable.

A skipped or blocked check is never reported as passed. Required failures make
the exit code nonzero.

Usage:
  python scripts/verify_project.py --root <project> [--fast|--full]
                                   [--config verification.json] [--json out.json] [--list]

verification.json (optional; project-owned):
  {
    "schema": 1,
    "checks": [
      {"name": "unit tests", "command": "npm test", "kind": "test",
       "required": true, "stage": "fast", "timeout": 300}
    ]
  }
command may be a string (run through the platform shell) or an argv list.
Runs only the project's own checks - it never starts servers or uses credentials.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

STATUSES = ("passed", "failed", "skipped", "blocked", "not_applicable")
DEFAULT_TIMEOUT = 600
MAX_TIMEOUT = 3600
TAIL_LINES = 20
TAIL_CHARS = 1500
REDACT = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"Bearer\s+[A-Za-z0-9._-]{16,}|"
    r"(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})",
    re.I,
)


# Evidence that the shell could not find the command itself (blocked), as
# opposed to the command running and failing. Covers cmd.exe, PowerShell,
# bash/zsh ("command not found") and dash/sh ("sh: 1: name: not found"). The
# shell name may be path-prefixed (e.g. "/bin/sh: 1: name: not found" on
# Ubuntu, where /bin/sh is dash).
MISSING_COMMAND = re.compile(
    r"is not recognized as an internal or external command"
    r"|not recognized as the name of a cmdlet"
    r"|command not found"
    r"|(?:^|[\r\n])[ \t]*(?:(?:[A-Za-z]:)?(?:[/\\][\w.-]+)*[/\\])?"
    r"(?:sh|dash|bash|zsh)(?::[ \t]*\d+)?:[^\r\n]*: not found\b",
    re.I,
)


def redact(text):
    return REDACT.sub("[REDACTED]", text or "")


def tail(text):
    lines = [l for l in (text or "").replace("\r", "").splitlines() if l.strip()]
    out = "\n".join(lines[-TAIL_LINES:])
    return redact(out)[-TAIL_CHARS:]


def opt(args, key, default=None):
    if key not in args:
        return default
    i = args.index(key)
    return args[i + 1] if i + 1 < len(args) else default


def load_config(root, config_path):
    path = Path(config_path) if config_path else root / "verification.json"
    if not path.is_file():
        return None, None
    data = json.loads(path.read_text(encoding="utf-8"))
    checks = data.get("checks")
    if not isinstance(checks, list):
        raise ValueError(f"{path}: 'checks' must be a list")
    return data, path


def auto_checks(root):
    """Conservative detection: only checks a project actually declares."""
    checks = []

    def add(name, command, kind, stage, required=True):
        checks.append({"name": name, "command": command, "kind": kind,
                       "stage": stage, "required": required})

    pkg = root / "package.json"
    if pkg.is_file():
        try:
            scripts = json.loads(pkg.read_text(encoding="utf-8")).get("scripts") or {}
        except (json.JSONDecodeError, OSError):
            scripts = {}
        if "lint" in scripts:
            add("lint", "npm run lint", "lint", "fast", required=False)
        if "test" in scripts:
            add("unit tests", "npm test", "test", "fast")
        if "build" in scripts:
            add("build", "npm run build", "build", "full")
    if (root / "pyproject.toml").is_file() or (root / "pytest.ini").is_file() \
            or (root / "tests").is_dir() or (root / "test").is_dir():
        add("python compile", f'"{sys.executable}" -m compileall -q .', "build", "fast")
        add("pytest", f'"{sys.executable}" -m pytest -q', "test", "full", required=False)
    if (root / "Cargo.toml").is_file():
        add("cargo test", "cargo test", "test", "full")
    if (root / "go.mod").is_file():
        add("go test", "go test ./...", "test", "full")
    return checks


def normalize(raw, index):
    if not isinstance(raw, dict):
        raise ValueError(f"check #{index} is not an object")
    name = str(raw.get("name") or f"check-{index}")
    command = raw.get("command")
    if not (isinstance(command, str) and command.strip()) and \
            not (isinstance(command, list) and command and all(isinstance(c, str) for c in command)):
        raise ValueError(f"check '{name}': command must be a non-empty string or argv list")
    timeout = raw.get("timeout", DEFAULT_TIMEOUT)
    if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout <= 0:
        raise ValueError(f"check '{name}': timeout must be a positive integer")
    return {
        "name": name,
        "command": command,
        "kind": str(raw.get("kind") or "check"),
        "required": bool(raw.get("required", True)),
        "stage": str(raw.get("stage") or "full"),
        "timeout": min(timeout, MAX_TIMEOUT),
    }


def should_skip(check, fast):
    """True when --fast excludes this check (its stage is not 'fast')."""
    return fast and check["stage"] != "fast"


def run_check(check, root):
    started = time.monotonic()
    row = {"name": check["name"], "kind": check["kind"], "required": check["required"],
           "stage": check["stage"],
           "command": ([redact(c) for c in check["command"]] if isinstance(check["command"], list)
                       else redact(check["command"])),
           "status": None,
           "exit_code": None, "duration_s": None, "timed_out": False, "tail": ""}
    if isinstance(check["command"], list):
        argv, shell = check["command"], False
    else:
        argv, shell = check["command"], True
    try:
        proc = subprocess.run(argv, cwd=root, shell=shell, capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=check["timeout"])
        row["exit_code"] = proc.returncode
        combined = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0 and MISSING_COMMAND.search(combined):
            row["status"] = "blocked"
            row["tail"] = "command not found"
        else:
            row["status"] = "passed" if proc.returncode == 0 else "failed"
            row["tail"] = tail(combined)
    except subprocess.TimeoutExpired:
        row["status"] = "failed"
        row["timed_out"] = True
        row["tail"] = f"timeout after {check['timeout']}s"
    except FileNotFoundError:
        row["status"] = "blocked"
        row["tail"] = "command not found"
    except OSError as exc:
        row["status"] = "blocked"
        row["tail"] = redact(f"{type(exc).__name__}: {exc}")
    row["duration_s"] = round(time.monotonic() - started, 2)
    return row


def summarize(rows, planned, fast):
    counts = {s: 0 for s in STATUSES}
    for row in rows:
        counts[row["status"]] += 1
    skipped = [c for c in planned if should_skip(c, fast)]
    counts["skipped"] = len(skipped)
    required_bad = [r["name"] for r in rows if r["required"] and r["status"] in ("failed", "blocked")]
    if not planned:
        overall = "not_applicable"
    elif not rows and skipped:
        # Nothing ran: never report this as passed.
        overall = "skipped"
    else:
        overall = "failed" if required_bad else "passed"
    return counts, overall, required_bad


def main():
    args = sys.argv[1:]
    root = Path(opt(args, "--root", ".")).expanduser().resolve()
    if not root.is_dir():
        print(f"FAIL root is not a directory: {root}")
        return 2
    fast = "--fast" in args
    if fast and "--full" in args:
        print("FAIL --fast and --full are mutually exclusive")
        return 2
    try:
        _, cfg_path = load_config(root, opt(args, "--config"))
        raw = (json.loads(cfg_path.read_text(encoding="utf-8")).get("checks")
               if cfg_path else auto_checks(root))
        planned = [normalize(c, i) for i, c in enumerate(raw or [])]
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"FAIL could not load checks: {exc}")
        return 2
    source = str(cfg_path) if cfg_path else "auto-detected"
    if "--list" in args:
        print(f"root: {root}\nsource: {source}\nmode: {'fast' if fast else 'full'}")
        for c in planned:
            print(f"  [{c['stage']}] {c['name']} ({c['kind']}) required={c['required']}: {redact(str(c['command']))}")
        if not planned:
            print("  (no checks detected - not_applicable)")
        return 0
    print(f"root: {root}\nsource: {source}\nmode: {'fast' if fast else 'full'}")
    rows = []
    for check in planned:
        if should_skip(check, fast):
            print(f"SKIP  {check['name']} (stage {check['stage']}, not selected by --fast)")
            continue
        row = run_check(check, root)
        rows.append(row)
        detail = f"exit={row['exit_code']}" if row["exit_code"] is not None else row["status"]
        print(f"{row['status'].upper():5} {row['name']} ({row['kind']}) {detail} {row['duration_s']}s")
        if row["tail"] and row["status"] != "passed":
            for line in row["tail"].splitlines()[-6:]:
                print(f"      {line}")
    counts, overall, required_bad = summarize(rows, planned, fast)
    summary = {**counts, "planned": len(planned), "executed": len(rows),
               "required_failures": required_bad}
    print("summary: " + " ".join(f"{k}={v}" for k, v in counts.items() if v)
          + f" overall={overall}")
    out = {"schema": 1, "root": str(root), "source": source,
           "mode": "fast" if fast else "full", "checks": rows, "summary": summary}
    json_path = opt(args, "--json")
    if json_path:
        Path(json_path).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(f"json: {json_path}")
    return 0 if overall in ("passed", "not_applicable", "skipped") else 1


if __name__ == "__main__":
    sys.exit(main())
