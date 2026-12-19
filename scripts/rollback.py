#!/usr/bin/env python3
"""Roll back a V19 install from <target>/.factory-backup/<stamp>/manifest.json:
- verifies each backup file's hash BEFORE copying it onto the target (never destroys good data for a corrupt backup),
- refuses linked or escaping manifest paths and accepts only installer backup stamps,
- removes "added" files only if their current hash still matches what install recorded
  (files edited since install are kept and reported, never silently deleted),
- when the install recorded a transaction.json, restores the merged opencode.json too - only if
  it is unchanged since install (post hash). A config edited afterwards is kept and reported
  with its recovery copy path. --no-config skips this step.
Usage: python scripts/rollback.py --target <config-dir> [--backup <stamp>] [--dry-run] [--no-config]
Default: latest backup. Exit 0 = all restores/removals verified, with no unresolved kept files.
"""
import hashlib, json, re, shutil, stat, sys
from pathlib import Path, PureWindowsPath

from install import containment_problem

STAMP = re.compile(r"\d{8}T\d{6}Z(?:-[1-9]\d*)?")
DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\.|$)", re.I)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def opt(args, key):
    if key not in args: return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def safe_path(base, rel):
    # Validate the manifest key before joining. Legacy Windows separators are
    # accepted; absolute paths, drive-relative paths and alternate streams aren't.
    s = rel.replace("\\", "/")
    parts = s.split("/")
    if PureWindowsPath(s).drive or any(
        part in ("", ".", "..") or part.endswith((" ", "."))
        or re.search(r'[<>:"|?*\x00-\x1f]', part) or DEVICE.match(part)
        for part in parts
    ):
        return None
    path = base
    try:
        for part in parts:
            path = path / part
            try:
                if linked(path):
                    return None
            except FileNotFoundError:
                pass
        return path if not containment_problem(base, path) else None
    except (OSError, RuntimeError, ValueError):
        return None


