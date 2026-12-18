#!/usr/bin/env python3
"""Create a hash-only manifest of an OpenCode config dir (no file contents copied).
The destination is PRIVATE and outside the repo: file names and hashes can themselves
be sensitive. A separate operator-controlled byte copy is required for rollback;
this manifest cannot restore file contents.

Phase 12 hardening (security F4):
- credential keys with prefixes/suffixes (e.g. GITHUB_TOKEN, CONTEXT7_API_KEY) are redacted;
- every value inside an "env" object is redacted regardless of its key name;
- manifest "meta" records canonical-JSON SHA-256 digests of config blocks only
  (mcp, permission, $schema, plugins) for the doctor merge profile.

Usage: python scripts/backup-config.py --source <config-dir> --dest <output-dir>
       python scripts/backup-config.py --self-test
"""
import hashlib, json, re, sys
from pathlib import Path

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def canonical_sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()

SECRET_WORDS = r"(?:api[_-]?key|authorization|token|secret|password|cookie|credential|session[_-]?key|x-[a-z-]*key)"
KEYPAT = rf"[A-Za-z0-9_.-]*{SECRET_WORDS}[A-Za-z0-9_.-]*"
REDACTORS = [
    # JSON/JSONC quoted "key": "value" forms (prefix/suffix aware)
    re.compile(rf'(?i)("{KEYPAT}"\s*:\s*")[^"]*(")'),
    # prose / key=value forms
    re.compile(rf"(?i)({KEYPAT}\s*[:=]\s*)[^\s,;\"']+"),
]
ENV_BLOCK = re.compile(r'(?i)("env"\s*:\s*\{)([^{}]*)(\})')

def _redact_env_inner(m):
    inner = re.sub(r'("[^"]+"\s*:\s*)"[^"]*"', r'\1"REDACTED"', m.group(2))
    return m.group(1) + inner + m.group(3)

def redact(text):
    text = ENV_BLOCK.sub(_redact_env_inner, text)
    text = REDACTORS[0].sub(r"\1REDACTED\2", text)
    return REDACTORS[1].sub(r"\1REDACTED", text)

def self_test():
    sample = (
        '{\n'
        '  "env": {"GITHUB_TOKEN": "s3cr3t-value", "ARBITRARY_NAME": "another-secret"},\n'
        '  "authorization": "Bearer abcdef123456",\n'
        '  "GITHUB_TOKEN": "ghp_x",\n'
        '  "CONTEXT7_API_KEY": "{env:SOMETHING}",\n'
        '  "note": "keep-me"\n'
        '}\n'
    )
    out = redact(sample)
    leaks = [v for v in ["s3cr3t-value", "another-secret", "abcdef123456", "ghp_x"] if v in out]
    keep = "keep-me" in out
    sentinel = "REDACTED" in out and out.count("REDACTED") >= 4
    ok = not leaks and keep and sentinel
    print(("PASS  " if ok else "FAIL  ") + f"backup-config self-test  leaks={leaks} keep={keep} redactions={out.count('REDACTED')}")
    return 0 if ok else 1

def opt(args, key):
    if key not in args:
        print(__doc__); sys.exit(2)
    i = args.index(key)
    if i + 1 >= len(args):
        print(f"FAIL {key} requires a value"); sys.exit(2)
    return args[i + 1]

def main():
    args = sys.argv[1:]
    if "--self-test" in args:
        return self_test()
    src = Path(opt(args, "--source")).expanduser().resolve()
    dest = Path(opt(args, "--dest")).expanduser().resolve()
    if not src.is_dir():
        print(f"FAIL source not a directory: {src}"); return 1
    if dest == src or src in dest.parents:
        print("FAIL refusing --dest inside --source (would write manifest into live config)"); return 2
    root = Path(__file__).resolve().parent.parent
    if dest == root or root in dest.parents:
        print("FAIL refusing snapshot destination inside repository"); return 2
    dest.mkdir(parents=True, exist_ok=True)
    manifest = {"source": str(src), "files": {}}
    for p in sorted(src.rglob("*")):
        if p.is_file() and ".factory-backup" not in p.parts:
            manifest["files"][str(p.relative_to(src)).replace("\\", "/")] = sha(p)
            # No redacted file copies: arbitrary/nested secret formats cannot be proven
            # safe by regex alone. Hash-only is fail-closed for unknown credential keys.
    # Non-secret baseline metadata for scripts/doctor.py --profile merge (digests only, never values).
    oc = src / "opencode.json"
    if oc.is_file():
        try:
            cfg = json.loads(oc.read_text(encoding="utf-8", errors="replace"))
            if isinstance(cfg, dict):
                meta = {}
                if "mcp" in cfg: meta["mcp_sha256"] = canonical_sha(cfg["mcp"])
                if "permission" in cfg: meta["permission_sha256"] = canonical_sha(cfg["permission"])
                if "$schema" in cfg: meta["schema_sha256"] = canonical_sha(cfg["$schema"])
                if "plugins" in cfg: meta["plugins_sha256"] = canonical_sha(cfg["plugins"])
                if meta:
                    manifest["meta"] = meta
        except Exception:
            pass
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"snapshot: {len(manifest['files'])} files hashed -> {dest}")
    print("hash-only manifest written; no source file contents copied (private byte copy needed for rollback)")
    print(f"meta recorded: {sorted(manifest.get('meta', {}).keys())}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
