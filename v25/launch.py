"""Launch OpenCode with local MCP environment variables in its process."""
import argparse
from pathlib import Path
import subprocess
import sys

from mcp_env import child_environment
from opencode_client import executable


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        exe = executable()
        env = child_environment(root)
        extra = args.args[1:] if args.args[:1] == ["--"] else args.args
        # Standalone is a run option. The serve command always starts its own
        # process and rejects this flag.
        if extra and extra[0] == "run" and "--standalone" not in extra:
            extra.insert(1, "--standalone")
        return subprocess.run([exe, *extra], cwd=root, env=env).returncode
    except (OSError, ValueError):
        print("Unable to resolve project, load profile .env, or launch OpenCode; run Doctor", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
