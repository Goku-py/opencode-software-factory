"""V25 local installer and read-only doctor. No network calls."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import shutil
import sys
import tempfile

from catalog import ROLES, SKILLS, CONTRACT, EXTERNAL
from mcp_env import (child_environment, key_status, config_directory, standard_config_directory,
                     legacy_override, env_path, KEYS)
from mcp_probe import probe
from cli_checks import check_target, check_dependencies, check_configuration, check_runtime_rules
from backups import retention, MARKER

ROOT = Path(__file__).resolve().parent
MANIFEST = "factory-v25/manifest.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse_jsonc(text):
    # Preserve strings, including URLs, while removing comments and trailing commas.
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'
    clean = re.sub(pattern, lambda m: m.group() if m.group().startswith('"') else " ", text)
    clean = re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])',
                   lambda m: m.group(1) or " ", clean)
    return json.loads(clean)


def target_path(explicit=None):
    if explicit:
        return Path(explicit).absolute()
    return standard_config_directory()


def canonical_system_path(path):
    """Resolve only macOS's root-owned system aliases, never user links."""
    if sys.platform != "darwin" or not path.is_absolute():
        return path
    for alias in (Path("/var"), Path("/tmp")):
        if path != alias and alias not in path.parents:
            continue
        expected = Path("/private") / alias.name
        try:
            info = alias.lstat()
            trusted = (alias.is_symlink() and info.st_uid == 0
                       and expected.resolve(strict=True) == expected
                       and expected.stat().st_uid == 0
                       and alias.resolve(strict=True) == expected)
        except OSError:
            trusted = False
        if trusted:
            return expected / path.relative_to(alias)
    return path


