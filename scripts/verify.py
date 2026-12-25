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
    tests = root / "tests"
    if not tests.is_dir():
        tests = root
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests), "-p", pattern, "-v"],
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
    try:
        version = subprocess.run([executable, "--version"], env=env, cwd=root, capture_output=True,
                                 text=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired):
        print("Runtime probe NOT_TESTED: OpenCode version unavailable.", file=sys.stderr)
        return 1
    if version.returncode or version.stdout.strip() not in {"2.6.7", "opencode v2.6.7"}:
        print("Runtime probe NOT_TESTED: requires OpenCode v2.6.7.", file=sys.stderr)
        return 1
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
    result = check_runtime(executable, env, root)
    return result or check_v24(executable, env, root)


def check_runtime(executable, env, root):
    """Load an isolated OpenCode fixture and directly evaluate callbacks and built-in tools without a model."""
    fixture = root / "runtime-fixture"
    (fixture / ".opencode/plugins").mkdir(parents=True)
    (fixture / ".opencode/fixtures").mkdir()
    (fixture / ".opencode/tasks").mkdir()
    (fixture / "scripts").mkdir()
    shutil.copytree(root / ".opencode/agents", fixture / ".opencode/agents")
    shutil.copytree(root / ".opencode/skills", fixture / ".opencode/skills")
    shutil.copytree(root / "config", fixture / "config")
    shutil.copy2(root / "opencode.json", fixture / "opencode.json")
    shutil.copy2(root / "scripts/v23_dispatch.mjs", fixture / "scripts/v23_dispatch.mjs")
    shutil.copy2(ROOT / ".opencode/plugins/v23-dispatch.js", fixture / ".opencode/fixtures/v23-dispatch.js")
    shutil.copy2(ROOT / "scripts/probes/v23_runtime.js", fixture / ".opencode/plugins/probe.js")
    (fixture / ".opencode/tasks/ledger.json").write_text(json.dumps({"version": 1, "tasks": {
        "T1": {"status": "active", "owner": "coder", "role_fit": "Probe assigned file",
               "files": ["assigned/file.py"], "checks": ["Write confinement"], "depends": []}
    }}), encoding="utf-8")
    try:
        result = subprocess.run([executable, "--standalone", "--log-level", "none", "debug", "agents"],
                                cwd=fixture, env=env, capture_output=True, text=True, timeout=45, check=False)
        report = json.loads((fixture / "probe-result.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("Runtime probe NOT_TESTED: isolated plugin probe did not complete.", file=sys.stderr)
        return 1
    if result.returncode or not report.get("ok"):
        print(f"Runtime probe NOT_TESTED: {report.get('error', 'CLI failed')}", file=sys.stderr)
        return 1
    print("OpenCode v2.6.7 isolated probe passed (no model/native dispatch; V23 evaluate callbacks are invoked directly): " +
          ", ".join(report["checks"]), flush=True)
    return 0


def check_v24(executable, env, root):
    """Exercise global discovery and scoped tools in isolated profiles."""
    home = root / "v24-home"
    home.mkdir()
    isolated = dict(env)
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
        isolated[key] = str(home)
    isolated["OPENCODE_CONFIG_DIR"] = str(home / ".config/opencode")
    project = root / "v24-unrelated"
    project.mkdir()
    install = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), "--global", "--apply"],
                             env=isolated, cwd=project, capture_output=True, text=True, timeout=60)
    if install.returncode:
        print("V24 isolated global installation failed.", file=sys.stderr)
        return 1
    shutil.copy2(ROOT / "scripts/probes/v24_discovery.js",
                 home / ".config/opencode/plugins/zz-probe.js")
    try:
        discovery = subprocess.run([executable, "--standalone", "--log-level", "none", "debug", "agents"],
                                   cwd=project, env=isolated, capture_output=True, text=True, timeout=45)
        agents = {a["id"]: a for a in json.loads(discovery.stdout)}
        marker = json.loads((project / "factory-discovery.json").read_text(encoding="utf-8"))
        if not marker.get("dispatch"):
            raise ValueError("global plugin discovery")
        if discovery.returncode or agents.get("orchestrator", {}).get("mode") != "primary":
            raise ValueError("global discovery")
        if len(set(agents) & ({"orchestrator"} | {x["id"] for x in json.loads((ROOT / "config/team.json").read_text())})) != 25:
            raise ValueError("global roster")
    except (ValueError, KeyError, OSError, subprocess.TimeoutExpired):
        print("V24 global discovery failed.", file=sys.stderr)
        return 1
    # Check simultaneous global and project installation in the same isolated home.
    combined = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), str(project), "--apply"],
                              env=isolated, cwd=root, capture_output=True, text=True, timeout=60)
    if combined.returncode:
        print("V24 combined installation failed.", file=sys.stderr)
        return 1
    shutil.copy2(ROOT / "scripts/probes/v24_discovery.js", project / ".opencode/plugins/zz-probe.js")
    (home / ".config/opencode/plugins/zz-probe.js").unlink()
    try:
        run = subprocess.run([executable, "--standalone", "--log-level", "none", "debug", "agents"],
                             cwd=project, env=isolated, capture_output=True, text=True, timeout=45)
        marker = json.loads((project / "factory-discovery.json").read_text(encoding="utf-8"))
        if run.returncode or not marker.get("dispatch"):
            raise ValueError("combined discovery")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("V24 combined discovery failed.", file=sys.stderr)
        return 1
    # Separate home prevents global plugin registration from affecting the direct callback probe.
    probe_env = dict(env)
    fixture = root / "v24-fixture"
    fixture.mkdir()
    result = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), str(fixture), "--apply"],
                            env=isolated, cwd=root, capture_output=True, text=True, timeout=60)
    if result.returncode:
        return 1
    plugins = fixture / ".opencode/plugins"
    fixtures = fixture / ".opencode/fixtures"
    fixtures.mkdir()
    (plugins / "v24-dispatch.js").rename(fixtures / "v24-dispatch.js")
    shutil.copy2(ROOT / "scripts/probes/v24_runtime.js", plugins / "probe.js")
    (fixture / ".opencode/tasks").mkdir()
    (fixture / ".opencode/tasks/ledger.json").write_text(json.dumps({"version": 1, "tasks": {
        "T1": {"status": "active", "owner": "coder", "role_fit": "Probe assigned file",
               "files": ["assigned/file.py"], "checks": ["Scope"], "depends": []}
    }}), encoding="utf-8")
    try:
        run = subprocess.run([executable, "--standalone", "--log-level", "none", "debug", "agents"],
                             cwd=fixture, env=probe_env, capture_output=True, text=True, timeout=45)
        report = json.loads((fixture / "probe-result.json").read_text(encoding="utf-8"))
        if run.returncode or not report.get("ok"):
            raise ValueError(report.get("error", "CLI failed"))
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"V24 runtime probe failed: {exc}", file=sys.stderr)
        return 1
    print("V24 global roster discovery and direct OpenCode permission/tool probes passed; model dispatch NOT_TESTED.", flush=True)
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
        target = Path(temporary).resolve()
        shutil.copy2(ROOT / "opencode.json", target / "opencode.json")
        (target / "tests").mkdir()
        shutil.copy2(ROOT / "tests/test_config.py", target / "tests/test_config.py")
        for directory in ("agents", "skills", "plugins"):
            shutil.copytree(ROOT / ".opencode" / directory, target / ".opencode" / directory)
        (target / "scripts").mkdir()
        for filename in ("sync_team.py", "v23_dispatch.mjs"):
            shutil.copy2(ROOT / "scripts" / filename, target / "scripts" / filename)
        shutil.copytree(ROOT / "config", target / "config")
        print("Checking disposable project copy", flush=True)
        result = check_profile(target)
        if result:
            return result
        return check_opencode(target) if args.check_opencode else 0


if __name__ == "__main__":
    raise SystemExit(main())
