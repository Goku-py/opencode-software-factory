#!/usr/bin/env python3
"""Runtime shell-guard slice: CLI contract and plugin static checks.

Exercises ``scripts/factory_shell_check.py --agent <id>``, which reads a
command from STDIN and exits ``0`` = permit, ``3`` = deny, ``2`` = usage/input
error. The command is passed on STDIN only; this test asserts the command text
never appears in argv. It also statically checks
``.opencode/plugins/factory-shell-guard/index.js`` (``node --check``,
``execute.before`` registration, explicit fail-closed path).

If the CLI (or the plugin) does not exist yet, every row is printed as
``PENDING_IMPL`` and the test exits ``0`` - no row is silently skipped. Once a
piece exists, every row for it runs and a mismatch is a finding (exit 1).
Expectations are never weakened to make a case pass.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "scripts" / "factory_shell_check.py"
PLUGIN = ROOT / ".opencode" / "plugins" / "factory-shell-guard" / "index.js"

GENERIC_SECRET = "factory-shell-test-secret-value"

# id, agent, command, expected exit, expected deny target (None = format only)
CASES = [
    ("C1", "frontend-engineer", "echo hi > frontend/x.ts", 0, None),
    ("C2", "frontend-engineer", "echo hi > backend/x.py", 3, "backend/x.py"),
    ("C3", "qa-verifier", "Set-Content evidence/v22/qa/out.json \"x\"", 3,
     "evidence/v22/qa/out.json"),
    ("C4", "frontend-engineer", "echo hi > $OUT", 3, None),
    ("C5", "frontend-engineer", "echo hi > .env", 3, ".env"),
    ("C6", "factory-director", "git push origin main", 0, None),
    ("C7", "factory-director", "git status", 3, None),
    ("C8", "unknown-agent", "git status", 2, None),
    ("C9", "frontend-engineer", "", 2, None),
    # Owner decision: for specialists with shell, ALL git commands permit
    # (exit 0 for allow and for the interactive ask). Only git commands that
    # delete or discard work/history ask; non-git destructive commands and a
    # sensitive write target deny (exit 3).
    ("C10", "frontend-engineer", "git status", 0, None),
    ("C11", "frontend-engineer", "git commit -m x", 0, None),
    ("C12", "frontend-engineer", "git push origin main", 0, None),
    ("C13", "frontend-engineer", "git config --global core.pager x", 0, None),
    ("C14", "frontend-engineer", "git reset --hard", 0, None),
    ("C15", "frontend-engineer", "git clean -fdx", 0, None),
    ("C16", "frontend-engineer", "git branch -D x", 0, None),
    ("C17", "frontend-engineer", "git tag -d x", 0, None),
    ("C18", "frontend-engineer", "git stash drop", 0, None),
    ("C19", "frontend-engineer", "git checkout -- file", 0, None),
    ("C20", "frontend-engineer", "git push --force origin main", 0, None),
    ("C21", "frontend-engineer", "git push origin +main", 0, None),
    ("C22", "frontend-engineer", "git push origin :main", 0, None),
    ("C23", "frontend-engineer", "git push > .env", 3, ".env"),
    ("C24", "frontend-engineer", "rm -rf x", 3, None),
    ("C25", "frontend-engineer", "curl x", 3, None),
    ("C26", "frontend-engineer", "FOO=1 git push", 0, None),
    ("C27", "frontend-engineer", "git push && rm -rf x", 3, None),
    ("C28", "frontend-engineer", "git status; git clean -fdx", 0, None),
    ("C29", "frontend-engineer", "git push '--force'", 0, None),
    ("C30", "frontend-engineer", "git -C repo reset --hard", 0, None),
    ("C31", "frontend-engineer", "git branch --delete x", 0, None),
    ("C32", "platform-engineer", "git push origin main", 0, None),
    ("C33", "platform-engineer", "git push --force origin main", 0, None),
    ("C34", "platform-engineer", "git -c core.sshCommand=x push", 0, None),
    ("C35", "platform-engineer", "git push origin main && git reset --hard HEAD~1", 0, None),
    ("C36", "platform-engineer", "git push origin main && git status", 0, None),
    ("C37", "platform-engineer", "git push > .env", 3, ".env"),
]

DENY_PREFIX = "shell write denied: target '"
TARGET_RE = re.compile(r"target '([^']*)'")

results: list[tuple[str, str, bool | None, str]] = []  # id, kind, pass/pending, detail


def record(rid: str, kind: str, passed: bool | None, detail: str = "") -> None:
    results.append((rid, kind, passed, detail))


def check_argv_has_no_command(command: str, argv: list[str]) -> None:
    if not command:
        return
    joined = " ".join(argv)
    assert command not in joined, f"command leaked into argv: {argv!r}"
    for token in argv:
        assert command not in token, f"command leaked into argv element: {token!r}"


def check_deny_message(proc: subprocess.CompletedProcess, case) -> tuple[bool, str]:
    rid, _agent, command, _expected, target = case
    combined = (proc.stdout or "") + (proc.stderr or "")
    lines = [line for line in combined.splitlines() if line.strip()]
    problems = []
    if len(lines) != 1:
        problems.append(f"expected exactly one message line, got {len(lines)}: {lines!r}")
    line = lines[0] if lines else ""
    if not line.startswith(DENY_PREFIX):
        problems.append(f"message does not start with {DENY_PREFIX!r}: {line!r}")
    targets = TARGET_RE.findall(line)
    if len(targets) != 1:
        problems.append(f"expected exactly one quoted target, got {targets!r}")
    if target is not None and target not in targets:
        problems.append(f"expected target {target!r}, got {targets!r}")
    if command and command.lower() in line.lower():
        problems.append("message echoes the full command")
    for secret in (GENERIC_SECRET, os.environ.get("OUT", "")):
        if secret and secret in line:
            problems.append(f"message leaks an environment value {secret!r}")
    if " is " not in line:
        problems.append("message has no reason (' is ...')")
    return (not problems), "; ".join(problems) or line


def run_cli_cases() -> None:
    for case in CASES:
        rid, agent, command, expected, _target = case
        if not CLI.is_file():
            record(rid, "cli", None, "factory_shell_check.py absent")
            continue
        argv = [sys.executable, str(CLI), "--agent", agent]
        try:
            check_argv_has_no_command(command, argv)
            env = os.environ.copy()
            env["FACTORY_SHELL_TEST_SECRET"] = GENERIC_SECRET
            env["OUT"] = "C:/factory/secret-leak-path"
            proc = subprocess.run(argv, input=command, text=True, capture_output=True,
                                  timeout=60, env=env)
        except AssertionError as exc:
            record(rid, "cli", False, str(exc))
            continue
        except subprocess.TimeoutExpired:
            record(rid, "cli", False, "timed out after 60s")
            continue
        except OSError as exc:
            record(rid, "cli", False, f"could not run: {exc}")
            continue
        if proc.returncode != expected:
            detail = f"exit={proc.returncode} expected={expected} out={proc.stdout!r} err={proc.stderr!r}"
            record(rid, "cli", False, detail)
            continue
        if expected == 3:
            ok, detail = check_deny_message(proc, case)
            record(rid, "cli", ok, detail)
        else:
            record(rid, "cli", True, f"exit={proc.returncode}")


def node_available() -> bool:
    try:
        return subprocess.run(["node", "--version"], capture_output=True,
                              timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def run_plugin_checks() -> None:
    if not PLUGIN.is_file():
        for rid in ("PL-1", "PL-2", "PL-3", "PL-4"):
            record(rid, "plugin", None, "factory-shell-guard/index.js absent")
        return
    text = PLUGIN.read_text(encoding="utf-8", errors="replace")
    if not node_available():
        record("PL-1", "plugin", None, "node not available for node --check")
    else:
        proc = subprocess.run(["node", "--check", str(PLUGIN)], capture_output=True,
                              text=True, timeout=60)
        record("PL-1", "plugin", proc.returncode == 0,
               "node --check" + ("" if proc.returncode == 0 else f": {proc.stderr.strip()}"))
    registers = bool(re.search(r"execute\.before|tool\.execute\.before", text))
    record("PL-2", "plugin", registers, "registers execute.before")

    hook_throws = bool(re.search(r"!\s*result\.permit[\s\S]{0,80}?throw", text))
    record("PL-3", "plugin", hook_throws,
           "hook throws when the guard does not permit (fail closed)")

    deny_paths = len(re.findall(r"permit:\s*false", text))
    has_timeout = bool(re.search(r"timed out", text))
    has_unexpected_exit = bool(re.search(r"could not verify", text))
    has_exception = bool(re.search(r"catch\s*\(", text)) and deny_paths > 0
    ok = deny_paths >= 3 and has_timeout and has_unexpected_exit and has_exception
    record("PL-4", "plugin", ok,
           f"permit:false paths={deny_paths} timeout={has_timeout} "
           f"unexpected-exit={has_unexpected_exit} exception={has_exception}")


def main() -> int:
    print(f"CLI: {CLI.relative_to(ROOT)}  exists={CLI.is_file()}")
    print(f"plugin: {PLUGIN.relative_to(ROOT)}  exists={PLUGIN.is_file()}")
    run_cli_cases()
    run_plugin_checks()

    print()
    for rid, kind, passed, detail in results:
        status = "PENDING_IMPL" if passed is None else ("PASS" if passed else "FAIL")
        print(f"{status:<13} {rid:<4} [{kind}] {detail}")

    cli_total = sum(1 for r in results if r[1] == "cli")
    cli_pass = sum(1 for r in results if r[1] == "cli" and r[2] is True)
    cli_fail = sum(1 for r in results if r[1] == "cli" and r[2] is False)
    cli_pending = sum(1 for r in results if r[1] == "cli" and r[2] is None)
    plug_total = sum(1 for r in results if r[1] == "plugin")
    plug_pass = sum(1 for r in results if r[1] == "plugin" and r[2] is True)
    plug_fail = sum(1 for r in results if r[1] == "plugin" and r[2] is False)
    plug_pending = sum(1 for r in results if r[1] == "plugin" and r[2] is None)
    print()
    print(f"cli: total={cli_total} pass={cli_pass} fail={cli_fail} pending_impl={cli_pending}")
    print(f"plugin: total={plug_total} pass={plug_pass} fail={plug_fail} pending_impl={plug_pending}")

    failures = [r[0] for r in results if r[2] is False]
    if failures:
        print(f"FAIL: {len(failures)} row(s) mismatched: " + ", ".join(failures))
        return 1
    if cli_pending or plug_pending:
        print("PENDING_IMPL: the shell-guard slice is not fully present; nothing was skipped")
    else:
        print("ALL SHELL-GUARD CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
