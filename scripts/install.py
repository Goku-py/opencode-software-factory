#!/usr/bin/env python3
"""Install V19 factory agents/skills into a target OpenCode config dir.

Safety contract:
- --dry-run prints the plan and changes nothing.
- The backup manifest is written BEFORE the first copy and rewritten after each file,
  so a crash mid-install still leaves a usable manifest.
- Existing files that would be overwritten (including a pre-existing snippet) are backed up first.
- <target>/opencode.json is NEVER overwritten. If absent, the project config is copied as
  opencode.jsonc; if present, a merge snippet is written next to it for manual merging.
- Refuses targets inside this repo (would copy files onto themselves).
- Usage: python scripts/install.py --target <config-dir> [--dry-run]
"""
import hashlib, json, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_AGENTS = ROOT / ".opencode" / "agents"
SRC_SKILLS = ROOT / ".opencode" / "skills"
SRC_PLUGINS = ROOT / ".opencode" / "plugins"
SRC_CFG = ROOT / ".opencode" / "opencode.jsonc"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def opt(args, key):
    if key not in args: return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def plan(target):
    ops = []
    for p in sorted(SRC_AGENTS.glob("*.md")):
        ops.append((p, target / "agents" / p.name))
    for p in sorted(SRC_SKILLS.rglob("*")):
        if p.is_file():
            ops.append((p, target / "skills" / p.relative_to(SRC_SKILLS)))
    if SRC_PLUGINS.is_dir():
        for p in sorted(SRC_PLUGINS.rglob("*")):
            if p.is_file():
                ops.append((p, target / "plugins" / p.relative_to(SRC_PLUGINS)))
    return ops

def main():
    args = sys.argv[1:]
    t = opt(args, "--target")
    if t is None:
        print(__doc__); return 2
    target = Path(t).expanduser().resolve()
    if ROOT in target.parents or target == ROOT or target in ROOT.parents:
        print("FAIL refusing repo-internal or repo-ancestor target (self-copy / collateral)"); return 2
    dry = "--dry-run" in args
    ops = plan(target)
    for _, d in ops:
        if d.is_symlink():
            print(f"FAIL refusing to follow symlinked destination: {d}"); return 2
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = target / ".factory-backup" / ts
    n = 1
    while backup_dir.exists():
        backup_dir = target / ".factory-backup" / f"{ts}-{n}"; n += 1
    cfg_dst = target / "opencode.jsonc"
    cfg_exists = (target / "opencode.json").is_file() or cfg_dst.is_file()
    snippet = target / "factory-opencode.snippet.jsonc"
    print(f"target: {target}  dry-run: {dry}")
    for s, d in ops:
        print(f"{'WOULD COPY' if dry else 'COPY'} {s.relative_to(ROOT)} -> {d} {'(overwrite, backed up first)' if d.is_file() else '(new)'}")
    print(f"config: {'existing config present -> snippet (backed up if it exists), never overwrite opencode.json' if cfg_exists else 'no existing config -> copy opencode.jsonc'}")
    if dry:
        print("dry-run: no changes made"); return 0
    manifest = {"created": ts, "backed_up": {}, "added": [], "added_hashes": {}}
    backup_dir.mkdir(parents=True, exist_ok=True)
    mpath = backup_dir / "manifest.json"
    def write_manifest():
        mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_manifest()  # manifest exists before any copy (crash-window safe)
    def install_one(src, dst):
        rel = str(dst.relative_to(target))
        if dst.is_file():
            b = backup_dir / rel
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, b)
            manifest["backed_up"][rel] = sha(b)
        else:
            manifest["added"].append(rel)
        write_manifest()
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        manifest.setdefault("added_hashes", {})[rel] = sha(dst)
        write_manifest()
    for s, d in ops:
        install_one(s, d)
    if cfg_exists:
        install_one(SRC_CFG, snippet)
        print("existing config preserved; merge snippet written. Review before merging manually.")
    else:
        install_one(SRC_CFG, cfg_dst)
    print(f"backup manifest: {mpath}")
    print("install complete. Rollback: python scripts/rollback.py --target <config-dir>")
    return 0

if __name__ == "__main__":
    sys.exit(main())
