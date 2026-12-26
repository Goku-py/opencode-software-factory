"""Create a task-local OpenCode permission overlay for explicitly approved files.

Run a separate standalone OpenCode process with OPENCODE_CONFIG pointing at
the generated file. The overlay never edits global configuration.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import sys

from catalog import ROLES, EXTERNAL


def restrict_tools(config):
    """Limit scoped runs to local inspection, named skills and explicit grants."""
    role_skills = {name: skills + EXTERNAL.get(name, []) for name, _, skills, _ in ROLES}
    for role, entry in config["agents"].items():
        local = [{"action": "*", "resource": "*", "effect": "deny"}]
        for action in ("read", "glob", "grep"):
            local.append({"action": action, "resource": "*", "effect": "allow"})
            for pattern in (".env*", "**/.env*", "**/.git/**", "**/.ssh/**",
                            "**/secrets/**", "**/*.pem", "**/*.key", "**/*.p12"):
                local.append({"action": action, "resource": pattern, "effect": "deny"})
        for skill in role_skills.get(role, []):
            local.append({"action": "skill", "resource": skill, "effect": "allow"})
        entry["permissions"] = local + entry.get("permissions", [])
    return config


def overlay(root, assignments):
    root = Path(root).resolve(strict=True)
    writable = {name for name, _, _, can_write in ROLES if can_write}
    agents = {}
    owners = set()
    for role, paths in assignments.items():
        if role not in writable or not isinstance(paths, list) or not paths:
            raise ValueError("Each assignment needs a writable role and explicit files")
        rules = [{"action": "edit", "resource": "*", "effect": "deny"},
                 {"action": "shell", "resource": "*", "effect": "deny"}]
        for value in paths:
            if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_./-]+", value):
                raise ValueError("Use plain project-relative file paths")
            rel = PurePosixPath(value)
            if rel.is_absolute() or any(p in (".", "..", ".git", ".ssh", "secrets")
                                        or p.startswith(".env") for p in rel.parts) or rel.suffix.lower() in (".pem", ".key", ".p12"):
                raise ValueError("Unsafe scope path")
            if rel.as_posix() in owners:
                raise ValueError("A file cannot have multiple owners")
            owners.add(rel.as_posix())
            path = root.joinpath(*rel.parts)
            if root not in path.resolve().parents or path.is_dir():
                raise ValueError("Scope must be a file inside the project")
            for parent in (path, *path.parents):
                if parent.is_symlink() or (parent.exists() and
                        getattr(parent.lstat(), "st_file_attributes", 0) & 0x400):
                    raise ValueError("Linked scope paths are not supported")
            for resource in (rel.as_posix(), path.as_posix(), str(path)):
                rules.append({"action": "edit", "resource": resource, "effect": "allow"})
        agents[role] = {"permissions": rules}
    # Leads can route findings to their own reviewers and assigned writers.
    # All other dispatches remain denied in this task.
    routes = {
        "creative-director": ["visual-qa", "frontend-engineer", "motion-designer", "accessibility-engineer"],
        "backend-lead": ["backend-qa", "backend-engineer", "api-engineer", "database-engineer", "test-engineer"],
        "orchestrator": ["creative-director", "backend-lead", "test-engineer", "code-reviewer"],
    }
    for role, targets in routes.items():
        entry = agents.setdefault(role, {"permissions": []})["permissions"]
        if role not in assignments:
            entry.append({"action": "edit", "resource": "*", "effect": "deny"})
        entry.append({"action": "subagent", "resource": "*", "effect": "deny"})
        for target in targets:
            if target in assignments or target in ("creative-director", "backend-lead", "visual-qa", "backend-qa", "code-reviewer", "test-engineer"):
                entry.append({"action": "subagent", "resource": target, "effect": "allow"})
    for entry in agents.values():
        entry["permissions"].append({"action": "shell", "resource": "*", "effect": "deny"})
    return {"agents": agents}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--assignments", required=True, help="JSON object mapping roles to approved files")
    parser.add_argument("--output", required=True, help="New overlay file, outside the global profile")
    args = parser.parse_args()
    try:
        assignments = json.loads(Path(args.assignments).read_text(encoding="utf-8"))
        result = overlay(args.root, assignments)
        with Path(args.output).open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    except (ValueError, OSError, TypeError, AttributeError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
