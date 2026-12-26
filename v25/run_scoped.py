"""Run an approved task with a temporary, file-scoped OpenCode configuration."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from opencode_client import executable
from scope import overlay
from mcp_env import child_environment


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--assignments", required=True)
    parser.add_argument("--prompt-file", required=True)
    args = parser.parse_args()
    try:
        exe = executable()
        root = Path(args.root).resolve(strict=True)
        assignments = json.loads(Path(args.assignments).read_text(encoding="utf-8"))
        config = overlay(root, assignments)
        prompt = Path(args.prompt_file).read_text(encoding="utf-8")
        if os.environ.get("OPENCODE_CONFIG"):
            raise ValueError("Existing OPENCODE_CONFIG is set; review its merge before scoped execution")
        with tempfile.TemporaryDirectory(prefix="factory-v25-scope-") as directory:
            path = Path(directory) / "opencode.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            env = child_environment(root)
            env["OPENCODE_CONFIG"] = str(path)
            return subprocess.run([exe, "run", "--standalone", "--agent", "orchestrator"],
                                  input=prompt, text=True, encoding="utf8",
                                  cwd=root, env=env, check=False).returncode
    except (OSError, ValueError, TypeError) as exc:
        print("Scoped run failed:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
