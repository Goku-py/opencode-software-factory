"""Search for skills and stage public GitHub skills for one V23 task."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}\Z")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
MARKER = ".v23-skill.json"
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 10 * 1024 * 1024
CLI = "skills@1.12.2"


def valid_name(value):
    if not NAME.fullmatch(value) or value in {".", ".."}:
        raise ValueError("Use a simple task or skill name")
    return value


def cache_path(task, skill):
    base = ROOT / ".opencode/tasks/skill-cache"
    path = base / valid_name(task) / valid_name(skill)
    if ROOT.resolve() not in base.resolve().parents or base.resolve() not in path.resolve().parents:
        raise ValueError("Skill cache path escapes the project")
    return path


def request(url, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "OpenCode-V23-skill-discovery"})
    with urllib.request.urlopen(req, timeout=30) as response:
        content = response.read(limit + 1)
    if len(content) > limit:
        raise ValueError("Download exceeds the size limit")
    return content


def api(path):
    return json.loads(request("https://api.github.com/" + path, 16 * 1024 * 1024))


def search(query):
    if not re.fullmatch(r"[A-Za-z0-9 _-]{2,120}", query):
        raise ValueError("Search must contain only letters, numbers, spaces, hyphens or underscores")
    executable = shutil.which("npx.cmd") or shutil.which("npx")
    if not executable:
        raise ValueError("Node.js and npx are required for skill search")
    result = subprocess.run([executable, "--yes", CLI, "find", *query.split()],
                            capture_output=True, text=True, encoding="utf-8", errors="replace",
                            timeout=90, check=False)
    if result.returncode:
        raise ValueError("Skills CLI search failed")
    output = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", result.stdout)
    matches = []
    for line in output.splitlines():
        if re.match(r"^\s*[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[A-Za-z0-9_.-]+", line):
            matches.append(line.strip())
    return matches[:10]


def stage(task, repo, skill, ref="HEAD", source_path=None):
    valid_name(skill)
    if not REPO.fullmatch(repo) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", ref):
        raise ValueError("Use a public GitHub owner/repo and a simple branch, tag or commit")
    dest = cache_path(task, skill)
    if dest.exists():
        raise ValueError("Skill already staged for this task")
    commit = api(f"repos/{repo}/commits/{ref}")["sha"]
    tree = api(f"repos/{repo}/git/trees/{commit}?recursive=1")
    if tree.get("truncated"):
        raise ValueError("Repository tree is too large to inspect")
    files = tree["tree"]
    candidates = [x["path"] for x in files if x["type"] == "blob" and
                  (x["path"] == f"{skill}/SKILL.md" or x["path"].endswith(f"/{skill}/SKILL.md"))]
    if source_path is not None:
        candidates = [p for p in candidates if p == source_path]
    if len(candidates) != 1:
        raise ValueError("Skill path is missing or ambiguous. Supply --path with its repository-relative SKILL.md path")
    entry = candidates[0]
    prefix = entry[:-len("SKILL.md")]
    members = [x for x in files if x["path"].startswith(prefix) and x["type"] != "tree"]
    if len(members) > 128:
        raise ValueError("Skill contains too many files")
    payloads = {}
    total = 0
    for item in members:
        relative = item["path"][len(prefix):]
        p = PurePosixPath(relative)
        if (item["type"] != "blob" or item.get("mode") not in {"100644", "100755"}
                or not relative or p.is_absolute() or ".." in p.parts
                or any(c in relative for c in "\\:") or relative == MARKER):
            raise ValueError("Skill contains an unsupported or unsafe file")
        if item.get("size", MAX_FILE + 1) > MAX_FILE:
            raise ValueError("Skill file exceeds the size limit")
        url = f"https://raw.githubusercontent.com/{repo}/{commit}/" + urllib.parse.quote(item["path"], safe="/")
        content = request(url, MAX_FILE)
        blob = hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()
        if blob != item["sha"]:
            raise ValueError("Downloaded file does not match the Git tree")
        total += len(content)
        if total > MAX_TOTAL:
            raise ValueError("Skill exceeds the total size limit")
        payloads[relative] = content
    if "SKILL.md" not in payloads:
        raise ValueError("Skill is missing SKILL.md")
    license_files = [x for x in files if x["type"] == "blob" and "/" not in x["path"]
                     and x["path"].lower() in {"license", "license.md", "license.txt", "copying"}]
    if license_files:
        item = license_files[0]
        if item.get("mode") not in {"100644", "100755"}:
            raise ValueError("Repository license is not a regular file")
        url = f"https://raw.githubusercontent.com/{repo}/{commit}/" + urllib.parse.quote(item["path"])
        content = request(url, MAX_FILE)
        if hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest() != item["sha"]:
            raise ValueError("License does not match the Git tree")
        if "V23-UPSTREAM-LICENSE.txt" in payloads:
            raise ValueError("Skill contains a reserved license filename")
        payloads["V23-UPSTREAM-LICENSE.txt"] = content
    manifest = {"task": task, "skill": skill, "repo": repo, "commit": commit,
                "source": f"https://github.com/{repo}/blob/{commit}/{entry}",
                "repository_license": license_files[0]["path"] if license_files else "Not found",
                "files": {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()}}
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temporary:
        folder = Path(temporary) / "skill"
        folder.mkdir()
        for name, data in payloads.items():
            target = folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        (folder / MARKER).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        os.replace(folder, dest)
    return {**manifest, "path": str(dest), "license": "Inspect the source license before use"}


def clean(task, skill):
    dest = cache_path(task, skill)
    marker = dest / MARKER
    if not marker.is_file() or marker.is_symlink():
        raise ValueError("No V23 staging manifest found")
    manifest = json.loads(marker.read_text(encoding="utf-8"))
    if manifest.get("task") != task or manifest.get("skill") != skill:
        raise ValueError("Staging manifest does not match the task")
    expected = manifest["files"]
    actual = {}
    for path in dest.rglob("*"):
        if path.is_symlink():
            raise ValueError("Staged files changed. Inspect before cleaning")
        if path.is_file() and path != marker:
            actual[path.relative_to(dest).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError("Staged files changed. Inspect before cleaning")
    for name in expected:
        (dest / name).unlink()
    marker.unlink()
    for directory in sorted((p for p in dest.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        directory.rmdir()
    dest.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search")
    find.add_argument("query", nargs="+")
    download = commands.add_parser("stage")
    download.add_argument("task")
    download.add_argument("repo")
    download.add_argument("skill")
    download.add_argument("--ref", default="HEAD")
    download.add_argument("--path")
    remove = commands.add_parser("clean")
    remove.add_argument("task")
    remove.add_argument("skill")
    args = parser.parse_args()
    try:
        if args.command == "search":
            print(json.dumps(search(" ".join(args.query)), indent=2))
        elif args.command == "stage":
            print(json.dumps(stage(args.task, args.repo, args.skill, args.ref, args.path), indent=2))
        else:
            clean(args.task, args.skill)
            print("Task skill removed.")
    except (ValueError, KeyError, OSError, urllib.error.URLError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Skill workflow failed: {exc}\n")


if __name__ == "__main__":
    main()
