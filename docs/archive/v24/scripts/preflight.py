"""Read-only prerequisite checks. Never installs packages or accesses credentials."""
import json
import shutil
import subprocess
import sys


def main():
    result = {"python": sys.version.split()[0]}
    for name in ("git", "node", "opencode"):
        exe = shutil.which(name + ".cmd") if name == "opencode" else None
        exe = exe or shutil.which(name)
        if not exe:
            result[name] = "NOT_TESTED: unavailable"
            continue
        try:
            proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=15)
            result[name] = proc.stdout.strip()[:100] if proc.returncode == 0 else "NOT_TESTED"
        except (OSError, subprocess.TimeoutExpired):
            result[name] = "NOT_TESTED"
    print(json.dumps(result, indent=2))
    print("Read-only checks complete. Install missing prerequisites manually from their official sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
