#!/usr/bin/env python3
"""Independently validate the packaged release artifact.

Expects the prebuilt artifact named by scripts/version_info.py under ``dist/``
(``dist/<artifact>.tar.gz``), extracts it, and runs the *shipped* validator
inside the extracted tree. This catches a payload that omits a file its own
validator requires - a class of defect the build exit code cannot see.

If the artifact has not been built yet the check reports ``PENDING_BUILD`` and
exits 0: it is neither a failure nor a silent skip.

Run: python tests/release_artifact_check.py
Exit 0 when the artifact validates or is not built; 1 when it is present but bad.
"""
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import version_info  # noqa: E402


def main():
    name = version_info.artifact()
    artifact = ROOT / "dist" / f"{name}.tar.gz"
    if not artifact.is_file():
        print(f"PENDING_BUILD  {artifact.relative_to(ROOT)} not built yet (artifact {name})")
        return 0
    with tempfile.TemporaryDirectory(prefix="release-artifact-") as tmp:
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
