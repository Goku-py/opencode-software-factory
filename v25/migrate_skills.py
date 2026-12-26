"""Copy verified legacy external skills without overwriting user files."""
import argparse
import json
from pathlib import Path, PurePosixPath
import sys

import factory


def migrate(source, target, apply=False):
    source, target = Path(source).absolute(), Path(target).absolute()
    factory.safe_path(source)
    factory.safe_path(target)
    if source == target:
        raise ValueError("Source and target must differ")
    manifest = source / "factory-v25/external-manifest.json"
    factory.safe_path(manifest)
    entries = json.loads(manifest.read_text(encoding="utf8"))
    registry = json.loads((factory.ROOT / "external-skills.json").read_text(encoding="utf8"))
    ids = {entry["id"] for entry in registry.values()}
    groups = {}
    for name, checksum in entries.items():
        rel = PurePosixPath(name)
        if (len(rel.parts) < 3 or rel.parts[0] != "skills" or rel.parts[1] not in ids
                or rel.is_absolute() or ".." in rel.parts or "\\" in name
                or any(p.lower().startswith(".env") for p in rel.parts)
                or rel.suffix.lower() in (".key", ".pem", ".p12")):
            raise ValueError("Unsafe external manifest")
        path = source / name
        factory.safe_path(path)
        data = path.read_bytes()
        if factory.digest(data) != checksum:
            raise ValueError("Legacy skill hash mismatch")
        groups.setdefault(rel.parts[1], {})[name] = data
    destination_manifest = target / "factory-v25/external-manifest.json"
    factory.safe_path(destination_manifest)
    previous = json.loads(destination_manifest.read_text(encoding="utf8")) if destination_manifest.exists() else {}
    selected, skipped = {}, []
    for skill, files in groups.items():
        if f"skills/{skill}/SKILL.md" not in files:
            raise ValueError("Incomplete legacy skill")
        conflict = False
        for name, data in files.items():
            path = target / name
            factory.safe_path(path)
            if path.exists() and (not path.is_file() or path.read_bytes() != data):
                print("SKIP user conflict", name)
                conflict = True
            if name in previous and previous[name] != factory.digest(data):
                raise ValueError("Existing external manifest conflicts")
        if conflict:
            skipped.append(skill)
        else:
            selected.update(files)
    merged = dict(previous)
    merged.update({name: factory.digest(data) for name, data in selected.items()})
    if destination_manifest.exists() and merged != previous:
        raise ValueError("Existing external manifest requires manual review")
    print("Skills selected", len(groups) - len(skipped), "conflicting skills", len(skipped))
    if not apply:
        print("Preview only.")
        return
    created = []
    try:
        for name, data in selected.items():
            path = target / name
            factory.safe_path(path)
            if path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            factory.safe_path(path)
            with path.open("xb") as stream:
                stream.write(data)
            created.append((path, data))
        if not destination_manifest.exists() and merged:
            destination_manifest.parent.mkdir(parents=True, exist_ok=True)
            factory.safe_path(destination_manifest)
            with destination_manifest.open("x", encoding="utf8") as stream:
                json.dump(merged, stream, indent=2, sort_keys=True)
                stream.write("\n")
    except (OSError, ValueError):
        for path, data in reversed(created):
            factory.safe_path(path)
            if path.exists() and path.read_bytes() == data:
                path.unlink()
        raise
    print("Copied missing verified files", len(created), "legacy profile preserved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, help="Legacy OpenCode profile")
    parser.add_argument("--target", help="Defaults to standard OpenCode profile")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        migrate(args.source, factory.target_path(args.target), args.apply)
    except (OSError, ValueError, TypeError, AttributeError):
        print("FAIL skill migration; inspect manifests and conflicts", file=sys.stderr)
        sys.exit(1)