def safe_path(path):
    path = Path(path)
    if ".." in path.parts:
        raise ValueError(f"Parent traversal refused: {path}")
    path = canonical_system_path(path)
    for part in (path, *path.parents):
        if part.is_symlink() or (part.exists() and
                getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError(f"Linked path refused: {part}")
    if path.is_file() and path.stat().st_nlink > 1:
        raise ValueError(f"Hard-linked file refused: {path}")


def inventory():
    files = {}
    for name, description, skills, writable in ROLES:
        skills = skills + EXTERNAL.get(name, [])
        rules = [{"action": "*", "resource": "*", "effect": "deny"}]
        for action in ("read", "glob", "grep"):
            rules.append({"action": action, "resource": "*", "effect": "allow"})
        for pattern in (".env*", "**/.env*", "**/secrets/**", "**/.git/**",
                        "**/.ssh/**", "**/*.pem", "**/*.key"):
            rules.append({"action": "read", "resource": pattern, "effect": "deny"})
        rules.append({"action": "skill", "resource": "*", "effect": "deny"})
        for skill in skills:
            rules.append({"action": "skill", "resource": skill, "effect": "allow"})
        if writable:
            # Until task-scoped grants are implemented, ask for edits rather than
            # granting unrestricted writes to the entire project.
            rules.append({"action": "edit", "resource": "*", "effect": "ask"})
            for pattern in (".env*", "**/.env*", "**/secrets/**", "**/.git/**", "**/*.pem", "**/*.key"):
                rules.append({"action": "edit", "resource": pattern, "effect": "deny"})
            rules.append({"action": "shell", "resource": "*", "effect": "ask"})
            for command in ("npm test", "npm run test", "npm run lint", "npm run build",
                            "python -m unittest", "pytest"):
                rules.append({"action": "shell", "resource": command, "effect": "allow"})
        if name == "orchestrator":
            rules.append({"action": "subagent", "resource": "*", "effect": "allow"})
            rules.append({"action": "shell", "resource": "*", "effect": "ask"})
        if name in ("research-engineer", "creative-director", "3d-specialist"):
            rules.append({"action": "firecrawl_*", "resource": "*", "effect": "ask"})
        if name in ("visual-qa", "accessibility-qa", "test-engineer"):
            rules.append({"action": "playwright_*", "resource": "*", "effect": "ask"})
        if name in ("research-engineer", "frontend-engineer", "backend-engineer", "api-engineer"):
            rules.append({"action": "context7_*", "resource": "*", "effect": "allow"})
        # Native permissions are coarse. Host approval and ownership are also
        # documented in the role contract; ask remains the enforcement boundary.
        header = {"description": description, "mode": "primary" if name == "orchestrator" else "subagent",
                  "permissions": rules}
        body = f"{description}\n\n{CONTRACT}\nRelevant skills: {', '.join(skills)}.\n"
        files[f"agents/{name}.md"] = ("---\n" + "\n".join(
            f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in header.items()
        ) + "\n---\n\n" + body).encode()
    for name, guidance in SKILLS.items():
        files[f"skills/{name}/SKILL.md"] = (
            f"---\nname: {name}\ndescription: {json.dumps(guidance)}\n---\n\n{guidance}\n"
        ).encode()
    for name, description in (("doctor", "Inspect V25 installation"),
                              ("install", "Preview V25 installation")):
        body = (f"{description}. Use the V25 factory runtime in the active OpenCode "
                "configuration directory. Run the read-only doctor or installer preview "
                "with the correct explicit target. Report results. For installation, "
                "ask the host to approve the displayed plan before applying. "
                "Never print credentials or overwrite custom files.\n")
        files[f"commands/{name}.md"] = (
            f"---\ndescription: {description}\nagent: orchestrator\n---\n\n{body}"
        ).encode()
    for name in ("factory.py", "backups.py", "migrate_skills.py", "cli_checks.py", "permission_probe.py", "catalog.py", "scope.py", "run_scoped.py", "dispatch.py", "opencode_client.py", "handoffs.py", "mcp_env.py", "mcp_probe.py", "launch.py", "sync_external.py", "external-skills.json", "workflow.py", "blueprints.json", "workflow-guide.md"):
        files[f"factory-v25/{name}"] = (ROOT / name).read_bytes()
    files["factory-v25/mcp.example.json"] = (ROOT / "mcp.example.json").read_bytes()
    files["factory-v25/capture.js"] = (ROOT / "capture.js").read_bytes()
    files["factory-v25/design-guidance.md"] = (ROOT / "design-guidance.md").read_bytes()
    files["factory-v25/mcp_runtime_check.py"] = (ROOT / "mcp_runtime_check.py").read_bytes()
    files["factory-v25/mcp.env.example"] = "".join(f"{key}=\n" for key in KEYS).encode()
    return files


def read_manifest(target):
    path = target / MANIFEST
    safe_path(path)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != 25 or not isinstance(data.get("files"), dict):
        raise ValueError("Unrecognized V25 manifest")
    return data["files"]


def plan(target):
    safe_path(target)
    checked_target = canonical_system_path(target)
    if checked_target == ROOT or ROOT in checked_target.parents or checked_target in ROOT.parents:
        raise ValueError("Target overlaps source")
    desired = inventory()
    previous = read_manifest(target)
    changes, conflicts = {}, []
    for rel, data in desired.items():
        dest = target / rel
        safe_path(dest)
        if dest.exists():
            if not dest.is_file():
                conflicts.append(rel)
                continue
            current = dest.read_bytes()
            if current == data:
                continue
            if previous.get(rel) != digest(current):
                conflicts.append(rel)
                continue
        changes[rel] = data
    manifest = json.dumps({"version": 25, "files": {k: digest(v) for k, v in desired.items()}},
                          indent=2, sort_keys=True).encode() + b"\n"
    if not conflicts and (not (target / MANIFEST).exists() or
                          (target / MANIFEST).read_bytes() != manifest):
        changes[MANIFEST] = manifest
    if not conflicts and not any((target / n).exists() for n in ("opencode.json", "opencode.jsonc")):
        # A fresh profile should start with the factory orchestrator.
        # Existing profiles are never rewritten by this installer.
        changes["opencode.json"] = (json.dumps({
            "$schema": "https://opencode.ai/config.json",
            "default_agent": "orchestrator",
            "skills": [str((target / "skills").resolve())],
            "agents": {name: {"disabled": name in ("general", "explore")}
                       for name in ("build", "plan", "general", "explore")},
        }, indent=2) + "\n").encode()
    return changes, conflicts


def write_atomic(path, data):
    safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    safe_path(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def create_key_template(target):
    """Create an empty local key file exclusively; never replace credentials."""
    path = env_path(config_dir=target)
    safe_path(path)
    if path.exists():
        return
    target.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf8") as stream:
        stream.write("".join(f"{key}=\n" for key in KEYS))
    print("Created empty MCP key template:", path)


def install(target, apply=False):
    changes, conflicts = plan(target)
    for name in conflicts:
        print("CONFLICT", name)
    for name in changes:
        print("CHANGE", name)
    if not env_path(config_dir=target).exists():
        print("CREATE empty MCP key template", env_path(config_dir=target))
    if conflicts:
        print("Resolve conflicts manually; no files written.")
        return 1
    if not apply:
        print("Preview only.")
        return 0
    if not changes:
        create_key_template(target)
        print("Already installed.")
        return 0
    # Preserve prior managed files in an exclusive private temporary backup.
    # No global configuration or credential files are included.
    safe_path(target)
    target.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=".factory-v25-backup-", dir=target))
    saved = {}
    for name in changes:
        path = target / name
        safe_path(path)
        saved[name] = path.read_bytes() if path.exists() else None
        if saved[name] is not None:
            write_atomic(backup / name, saved[name])
    write_atomic(backup / "index.json", json.dumps(
        {k: v is not None for k, v in saved.items()}, indent=2).encode())
    write_atomic(backup / MARKER, b'{"format":25,"state":"in-progress"}')
    completed = []
    try:
        for name, data in changes.items():
            path = target / name
            now = path.read_bytes() if path.exists() else None
            if now != saved[name]:
                raise ValueError(f"Destination changed during installation: {name}")
            write_atomic(path, data)
            completed.append(name)
        write_atomic(backup / MARKER, b'{"format":25,"state":"complete"}')
    except (OSError, ValueError):
        for name in reversed(completed):
            path = target / name
            if path.exists() and path.read_bytes() == changes[name]:
                if saved[name] is None:
                    path.unlink()
                else:
                    write_atomic(path, saved[name])
        print("Installation failed; best-effort recovery attempted. Backup:", backup)
        raise
    print("Installed. Backup:", backup)
    create_key_template(target)
    print("MCP keys belong in", env_path(config_dir=target))
    return 0


