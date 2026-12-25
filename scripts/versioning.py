"""Validate factory versions and build reproducible, tracked-file release archives."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z.-]+))?\Z")


def version(root=ROOT):
    value = (root / "VERSION").read_text(encoding="utf-8").strip()
    match = SEMVER.fullmatch(value)
    if not match or (match[4] and any(not part for part in match[4].split("."))):
        raise ValueError("VERSION must contain a semantic version")
    return value


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def release_tag(root, tag):
    value = version(root)
    if "-" in value or tag != "v" + value:
        raise ValueError("Release tag must match a stable VERSION")
    if git(root, "rev-parse", "--verify", "refs/tags/" + tag + "^{commit}").strip() != git(root, "rev-parse", "HEAD").strip():
        raise ValueError("Release tag must point to the checked out commit")
    if git(root, "status", "--porcelain", "--untracked-files=no").strip():
        raise ValueError("Release requires a clean tracked working tree")
    return value


def package(root, tag, output):
    value = release_tag(root, tag)
    name = "opencode-software-factory-" + value
    archive = git(root, "archive", "--format=zip", "--prefix=" + name + "/", "HEAD")
    digest = hashlib.sha256(archive).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    target = output / (name + ".zip")
    checksum = output / (name + ".zip.sha256")
    if target.exists() or checksum.exists():
        raise ValueError("Release output already exists")
    with target.open("xb") as stream:
        stream.write(archive)
    with checksum.open("x", encoding="ascii") as stream:
        stream.write(digest + "  " + target.name + "\n")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    release = sub.add_parser("release-check")
    release.add_argument("tag")
    build = sub.add_parser("package")
    build.add_argument("tag")
    build.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.cmd == "check":
            print(version())
        elif args.cmd == "release-check":
            print(release_tag(ROOT, args.tag))
        else:
            print(package(ROOT, args.tag, args.output))
        return 0
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("Version check failed:", error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
