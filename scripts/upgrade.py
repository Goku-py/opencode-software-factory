#!/usr/bin/env python3
"""UPGRADE: install/refresh V19 into a target config dir (backup-first via install.py),
then verify the result with doctor.py. Idempotent; preserves existing user config
(installer never overwrites opencode.json — merge snippet written instead).
Usage: python scripts/upgrade.py --target <config-dir> [--dry-run]
Exit: installer's code if install fails, else doctor's code.
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def opt(args, key):
    if key not in args:
        print(__doc__); sys.exit(2)
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def main():
    args = sys.argv[1:]
    target = opt(args, "--target")
    dry = "--dry-run" in args
    inst = [sys.executable, str(ROOT / "scripts/install.py"), "--target", target]
    if dry: inst.append("--dry-run")
    r = subprocess.run(inst, cwd=ROOT, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"UPGRADE FAILED at install step (exit {r.returncode}); target left as-is or rolled back via scripts/rollback.py")
        return r.returncode
    if dry:
        print("UPGRADE dry-run complete (doctor skipped)")
        return 0
    d = subprocess.run([sys.executable, str(ROOT / "scripts/doctor.py"), "--target", target], cwd=ROOT, text=True, encoding="utf-8", errors="replace")
    print("UPGRADE complete; doctor exit:", d.returncode)
    return d.returncode

if __name__ == "__main__":
    sys.exit(main())
