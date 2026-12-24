"""Verify the V23 profile locally, including a disposable project copy."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_profile(root, pattern="test_config.py"):
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(root), "-p", pattern, "-v"],
        cwd=root,
        check=False,
    ).returncode


def check_opencode(root):
    executable = shutil.which("opencode.cmd") if os.name == "nt" else None
    executable = executable or shutil.which("opencode")
    if not executable:
        print("OpenCode executable not found; CLI discovery check unavailable.", file=sys.stderr)
        return 1
    home = root / "isolated-home"
    home.mkdir()
    # Do not pass credentials or user OpenCode settings to the subprocess.
    env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP") if key in os.environ}
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
        env[key] = str(home)
    # Discovery needs no network access. Disable servers only in the disposable copy.
    config_path = root / "opencode.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for server in config["mcp"]["servers"].values():
        server["disabled"] = True
    config_path.write_text(json.dumps(config), encoding="utf-8")
    try:
        result = subprocess.run(
            [executable, "--standalone", "--log-level", "none", "debug", "agents"],
            cwd=root, env=env, capture_output=True, text=True, timeout=45, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        print("OpenCode CLI discovery could not complete.", file=sys.stderr)
        return 1
    entries = json.loads((ROOT / "config/team.json").read_text(encoding="utf-8"))
    roles = {"orchestrator"} | {entry["id"] for entry in entries}
    try:
        agents = {agent["id"]: agent for agent in json.loads(result.stdout)}
    except (ValueError, TypeError, KeyError):
        agents = {}
    missing = sorted(role for role in roles if role not in agents)
    wrong_modes = sorted(role for role in roles & agents.keys()
                         if agents[role].get("mode") != ("primary" if role == "orchestrator" else "subagent"))
    if result.returncode or missing or wrong_modes:
        print(f"OpenCode discovery failed (exit {result.returncode}, missing {missing}, wrong modes {wrong_modes}).", file=sys.stderr)
        return 1
    print(f"OpenCode CLI discovered all {len(roles)} V23 roles in the isolated copy.", flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-opencode", action="store_true", help="Also check discovery with the installed OpenCode CLI")
    args = parser.parse_args()
    sync = subprocess.run([sys.executable, str(ROOT / "scripts/sync_team.py")], cwd=ROOT, check=False)
    if sync.returncode:
        return sync.returncode
    result = check_profile(ROOT, "test_*.py")
    if result:
        return result
    # Copy only the portable project configuration into a fresh directory.
    # No global OpenCode profile is read or modified.
    with tempfile.TemporaryDirectory(prefix="opencode-v23-verify-") as temporary:
        target = Path(temporary)
        for filename in ("opencode.json", "test_config.py"):
            shutil.copy2(ROOT / filename, target / filename)
        shutil.copytree(ROOT / ".opencode", target / ".opencode")
        shutil.copytree(ROOT / "config", target / "config")
        print("Checking disposable project copy", flush=True)
        result = check_profile(target)
        if result:
            return result
        return check_opencode(target) if args.check_opencode else 0


if __name__ == "__main__":
    raise SystemExit(main())
