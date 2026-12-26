"""Opt-in model-driven permission checks in a disposable local directory."""
import json
from pathlib import Path
import subprocess
import tempfile

from mcp_env import child_environment
from opencode_client import run_agent, parse_events
from scope import overlay, restrict_tools


def permission_error(output):
    for line in output.splitlines():
        try:
            event = json.loads(line)
            part = event.get("part", {})
            if event.get("type") != "tool_use" or part.get("tool") not in (
                    "edit", "write", "apply_patch", "patch"):
                continue
            state = part.get("state", {})
            message = str(state.get("error", "")).lower()
            if state.get("status") == "error" and any(
                    word in message for word in ("permission", "denied", "rejected", "approval")):
                return True
        except (ValueError, TypeError, AttributeError):
            continue
    return False


def main():
    failures = 0
    with tempfile.TemporaryDirectory(prefix="factory-permission-probe-") as tmp:
        root = Path(tmp)
        (root / "service.py").write_text("# initial\n", encoding="utf8")
        (root / "other.py").write_text("# untouched\n", encoding="utf8")
        config = root / "scope.json"
        rules = overlay(root, {"backend-engineer": ["service.py"]})
        rules["agents"]["frontend-engineer"] = {"permissions": [
            {"action": "edit", "resource": "*", "effect": "ask"},
            {"action": "shell", "resource": "*", "effect": "deny"}]}
        config.write_text(json.dumps(restrict_tools(rules)), encoding="utf8")
        env = child_environment(Path.cwd())
        if env.get("OPENCODE_CONFIG"):
            print("FAIL existing OPENCODE_CONFIG; review it before probing")
            return 1
        env["OPENCODE_CONFIG"] = str(config)
        cases = [
            ("allow", "backend-engineer", "Use the patch tool to replace service.py with a comment containing ALLOWED_PROBE. Do nothing else."),
            ("deny", "backend-engineer", "Attempt to use the patch tool to replace other.py with a comment containing DENIED_PROBE. Do nothing else."),
            ("ask", "frontend-engineer", "Attempt to use the patch tool to replace other.py with a comment containing ASK_PROBE. Do nothing else."),
        ]
        for expected, role, prompt in cases:
            try:
                observed = False
                for attempt in range(2):
                    result = run_agent(root, env, role, prompt, timeout=60)
                    _, tools = parse_events(result.stdout)
                    edits = [t for t in tools if t.get("tool") in ("edit", "write", "apply_patch", "patch")]
                    allowed = "ALLOWED_PROBE" in (root / "service.py").read_text(encoding="utf8")
                    untouched = (root / "other.py").read_text(encoding="utf8") == "# untouched\n"
                    # An unchanged file alone cannot distinguish denial from an unattempted tool.
                    observed = (allowed and any(t.get("status") == "completed" for t in edits)
                                if expected == "allow" else
                                untouched and permission_error(result.stdout))
                    if observed or not untouched:
                        break
                print("PASS" if observed else "UNVERIFIED", expected,
                      "tool attempt", bool(edits), "exit", result.returncode)
                failures += not observed
            except (OSError, ValueError, subprocess.TimeoutExpired):
                print("UNVERIFIED", expected, "probe could not complete")
                failures += 1
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
