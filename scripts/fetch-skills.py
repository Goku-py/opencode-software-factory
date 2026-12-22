#!/usr/bin/env python3
"""Fetch an approved pinned skill set at its pinned commit, hash-verified.

A manifest (config/source/skills.<name>.json; the default is skills.motion.json) records
the source repository, the exact commit, the license, and the SHA-256 of every approved
file. This script:
- clones nothing into the repository: it fetches into a temporary staging dir;
- checks out ONLY the pinned commit (never upstream HEAD);
- verifies every file hash before copying;
- copies only the listed skill files (never executes upstream content);
- is idempotent (identical files skipped) and refuses to overwrite a different
  local file unless --force is given;
- preserves each skill's LICENSE file.
A skill entry may set "source_dir" (repo-relative) when the upstream folder is not
skills/<id>; without it skills/<id> is used, as before.

Usage: python scripts/fetch-skills.py --target <skills-dir> [--manifest <json>]
                                     [--dry-run] [--force]
The target is required explicitly so the live global profile is never written by accident.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from config_paths import source

DEFAULT_MANIFEST = source("skills.motion.json")


def sha(p):
    """SHA-256 over UTF-8 text with LF line endings (matches the manifest's hash_method)."""
    data = p.read_bytes()
    try:
        data = data.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
    except UnicodeDecodeError:
        pass
    return hashlib.sha256(data).hexdigest()


def opt(args, key):
    if key not in args:
        return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value")
        sys.exit(2)
    return args[i + 1]


def run(argv, cwd=None):
    r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"FAIL {' '.join(argv)} (exit {r.returncode})\n{(r.stderr or r.stdout).strip()[:500]}")
    return r


def unsafe_component(target, path):
    """Refuse a symlink/junction component between target and path."""
    try:
        rel = path.relative_to(target)
    except ValueError:
        return "path escapes target"
    cur = target
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():  # also true for a dangling link
            return f"symlink component: {cur}"
        if hasattr(os.path, "isjunction") and os.path.isjunction(cur):
            return f"junction component: {cur}"
    return None


def main():
    args = sys.argv[1:]
    target_arg = opt(args, "--target")
    if target_arg is None:
        print(__doc__)
        return 2
    manifest = Path(opt(args, "--manifest") or DEFAULT_MANIFEST).resolve()
    target = Path(target_arg).expanduser().resolve()
    dry = "--dry-run" in args
    force = "--force" in args
    doc = json.loads(manifest.read_text(encoding="utf-8"))
    commit = doc["commit"]
    print(f"source: {doc['source']} @ {commit}  target: {target}  dry-run: {dry}")

    staging = Path(tempfile.mkdtemp(prefix="v19-motion-skills-"))
    try:
        run(["git", "init", "-q", str(staging)])
        run(["git", "-C", str(staging), "remote", "add", "origin", doc["source"]])
        run(["git", "-C", str(staging), "fetch", "-q", "--depth", "1", "origin", commit])
        run(["git", "-C", str(staging), "checkout", "-q", "FETCH_HEAD"])

        planned = copied = skipped = conflicts = 0

        def place(src, dst, want, label):
            nonlocal planned, copied, skipped, conflicts
            problem = unsafe_component(target, dst)
            if problem:
                print(f"FAIL unsafe destination ({problem}): {dst}")
                return False
            if not src.is_file():
                print(f"FAIL missing upstream file: {label}")
                return False
            if sha(src) != want:
                print(f"FAIL hash mismatch at the pinned commit: {label}")
                return False
            if dst.exists() and not dst.is_file():
                print(f"FAIL non-file destination (remove it first): {label}")
                return False
            if dst.is_file():
                if sha(dst) == want:
                    skipped += 1
                    return True
                if not force:
                    print(f"KEEP (different content, use --force to replace): {label}")
                    conflicts += 1
                    return True
            planned += 1
            if not dry:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                if sha(dst) != want:
                    print(f"FAIL installed bytes differ: {label}")
                    return False
                copied += 1
            return True

        lic = doc.get("license") or {}
        for skill in doc["skills"]:
            base = skill.get("source_dir") or f"skills/{skill['id']}"
            for rel, want in sorted(skill["files"].items()):
                if not place(staging / base / rel,
                             target / skill["id"] / rel, want, f"{skill['id']}/{rel}"):
                    return 2
            if lic.get("install_to_each_skill"):
                if not place(staging / lic["source_path"], target / skill["id"] / "LICENSE",
                             lic["sha256"], f"{skill['id']}/LICENSE"):
                    return 2
        print(f"summary: {'would copy' if dry else 'copied'}={planned} identical={skipped} conflicts={conflicts}")
        return 0 if conflicts == 0 else 1
    finally:
        import shutil
        shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
