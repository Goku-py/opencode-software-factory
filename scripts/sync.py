#!/usr/bin/env python3
"""SYNC: capture useful local agent/skill/plugin changes into this repository.

Only files already owned by the repo's .opencode/ tree are considered:
  - the 15 agent files under agents/
  - files under each of the repo's skills/<id>/
  - plugins/factory-runtime/**
It NEVER copies opencode.json, MCP/auth configuration, service.json, model
state, sessions, caches, logs or databases, so credentials cannot enter Git
through this command. Files matching a credential-shaped pattern are refused.

Usage: python scripts/sync.py [--source <config-dir>] [--dest <repo-root>]
                             [--apply] [--dry-run]
Default source: %USERPROFILE%/.config/opencode (or $HOME/.config/opencode).
Default is dry-run; --apply writes changed files. --dest exists only for
sandboxed testing and must contain .opencode/.
Exit: 0 in sync or applied; 1 pending differences or refused files; 2 usage/source error.
"""
import hashlib
import re
import shutil
import sys
from pathlib import Path

LEAK = re.compile(
    r"(?i)(?:sk-[a-z0-9]{16,}|ghp_[a-z0-9]{16,}|AKIA[A-Z0-9]{16}|"
    r"bearer\s+[a-z0-9._-]{16,}|(?:api[_-]?key|token|password|secret)"
    r"\s*[:=]\s*[^\s\"',}]{8,})"
)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def opt(args, key):
    if key not in args:
        return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value")
        sys.exit(2)
    return args[i + 1]


def owned_pairs(source: Path, dest: Path):
    """(repo-relative path, source path, dest path) for repo-owned files only."""
    pairs = []
    src_tree = dest / ".opencode"
    for agent in sorted((src_tree / "agents").glob("*.md")):
        pairs.append((f"agents/{agent.name}", source / "agents" / agent.name, agent))
    for skill in sorted(p for p in (src_tree / "skills").iterdir() if p.is_dir()):
        for f in sorted(skill.rglob("*")):
            if f.is_file():
                rel = f.relative_to(src_tree).as_posix()
                pairs.append((rel, source / rel, f))
    for f in sorted((src_tree / "plugins").rglob("*")) if (src_tree / "plugins").is_dir() else []:
        if f.is_file():
            rel = f.relative_to(src_tree).as_posix()
            pairs.append((rel, source / rel, f))
    return pairs


def main():
    args = sys.argv[1:]
    source = Path(opt(args, "--source") or (Path.home() / ".config" / "opencode")).expanduser().resolve()
    dest = Path(opt(args, "--dest") or Path(__file__).resolve().parent.parent).expanduser().resolve()
    apply = "--apply" in args
    if "--apply" in args and "--dry-run" in args:
        print("FAIL --apply and --dry-run are mutually exclusive")
        return 2
    if not source.is_dir():
        print(f"FAIL source is not a directory: {source}")
        return 2
    if not (dest / ".opencode").is_dir():
        print(f"FAIL destination has no .opencode/: {dest}")
        return 2
    changed, missing, refused = [], [], []
    for rel, src, dst in owned_pairs(source, dest):
        if not src.is_file():
            missing.append(rel)
            continue
        if sha(src) == sha(dst):
            continue
        text = src.read_text(encoding="utf-8", errors="replace")
        if LEAK.search(text):
            refused.append(rel)
            continue
        changed.append((rel, src, dst))
    print(f"source: {source}")
    print(f"dest:   {dest}  mode: {'APPLY' if apply else 'DRY-RUN'}")
    print(f"changed={len(changed)} identical-or-absent-source={len(missing)} refused-secret-shaped={len(refused)}")
    for rel, _, _ in changed:
        print(f"  CHANGED  {rel}")
    for rel in refused:
        print(f"  REFUSED  {rel} (credential-shaped content; not copied)")
    if not changed and not refused:
        print("in sync")
        return 0
    if apply and changed:
        for rel, src, dst in changed:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        print(f"applied {len(changed)} file(s); review with: git diff -- .opencode")
    return 0 if apply and not refused else 1


if __name__ == "__main__":
    sys.exit(main())
