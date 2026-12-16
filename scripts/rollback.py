#!/usr/bin/env python3
"""Roll back a V19 install in a target config dir from its .factory-backup/<timestamp>/manifest.json:
restores backed-up files byte-for-byte, removes files the install added.
Usage: python scripts/rollback.py --target <config-dir> [--backup <timestamp-or-path>] [--dry-run]
Default: latest backup. Exit 0 = restored and verified by hash.
"""
import hashlib, json, shutil, sys
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    args = sys.argv[1:]
    if "--target" not in args:
        print(__doc__); return 2
    target = Path(args[args.index("--target") + 1]).expanduser()
    dry = "--dry-run" in args
    root = target / ".factory-backup"
    if "--backup" in args:
        b = Path(args[args.index("--backup") + 1])
        backup_dir = b if b.is_dir() else root / b
    else:
        stamps = sorted([p for p in root.iterdir() if p.is_dir()], key=lambda p: p.name) if root.is_dir() else []
        if not stamps:
            print(f"FAIL no backups under {root}"); return 1
        backup_dir = stamps[-1]
    manifest = json.loads((backup_dir / "manifest.json").read_text(encoding="utf-8"))
    print(f"backup: {backup_dir}  dry-run: {dry}")
    ok = True
    for rel, h in manifest.get("backed_up", {}).items():
        src, dst = backup_dir / rel, target / rel
        print(f"{'WOULD RESTORE' if dry else 'RESTORE'} {rel}")
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            good = sha(dst) == h
            ok = ok and good
            print(f"  hash {'OK' if good else 'MISMATCH'}")
    for rel in manifest.get("added", []):
        dst = target / rel
        print(f"{'WOULD REMOVE' if dry else 'REMOVE'} {rel} (added by install)")
        if not dry and dst.is_file():
            dst.unlink()
    print("rollback verified" if ok and not dry else ("dry-run: nothing changed" if dry else "rollback FAILED hash check"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
