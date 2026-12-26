"""Read-only, secret-safe preflight diagnostics for the V25 CLI."""
import os
import fnmatch
import json
from pathlib import Path
import re
import shutil

from mcp_env import child_environment, key_status, env_path


def check_runtime_rules(agents, scoped=False):
    """Evaluate the ordered permission rules returned by OpenCode debug agents."""
    def effect(role, action, resource):
        rules = agents.get(role, {}).get("permissions", [])
        matches = [rule.get("effect") for rule in rules
                   if fnmatch.fnmatchcase(action, rule.get("action", "")) and
                   fnmatch.fnmatchcase(resource, rule.get("resource", ""))]
        return matches[-1] if matches else "deny"

    probes = ([("backend-engineer", "edit", "service.py", "allow"),
               ("backend-engineer", "edit", "other.py", "deny"),
               ("backend-engineer", "shell", "npm test", "deny")]
              if scoped else
              [("frontend-engineer", "edit", "page.tsx", "ask"),
               ("visual-qa", "edit", "page.tsx", "deny"),
               ("orchestrator", "skill", "task-routing", "allow")])
    failures = 0
    for role, action, resource, expected in probes:
        actual = effect(role, action, resource)
        ok = actual == expected
        print("PASS" if ok else "FAIL", "runtime rule", role, action, resource,
              "expected", expected, "observed", actual)
        failures += not ok
    print("CHECK OpenCode-loaded rules; tool execution and interactive approval remain untested")
    return failures


def check_target(target, installing=False):
    """Check access without creating files or changing permissions."""
    parent = target
    while not parent.exists() and parent != parent.parent:
        parent = parent.parent
    if not parent.is_dir() or not os.access(parent, os.R_OK | os.X_OK):
        print("FAIL TARGET_ACCESS: choose a readable configuration directory with --target")
        return 1
    if installing and not os.access(parent, os.W_OK):
        print("FAIL TARGET_WRITE: choose a writable profile or correct its permissions")
        return 1
    print("PASS target access")
    return 0


def check_dependencies(require_opencode=False):
    if shutil.which("opencode") or shutil.which("opencode.cmd"):
        from opencode_client import executable
        try:
            executable()
            print("PASS OpenCode executable")
            return 0
        except ValueError:
            pass
    print(("FAIL" if require_opencode else "WARN"),
          "OPENCODE_COMMAND: install OpenCode or add its native executable to PATH")
    return int(require_opencode)


def check_configuration(target, parse, strict=False):
    """Inspect configuration and key references without printing values or URLs."""
    failures = 0
    try:
        env = child_environment(Path.cwd(), config_dir=target)
        statuses = key_status(env)
    except (OSError, ValueError, UnicodeError):
        print("FAIL ENV_FILE: check local .env syntax and read permissions")
        return 1
    legacy = Path.cwd() / ".env"
    if legacy.absolute() != env_path(config_dir=target).absolute() and legacy.exists():
        print("WARN PROJECT_ENV_IGNORED: review the project .env privately and migrate needed keys to",
              env_path(config_dir=target).absolute(), "— no files were copied or removed")
    configs = []
    for root in dict.fromkeys((target, Path.cwd())):
        found = [root / name for name in ("opencode.json", "opencode.jsonc")
                 if (root / name).exists()]
        if len(found) > 1:
            print("FAIL CONFIG_AMBIGUOUS: keep one config per directory")
            failures += 1
        configs.extend(found)
    if not configs:
        print(("FAIL" if strict else "WARN"),
              "CONFIG_MISSING: create an OpenCode configuration in the profile or project")
        failures += int(strict)
    for path in configs:
        try:
            data = parse(path.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError()
            mcp = data.get("mcp", {})
            if not isinstance(mcp, dict):
                raise ValueError()
            servers = mcp.get("servers", mcp)
            if not isinstance(servers, dict):
                raise ValueError()
            for entry in servers.values():
                if not isinstance(entry, dict) or entry.get("disabled") or entry.get("enabled") is False:
                    continue
                serialized = json.dumps(entry)
                names = set(re.findall(r"\{env:([A-Z_][A-Z0-9_]*)\}", serialized))
                if "{env:" in re.sub(r"\{env:[A-Z_][A-Z0-9_]*\}", "", serialized):
                    print("FAIL MCP_SUBSTITUTION: use {env:VARIABLE_NAME} in MCP configuration")
                    failures += 1
                for name in sorted(names):
                    value = env.get(name, "")
                    status = statuses.get(name, "missing" if not value else
                                          "unresolved" if "{" in value or value.startswith("$") else "present")
                    if status != "present":
                        print(("FAIL" if strict else "WARN"), "MCP_KEY", name, status,
                              "— set it in the process environment or", str(env_path(config_dir=target).absolute()))
                        failures += int(strict)
            print("PASS configuration syntax", path.name)
        except (OSError, ValueError, TypeError, UnicodeError):
            print("FAIL CONFIG_READ: check JSON/JSONC syntax and file permissions for", path.name)
            failures += 1
    return failures
