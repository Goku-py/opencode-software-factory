#!/usr/bin/env python3
"""Create a secret-safe snapshot of an OpenCode config dir: hashes for every file +
redacted copies of top-level config files (credential values replaced).
Secrets are NEVER copied into the repo. Refuses a --dest inside (or equal to) --source,
which would overwrite the live files being snapshotted with their redacted copies.

Usage: python scripts/backup-config.py --source <config-dir> --dest <output-dir>
"""
import hashlib, json, re, sys
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

KEYS = r"(?:api[_-]?key|authorization|token|secret|password|cookie|credential|session[_-]?key|x-[a-z-]*key)"
REDACTORS = [
    # JSON/JSONC + prose "key": "value" / key: value / key=value forms
    re.compile(rf'(?i)("{KEYS}"\s*:\s*")[^"]*(")'),
    re.compile(rf"(?i)\b({KEYS}\b\s*[:=]\s*)[^\s,;\"']+"),
]

def redact(text):
    text = REDACTORS[0].sub(r"\1REDACTED\2", text)
    return REDACTORS[1].sub(r"\1REDACTED", text)

def opt(args, key):
    if key not in args:
        print(__doc__); sys.exit(2)
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def main():
    args = sys.argv[1:]
    src = Path(opt(args, "--source")).expanduser().resolve()
    dest = Path(opt(args, "--dest")).expanduser().resolve()
    if not src.is_dir():
        print(f"FAIL source not a directory: {src}"); return 1
    if dest == src or src in dest.parents:
        print("FAIL refusing --dest inside --source (would overwrite live config with redacted copies)"); return 2
    dest.mkdir(parents=True, exist_ok=True)
    manifest = {"source": str(src), "files": {}}
    for p in sorted(src.rglob("*")):
        if p.is_file() and ".factory-backup" not in p.parts:
            manifest["files"][str(p.relative_to(src))] = sha(p)
            if p.parent == src and p.suffix in {".json", ".jsonc", ".md"}:
                txt = redact(p.read_text(encoding="utf-8", errors="replace"))
                (dest / p.name).write_text(txt, encoding="utf-8")
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"snapshot: {len(manifest['files'])} files hashed -> {dest}")
    print("redacted copies written for top-level .json/.jsonc/.md (credential values replaced)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
