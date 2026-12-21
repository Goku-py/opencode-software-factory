#!/usr/bin/env python3
"""Build the deterministic V21 release tarball from the distributable payload only.

Payload (machine-specific / most evidence / backup / historical material EXCLUDED):
  .opencode/  config/  scripts/  docs/  tests/*.py  tests/*.mjs  .github/
  root documents and entrypoints: AGENTS.md README.md VERSION CHANGELOG.md dependencies.json
  env.example *.cmd (see INCLUDE_FILES; the two living evidence records are included because
  scripts/validate.py requires them)
Excluded by construction: backups/, dist/, .git/, __pycache__, and non-payload material
(evidence logs, screenshots, historical reports).
Deterministic: sorted entries, mtime=0, uid/gid=0, gzip mtime=0 → rebuilds are bit-identical.
Usage: python scripts/package_release.py [--out-dir dist]
Prints: artifact path, sha256, file count.
"""
import gzip, hashlib, io, sys, tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INCLUDE_DIRS = [".opencode", "config", "scripts", "docs", ".github", "benchmarks"]
INCLUDE_FILES = ["AGENTS.md", "README.md", "VERSION", "CHANGELOG.md", "dependencies.json", "env.example",
                 "install.cmd", "update.cmd", "backup.cmd", "restore.cmd", "sync.cmd", "doctor.cmd", "init-project.cmd",
                 # Living evidence records required by scripts/validate.py in a shipped payload.
                 "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md"]
# H2 hardening: extension allowlist + secret-name denylist + symlink refusal (fail build, never silently package).
ALLOWED_SUFFIXES = {".md", ".py", ".js", ".mjs", ".json", ".jsonc", ".yml", ".yaml", ".sh", ".ps1", ".cmd", ".html", ".css", ".txt", ".example"}
EXTENSIONLESS_OK = {"VERSION"}
DENY_NAMES = ("node_modules",)
DENY_GLOBS = (".env", ".env.*", "*.pem", "*.key", "*.jsonl", "*.bak", "*credentials*", "*token*")

def payload_files():
    files = []
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if base.is_dir():
            files += [p for p in base.rglob("*") if p.is_file()]
    files += [ROOT / f for f in INCLUDE_FILES if (ROOT / f).is_file()]
    tests = ROOT / "tests"
    if tests.is_dir():
        files += [p for p in tests.glob("*.py")] + [p for p in tests.glob("*.mjs")]
    out = []
    import fnmatch
    for p in files:
        if "__pycache__" in p.parts or p.suffix == ".pyc":
            continue
        if p.suffix not in ALLOWED_SUFFIXES and p.name not in EXTENSIONLESS_OK:
            continue
        if any(part in DENY_NAMES for part in p.parts):
            continue
        if any(fnmatch.fnmatch(p.name.lower(), g.lower()) for g in DENY_GLOBS):
            continue
        out.append(p)
    return sorted(set(out), key=lambda p: str(p.relative_to(ROOT)).replace("\\", "/"))

SECRET_SCAN = None
def _secret_re():
    global SECRET_SCAN
    if SECRET_SCAN is None:
        import re as _re
        SECRET_SCAN = _re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,}|(?:api[_-]?key|secret|password|token|cookie|credential)\s*[:=]\s*[^\s\"',}]{8,})", _re.I)
    return SECRET_SCAN
SCAN_EXEMPT = {"scripts/package_release.py", "scripts/validate.py", "scripts/doctor.py"}

def find_violations(files):
    """Refuse symlinked/junction/hardlinked payload paths, resolved escapes, and
    secret-pattern content in payload files (M3 content scan; gate scripts exempt as pattern holders)."""
    problems = []
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if base.exists() and (base.is_symlink() or base.resolve() != base.absolute()):
            problems.append(f"include dir is symlink/junction: {base}")
    def check_path(p):
        cur = ROOT
        for part in p.relative_to(ROOT).parts:
            cur = cur / part
            if cur.is_symlink():
                return f"symlink component: {cur} -> {cur.resolve()}"
            if cur.exists() and cur.resolve() != cur.absolute():
                return f"junction/reparse component: {cur} -> {cur.resolve()}"
        if p.is_file() and ROOT not in p.resolve().parents and p.resolve() != ROOT:
            return f"resolved escape: {p} -> {p.resolve()}"
        return None
    for p in files:
        prob = check_path(p)
        if prob:
            problems.append(prob)
            continue
        try:
            if p.is_file() and p.stat().st_nlink > 1:
                problems.append(f"hardlinked payload file refused (st_nlink>1): {p}")
                continue
        except OSError:
            pass
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        if rel not in SCAN_EXEMPT and p.suffix in ALLOWED_SUFFIXES:
            try:
                if _secret_re().search(p.read_text(encoding="utf-8", errors="replace")):
                    problems.append(f"secret-shaped content in payload file: {rel}")
            except OSError:
                pass
    # also scan included directory trees themselves (empty junction dirs carry no files to check)
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        for entry in base.rglob("*"):
            prob = check_path(entry)
            if prob:
                problems.append(prob)
                break
    return problems

def build(out_dir):
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    import json
    configuration = json.loads((ROOT / "config" / "versions.json").read_text(encoding="utf-8"))["configuration"]
    files = payload_files()
    present = {str(p.relative_to(ROOT)).replace("\\", "/") for p in files}
    missing = [f for f in INCLUDE_FILES if f not in present]
    if missing:
        # A suffix/deny filter must never silently drop a required payload file.
        for f in missing:
            print(f"FAIL required payload file excluded by filters: {f}")
        sys.exit(2)
    problems = find_violations(files)
    if problems:
        for prob in problems:
            print(f"FAIL refusing to package: {prob}")
        sys.exit(2)
    out_dir.mkdir(parents=True, exist_ok=True)
    artifact = out_dir / f"opencode-software-factory-{configuration}-{version}.tar.gz"
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tf:
            for p in files:
                data = p.read_bytes()
                ti = tarfile.TarInfo(name=str(p.relative_to(ROOT)).replace("\\", "/"))
                ti.size = len(data); ti.mtime = 0; ti.uid = 0; ti.gid = 0; ti.uname = ""; ti.gname = ""
                ti.mode = 0o755 if p.suffix == ".sh" else 0o644
                tf.addfile(ti, io.BytesIO(data))
    blob = buf.getvalue()
    artifact.write_bytes(blob)
    digest = hashlib.sha256(blob).hexdigest()
    print(f"artifact: {artifact}")
    print(f"sha256: {digest}")
    print(f"files: {len(files)} bytes: {len(blob)} version: {version}")
    return artifact, digest, files

def main():
    args = sys.argv[1:]
    out_dir = Path(args[args.index("--out-dir") + 1]) if "--out-dir" in args else ROOT / "dist"
    build(out_dir)
    return 0

if __name__ == "__main__":
    sys.exit(main())
