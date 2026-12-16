#!/usr/bin/env python3
"""Install V19 factory agents/skills into a target OpenCode config dir.

Safety contract:
- --dry-run prints the plan and changes nothing.
- Existing files that would be overwritten are first copied to <target>/.factory-backup/<timestamp>/
  with a manifest.json (path -> sha256 of the BACKED-UP copy, plus the list of added files).
- <target>/opencode.json is NEVER overwritten. If absent, the project config is copied as
  opencode.jsonc; if present, a merge snippet is written next to it and the user merges manually.
- Usage: python scripts/install.py --target <config-dir> [--dry-run]
"""
import hashlib, json, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_AGENTS = ROOT / ".opencode" / "agents"
SRC_SKILLS = ROOT / ".opencode" / "skills"
SRC_CFG = ROOT / ".opencode" / "opencode.jsonc"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def plan(target):
    ops = []  # (src, dst)
    for p in sorted(SRC_AGENTS.glob("*.md")):
        ops.append((p, target / "agents" / p.name))
    for p in sorted(SRC_SKILLS.rglob("*")):
        if p.is_file():
            ops.append((p, target / "skills" / p.relative_to(SRC_SKILLS)))
    return ops

def main():
    args = sys.argv[1:]
    if "--target" not in args:
        print(__doc__); return 2
    target = Path(args[args.index("--target") + 1]).expanduser()
    dry = "--dry-run" in args
    ops = plan(target)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = target / ".factory-backup" / ts
    cfg_dst = target / "opencode.jsonc"
    cfg_exists = (target / "opencode.json").is_file() or cfg_dst.is_file()
    print(f"target: {target}  dry-run: {dry}")
    for s, d in ops:
        print(f"{'WOULD COPY' if dry else 'COPY'} {s.relative_to(ROOT)} -> {d} {'(overwrite, backed up first)' if d.is_file() else '(new)'}")
    print(f"config: {'existing config present -> write factory-opencode.snippet.jsonc, never overwrite' if cfg_exists else 'no existing config -> copy opencode.jsonc'}")
    if dry:
        print("dry-run: no changes made"); return 0
    manifest = {"created": ts, "backed_up": {}, "added": []}
    for s, d in ops:
        if d.is_file():
            b = backup_dir / d.relative_to(target)
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(d, b)
            manifest["backed_up"][str(d.relative_to(target))] = sha(b)
        else:
            manifest["added"].append(str(d.relative_to(target)))
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
    if cfg_exists:
        shutil.copy2(SRC_CFG, target / "factory-opencode.snippet.jsonc")
        manifest["added"].append("factory-opencode.snippet.jsonc")
        print("existing config preserved; merge snippet written. Review before merging manually.")
    else:
        shutil.copy2(SRC_CFG, cfg_dst)
        manifest["added"].append("opencode.jsonc")
    backup_dir.mkdir(parents=True, exist_ok=True)
    (backup_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"backup manifest: {backup_dir / 'manifest.json'}")
    print("install complete. Rollback: python scripts/rollback.py --target <config-dir>")
    return 0

if __name__ == "__main__":
    sys.exit(main())
