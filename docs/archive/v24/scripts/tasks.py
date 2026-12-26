"""Local task ledger for V23 coordination. Run from the project root."""
import argparse
import contextlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tempfile
import time
import workflow_policy

LIMIT = 1
ROOT = Path.cwd().resolve()
CATALOG = Path(__file__).resolve().parents[1] / "config/team.json"
TASK_DIR = ROOT / ".opencode" / "tasks"


def reject_links(path):
    """Reject existing symlinks and Windows reparse points below the project root."""
    relative = path.relative_to(ROOT)
    current = ROOT
    for part in relative.parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        ):
            raise ValueError("Symlinks and reparse points are not allowed")


def ledger_path(value):
    # Check the supplied spelling before normalization so traversal cannot disappear.
    if ".." in value.parts or any(
        part.endswith((".", " ")) or any(ord(c) < 32 or c == ":" for c in part)
        for part in value.parts if part not in (".", value.anchor)
    ):
        raise ValueError("Ledger traversal or ambiguous path is not allowed")
    path = value if value.is_absolute() else ROOT / value
    try:
        path.relative_to(TASK_DIR)
    except ValueError:
        raise ValueError("Ledger must be inside the project .opencode/tasks directory") from None
    if path == TASK_DIR or path.suffix.lower() != ".json":
        raise ValueError("Ledger must be a JSON file inside .opencode/tasks")
    reject_links(path)
    reject_links(path.with_suffix(path.suffix + ".lock"))
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("Ledger must be a regular file without hard links")
    return path


def scope_path(value):
    value = value.replace("\\", "/")
    if any(part in ("", ".", "..") for part in value.split("/")):
        raise ValueError("Scope paths must use unambiguous project-relative components")
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or ":" in value or any(c in value for c in "*?[]\x00"):
        raise ValueError("Use project-relative file or directory paths without wildcards")
    if str(path) == ".":
        raise ValueError("The whole project cannot be assigned as a scope")
    if str(path).casefold() == ".opencode/tasks" or str(path).casefold().startswith(".opencode/tasks/"):
        raise ValueError("The orchestrator owns the task ledger and cache")
    if any(part.endswith((".", " ")) or any(ord(c) < 32 for c in part) for part in path.parts):
        raise ValueError("Ambiguous path names are not allowed")
    sensitive = {
        "secrets", "secret", "credentials", "credential", ".ssh", ".aws", ".git",
        ".gnupg", ".config", ".azure", ".npmrc", ".netrc", ".pypirc", "id_rsa", "id_ed25519",
        "id_ecdsa", "id_dsa", "kubeconfig",
    }
    if any(part.casefold() in sensitive or part.casefold().startswith(".env")
           or __import__("re").search(r"(?:^|[._-])(?:secret|secrets|credential|credentials|token|tokens|oauth)(?:$|[._-])", part.casefold())
           or part.casefold().endswith((".pem", ".key", ".p12", ".pfx")) for part in path.parts):
        raise ValueError("Sensitive paths cannot be assigned")
    reject_links(ROOT.joinpath(*path.parts))
    return str(path)


def overlaps(a, b):
    a, b = a.casefold(), b.casefold()
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


@contextlib.contextmanager
def locked(path):
    path = ledger_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path(path)
    lock = path.with_suffix(path.suffix + ".lock")
    deadline = time.monotonic() + 5
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise ValueError("Ledger is locked. Check for a running task command before removing a stale lock.")
            time.sleep(0.1)
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink(missing_ok=True)


