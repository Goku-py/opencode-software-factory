"""Opt-in, potentially billable OpenCode model dispatch probe in a disposable project."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Authorize provider usage and possible charges")
    parser.add_argument("--model", required=True, help="Explicit provider/model selection")
    parser.add_argument("--credential-env", action="append", default=[], help="Provider credential variable to forward")
    args = parser.parse_args()
    if not args.run:
        parser.error("Live model usage requires --run")
    exe = shutil.which("opencode.cmd") or shutil.which("opencode")
    if not exe:
        print("NOT_TESTED: OpenCode unavailable")
        return 1
    with tempfile.TemporaryDirectory(prefix="factory-live-") as tmp:
        root = Path(tmp)
        home, project = root / "home", root / "project"
        home.mkdir()
        project.mkdir()
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP") if k in os.environ}
        for key in args.credential_env:
            if key in os.environ:
                env[key] = os.environ[key]
        for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
            env[key] = str(home)
        env["OPENCODE_CONFIG_DIR"] = str(home / ".config/opencode")
        install = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), str(project), "--apply"],
                                 env=env, capture_output=True)
        if install.returncode:
            print("NOT_TESTED: isolated installation failed")
            return 1
        ledger = project / ".opencode/tasks/ledger.json"
        ledger.parent.mkdir(parents=True)
        ledger.write_text(json.dumps({"version": 1, "tasks": {"T1": {
            "status": "active", "owner": "coder", "role_fit": "Write one fixture file",
            "outcome": "Create assigned/result.txt containing the word verified",
            "files": ["assigned/result.txt"], "checks": ["File contains verified"], "depends": []}}}), encoding="utf-8")
        try:
            run = subprocess.run([exe, "--standalone", "run", "--model", args.model, "--agent", "orchestrator",
                "--format", "json", "Use v24_dispatch for task T1. Report the child session ID and outcome."],
                cwd=project, env=env, capture_output=True, text=True, timeout=240)
        except subprocess.TimeoutExpired:
            print("NOT_TESTED: provider or dispatch timed out")
            return 1
        events = []
        for line in run.stdout.splitlines():
            try:
                events.append(json.loads(line)
                )
            except ValueError:
                pass
        dispatch = any("v24_dispatch" in json.dumps(event) for event in events)
        output = project / "assigned/result.txt"
        passed = run.returncode == 0 and dispatch and output.is_file() and output.read_text().strip() == "verified"
        print("PASS: observed dispatch and fixture result" if passed else
              "NOT_TESTED: provider or model dispatch did not establish the expected result")
        return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
