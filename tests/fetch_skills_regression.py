#!/usr/bin/env python3
"""Offline regression tests for scripts/fetch-skills.py using a local git repository.

Covers: pinned checkout, hash verification, copy, idempotence, tamper conflict,
non-file destination refusal. No network access is used.
Run: python tests/fetch_skills_regression.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "fetch-skills.py"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())


def norm(p):
    data = p.read_bytes().decode("utf-8").replace("\r\n", "\n").encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def main():
    base = Path(tempfile.mkdtemp(prefix="fetch-skills-"))
    try:
        up = base / "upstream"
        up.mkdir()
        git("init", "-q", cwd=up)
        git("config", "user.email", "t@example.invalid", cwd=up)
        git("config", "user.name", "t", cwd=up)
        (up / "LICENSE").write_text("MIT License\n\nCopyright (c) test\n", encoding="utf-8")
        sk = up / "skills" / "demo"
        sk.mkdir(parents=True)
        (sk / "SKILL.md").write_text("---\nname: demo\n---\n# Demo\n", encoding="utf-8")
        git("add", ".", cwd=up)
        git("commit", "-q", "-m", "init", cwd=up)
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=up, capture_output=True, text=True, check=True).stdout.strip()

        manifest = base / "manifest.json"
        manifest.write_text(json.dumps({
            "schema": 1,
            "source": up.as_uri(),
            "commit": commit,
            "license": {"source_path": "LICENSE", "sha256": norm(up / "LICENSE"), "install_to_each_skill": True},
            "skills": [{"id": "demo", "files": {"SKILL.md": norm(sk / "SKILL.md")}}],
        }), encoding="utf-8")
        target = base / "target"

        def run(*extra):
            return subprocess.run([sys.executable, str(SCRIPT), "--target", str(target),
                                   "--manifest", str(manifest), *extra],
                                  capture_output=True, text=True)

        r = run("--dry-run")
        check("dry-run writes nothing", r.returncode == 0 and not target.exists(), f"rc={r.returncode}")
        r = run()
        check("pinned fetch copies skill + license",
              r.returncode == 0 and (target / "demo" / "SKILL.md").is_file()
              and (target / "demo" / "LICENSE").is_file(), f"rc={r.returncode}")
        r = run()
        check("second run is idempotent", r.returncode == 0 and "identical=2" in r.stdout,
              r.stdout.strip().splitlines()[-1])
        (target / "demo" / "SKILL.md").write_text("tampered", encoding="utf-8")
        r = run()
        kept = (target / "demo" / "SKILL.md").read_text(encoding="utf-8") == "tampered"
        check("different local content is kept without --force", r.returncode == 1 and kept,
              f"rc={r.returncode} kept={kept}")
        r = run("--force")
        check("--force replaces with the pinned content",
              r.returncode == 0 and norm(target / "demo" / "SKILL.md") == norm(sk / "SKILL.md"))
        (target / "demo" / "SKILL.md").unlink()
        (target / "demo" / "SKILL.md").mkdir()
        r = run("--force")
        check("non-file destination is refused", r.returncode == 2 and "non-file destination" in r.stdout,
              f"rc={r.returncode}")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print(f"summary: {sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
