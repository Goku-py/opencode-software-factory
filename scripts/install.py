"""Install the V23 project profile into an explicit project directory."""
import argparse
import json
import os
from pathlib import Path
import tempfile

SOURCE = Path(__file__).resolve().parents[1]


def merge(existing, incoming, location=""):
    result = dict(existing)
    for key, value in incoming.items():
        name = f"{location}.{key}" if location else key
        if key not in result:
            result[key] = value
        elif isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge(result[key], value, name)
        elif result[key] != value:
            raise ValueError(f"Configuration conflict at {name}; resolve it before installing")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Existing project directory")
    parser.add_argument("--apply", action="store_true", help="Write the planned files")
    args = parser.parse_args()
    try:
        target = args.target.resolve(strict=True)
        if not target.is_dir() or target == SOURCE or SOURCE in target.parents:
            raise ValueError("Choose an existing project directory outside the V23 source")
        if any((target / name).exists() for name in ("opencode.jsonc", ".opencode/opencode.json", ".opencode/opencode.jsonc")):
            raise ValueError("Resolve the existing alternate OpenCode configuration first")
        paths = list((SOURCE / ".opencode/agents").glob("*.md"))
        paths += list((SOURCE / ".opencode/skills").glob("*/SKILL.md"))
        paths += [SOURCE / "scripts/tasks.py", SOURCE / "scripts/sync_team.py"]
        paths += [SOURCE / "scripts/task_skills.py", SOURCE / ".opencode/skills/find-skills/LICENSE.txt"]
        paths += [SOURCE / ".opencode/plugins/v23-dispatch.js", SOURCE / "scripts/v23_dispatch.mjs"]
        paths += [SOURCE / "config/team.json"]
        if len(paths) < 8:
            raise ValueError("V23 agent or skill files are missing")
        writes = {}
        for source in paths:
            relative = source.relative_to(SOURCE)
            dest = target / relative
            if target not in dest.resolve().parents:
                raise ValueError("Destination escapes the project directory")
            content = source.read_bytes()
            if dest.exists():
                if not dest.is_file() or dest.read_bytes() != content:
                    raise ValueError(f"Existing file conflicts: {relative}")
            else:
                writes[dest] = content
        config = target / "opencode.json"
        if config.is_symlink():
            raise ValueError("Configuration must not be a symbolic link")
        incoming = json.loads((SOURCE / "opencode.json").read_text(encoding="utf-8"))
        current = json.loads(config.read_text(encoding="utf-8")) if config.exists() else {}
        combined = merge(current, incoming)
        if combined != current:
            writes[config] = (json.dumps(combined, indent=2) + "\n").encode()
        for path in writes:
            print(path.relative_to(target))
        if not args.apply:
            print("Dry run. Use --apply to write these files.")
            return
        for path, content in writes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
                temp.write(content)
                temporary = temp.name
            try:
                os.replace(temporary, path)
            finally:
                Path(temporary).unlink(missing_ok=True)
        print(f"Installed {len(writes)} files.")
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f"Install failed: {exc}\n")


if __name__ == "__main__":
    main()
