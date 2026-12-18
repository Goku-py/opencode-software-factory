#!/usr/bin/env python3
"""Roll back a V19 install from <target>/.factory-backup/<stamp>/manifest.json:
- verifies each backup file's hash BEFORE copying it onto the target (never destroys good data for a corrupt backup),
- refuses manifest entries that escape the target/backup dirs,
- removes "added" files only if their current hash still matches what install recorded
  (files edited since install are kept and reported, never silently deleted).
Usage: python scripts/rollback.py --target <config-dir> [--backup <stamp>] [--dry-run]
Default: latest backup. Exit 0 = all verified restores/removals done (kept-modified files are reported, not fatal).
"""
import hashlib, json, shutil, sys
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def opt(args, key):
    if key not in args: return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def inside(base, p):
    return p.resolve().is_relative_to(base.resolve())

def main():
    args = sys.argv[1:]
    t = opt(args, "--target")
    if t is None:
        print(__doc__); return 2
    target = Path(t).expanduser().resolve()
    dry = "--dry-run" in args
    root = target / ".factory-backup"
    bsel = opt(args, "--backup")
    if bsel:
        b = Path(bsel)
        backup_dir = b if b.is_dir() else root / b
    else:
        stamps = sorted([p for p in root.iterdir() if p.is_dir()], key=lambda p: p.stat().st_mtime) if root.is_dir() else []
        if not stamps:
            print(f"FAIL no backups under {root}"); return 1
        backup_dir = stamps[-1]
    manifest = json.loads((backup_dir / "manifest.json").read_text(encoding="utf-8"))
    print(f"backup: {backup_dir}  dry-run: {dry}")
    ok = True
    for rel, h in manifest.get("backed_up", {}).items():
        # Normalize legacy win32 manifest keys for filesystem use (as doctor.py
        # does for baselines); hash lookup above/below keeps the original key.
        rel_fs = rel.replace("\\", "/")
        src, dst = backup_dir / rel_fs, target / rel_fs
        if not inside(backup_dir, src) or not inside(target, dst):
            print(f"  REFUSE escaping path in manifest: {rel}"); ok = False; continue
        if not src.is_file():
            print(f"  MISSING backup file: {rel}"); ok = False; continue
        if sha(src) != h:
            print(f"  REFUSE corrupt backup (hash mismatch, target untouched): {rel}"); ok = False; continue
        print(f"{'WOULD RESTORE' if dry else 'RESTORE'} {rel} (backup hash verified)")
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            ok = ok and sha(dst) == h
    added_hashes = manifest.get("added_hashes", {})
    for rel in manifest.get("added", []):
        rel_fs = rel.replace("\\", "/")
        dst = target / rel_fs
        if not inside(target, dst):
            print(f"  REFUSE escaping path in manifest: {rel}"); ok = False; continue
        if not dst.is_file():
            print(f"  already gone: {rel}"); continue
        want = added_hashes.get(rel, added_hashes.get(rel_fs))
        if want is None:
            print(f"  KEEP (no recorded hash for added file; refusing blind delete): {rel}"); continue
        if sha(dst) != want:
            print(f"  KEEP (modified since install, not deleting): {rel}"); continue
        print(f"{'WOULD REMOVE' if dry else 'REMOVE'} {rel} (added by install, unmodified)")
        if not dry:
            dst.unlink()
    print("rollback verified" if ok and not dry else ("dry-run: nothing changed" if dry else "rollback had FAILURES (see above)"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
