"""Run the V25 test suite without modifying the installed profile."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-opencode", action="store_true")
    args = parser.parse_args()
    if args.check_opencode and not (shutil.which("opencode") or shutil.which("opencode.cmd")):
        print("OpenCode is required for the requested discovery check.", file=sys.stderr)
        return 1
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "v25", "-p", "test_*.py", "-v"],
        cwd=ROOT, check=False,
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
