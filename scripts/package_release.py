#!/usr/bin/env python3
"""Build the deterministic V19 release tarball from the distributable payload only.

Payload (machine-specific / fixture / evidence / backup material EXCLUDED):
  .opencode/  scripts/  docs/  tests/*.py  workflows/  .github/
  AGENTS.md README.md VERSION CHANGELOG.md PHASE_*_REPORT.md (see INCLUDE_FILES;
  minimal fixture + evidence files included so shipped gates self-verify)
Excluded by construction: fixtures/, evidence/, backups/, dist/, dept. working trees
(analytics/ data/ ml/ perf/ design/ research/ ai/ security/ infra/), .git/, __pycache__.
Deterministic: sorted entries, mtime=0, uid/gid=0, gzip mtime=0 → rebuilds are bit-identical.
Usage: python scripts/package_release.py [--out-dir dist]
Prints: artifact path, sha256, file count.
"""
import gzip, hashlib, io, sys, tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INCLUDE_DIRS = [".opencode", "scripts", "docs", "workflows", ".github"]
INCLUDE_FILES = ["AGENTS.md", "README.md", "VERSION", "CHANGELOG.md",
                 "PHASE_0_2_REPORT.md",
                 "PHASE_3_REPORT.md", "PHASE_4_REPORT.md", "PHASE_5_REPORT.md",
                 "PHASE_6_REPORT.md", "PHASE_7_REPORT.md", "PHASE_8_REPORT.md", "PHASE_9_REPORT.md",
                 "PHASE_10_REPORT.md", "GITHUB_PUBLICATION_REPORT.md",
                 "PHASE_12_REPORT.md", "PHASE_12C_REPORT.md", "POST_RELEASE_VALIDATION_REPORT.md",
                 # Minimal fixture/evidence files so the shipped gates (validate/integration/contrast) run from an extracted tarball (review M2 self-verification).
                 "fixtures/fullstack-todo/CONTRACT.md", "fixtures/fullstack-todo/backend/server.mjs",
                 "fixtures/fullstack-todo/frontend/index.html",
                 "fixtures/design-studio/marketing/index.html", "fixtures/design-studio/marketing/styles.css", "fixtures/design-studio/marketing/app.js",
                 "fixtures/design-studio/dashboard/index.html", "fixtures/design-studio/dashboard/styles.css", "fixtures/design-studio/dashboard/app.js",
                 "fixtures/post-release-app/backend/server.mjs", "fixtures/post-release-app/frontend/index.html",
                 "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md"]
# H2 hardening: extension allowlist + secret-name denylist + symlink refusal (fail build, never silently package).
ALLOWED_SUFFIXES = {".md", ".py", ".js", ".mjs", ".jsonc", ".yml", ".yaml", ".sh", ".ps1", ".html", ".css", ".txt"}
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
        files += [p for p in tests.glob("*.py")]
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
    files = payload_files()
    problems = find_violations(files)
    if problems:
        for prob in problems:
            print(f"FAIL refusing to package: {prob}")
        sys.exit(2)
    out_dir.mkdir(parents=True, exist_ok=True)
    artifact = out_dir / f"opencode-software-factory-{version}.tar.gz"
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
