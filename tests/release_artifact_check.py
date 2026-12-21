#!/usr/bin/env python3
"""Independently validate the packaged release artifact.

Builds the deterministic tarball into a disposable directory, extracts it, and runs
the *shipped* validator inside the extracted tree. This catches a payload that omits
a file its own validator requires - a class of defect the build exit code cannot see.

Run: python tests/release_artifact_check.py
Exit 0 only when the artifact builds, extracts and validates cleanly.
"""
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    with tempfile.TemporaryDirectory(prefix="release-artifact-") as tmp:
        out = Path(tmp) / "dist"
        build = subprocess.run([sys.executable, str(ROOT / "scripts" / "package_release.py"),
                                "--out-dir", str(out)],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=600)
        artifacts = sorted(out.glob("*.tar.gz")) if out.is_dir() else []
        if build.returncode != 0 or len(artifacts) != 1:
            print(f"FAIL artifact build rc={build.returncode} artifacts={[a.name for a in artifacts]}")
            print((build.stdout + build.stderr)[-500:])
            return 1
        artifact = artifacts[0]
        extract = Path(tmp) / "tree"
        extract.mkdir()
        with tarfile.open(artifact, "r:gz") as tf:
            if hasattr(tarfile, "data_filter"):
                tf.extractall(extract, filter="data")
            else:  # Python 3.10/3.11
                tf.extractall(extract)
        check = subprocess.run([sys.executable, "scripts/validate.py"], cwd=extract,
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=600)
        tail = "\n".join((check.stdout + check.stderr).splitlines()[-5:])
        ok = check.returncode == 0
        print(f"{'PASS' if ok else 'FAIL'}  extracted artifact validates "
              f"({artifact.name}, rc={check.returncode})")
        if not ok:
            print(tail)
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
