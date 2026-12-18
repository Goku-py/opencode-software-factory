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

def containment_problem(target, path):
    """Return a problem string if `path` (under resolved `target`) traverses any symlink
    component or resolves outside target; else None. Mirrors rollback.py containment."""
    target = Path(target).resolve(); path = Path(path)
    try:
        rel = path.relative_to(target)
    except ValueError:
        return f"path escapes target: {path}"
    cur = target
    for part in rel.parts:
        cur = cur / part
        if cur.is_file():
            try:
                if cur.stat().st_nlink > 1:
                    return f"hardlinked destination refused (st_nlink>1): {cur}"
            except OSError:
                pass
        if cur.is_symlink():
            return f"symlink component in write path: {cur} -> {cur.resolve()}"
        if cur.exists() and cur.resolve() != cur.absolute():
            return f"junction/reparse component in write path: {cur} -> {cur.resolve()}"
        if not cur.exists():
            break
    resolved = path.resolve()
    if resolved != target and target not in resolved.parents:
        return f"resolved path escapes target: {path} -> {resolved}"
    return None

def opt(args, key):
    if key not in args: return None
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def file_destination(target, path):
    problem = containment_problem(target, path)
    if problem:
        return problem
    if path.exists() and not path.is_file():
        return f"non-file destination refused: {path}"
    return None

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

def version_preflight(target):
    """Supported range: OpenCode v2.x (tested v2.5.1, path-gate re-verified v2.6.3). Warn-only for sandbox copies;
    refuse only for global-config-looking targets on a detected major!=2."""
    import shutil as _sh, subprocess as _sp
    exe = _sh.which("opencode")
    if not exe:
        print("INFO opencode binary not found on PATH — file-copy install only; runtime compatibility NOT_TESTED here (supported: v2.x, tested v2.5.1/v2.6.3)")
        return 0
    try:
        r = _sp.run([exe, "--version"], capture_output=True, text=True, timeout=30)
        ver = (r.stdout + r.stderr).strip().splitlines()[0] if (r.stdout + r.stderr).strip() else "unknown"
    except Exception as e:
        print(f"WARN could not determine opencode version ({e}); proceeding as file-copy install")
        return 0
    print(f"INFO opencode version: {ver} (supported range: v2.x; tested: v2.5.1/v2.6.3)")
    is_global = Path(target).name == "opencode"
    import re as _re
    m = _re.search(r"(\d+)\.(\d+)\.(\d+)", ver)
    if is_global and m and int(m.group(1)) != 2:
        print(f"FAIL unsupported opencode major version for global install: {ver} (V19 agent syntax targets v2)")
        return 2
    return 0

def main():
    args = sys.argv[1:]
    t = opt(args, "--target")
    if t is None:
        print(__doc__); return 2
    target = Path(t).expanduser().resolve()
    if ROOT in target.parents or target == ROOT or target in ROOT.parents:
        print("FAIL refusing repo-internal or repo-ancestor target (self-copy / collateral)"); return 2
    dry = "--dry-run" in args
    if dry:
        print("INFO dry-run: version preflight deferred")
    elif version_preflight(target) != 0:
        return 2
    ops = plan(target)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = target / ".factory-backup" / ts
    n = 1
    while backup_dir.exists():
        backup_dir = target / ".factory-backup" / f"{ts}-{n}"; n += 1
    cfg_dst = target / "opencode.jsonc"
    cfg_exists = (target / "opencode.json").is_file() or cfg_dst.is_file()
    snippet = target / "factory-opencode.snippet.jsonc"
    # Containment: every write path (ops, snippet/cfg, backup dir) must stay inside target with no symlink components.
    for _, d in ops:
        prob = file_destination(target, d)
        if prob:
            print(f"FAIL refusing symlinked/escaping destination ({prob}): {d}"); return 2
    for special in ([snippet] if cfg_exists else [cfg_dst]) + [backup_dir]:
        prob = (containment_problem(target, special) if special == backup_dir
                else file_destination(target, special))
        if prob:
            print(f"FAIL refusing symlinked/escaping path ({prob}): {special}"); return 2
    print(f"target: {target}  dry-run: {dry}")
    for s, d in ops:
        print(f"{'WOULD COPY' if dry else 'COPY'} {s.relative_to(ROOT)} -> {d} {'(overwrite, backed up first)' if d.is_file() else '(new)'}")
    print(f"config: {'existing config present -> snippet (backed up if it exists), never overwrite opencode.json' if cfg_exists else 'no existing config -> copy opencode.jsonc'}")
    if dry:
        print("dry-run: no changes made"); return 0
    manifest = {"created": ts, "backed_up": {}, "added": [], "added_hashes": {}}
    backup_dir.mkdir(parents=True, exist_ok=False)
    mpath = backup_dir / "manifest.json"
    def write_manifest():
        tmp = mpath.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        tmp.replace(mpath)  # atomic rename: crash mid-write never corrupts manifest.json
    write_manifest()  # manifest exists before any copy (crash-window safe)
    print(f"backup manifest: {mpath}", flush=True)
    def install_one(src, dst):
        prob = file_destination(target, dst)
        if prob:
            print(f"FAIL refusing symlinked/escaping destination ({prob}): {dst}")
            raise SystemExit(2)
        rel_path = dst.relative_to(target)
        # Canonical POSIX manifest keys (as in backup-config.py/package_release.py);
        # str(Path) would embed win32 backslashes that POSIX rollback cannot use.
        rel = rel_path.as_posix()
        if dst.is_file():
            b = backup_dir / rel_path
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, b)
            manifest["backed_up"][rel] = sha(b)
        else:
            manifest["added"].append(rel)
        # Persist the expected payload before writing. If copying is interrupted,
        # rollback can distinguish a complete payload from partial/user-edited bytes.
        manifest["added_hashes"][rel] = sha(src)
        write_manifest()
        dst.parent.mkdir(parents=True, exist_ok=True)
        prob = file_destination(target, dst)
        if prob:
            print(f"FAIL refusing unsafe destination ({prob})")
            raise SystemExit(2)
        shutil.copy2(src, dst)
        if sha(dst) != manifest["added_hashes"][rel]:
            print("FAIL installed bytes do not match the recorded payload")
            raise SystemExit(2)
    for s, d in ops:
        install_one(s, d)
    if cfg_exists:
        install_one(SRC_CFG, snippet)
        print("existing config preserved; merge snippet written. Review before merging manually.")
    else:
        install_one(SRC_CFG, cfg_dst)
    print("install complete. Rollback: python scripts/rollback.py --target <config-dir>")
    return 0

if __name__ == "__main__":
    sys.exit(main())