def save(path, data):
    path = ledger_path(path)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as temp:
        json.dump(data, temp, indent=2)
        temp.write("\n")
        name = temp.name
    try:
        ledger_path(path)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def main():
    team = json.loads(CATALOG.read_text(encoding="utf-8"))
    reviewers = {entry["id"] for entry in team if entry["kind"] == "review"}
    writers = {entry["id"] for entry in team if entry["kind"] in {"code", "documents"}}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path(".opencode/tasks/ledger.json"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("status")
    readers = {entry["id"] for entry in team} - writers
    for command in ("add", "add-read"):
        add = commands.add_parser(command)
        add.add_argument("id")
        add.add_argument("--outcome", required=True)
        add.add_argument("--files", nargs="+", required=True)
        add.add_argument("--check", action="append", required=True)
        add.add_argument("--risk", action="append", default=[])
        add.add_argument("--tag", action="append", choices=sorted(workflow_policy.ROUTES), default=[])
        add.add_argument("--risk-level", choices=("low", "medium", "high"), default="medium")
        add.add_argument("--verify", action="append", default=[])
        add.add_argument("--depends", nargs="*", default=[])
        add.add_argument("--reviewers", nargs="+", default=["reviewer"])
        add.add_argument("--owner", choices=sorted(writers if command == "add" else readers),
                         required=command == "add-read", default="coder" if command == "add" else None)
    for command in ("start", "finish", "check", "review", "retry", "resume"):
        sub = commands.add_parser(command)
        sub.add_argument("id")
        if command == "retry":
            sub.add_argument("--failure", required=True)
            sub.add_argument("--evidence", required=True)
            sub.add_argument("--progress", action="store_true")
            sub.add_argument("--pause", choices=workflow_policy.STOP)
        if command == "resume":
            sub.add_argument("--evidence", required=True, help="User direction resolving the pause")
        if command == "start":
            sub.add_argument("--role-fit", help="Orchestrator's recorded role and scope validation")
            sub.add_argument("--worker-session", help="Actual worker session ID when available")
        if command in ("finish", "check", "review"):
            sub.add_argument("--evidence", required=True)
        if command in ("check", "review"):
            sub.add_argument("--result", choices=("accept", "reject"), required=True)
        if command == "check":
            sub.add_argument("--role", required=True, choices=sorted(reviewers))
            sub.add_argument("--requires-peer", action="store_true")
            sub.add_argument("--verifies", choices=sorted(reviewers))
    args = parser.parse_args()
    try:
        path = ledger_path(args.ledger)
        with locked(path):
            if args.command == "init":
                if path.exists():
                    raise ValueError("Ledger already exists")
                save(path, {"version": 1, "tasks": {}})
                return
            if not path.exists():
                raise ValueError("Initialize the ledger first")
            data = json.loads(path.read_text(encoding="utf-8"))
            tasks = data["tasks"]
            if args.command == "status":
                print(json.dumps(data, indent=2))
                return
            if args.command in ("add", "add-read"):
                if args.id in tasks:
                    raise ValueError("Task ID already exists")
                if any(d not in tasks for d in args.depends):
                    raise ValueError("Dependencies must already exist")
                if not set(args.reviewers) <= reviewers or len(set(args.reviewers)) != len(args.reviewers):
                    raise ValueError("Reviewers must be unique catalog roles")
                files = [scope_path(f) for f in args.files]
                if any(t["outcome"].strip().casefold() == args.outcome.strip().casefold() for t in tasks.values()):
                    raise ValueError("An identical outcome already exists")
                tasks[args.id] = {"outcome": args.outcome, "files": files, "checks": args.check,
                                 "risks": args.risk, "verification": args.verify,
                                 "tags": args.tag, "risk_level": args.risk_level,
                                 "read_only": args.command == "add-read",
                                 "depends": args.depends, "owner": args.owner, "reviewers": args.reviewers,
                                 "results": {}, "status": "queued"}
                selected = workflow_policy.route(args.tag, args.risk_level)["independent_reviewers"]
                tasks[args.id]["reviewers"] = sorted(set(args.reviewers) | set(selected))
            else:
                if args.id not in tasks:
                    raise ValueError("Unknown task")
                task = tasks[args.id]
                if args.command == "start":
                    if task["status"] != "queued":
                        raise ValueError("Task must be queued")
                    allowed = {"accepted", "review"} if task.get("read_only") else {"accepted"}
                    if any(tasks[d]["status"] not in allowed for d in task["depends"]):
                        raise ValueError("Dependencies must be accepted")
                    active = [t for t in tasks.values() if not t.get("read_only") and t["status"] in ("active", "review")]
                    if not task.get("read_only") and len(active) >= LIMIT:
                        raise ValueError("The implementation slot is occupied")
                    if not task.get("read_only") and any(overlaps(a, b) for t in active for a in t["files"] for b in task["files"]):
                        raise ValueError("Scope overlaps a task still holding a slot")
                    task["status"] = "active"
                    task["role_fit"] = args.role_fit
                    task["worker_session"] = args.worker_session
                    task["results"] = {}
                elif args.command == "finish":
                    if task["status"] != "active":
                        raise ValueError("Task must be active")
                    task.update(status="accepted" if task.get("read_only") else "review", evidence=args.evidence)
                elif args.command == "check":
                    if task["status"] != "review":
                        raise ValueError("Task must be awaiting review")
                    if args.role == task["owner"]:
                        raise ValueError("An implementation owner cannot review their own work")
                    results = task["results"]
                    if args.verifies and (args.verifies == args.role or args.verifies not in results):
                        raise ValueError("A peer must verify an existing check by another role")
                    if args.verifies and results[args.verifies].get("verifies") == args.role:
                        raise ValueError("Circular peer verification is not allowed")
                    previous = results.get(args.role, {})
                    # A changed finding needs a fresh peer check.
                    for role in list(results):
                        if results[role].get("verifies") == args.role:
                            del results[role]
                    results[args.role] = {
                        "result": args.result, "evidence": args.evidence,
                        "requires_peer": args.requires_peer or previous.get("requires_peer", False),
                        "verifies": args.verifies,
                    }
                elif args.command == "review":
                    if task["status"] != "review":
                        raise ValueError("Task must be awaiting review")
                    if args.result == "accept":
                        import factory
                        report = factory.safe_path(".opencode/evidence/gates.json")
                        if not report.exists() or json.loads(report.read_text(encoding="utf-8")).get("task") != args.id or not factory.acceptance(task["owner"], task):
                            raise ValueError("Current mandatory gates and independent review evidence must pass")
                        results = task["results"]
                        if not set(task["reviewers"]) <= results.keys() or any(
                            result["result"] != "accept" for result in results.values()
                        ):
                            raise ValueError("All required and recorded checks must accept first")
                        for role, result in results.items():
                            if result.get("requires_peer") and not any(
                                other.get("verifies") == role for other in results.values()
                            ):
                                raise ValueError(f"An independent peer must verify {role}")
                    task.update(status="accepted" if args.result == "accept" else "rejected",
                                review=args.evidence)
                elif args.command == "retry":
                    if task["status"] != "rejected":
                        raise ValueError("Task must be rejected")
                    decision = workflow_policy.repair(args.id, args.failure, args.evidence, args.progress, args.pause)
                    task["retry_count"] = task.get("retry_count", 0) + 1
                    task["status"] = "blocked" if decision["state"] == "paused" else "queued"
                    task["pause_reason"] = decision["reason"]
                    task.pop("evidence", None)
                    task.pop("review", None)
                elif args.command == "resume":
                    if task["status"] != "blocked":
                        raise ValueError("Task must be blocked")
                    task["status"] = "queued"
                    task["resume_evidence"] = args.evidence
            save(path, data)
            print("Updated", args.command)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Task ledger error: {exc}\n")


if __name__ == "__main__":
    main()
