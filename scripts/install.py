"""V24 preview-first installer. No network access or global writes without --apply."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile

import global_install as safety

SOURCE = Path(__file__).resolve().parents[1]
INSTALLER_VERSION = "1.0.0"
RUNTIME = "factory-runtime"
CONFIG_KEYS = ("$schema", "default_agent", "subagent_depth", "agents", "permissions")


def config_text(text):
    """Parse JSONC while retaining offsets for a comment-preserving root append."""
    pattern = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'
    clean = re.sub(pattern, lambda m: m.group() if m.group().startswith('"')
                   else ' ' * len(m.group()), text)
    clean = re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])',
                   lambda m: m.group(1) if m.group(1) else ' ', clean)
    value = json.loads(clean)
    if not isinstance(value, dict):
        raise ValueError("Configuration root must be an object")
    return value, clean


def merge_config(path, migrate=False):
    original = path.read_text(encoding="utf-8") if path.exists() else "{}"
    current, clean = config_text(original)
    before = json.loads(json.dumps(current))
    incoming = json.loads((SOURCE / "opencode.json").read_text(encoding="utf-8"))
    incoming = {key: incoming[key] for key in CONFIG_KEYS}
    incoming["permissions"] = [dict(rule, action="v24_dispatch") if rule["action"] == "v23_dispatch" else rule for rule in incoming["permissions"]]
    # Existing user settings are never silently replaced.
    if migrate:
        original_config = json.loads((SOURCE / "opencode.json").read_text(encoding="utf-8"))
        if current.get("permissions") != original_config["permissions"]:
            raise ValueError("V23 permissions differ from the source; reconcile manually")
        current = dict(current)
        current["permissions"] = incoming["permissions"]
        plugins = list(current.get("plugins", []))
        if "-v23-scoped-dispatch" not in plugins:
            plugins.append("-v23-scoped-dispatch")
        current["plugins"] = plugins
        merged = safety.merge(current, incoming)
    else:
        merged = safety.merge(current, incoming)
    if merged == before:
        return None
    additions = {k: v for k, v in merged.items() if k not in before}
    if any(k in before and before[k] != merged[k] for k in before):
        if path.suffix == ".jsonc":
            raise ValueError("JSONC nested configuration conflict; merge the named settings manually")
        return (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode()
    end = clean.rfind("}")
    if end < 0:
        raise ValueError("Invalid configuration")
    prefix = clean[:end].rstrip()
    needs_comma = not prefix.endswith(("{", ","))
    insertion = ("," if needs_comma else "") + "\n" + ",\n".join(
        "  " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False)
        for k, v in additions.items()) + "\n"
    result = original[:end] + insertion + original[end:]
    config_text(result)
    return result.encode()


def payload(global_mode):
    files = {}
    for directory, pattern in (("agents", "*.md"), ("skills", "*/SKILL.md")):
        for src in sorted((SOURCE / ".opencode" / directory).glob(pattern)):
            rel = src.relative_to(SOURCE / ".opencode").as_posix()
            data = src.read_bytes()
            if rel == "agents/orchestrator.md":
                data = data.replace(b"v23_dispatch", b"v24_dispatch")
                location = ("the global OpenCode configuration directory's factory-runtime/scripts/" if global_mode
                            else ".opencode/factory-runtime/scripts/")
                data += ("\nRun tasks.py and factory.py from " + location +
                         " with the project as the working directory. Retrieve project knowledge before planning. "
                         "Configure mandatory gates and record independent reviews against the current diff. "
                         "Run workflow_policy.py route before assigning specialists. Use tasks.py retry with "
                         "failure fingerprints, evidence and --progress only when progress is verified. "
                         "Pause for repeated failures, security concerns, unclear requirements or high-severity review. "
                         "Report each completed task. Ask before releases, external writes, deletions or permission changes. "
                         "Use concise context and deduplicate lessons. Activate low-risk skill examples only after "
                         "fixture tests and independent review.\n").encode()
            files[rel if global_mode else ".opencode/" + rel] = data
    base = RUNTIME if global_mode else ".opencode/" + RUNTIME
    plugin = "plugins/v24-dispatch.js" if global_mode else ".opencode/plugins/v24-dispatch.js"
    plugin_data = (SOURCE / "scripts/templates/v24-dispatch.js").read_bytes()
    if global_mode:
        plugin_data = plugin_data.replace(b"factory-v24-dispatch", b"factory-v24-dispatch-global")
    else:
        plugin_data = plugin_data.replace(b"factory-v24-dispatch", b"factory-v24-dispatch-project")
    files[plugin] = plugin_data
    for rel in ("scripts/v24_dispatch.mjs", "scripts/tasks.py", "scripts/task_skills.py", "scripts/factory.py", "scripts/workflow_policy.py", "scripts/triage.py", "scripts/security.py",
                  "scripts/harness.py", "scripts/issue_runner.py",
                  "config/team.json", ".opencode/skills/find-skills/LICENSE.txt"):
        files[base + "/" + rel] = (SOURCE / rel).read_bytes()
    if len(files) < 30:
        raise ValueError("Factory source inventory incomplete")
    return files


def plan(target, global_mode, migrate=False):
    safety.checked_chain(target)
    if target.exists() and not target.is_dir():
        raise ValueError("Target is not a directory")
    configs = [target / n for n in ("opencode.json", "opencode.jsonc")]
    for p in configs:
        safety.checked_chain(p)
    existing = [p for p in configs if p.exists()]
    if len(existing) > 1:
        raise ValueError("Multiple OpenCode configurations; resolve precedence first")
    for rel in (".opencode/opencode.json", ".opencode/opencode.jsonc") if not global_mode else ():
        if (target / rel).exists():
            raise ValueError("Alternate project configuration requires manual reconciliation")
    files = payload(global_mode)
    old_plugin = target / (".opencode/plugins/v23-dispatch.js" if not global_mode else "plugins/v23-dispatch.js")
    if old_plugin.exists() and not migrate:
        config_file = next(iter(existing), configs[0])
        settings = config_text(config_file.read_text(encoding="utf-8"))[0] if config_file.exists() else {}
        manifest = target / (RUNTIME if global_mode else ".opencode/" + RUNTIME) / "install-manifest.json"
        if "-v23-scoped-dispatch" not in settings.get("plugins", []) or not manifest.is_file():
            raise ValueError("V23 dispatcher present; resolve migration explicitly before installing V24")
    manifest_rel = (RUNTIME if global_mode else ".opencode/" + RUNTIME) + "/install-manifest.json"
    manifest_path = target / manifest_rel
    safety.checked_chain(manifest_path)
    previous = safety.read_json(manifest_path, {})
    if manifest_path.exists():
        if previous.get("factory") != "opencode-software-factory":
            raise ValueError("Unrecognized installation manifest")
        safety.verify_manifest_auth(previous)
    hashes = previous.get("files", {})
    writes = {}
    for rel, data in files.items():
        dest = target.joinpath(*PurePosixPath(rel).parts)
        safety.checked_chain(dest)
        if dest.exists():
            if not dest.is_file():
                raise ValueError(f"Existing destination is not a file: {rel}")
            existing_data = dest.read_bytes()
            if existing_data != data:
                legacy = SOURCE / ".opencode" / rel if global_mode else SOURCE / rel
                legacy_match = migrate and legacy.is_file() and legacy.read_bytes() == existing_data
                if hashes.get(rel) != safety.digest(existing_data) and not legacy_match:
                    raise ValueError(f"Existing file conflicts: {rel}")
                writes[rel] = data
        else:
            writes[rel] = data
    config = existing[0] if existing else configs[0]
    update = merge_config(config, migrate and old_plugin.exists())
    if update is not None:
        writes[config.name] = update
    manifest = {"factory": "opencode-software-factory", "version": "24.0.0-dev",
                "files": {rel: safety.digest(data) for rel, data in files.items()}}
    manifest_data = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    previous_unsigned = {k: v for k, v in previous.items() if k != "auth"}
    if previous_unsigned != manifest:
        writes[manifest_rel] = manifest_data
    return writes


def backup_location():
    return safety.key_directory() / "archives" / (next(tempfile._get_candidate_names()) + ".zip")


def apply(target, global_mode, writes, archive, migrate=False):
    if plan(target, global_mode, migrate) != writes:
        raise ValueError("Destination changed; preview again")
    # Sign provenance before backing up or writing the installation manifest.
    writes = dict(writes)
    manifest_rel = (RUNTIME if global_mode else ".opencode/" + RUNTIME) + "/install-manifest.json"
    if manifest_rel in writes:
        manifest = json.loads(writes[manifest_rel])
        key = safety._load_or_create_backup_key(create=True)
        manifest["auth"] = safety.authenticate_manifest(manifest, key)
        writes[manifest_rel] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    safety.create_backup(target, writes, archive)
    completed = []
    try:
        for rel, data in sorted(writes.items()):
            path = target / rel
            safety.checked_chain(path)
            before = path.read_bytes() if path.exists() else None
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".factory-")
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                if before is not None:
                    os.chmod(tmp, path.stat().st_mode & 0o777)
                safety.checked_chain(path)
                if (path.read_bytes() if path.exists() else None) != before:
                    raise ValueError(f"Destination changed: {rel}")
                os.replace(tmp, path)
                completed.append((path, before, data))
            finally:
                Path(tmp).unlink(missing_ok=True)
    except Exception:
        for path, before, data in reversed(completed):
            try:
                safety.checked_chain(path)
                if path.is_file() and path.read_bytes() == data:
                    if before is None:
                        path.unlink()
                    else:
                        atomic_restore(path, before)
            except OSError:
                pass
        raise


def atomic_restore(path, data):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".factory-restore-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(tmp, path.stat().st_mode & 0o777)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def rollback(archive, target, global_mode, apply_changes):
    # Reuse the authenticated V23 archive reader and guarded restore engine.
    # Its allowlist is derived from this release's exact payload.
    manifest = safety.load_archive(archive)
    allowed = set(payload(global_mode)) | {(RUNTIME if global_mode else ".opencode/" + RUNTIME) + "/install-manifest.json", "opencode.json", "opencode.jsonc"}
    if not set(manifest["entries"]) <= allowed:
        raise ValueError("Archive contains paths outside the V24 inventory")
    original_source_files = safety.source_files
    try:
        safety.source_files = lambda: {key: b"" for key in allowed}
        safety.restore(archive, target, apply_changes)
    finally:
        safety.source_files = original_source_files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="V24 installer " + INSTALLER_VERSION)
    parser.add_argument("target", nargs="?", type=Path, help="Existing project directory")
    parser.add_argument("--global", dest="global_mode", action="store_true")
    parser.add_argument("--apply", action="store_true", help="Apply the displayed plan")
    parser.add_argument("--migrate-v23", action="store_true", help="Migrate matching V23 files and disable its dispatcher")
    parser.add_argument("--doctor", action="store_true", help="Inspect the selected installation")
    parser.add_argument("--backup", type=Path, help="Create a backup of the planned changes")
    parser.add_argument("--rollback", type=Path, help="Restore an authenticated backup")
    args = parser.parse_args(argv)
    if args.target and args.global_mode:
        parser.error("Choose a project path or --global, not both")
    if not args.target:
        args.global_mode = True
    if sum(bool(v) for v in (args.doctor, args.backup, args.rollback)) > 1:
        parser.error("Choose one operation")
    try:
        target = safety.global_target() if args.global_mode else safety.project_target(str(args.target))
        print(f"Target: {target}")
        if args.rollback:
            rollback(args.rollback, target, args.global_mode, args.apply)
            return 0
        writes = plan(target, args.global_mode, args.migrate_v23)
        if args.doctor:
            print(f"Missing or unmerged files: {len(writes)}")
            return int(bool(writes))
        for rel in sorted(writes):
            print(f"  {'replace' if (target / rel).exists() else 'create'} {rel}")
        if not writes:
            print("Already installed.")
            return 0
        archive = args.backup or backup_location()
        print(f"Backup: {archive}")
        if not args.apply:
            print("Preview only. Use --apply to write.")
        elif args.backup:
            safety.create_backup(target, writes, archive)
            print("Backup created.")
        else:
            apply(target, args.global_mode, writes, archive, args.migrate_v23)
            print("Installation complete.")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Installation failed: {exc}", file=__import__("sys").stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