def skill_path_plan(target):
    """Add the installed skill directory without replacing user configuration."""
    paths = [target / n for n in ("opencode.json", "opencode.jsonc") if (target / n).exists()]
    if len(paths) != 1:
        raise ValueError("Exactly one existing OpenCode config is required for skill linking")
    path = paths[0]
    safe_path(path)
    original = path.read_bytes()
    # Refuse JSONC comments instead of discarding user formatting or comments.
    config = json.loads(original.decode("utf-8-sig"))
    skills = config.setdefault("skills", [])
    if not isinstance(skills, list):
        raise ValueError("Existing skills configuration is not an array")
    directory = str((target / "skills").resolve())
    if directory in skills:
        return path, original, None
    skills.append(directory)
    return path, original, (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode("utf8")


def link_skills(target, apply=False):
    path, original, updated = skill_path_plan(target)
    if updated is None:
        print("PASS skill source already linked")
        return 0
    print("CHANGE skill source in", path.name)
    if not apply:
        print("Preview only.")
        return 0
    backup = Path(tempfile.mkdtemp(prefix=".factory-v25-skills-backup-", dir=target))
    write_atomic(backup / path.name, original)
    if path.read_bytes() != original:
        raise ValueError("Configuration changed during skill linking")
    write_atomic(path, updated)
    print("Linked skill source. Backup:", backup)
    return 0


def check_opencode(target):
    """Probe only managed files in a disposable home, without model or MCP calls."""
    exe = (shutil.which("opencode.cmd") if os.name == "nt" else None) or shutil.which("opencode")
    if not exe:
        print("FAIL OpenCode executable not found")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        home = root / "home"
        home.mkdir()
        profile = root / "profile"
        project = root / "project"
        project.mkdir()
        for rel in inventory():
            if rel.startswith(("agents/", "skills/", "commands/")):
                source = target / rel
                safe_path(source)
                if source.is_file():
                    write_atomic(profile / rel, source.read_bytes())
        env = {k: os.environ[k] for k in ("PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP")
               if k in os.environ}
        for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                    "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
            env[key] = str(home)
        env["OPENCODE_CONFIG_DIR"] = str(profile)
        try:
            result = subprocess.run([exe, "--standalone", "--log-level", "none", "debug", "agents"],
                                    cwd=project, env=env, capture_output=True, text=True, timeout=45)
            agents = {a["id"]: a for a in json.loads(result.stdout)}
            missing = [name for name, *_ in ROLES if name not in agents or
                       agents[name].get("mode") != ("primary" if name == "orchestrator" else "subagent")]
            if result.returncode or missing:
                print("FAIL isolated OpenCode discovery", ", ".join(missing))
                return 1
            if any(name not in agents for name in ("build", "plan")):
                print("FAIL built-in Build/Plan discovery")
                return 1
            print("PASS Orchestrator, Build and Plan discovery")
            failures = check_runtime_rules(agents)
            from scope import overlay, restrict_tools
            scoped = root / "scope.json"
            scoped.write_text(json.dumps(restrict_tools(overlay(project, {
                "backend-engineer": ["service.py"]}))), encoding="utf8")
            scoped_env = dict(env, OPENCODE_CONFIG=str(scoped))
            result = subprocess.run([exe, "--standalone", "--log-level", "none", "debug", "agents"],
                                    cwd=project, env=scoped_env, capture_output=True, text=True, timeout=45)
            scoped_agents = {a["id"]: a for a in json.loads(result.stdout)}
            if result.returncode:
                return 1
            failures += check_runtime_rules(scoped_agents, scoped=True)
            if failures:
                return 1
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
            print("FAIL isolated OpenCode discovery could not complete")
            return 1
    print("PASS isolated OpenCode agent discovery; live profile and MCPs not tested")
    return 0


def check_live_profile(target):
    """Read OpenCode's effective agents in a clean working directory."""
    from opencode_client import executable
    try:
        configs = [target / name for name in ("opencode.json", "opencode.jsonc")
                   if (target / name).is_file()]
        if len(configs) != 1 or parse_jsonc(configs[0].read_text(encoding="utf-8-sig")).get("default_agent") != "orchestrator":
            print("FAIL profile default agent; review the existing config and set default_agent to orchestrator")
            return 1
        env = child_environment(Path.cwd(), config_dir=target)
        env["OPENCODE_CONFIG_DIR"] = str(target)
        with tempfile.TemporaryDirectory(prefix="factory-live-check-", ignore_cleanup_errors=True) as directory:
            result = subprocess.run([executable(), "--standalone", "--log-level", "none",
                                     "debug", "agents"], cwd=directory, env=env,
                                    capture_output=True, text=True, encoding="utf8", timeout=60)
        agents = {a["id"]: a for a in json.loads(result.stdout)}
        missing = [name for name, description, *_ in ROLES
                   if name not in agents or agents[name].get("description") != description]
        if result.returncode or missing or any(n not in agents for n in ("build", "plan")):
            print("FAIL effective profile discovery", ", ".join(missing))
            return 1
        print("PASS effective V25 agents, Build and Plan from unrelated directory")
        return check_runtime_rules(agents)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        print("FAIL effective profile discovery; check OpenCode and profile configuration")
        return 1


def doctor(target, runtime=False, probe_mcp=False, check_mcp_runtime=False, check_configured_mcp=False):
    safe_path(target)
    failures = 0
    try:
        statuses = key_status(child_environment(Path.cwd(), config_dir=target))
        for key, status in statuses.items():
            print("PASS" if status == "present" else "WARN", key, status)
    except (OSError, ValueError):
        print("FAIL local MCP environment file")
        failures += 1
    for rel, expected in inventory().items():
        path = target / rel
        safe_path(path)
        ok = path.is_file() and path.read_bytes() == expected
        print("PASS" if ok else "FAIL", rel)
        failures += not ok
    try:
        manifest = read_manifest(target)
        ok = manifest == {k: digest(v) for k, v in inventory().items()}
    except (ValueError, OSError):
        ok = False
    print("PASS" if ok else "FAIL", "managed manifest")
    failures += not ok
    external_manifest = target / "factory-v25/external-manifest.json"
    safe_path(external_manifest)
    if external_manifest.exists():
        try:
            entries = json.loads(external_manifest.read_text(encoding="utf-8"))
            registry = json.loads((ROOT / "external-skills.json").read_text(encoding="utf-8"))
            for rel, expected in entries.items():
                parts = rel.split("/")
                if len(parts) < 3 or parts[0] != "skills" or any(p in ("", ".", "..") for p in parts):
                    raise ValueError("Invalid external manifest path")
                path = target / rel
                safe_path(path)
                if not path.is_file() or digest(path.read_bytes()) != expected:
                    print("FAIL external file", rel)
                    failures += 1
            for entry in registry.values():
                if f"skills/{entry['id']}/SKILL.md" not in entries:
                    print("WARN external skill not managed", entry["id"])
            print("CHECKED managed external files", len(entries))
        except (ValueError, OSError, TypeError, AttributeError):
            print("FAIL external skill manifest")
            failures += 1
    else:
        print("WARN external skills not installed; run sync_external.py")
    configs = []
    for name in ("opencode.json", "opencode.jsonc"):
        path = target / name
        safe_path(path)
        if path.exists():
            configs.append(name)
            try:
                config = parse_jsonc(path.read_text(encoding="utf-8"))
                if config.get("default_agent") == "orchestrator":
                    print("PASS default orchestrator")
                else:
                    print("WARN default agent is not orchestrator")
                for agent_name in ("build", "plan"):
                    if config.get("agents", {}).get(agent_name, {}).get("disabled") is not True:
                        print("PASS enabled", agent_name)
                    else:
                        print("WARN default agent disabled:", agent_name)
                servers = config.get("mcp", {}).get("servers", {})
                for server in ("firecrawl", "context7", "github", "playwright"):
                    entry = servers.get(server)
                    if not entry or entry.get("disabled", False):
                        print("WARN", server, "not configured or disabled")
                    else:
                        print("WARN", server, "declared in configuration; runtime connection unverified")
                        if probe_mcp:
                            status = probe(entry, child_environment(Path.cwd(), config_dir=target))
                            print("PASS" if status == "connected" else "FAIL", server, status)
                            failures += status != "connected"
                print("PASS", name, "parsed")
            except (ValueError, TypeError, AttributeError):
                print("FAIL", name, "invalid configuration")
                failures += 1
    if len(configs) > 1:
        print("WARN multiple configuration files; check OpenCode precedence")
    if not configs:
        print("WARN no global configuration file in selected directory")
    print("SKIP live MCP connectivity and effective runtime permissions; verify in OpenCode.")
    if runtime:
        failures += check_opencode(target)
    else:
        print("SKIP isolated OpenCode discovery; use --check-opencode")
    if check_mcp_runtime:
        try:
            result = subprocess.run([sys.executable, str(ROOT / "mcp_runtime_check.py")],
                                    capture_output=True, text=True, timeout=40)
            print("PASS" if result.returncode == 0 else "FAIL", "isolated MCP runtime discovery")
            failures += result.returncode != 0
        except (OSError, subprocess.TimeoutExpired):
            print("FAIL isolated MCP runtime discovery")
            failures += 1
    if check_configured_mcp:
        try:
            result = subprocess.run([sys.executable, str(ROOT / "mcp_runtime_check.py"),
                                     "--configured"],
                                    capture_output=True, text=True, timeout=180)
            print("PASS" if result.returncode == 0 else "WARN",
                  "configured project MCP runtime", "connected" if result.returncode == 0
                  else "connection incomplete; run mcp_runtime_check.py --configured")
            failures += result.returncode != 0
        except (OSError, subprocess.TimeoutExpired):
            print("FAIL configured MCP runtime check timed out")
            failures += 1
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("install", "doctor", "backups"))
    parser.add_argument("--target", help="Explicit OpenCode configuration directory")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--link-skills", action="store_true", help="Link installed skills in existing JSON config")
    parser.add_argument("--check-opencode", action="store_true", help="Run isolated OpenCode discovery")
    parser.add_argument("--probe-mcp", action="store_true", help="Send MCP initialization to configured remote servers")
    parser.add_argument("--check-mcp-runtime", action="store_true", help="Test OpenCode with a disposable local MCP server")
    parser.add_argument("--check-configured-mcp", action="store_true", help="Connect enabled project MCP servers in an isolated OpenCode process")
    parser.add_argument("--check-profile-mcp", action="store_true", help="Connect enabled profile MCP servers in an isolated OpenCode process")
    parser.add_argument("--strict", action="store_true", help="Fail Doctor for missing enabled MCP keys or configuration")
    parser.add_argument("--probe-permissions", action="store_true", help="Run model-driven permission probes in a temporary directory")
    parser.add_argument("--check-live", action="store_true", help="Inspect effective profile discovery from an unrelated directory")
    parser.add_argument("--keep", type=int, default=3, help="Backups to retain, minimum two")
    parser.add_argument("--include-legacy", action="store_true", help="Include validated older unmarked backups in cleanup")
    args = parser.parse_args()
    if args.command == "doctor" and args.apply:
        parser.error("doctor is read-only")
    if args.command != "doctor" and (args.strict or args.probe_permissions or args.check_live or args.check_opencode or args.probe_mcp or
                                      args.check_mcp_runtime or args.check_configured_mcp or args.check_profile_mcp):
        parser.error("diagnostic flags require doctor")
    if args.command != "backups" and (args.include_legacy or args.keep != 3):
        parser.error("backup retention flags require backups")
    try:
        target = target_path(args.target)
        print("Target:", target)
        print("MCP key file:", env_path(config_dir=target))
        if legacy_override():
            print("WARN legacy OPENCODE_CONFIG_DIR points to opencode-v24; remove the override and restart OpenCode.")
        elif config_directory() != standard_config_directory():
            print("WARN custom OPENCODE_CONFIG_DIR differs from the standard install target; "
                  "use --target explicitly or remove the override and restart OpenCode.")
        if check_target(target, installing=args.command == "install" and args.apply):
            return 1
        if args.command == "backups":
            allowed = set(inventory()) | {MANIFEST, "opencode.json"}
            return retention(target, allowed, safe_path, args.keep, args.apply, args.include_legacy)
        if args.command == "install":
            check_dependencies()
            if check_configuration(target, parse_jsonc):
                return 1
        if args.command == "doctor":
            failures = check_dependencies(require_opencode=args.check_live or args.check_opencode or args.check_mcp_runtime or args.check_configured_mcp or args.check_profile_mcp or args.probe_permissions)
            failures += check_configuration(target, parse_jsonc, args.strict)
            if failures:
                return 1
            if args.check_live and check_live_profile(target):
                return 1
            if args.probe_permissions:
                sys.stdout.flush()
                result = subprocess.run([sys.executable, str(ROOT / "permission_probe.py")],
                                        timeout=390, check=False)
                if result.returncode:
                    return 1
        if args.link_skills:
            if args.command != "install":
                parser.error("--link-skills requires install")
            return link_skills(target, args.apply)
        if args.check_profile_mcp:
            result = subprocess.run([sys.executable, str(ROOT / "mcp_runtime_check.py"),
                                     "--configured", "--profile", str(target)],
                                    capture_output=True, text=True, timeout=180)
            for line in result.stdout.splitlines():
                if re.fullmatch(r"Server (status|skipped): [a-zA-Z0-9_-]{1,80} [a-z_ ]{1,40}", line):
                    print(line)
            print("PASS" if result.returncode == 0 else "FAIL", "profile MCP runtime",
                  "connected" if result.returncode == 0 else "connection incomplete")
            if result.returncode:
                return 1
        return install(target, args.apply) if args.command == "install" else doctor(target, args.check_opencode, args.probe_mcp, args.check_mcp_runtime, args.check_configured_mcp)
    except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as exc:
        print("FAIL CLI_OPERATION:", type(exc).__name__,
              "— check configuration syntax, target access and installer conflicts", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
