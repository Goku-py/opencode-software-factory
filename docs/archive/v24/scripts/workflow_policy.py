"""Interview-selected workflow policies for local factory projects."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path.cwd().resolve()
ROUTES = {
    "architecture": ["architect"], "research": ["researcher", "dependency-reviewer"],
    "implementation": ["coder"], "backend": ["backend-engineer"], "api": ["api-engineer", "api-reviewer"],
    "database": ["data-engineer", "data-reviewer"], "ui": ["frontend-coder", "visual-reviewer", "accessibility-reviewer"],
    "security": ["security-reviewer"], "docs": ["editor"], "cross-module": ["integration-reviewer"],
}
APPROVALS = ("delete-files", "delete-git", "discard-work", "push", "pull-request", "release", "deploy",
             "permissions", "external-data", "paid-service", "production-migration")
STOP = ("repeated-failure", "security", "unclear-requirements", "high-severity-review", "no-progress")


def local(value):
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError("Expected a project-relative path")
    path = ROOT
    for part in rel.parts:
        path /= part
        if path.is_symlink() or (path.exists() and (getattr(path.lstat(), "st_file_attributes", 0) & 0x400
                                                   or (path.is_file() and path.stat().st_nlink != 1))):
            raise ValueError("Links and reparse points are not permitted")
    if ROOT not in path.resolve().parents:
        raise ValueError("Path escapes project")
    return path


def read(value, default=None):
    path = local(value)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write(value, data):
    path = local(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        local(value)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def identifier(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Invalid identifier")
    return value


def digest(data):
    return hashlib.sha256(data).hexdigest()


def route(tags, risk):
    if risk not in ("low", "medium", "high"):
        raise ValueError("Invalid risk")
    unknown = set(tags) - ROUTES.keys()
    if unknown:
        raise ValueError("Unknown task classification")
    writers = []
    reviewers = ["reviewer"]
    review_roles = {"api-reviewer", "data-reviewer", "visual-reviewer", "accessibility-reviewer",
                    "security-reviewer", "integration-reviewer", "dependency-reviewer"}
    for tag in tags:
        for role in ROUTES[tag]:
            group = reviewers if role in review_roles else writers
            if role not in group:
                group.append(role)
    if risk == "high" and "security-reviewer" not in reviewers:
        reviewers.append("security-reviewer")
    if not writers:
        writers.append("coder")
    return {"implementers_and_research": writers, "independent_reviewers": reviewers,
            "risk": risk, "review_required": True, "approval_required_for": list(APPROVALS)}


def repair(task, failure, evidence, progress, concern=None):
    """Record a proposed next attempt. Equal failures or missing progress pause it."""
    key = ".opencode/evidence/repairs-" + identifier(task) + ".json"
    history = read(key, [])
    if not failure or not evidence:
        raise ValueError("Failure fingerprint and evidence are required")
    if concern and concern not in STOP:
        raise ValueError("Unknown pause reason")
    reason = concern
    if history and history[-1]["failure"] == failure:
        reason = "repeated-failure"
    if not progress and not reason:
        reason = "no-progress"
    row = {"failure": failure, "evidence": evidence, "progress": bool(progress),
           "state": "paused" if reason else "continue", "reason": reason}
    history.append(row)
    write(key, history)
    return row


def writer_limit():
    record = read(".opencode/evidence/concurrency.json", {"writers": 2})
    return int(record["writers"])


def promote(writers, run_evidence, reviewer):
    if writers <= writer_limit() or not run_evidence or not reviewer:
        raise ValueError("A higher limit, measured run evidence and reviewer are required")
    runs = read(".opencode/evidence/worktree-runs.json", {})
    if len(runs) < 2 or not all(r.get("gates_passed") and r.get("dispatch_observed")
                                and isinstance(r.get("duration_seconds"), (int, float))
                                and r["duration_seconds"] > 0 for r in runs.values()):
        raise ValueError("Successful measured worktree gates and durations are required")
    catalog = json.loads((Path(__file__).resolve().parents[1] / "config/team.json").read_text(encoding="utf-8"))
    if reviewer not in {r["id"] for r in catalog if r["kind"] == "review"}:
        raise ValueError("A catalog reviewer is required")
    write(".opencode/evidence/concurrency.json", {"writers": writers, "evidence": run_evidence,
                                                 "reviewer": reviewer})
    return {"writers": writers}


def proposal_path(key):
    return ".opencode/tasks/skill-proposals/" + identifier(key) + ".json"


def skill_target(value):
    # Only illustrative examples can change automatically. Skill instructions,
    # agent definitions, configuration and permission rules require human review.
    normalized = value.replace("\\", "/")
    if not re.fullmatch(r"\.opencode/skills/[A-Za-z0-9_-]+/examples/[A-Za-z0-9_-]+\.md", normalized):
        raise ValueError("Automatic updates are restricted to skill example Markdown files")
    return local(normalized)


def propose(key, target, candidate, author):
    dest = skill_target(target)
    content = local(candidate).read_text(encoding="utf-8")
    if not author or not content.strip():
        raise ValueError("Author and candidate content required")
    record = {"target": target, "before": digest(dest.read_bytes()) if dest.exists() else None,
              "content": content, "candidate_hash": digest(content.encode()), "author": author}
    if local(proposal_path(key)).exists():
        raise ValueError("Proposal already exists")
    staged = local(proposal_path(key).replace(".json", ".md"))
    staged.parent.mkdir(parents=True, exist_ok=True)
    if staged.exists():
        raise ValueError("Staged candidate already exists")
    staged.write_text(content, encoding="utf-8")
    record["staged"] = staged.relative_to(ROOT).as_posix()
    write(proposal_path(key), record)
    return {"proposal": key, "hash": record["candidate_hash"]}


def test_proposal(key, command):
    path = proposal_path(key)
    item = read(path)
    if not item or not command:
        raise ValueError("Proposal and fixture command required")
    # The caller explicitly selects the local fixture command. No shell is used.
    staged = local(item["staged"])
    if digest(staged.read_bytes()) != item["candidate_hash"]:
        raise ValueError("Staged candidate changed")
    env = {**os.environ, "FACTORY_SKILL_CANDIDATE": str(staged)}
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, timeout=300)
    item["test"] = {"exit_code": result.returncode, "hash": item["candidate_hash"]}
    write(path, item)
    response = {"result": "PASS" if result.returncode == 0 else "FAIL"}
    if result.returncode == 0 and item.get("review"):
        response["activation"] = activate(key)
    return response


def review_proposal(key, reviewer, evidence):
    path = proposal_path(key)
    item = read(path)
    if not item or not reviewer or reviewer == item["author"] or not evidence:
        raise ValueError("A distinct reviewer and review evidence are required")
    item["review"] = {"reviewer": reviewer, "evidence": evidence, "hash": item["candidate_hash"]}
    write(path, item)
    response = {"review_recorded": True}
    if item.get("test", {}).get("exit_code") == 0:
        response["activation"] = activate(key)
    return response


def activate(key):
    item = read(proposal_path(key))
    if not item or digest(item["content"].encode()) != item["candidate_hash"]:
        raise ValueError("Candidate changed")
    if item.get("test", {}).get("exit_code") != 0 or item["test"].get("hash") != item["candidate_hash"]:
        raise ValueError("Passing fixture evidence required")
    review = item.get("review", {})
    if review.get("hash") != item["candidate_hash"] or review.get("reviewer") == item["author"] or not review.get("evidence"):
        raise ValueError("Independent review required")
    dest = skill_target(item["target"])
    previous = dest.read_bytes() if dest.exists() else None
    if (digest(previous) if previous is not None else None) != item["before"]:
        raise ValueError("Target changed since proposal")
    # Retain previous content for manual rollback and audit.
    audit = ".opencode/evidence/skill-" + identifier(key) + ".json"
    if local(audit).exists():
        raise ValueError("Proposal already activated")
    write(audit, {"target": item["target"], "before": previous.decode() if previous is not None else None,
                  "after_hash": item["candidate_hash"], "review": review})
    dest.parent.mkdir(parents=True, exist_ok=True)
    local(item["target"])
    fd, tmp = tempfile.mkstemp(dir=dest.parent)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(item["content"].encode())
            out.flush()
            os.fsync(out.fileno())
        if dest.exists():
            os.chmod(tmp, dest.stat().st_mode & 0o777)
        local(item["target"])
        if (digest(dest.read_bytes()) if dest.exists() else None) != item["before"]:
            raise ValueError("Target changed during activation")
        os.replace(tmp, dest)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return {"activated": item["target"], "audit": audit}


def context(query, files=()):
    """Return relevant verified, non-stale lessons once each."""
    words = set(re.findall(r"[a-z0-9_]+", query.lower()))
    seen, matches = set(), []
    folder = local(".opencode/knowledge")
    for path in sorted(folder.glob("*.json")) if folder.exists() else []:
        item = read(path.relative_to(ROOT).as_posix())
        if item.get("verification") != "source-hashed":
            continue
        try:
            if any(digest(local(f).read_bytes()) != h for f, h in item["files"].items()):
                continue
        except (OSError, ValueError):
            continue
        text = item.get("finding", "")
        signature = " ".join(text.casefold().split())
        if signature in seen:
            continue
        score = len(words & set(re.findall(r"[a-z0-9_]+", text.lower()))) + len(set(files) & item["files"].keys())
        if score:
            seen.add(signature)
            matches.append((score, {"finding": text, "evidence": item["evidence"], "files": list(item["files"])}))
    return [item for _, item in sorted(matches, key=lambda pair: -pair[0])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("route"); r.add_argument("--tags", nargs="+", required=True); r.add_argument("--risk", choices=("low", "medium", "high"), default="low")
    r = sub.add_parser("repair"); r.add_argument("task"); r.add_argument("--failure", required=True); r.add_argument("--evidence", required=True); r.add_argument("--progress", action="store_true"); r.add_argument("--pause", choices=STOP)
    r = sub.add_parser("context"); r.add_argument("query"); r.add_argument("--files", nargs="*", default=[])
    r = sub.add_parser("promote"); r.add_argument("writers", type=int); r.add_argument("--evidence", required=True); r.add_argument("--reviewer", required=True)
    r = sub.add_parser("propose"); r.add_argument("id"); r.add_argument("--target", required=True); r.add_argument("--candidate", required=True); r.add_argument("--author", required=True)
    r = sub.add_parser("test"); r.add_argument("id"); r.add_argument("command", nargs=argparse.REMAINDER)
    r = sub.add_parser("review"); r.add_argument("id"); r.add_argument("--reviewer", required=True); r.add_argument("--evidence", required=True)
    sub.add_parser("activate").add_argument("id")
    u = sub.add_parser("usage")
    u.add_argument("task")
    u.add_argument("--input-tokens", type=int, default=0)
    u.add_argument("--output-tokens", type=int, default=0)
    u.add_argument("--cost", help="Provider-reported cost with currency, or unknown")
    args = parser.parse_args()
    try:
        if args.cmd == "route": result = route(args.tags, args.risk)
        elif args.cmd == "repair": result = repair(args.task, args.failure, args.evidence, args.progress, args.pause)
        elif args.cmd == "context": result = context(args.query, args.files)
        elif args.cmd == "promote": result = promote(args.writers, args.evidence, args.reviewer)
        elif args.cmd == "propose": result = propose(args.id, args.target, args.candidate, args.author)
        elif args.cmd == "test": result = test_proposal(args.id, args.command[1:] if args.command[:1] == ["--"] else args.command)
        elif args.cmd == "review": result = review_proposal(args.id, args.reviewer, args.evidence)
        elif args.cmd == "usage":
            key = ".opencode/evidence/usage-" + identifier(args.task) + ".json"
            if args.input_tokens < 0 or args.output_tokens < 0:
                raise ValueError("Token counts must be nonnegative")
            rows = read(key, [])
            rows.append({"input_tokens": args.input_tokens, "output_tokens": args.output_tokens,
                         "reported_cost": args.cost or "unknown"})
            write(key, rows)
            result = {"calls": len(rows), "input_tokens": sum(r["input_tokens"] for r in rows),
                      "output_tokens": sum(r["output_tokens"] for r in rows)}
        else: result = activate(args.id)
        print(json.dumps(result, indent=2))
        return int(result.get("state") == "paused" or result.get("result") == "FAIL") if isinstance(result, dict) else 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.exit(1, "Workflow policy error: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