def linked(path):
    attr = path.lstat()
    return stat.S_ISLNK(attr.st_mode) or bool(
        getattr(attr, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def restore_config(target, backup_dir, dry):
    """Restore the merged config recorded by bootstrap's transaction.json.

    Conflict rule: only the exact post-install bytes are reverted. Anything else is
    user work and is kept, with the pre-install copy path reported for manual recovery.
    """
    tx_path = safe_path(target, f".factory-backup/{backup_dir.name}/transaction.json")
    if tx_path is None:
        print("  REFUSE unsafe transaction path"); return False
    if not tx_path.is_file():
        print("  config: no transaction record (manual restore from pre-bootstrap backup if needed)")
        return True
    try:
        tx = json.loads(tx_path.read_text(encoding="utf-8-sig"))
        cfg_rel = tx["config"]
        post = str(tx["post_hash"]).lower()
        pre = str(tx["pre_hash"]).lower() if tx.get("pre_hash") else None
        pre_absent = bool(tx.get("pre_absent"))
    except (OSError, ValueError, KeyError, TypeError):
        print("  REFUSE malformed transaction record"); return False
    cfg = safe_path(target, cfg_rel)
    if cfg is None:
        print("  REFUSE unsafe config path in transaction"); return False
    current = sha(cfg) if cfg.is_file() else None
    if pre_absent:
        if current is None:
            print(f"  config already absent: {cfg_rel}"); return True
        if current != post:
            print(f"  KEEP (config changed since install, not deleting; recovery copy not needed): {cfg_rel}")
            return False
        print(f"{'WOULD REMOVE' if dry else 'REMOVE'} {cfg_rel} (created by install, unmodified)")
        if not dry:
            cfg.unlink()
        return True
    src = safe_path(backup_dir, tx.get("restore_file") or "")
    if src is None or not src.is_file():
        print("  REFUSE missing/unsafe config restore copy"); return False
    if sha(src) != pre:
        print("  REFUSE corrupt config restore copy (hash mismatch)"); return False
    if current == pre:
        print(f"  config already restored: {cfg_rel}"); return True
    if current != post:
        print(f"  KEEP (config changed since install; recovery copy: {src})")
        return False
    print(f"{'WOULD RESTORE' if dry else 'RESTORE'} {cfg_rel} (transaction hash verified)")
    if not dry:
        shutil.copy2(src, cfg)
        if sha(cfg) != pre:
            print("  FAIL restored config hash mismatch"); return False
    return True

def main():
    args = sys.argv[1:]
    known = {"--target", "--backup", "--dry-run", "--no-config"}
    unknown = [a for a in args if a.startswith("-") and a not in known]
    if unknown:
        print(f"FAIL unknown option(s): {' '.join(unknown)} (supported: --target, --backup, --dry-run, --no-config)")
        return 2
    t = opt(args, "--target")
    if t is None:
        print(__doc__); return 2
    target = Path(t).expanduser().absolute()
    if not target.is_dir() or any(linked(p) for p in (target, *target.parents)):
        print("FAIL missing or linked rollback target"); return 2
    # Canonicalize only after the link refusal: aliases (8.3 short names, subst drives) are
    # not links, but containment checks compare resolved paths, so a non-canonical base
    # would be misread as a reparse point. scripts/install.py canonicalizes the same way.
    target = target.resolve()
    dry = "--dry-run" in args
    root = target / ".factory-backup"
    bsel = opt(args, "--backup")
    if bsel:
        if not STAMP.fullmatch(bsel):
            print("FAIL expected an installer backup stamp"); return 2
        backup_dir = root / bsel
    else:
        stamps = sorted(
            (p for p in root.iterdir() if STAMP.fullmatch(p.name) and p.is_dir() and not linked(p)),
            key=lambda p: (p.stat().st_mtime, p.name),
        ) if root.is_dir() and not linked(root) else []
        if not stamps:
            print(f"FAIL no backups under {root}"); return 1
        backup_dir = stamps[-1]
    manifest_path = safe_path(target, f".factory-backup/{backup_dir.name}/manifest.json")
    if manifest_path is None:
        print("FAIL unsafe installer manifest path (containment/link validation refused)"); return 2
    if not manifest_path.is_file():
        print(f"FAIL installer manifest not found: .factory-backup/{backup_dir.name}/manifest.json"); return 2
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        backed_up = manifest.get("backed_up", {})
        added = manifest.get("added", [])
        added_hashes = manifest.get("added_hashes", {})
        if not (
            isinstance(backed_up, dict) and isinstance(added_hashes, dict)
            and isinstance(added, list) and all(isinstance(rel, str) for rel in added)
        ):
            raise ValueError("invalid manifest structure")
    except (AttributeError, OSError, ValueError):
        print("FAIL unreadable or malformed installer manifest"); return 2
    print(f"backup: {backup_dir}  dry-run: {dry}")
    ok = True
    for rel, h in backed_up.items():
        src, dst = safe_path(backup_dir, rel), safe_path(target, rel)
        if src is None or dst is None:
            print("  REFUSE unsafe restore path in manifest"); ok = False; continue
        if not src.is_file():
            print(f"  MISSING backup file: {rel}"); ok = False; continue
        if dst.exists() and not dst.is_file():
            print(f"  REFUSE non-file restore destination: {rel!r}"); ok = False; continue
        if sha(src) != h:
            print(f"  REFUSE corrupt backup (hash mismatch, target untouched): {rel}"); ok = False; continue
        current = sha(dst) if dst.is_file() else None
        if current == h:
            print(f"  already restored: {rel!r}"); continue
        installed = added_hashes.get(rel, added_hashes.get(rel.replace("\\", "/")))
        if current is None or installed is None or current != installed:
            print(f"  KEEP (restore destination is missing, changed or unverified): {rel!r}")
            ok = False
            continue
        print(f"{'WOULD RESTORE' if dry else 'RESTORE'} {rel!r} (backup hash verified)")
        if not dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            ok = ok and sha(dst) == h
    for rel in added:
        rel_fs = rel.replace("\\", "/")
        dst = safe_path(target, rel)
        if dst is None:
            print("  REFUSE unsafe removal path in manifest"); ok = False; continue
        if dst.exists() and not dst.is_file():
            print(f"  KEEP (added file was replaced by a non-file): {rel!r}"); ok = False; continue
        if not dst.is_file():
            print(f"  already gone: {rel}"); continue
        want = added_hashes.get(rel, added_hashes.get(rel_fs))
        if want is None:
            print(f"  KEEP (no recorded hash for added file; refusing blind delete): {rel}"); ok = False; continue
        if sha(dst) != want:
            print(f"  KEEP (modified since install, not deleting): {rel}"); ok = False; continue
        print(f"{'WOULD REMOVE' if dry else 'REMOVE'} {rel} (added by install, unmodified)")
        if not dry:
            dst.unlink()
    if "--no-config" not in args and not restore_config(target, backup_dir, dry):
        ok = False
    print("rollback had FAILURES (see above)" if not ok else
          ("dry-run: nothing changed" if dry else "rollback verified"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
