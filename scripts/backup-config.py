#!/usr/bin/env python3
"""Create a secret-safe snapshot of an OpenCode config dir: hashes for every file +
redacted copies of top-level config files (credential header values replaced).
Secrets themselves are NEVER copied into the repo.

Usage: python scripts/backup-config.py --source <config-dir> --dest <output-dir>
"""
import hashlib, json, re, shutil, sys
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    args = sys.argv[1:]
    def opt(k, d=None):
        return args[args.index(k) + 1] if k in args else d
    src, dest = Path(opt("--source")).expanduser(), Path(opt("--dest"))
    if not src.is_dir():
        print(f"FAIL source not a directory: {src}"); return 1
    dest.mkdir(parents=True, exist_ok=True)
    manifest = {"source": str(src), "files": {}}
    secret_re = re.compile(r'(?i)("((?:api[_-]?key|authorization|token|secret|password|x-[a-z-]*key))"\s*:\s*")[^"]*(")')
    for p in sorted(src.rglob("*")):
        if p.is_file() and ".factory-backup" not in p.parts:
            rel = str(p.relative_to(src))
            manifest["files"][rel] = sha(p)
            if p.parent == src and p.suffix in {".json", ".jsonc", ".md"}:
                txt = secret_re.sub(r"\1REDACTED\3", p.read_text(encoding="utf-8", errors="replace"))
                (dest / p.name).write_text(txt, encoding="utf-8")
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"snapshot: {len(manifest['files'])} files hashed -> {dest}")
    print("redacted copies written for top-level .json/.jsonc/.md (secret values replaced)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
