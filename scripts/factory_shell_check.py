#!/usr/bin/env python3
"""Deny-only pre-execution veto for shell writes.

Reads the shell command from STDIN (never argv), classifies it with
factory_policy.classify_shell for one agent, and exits:

  0  permit (allow or ask; the OpenCode permission layer still applies)
  3  deny, printing exactly one line naming the normalized target and reason
  2  usage/input error (unknown agent, empty/unreadable stdin, exception)

It never echoes the command, environment variables or file contents, and it
can only turn an ask into a deny, never an ask into an allow.

Usage: python scripts/factory_shell_check.py --agent <id> < command.txt
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from factory_policy import classify_shell  # noqa: E402

DENY_LINE = ("shell write denied: target '{target}' is {reason}. "
             "Use the edit tool or factory-write inside your owned paths.")


def _option(argv: list[str], name: str) -> str | None:
    if name not in argv:
        return None
    index = argv.index(name)
    return argv[index + 1] if index + 1 < len(argv) else None


def main() -> int:
    agent = _option(sys.argv[1:], "--agent")
    if not agent:
        print("factory_shell_check: --agent <id> is required", file=sys.stderr)
        return 2
    try:
        command = sys.stdin.read()
    except Exception:
        print("factory_shell_check: stdin is unreadable", file=sys.stderr)
        return 2
    if not command.strip():
        print("factory_shell_check: empty command on stdin", file=sys.stderr)
        return 2
    try:
        result = classify_shell(command, agent)
    except Exception as exc:  # unknown agent, malformed policy, ...
        print(f"factory_shell_check: cannot classify: {type(exc).__name__}", file=sys.stderr)
        return 2
    if result["effect"] == "deny":
        target = result.get("deny_target") or "-"
        reason = result.get("reason") or "denied"
        print(DENY_LINE.format(target=target, reason=reason))
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
