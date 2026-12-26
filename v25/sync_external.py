"""Install selected pinned external skills. Downloads never execute scripts."""
import argparse
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile
import urllib.request

import factory


def fetch(repo, commit):
    url = f"https://codeload.github.com/{repo}/tar.gz/{commit}"
    request = urllib.request.Request(url, headers={"User-Agent": "factory-v25"})
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(100 * 1024 * 1024 + 1)
    if len(data) > 100 * 1024 * 1024:
        raise ValueError("Upstream archive exceeds size limit")
    return tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")


def sync(target, apply):
    registry = json.loads((factory.ROOT / "external-skills.json").read_text(encoding="utf-8"))
    manifest_path = target / "factory-v25/external-manifest.json"
    factory.safe_path(manifest_path)
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    files = {}
    for repo in sorted({r["repo"] for r in registry.values()}):
        selected = [r for r in registry.values() if r["repo"] == repo]
        commits = {r["commit"] for r in selected}
        if len(commits) != 1 or not re.fullmatch(r"[0-9a-f]{40}", next(iter(commits))):
            raise ValueError("Invalid pinned commit")
        with fetch(repo, next(iter(commits))) as archive:
            for member in archive:
                parts = PurePosixPath(member.name).parts
                if len(parts) < 2:
                    continue
                rel = "/".join(parts[1:])
                for entry in selected:
                    skill_id, prefix = entry["id"], entry["path"] + "/"
                    if not re.fullmatch(r"[a-z0-9-]+", skill_id):
                        raise ValueError("Invalid skill identifier")
                    if rel.startswith(prefix):
                        suffix = rel[len(prefix):]
                    elif "/" not in rel and rel.lower() in ("license", "license.md", "license.txt", "copying"):
                        suffix = "UPSTREAM-" + rel
                    else:
                        continue
                    if not member.isfile():
                        continue
                    if not suffix or ".." in PurePosixPath(suffix).parts or member.size > 5 * 1024 * 1024:
                        raise ValueError("Unsafe or oversized skill file")
                    files[f"skills/{skill_id}/{suffix}"] = archive.extractfile(member).read()
    for entry in registry.values():
        content = files.get(f"skills/{entry['id']}/SKILL.md", b"").decode("utf-8")
        match = re.search(r"^name:\s*[\"']?([a-z0-9-]+)", content, re.M)
        if not match or match.group(1) != entry["id"]:
            raise ValueError(f"Skill name mismatch: {entry['id']}")
    for rel, data in files.items():
        path = target / rel
        factory.safe_path(path)
        if path.exists() and path.read_bytes() != data:
            if previous.get(rel) != factory.digest(path.read_bytes()):
                raise ValueError(f"Unmanaged or modified file: {rel}")
            raise ValueError(f"Existing pinned version differs; preserve and review: {rel}")
    print("Verified pinned skills:", len(registry), "files:", len(files))
    if not apply:
        print("Preview only.")
        return
    completed = []
    try:
        for rel, data in files.items():
            path = target / rel
            if not path.exists():
                factory.write_atomic(path, data)
                completed.append(path)
        manifest = {rel: factory.digest(data) for rel, data in files.items()}
        factory.write_atomic(manifest_path, (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode())
    except (ValueError, OSError):
        for path in reversed(completed):
            path.unlink(missing_ok=True)
        raise
    print("External skills installed; no scripts executed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        sync(factory.target_path(args.target), args.apply)
    except (OSError, ValueError, tarfile.TarError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        sys.exit(1)
