"""Local V25 task workspaces and evidence gates. No Git or remote operations."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import uuid

from scope import overlay

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def atomic_json(path, value):
    path = Path(path)
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temp.open("x", encoding="utf8") as stream:
            json.dump(value, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


def plain_path(root, value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_./-]+", value):
        raise ValueError("Expected a plain relative file path")
    rel = PurePosixPath(value)
    if any(p in ("", ".", "..") for p in value.split("/")) or rel.is_absolute() or not rel.parts or any(
        p.lower() in (".git", ".ssh", "secrets", "node_modules", ".npmrc", ".pypirc",
                      "credentials.json", "id_rsa", "id_ed25519") or p.lower().startswith(".env")
        for p in rel.parts
    ) or rel.suffix.lower() in (".pem", ".key", ".p12", ".pfx"):
        raise ValueError("Unsafe file path")
    path = root.joinpath(*rel.parts)
    for part in (path, *path.parents):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Linked paths are unsupported")
        if part == root:
            break
    if root not in path.resolve().parents or path.is_dir():
        raise ValueError("Path must be a file within the workspace")
    return path


def check_inputs(task, state):
    owned = {p for group in state["assignments"].values() for p in group}
    for name, expected in state["inputs"].items():
        if name not in owned:
            path = plain_path(task / "work", name)
            if not path.is_file() or digest(path) != expected:
                raise ValueError("Read-only input changed")


@contextmanager
def locked(task):
    # OS locks are released when the process exits, including after a crash.
    with (task / ".lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def blueprint(name):
    plans = read_json(ROOT / "blueprints.json")["blueprints"]
    if name not in plans:
        raise ValueError("Unknown blueprint")
    return plans[name]


def initialize(store, task_id, source, spec, kind):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", task_id):
        raise ValueError("Invalid task ID")
    source = Path(source).resolve(strict=True)
    store = Path(store).resolve()
    dest = store / task_id
    if dest == source or source in dest.parents or dest in source.parents:
        raise ValueError("Task workspace and source must be disjoint")
    plan = blueprint(kind)
    if plan["area"] == "visual" and spec.get("host_approved_direction") is not True:
        raise ValueError("Web tasks require explicit host approval of design direction")
    if not isinstance(spec.get("task"), str) or not spec["task"].strip():
        raise ValueError("A task description is required")
    assignments = spec.get("assignments")
    if not isinstance(assignments, dict) or not assignments or not set(assignments) <= set(plan["writers"]):
        raise ValueError("Assignments must use blueprint writers")
    overlay(source, assignments)  # Reuse V25's exact-file ownership validation.
    files = spec.get("files", [])
    if not isinstance(files, list) or len(files) != len(set(files)):
        raise ValueError("Files must be a unique list")
    inputs = [(name, plain_path(source, name)) for name in files]
    if any(not path.is_file() or path.stat().st_nlink > 1 for _, path in inputs):
        raise ValueError("Inputs must be ordinary, unlinked files")
    for paths in assignments.values():
        for name in paths:
            plain_path(source, name)
    store.mkdir(parents=True, exist_ok=True)
    dest.mkdir()  # Never reuse or overwrite an existing task.
    work = dest / "work"
    work.mkdir()
    for name, path in inputs:
        target = plain_path(work, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    for paths in assignments.values():
        for name in paths:
            plain_path(work, name).parent.mkdir(parents=True, exist_ok=True)
    state = {"version": 1, "id": task_id, "blueprint": kind, "plan": plan,
             "task": spec["task"], "assignments": assignments, "phase": "planned",
             "runs": [], "inputs": {name: digest(path) for name, path in inputs}}
    atomic_json(dest / "state.json", state)
    return dest


def current_revision(work, state):
    from dispatch import fingerprint
    paths = [p for group in state["assignments"].values() for p in group]
    for name in paths:
        plain_path(work, name)
    return fingerprint(work, paths)


def run(task, resume=False, review_only=False, evidence=()):
    task = Path(task).resolve(strict=True)
    with locked(task):
        state = read_json(task / "state.json")
        check_inputs(task, state)
        allowed = (("planned", "blocked", "running", "awaiting-evidence") if review_only else
                   ("blocked", "running", "awaiting-evidence") if resume else ("planned",))
        if state["phase"] not in allowed:
            raise ValueError("Use --resume for interrupted or blocked tasks")
        plan = state["plan"]
        manifest = {"area": plan["area"], "assignments": state["assignments"],
                    "repair_limit": plan["repair_limit"], "task": state["task"],
                    "restricted_tools": True,
                    "run_tests": plan["area"] == "backend",
                    "resume": resume,
                    "acceptance": json.dumps({"approved_task": state["task"], "criteria": plan["criteria"]})}
        verification = []
        for name in evidence:
            path = plain_path(task / "work", name)
            if not path.is_file() or path.stat().st_size == 0:
                raise ValueError("Verification artifact missing or empty")
            verification.append({"path": name, "sha256": digest(path)})
        manifest["verification"] = verification
        if resume:
            manifest["task"] += " Resume from the existing isolated files. Inspect prior work and preserve it."
        # Visual capture is enabled only for a specified assigned HTML entry.
        if plan["area"] == "visual":
            html = [p for group in state["assignments"].values() for p in group if p.endswith(".html")]
            if len(html) != 1:
                raise ValueError("Web blueprint requires exactly one assigned HTML entry")
            manifest.update(capture=html[0], serve=True, motion_probe=False)
        run_id = uuid.uuid4().hex
        manifest_path = task / ("manifest-" + run_id + ".json")
        atomic_json(manifest_path, manifest)
        state["phase"] = "running"
        state["active_run"] = run_id
        atomic_json(task / "state.json", state)
        try:
            command = [sys.executable, "-B", str(ROOT / "dispatch.py"),
                       "--root", str(task / "work"), "--manifest", str(manifest_path)]
            if review_only:
                command.append("--review-only")
            result = subprocess.run(command,
                                    capture_output=True, text=True, encoding="utf8", timeout=1800)
            report = json.loads(result.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            state["phase"] = "blocked"
            state["runs"].append({"id": run_id, "status": "dispatch-failed"})
            atomic_json(task / "state.json", state)
            return False
        report_path = task / ("review-" + run_id + ".json")
        atomic_json(report_path, report)
        # Backend test artifacts are produced by the trusted host runner and
        # included in the QA prompt. Verify their hashes before retaining them.
        for event in report.get("events", []):
            if event.get("stage") == "tests" and event.get("exit_code") == 0:
                item = event.get("artifact", {})
                path = plain_path(task / "work", item.get("path"))
                if not path.is_file() or digest(path) != item.get("sha256"):
                    state["phase"] = "blocked"
                    state["runs"].append({"id": run_id, "status": "invalid-test-artifact"})
                    atomic_json(task / "state.json", state)
                    return False
                verification.append(item)
        state["runs"].append({"id": run_id, "report": report_path.name,
                              "sha256": digest(report_path), "exit_code": result.returncode,
                              "verification": verification})
        reviews = [e for e in report.get("events", []) if e.get("stage") == "review"]
        passed = (result.returncode == 0 and report.get("outcome", {}).get("action") == "complete"
                  and bool(reviews) and reviews[-1].get("reviewer") == plan["reviewer"]
                  and reviews[-1].get("approved") is True
                  and bool(reviews[-1].get("evidence")) and not reviews[-1].get("findings"))
        state["phase"] = "awaiting-evidence" if passed else "blocked"
        atomic_json(task / "state.json", state)
        return state["phase"] == "awaiting-evidence"


def gate(task, receipt):
    task = Path(task).resolve(strict=True)
    with locked(task):
        state = read_json(task / "state.json")
        check_inputs(task, state)
        if state["phase"] != "awaiting-evidence" or not state["runs"]:
            raise ValueError("A successful independent dispatch review is required")
        last = state["runs"][-1]
        report_path = plain_path(task, last["report"])
        if digest(report_path) != last["sha256"]:
            raise ValueError("Review report changed")
        report = read_json(report_path)
        reviews = [e for e in report.get("events", []) if e.get("stage") == "review"]
        revision = current_revision(task / "work", state)
        if (report.get("outcome", {}).get("action") != "complete" or not reviews
            or reviews[-1].get("revision") != revision or reviews[-1].get("reviewer") != state["plan"]["reviewer"]
            or not reviews[-1].get("evidence")
            or reviews[-1].get("findings") or reviews[-1].get("approved") is not True):
            raise ValueError("Review is stale, unapproved or lacks evidence")
        if state["plan"]["area"] == "backend":
            tests = [e for e in report.get("events", []) if e.get("stage") == "tests"]
            if (not tests or tests[-1].get("exit_code") != 0
                or tests[-1].get("revision") != revision):
                raise ValueError("Current passing backend test evidence required")
        receipt = read_json(receipt)
        if receipt.get("reviewer") != state["plan"]["reviewer"] or receipt.get("revision") != revision:
            raise ValueError("Receipt reviewer or revision mismatch")
        criteria = receipt.get("criteria", {})
        if set(criteria) != set(state["plan"]["criteria"]):
            raise ValueError("Receipt must cover every blueprint criterion")
        reviewed = {item["path"]: item["sha256"] for item in last.get("verification", [])}
        if not reviewed:
            raise ValueError("Run a read-only review with verification artifacts first")
        for name, expected in reviewed.items():
            path = plain_path(task / "work", name)
            if not path.is_file() or digest(path) != expected:
                raise ValueError("Reviewed verification artifact changed")
        for item in criteria.values():
            if not isinstance(item, dict) or item.get("status") != "pass" or not item.get("artifacts"):
                raise ValueError("Each criterion requires passing artifact evidence")
            for artifact in item["artifacts"]:
                path = plain_path(task / "work", artifact["path"])
                if (not path.is_file() or path.stat().st_size == 0 or digest(path) != artifact.get("sha256")
                    or reviewed.get(artifact["path"]) != artifact.get("sha256")):
                    raise ValueError("Artifact missing or changed")
        atomic_json(task / "accepted-receipt.json", receipt)
        state["phase"] = "complete"
        state["revision"] = revision
        state["receipt_sha256"] = digest(task / "accepted-receipt.json")
        atomic_json(task / "state.json", state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    for name in ("store", "id", "source", "spec", "blueprint"):
        init.add_argument("--" + name, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("task")
    execute.add_argument("--resume", action="store_true")
    review = sub.add_parser("review")
    review.add_argument("task")
    review.add_argument("--evidence", action="append", default=[])
    accept = sub.add_parser("gate")
    accept.add_argument("task")
    accept.add_argument("--receipt", required=True)
    status = sub.add_parser("status")
    status.add_argument("task")
    args = parser.parse_args()
    try:
        if args.command == "init":
            print(initialize(args.store, args.id, args.source, read_json(args.spec), args.blueprint))
        elif args.command == "run":
            return 0 if run(args.task, args.resume) else 1
        elif args.command == "review":
            return 0 if run(args.task, review_only=True, evidence=args.evidence) else 1
        elif args.command == "gate":
            gate(args.task, args.receipt)
            print("complete")
        else:
            state = read_json(Path(args.task) / "state.json")
            print(json.dumps({k: state.get(k) for k in ("id", "blueprint", "phase", "revision", "runs")}, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Workflow blocked:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
