"""Project-local V24 quality evidence, knowledge and worktree planning."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path.cwd().resolve()
STATE = ROOT / ".opencode"
CONFIG = STATE / "factory.json"


def safe_path(value):
    p = Path(value)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError("Expected a project-relative path")
    current = ROOT
    for part in p.parts:
        current /= part
        if current.is_symlink() or (current.exists() and getattr(current.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Links are not allowed")
    if ROOT not in current.resolve().parents:
        raise ValueError("Path escapes project")
    return current


def run_git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def fingerprint():
    h = hashlib.sha256()
    exclude = ["--", ".", ":(exclude).opencode/evidence/**", ":(exclude).opencode/tasks/**",
               ":(exclude).opencode/knowledge/**", ":(exclude).opencode/worktrees/**",
               ":(exclude).opencode/runs/**", ":(exclude).opencode/usage/**"]
    for args in (("rev-parse", "HEAD"), ("diff", "--binary", *exclude), ("diff", "--cached", "--binary", *exclude)):
        h.update(run_git(*args))
    for name in run_git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if not name or os.fsdecode(name).replace("\\", "/").startswith((".opencode/evidence/", ".opencode/tasks/", ".opencode/knowledge/", ".opencode/worktrees/", ".opencode/runs/", ".opencode/usage/")):
            continue
        h.update(name)
        try:
            path = safe_path(os.fsdecode(name))
            if path.is_file():
                h.update(hashlib.sha256(path.read_bytes()).digest())
        except (ValueError, OSError):
            h.update(b"unreadable")
    return h.hexdigest()


def save(relative, data):
    import tempfile
    path = safe_path(relative)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}


def detect():
    import shutil
    names = ("package.json", "pyproject.toml", "pytest.ini", "Cargo.toml", "go.mod",
             "tsconfig.json", "playwright.config.ts", "playwright.config.js")
    files = [name for name in names if (ROOT / name).is_file()]
    scripts = {}
    if "package.json" in files:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        scripts = {name: ["npm", "run", name] for name in package.get("scripts", {})
                   if name in ("lint", "format:check", "typecheck", "test", "build", "check")}
    tools = {name: bool(shutil.which(name)) for name in
             ("ruff", "pyright", "mypy", "pytest", "oxlint", "depcruise", "knip", "ast-grep",
              "gitleaks", "cargo", "go", "react-doctor")}
    return {"files": files, "suggested_package_scripts": scripts, "available_tools": tools}


def gates(task, allow_equivalent=False):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", task):
        raise ValueError("Invalid task ID")
    settings = config()
    before = fingerprint()
    results = []
    for gate in settings.get("gates", []):
        name = gate["name"]
        argv = gate.get("command")
        cwd = safe_path(gate["cwd"]) if gate.get("cwd") else ROOT
        row = {"name": name, "command": argv, "cwd": str(cwd.relative_to(ROOT)),
               "task": task, "fingerprint": before, "mandatory": bool(gate.get("mandatory")),
               "duration": 0, "exit_code": None}
        if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
            row.update(result="NOT_TESTED", diagnostics="No valid argument list configured")
        elif gate.get("skip"):
            row.update(result="SKIPPED", diagnostics="Explicitly disabled")
        else:
            start = time.monotonic()
            try:
                proc = subprocess.run(argv, cwd=cwd, capture_output=True, timeout=min(int(gate.get("timeout", 120)), 1800))
                row.update(result="PASS" if proc.returncode == 0 else "FAIL", exit_code=proc.returncode,
                           diagnostics=f"Output withheld ({len(proc.stdout)} stdout bytes, {len(proc.stderr)} stderr bytes)")
            except (OSError, subprocess.TimeoutExpired):
                row.update(result="NOT_TESTED", diagnostics="Executable unavailable or timeout")
            row["duration"] = round(time.monotonic() - start, 3)
        alternative = gate.get("alternative", {})
        if allow_equivalent and row["result"] == "NOT_TESTED" and alternative.get("reason"):
            command = alternative.get("command")
            if isinstance(command, list) and command and all(isinstance(x, str) for x in command):
                try:
                    proc = subprocess.run(command, cwd=cwd, capture_output=True,
                                          timeout=min(int(gate.get("timeout", 120)), 1800))
                    row["original_result"] = "NOT_TESTED"
                    row["equivalence"] = alternative["reason"]
                    row["alternative_command"] = command
                    row["exit_code"] = proc.returncode
                    row["result"] = "PASS" if proc.returncode == 0 else "FAIL"
                    row["diagnostics"] = "Equivalent check output withheld"
                except (OSError, subprocess.TimeoutExpired):
                    pass
        results.append(row)
    after = fingerprint()
    report = {"task": task, "fingerprint": before, "valid": before == after, "gates": results}
    save(".opencode/evidence/gates.json", report)
    return report


def acceptance(owner=None, task_policy=None):
    path = safe_path(".opencode/evidence/gates.json")
    report = json.loads(path.read_text(encoding="utf-8"))
    valid = any(g["mandatory"] for g in report["gates"]) and report["valid"] and report["fingerprint"] == fingerprint() and all(
        not g["mandatory"] or g["result"] == "PASS" for g in report["gates"])
    roles = {"reviewer", *config().get("required_reviewers", [])}
    ledger = safe_path(".opencode/tasks/ledger.json")
    task = task_policy or {}
    if task_policy is None and ledger.exists():
        task = json.loads(ledger.read_text(encoding="utf-8")).get("tasks", {}).get(report["task"], {})
        roles.update(task.get("reviewers", []))
    sessions = set()
    for role in sorted(roles):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", role):
            return False
        path = safe_path(f".opencode/evidence/review-{report['task']}-{role}.json")
        if not path.exists():
            return False
        review = json.loads(path.read_text(encoding="utf-8"))
        valid = valid and review["result"] == "PASS" and review["owner"] != role and review.get("reviewer") == role and review["fingerprint"] == report["fingerprint"]
        if "risk_level" in task:
            session = review.get("session")
            valid = valid and bool(session) and session != task.get("worker_session") and session not in sessions and bool(review.get("evidence")) and review.get("resolution") in ("resolved", "accepted-risk")
            sessions.add(session)
        if owner is not None:
            valid = valid and review["owner"] == owner
    return valid


def knowledge_add(key, finding, files, evidence):
    if not re.fullmatch(r"[a-z0-9-]+", key):
        raise ValueError("Invalid knowledge key")
    hashes = {}
    for file in files:
        p = safe_path(file)
        hashes[file] = hashlib.sha256(p.read_bytes()).hexdigest()
    if not hashes or not evidence:
        raise ValueError("Source files and evidence required")
    item = {"finding": finding, "evidence": evidence, "files": hashes, "date": time.strftime("%Y-%m-%d"),
            "scope": files, "verification": "source-hashed", "stale_when": "Any source hash changes"}
    dest = safe_path(f".opencode/knowledge/{key}.json")
    if dest.exists():
        if json.loads(dest.read_text(encoding="utf-8")) == item:
            return "duplicate"
        raise ValueError("Existing knowledge differs; review conflict before replacement")
    save(f".opencode/knowledge/{key}.json", item)
    return "stored"


def knowledge_list():
    result = []
    for p in sorted((STATE / "knowledge").glob("*.json")):
        safe_path(str(p.relative_to(ROOT)))
        item = json.loads(p.read_text(encoding="utf-8"))
        try:
            stale = any(hashlib.sha256(safe_path(f).read_bytes()).hexdigest() != h for f, h in item["files"].items())
        except OSError:
            stale = True
        result.append({"key": p.stem, "stale": stale, "entry": item})
    return result


def review_record(task, owner, reviewer, result, findings, session=None, evidence=None, resolution=None):
    if owner == reviewer:
        raise ValueError("An implementation owner cannot review their own work")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", task) or not reviewer:
        raise ValueError("Invalid review identity")
    catalog = json.loads((Path(__file__).resolve().parents[1] / "config/team.json").read_text(encoding="utf-8"))
    if reviewer not in {r["id"] for r in catalog if r["kind"] == "review"}:
        raise ValueError("Reviewer must be a catalog review role")
    item = {"task": task, "owner": owner, "reviewer": reviewer, "result": result,
            "findings": findings, "fingerprint": fingerprint(), "date": time.strftime("%Y-%m-%d")}
    if session:
        item.update(session=session, evidence=evidence, resolution=resolution)
    save(f".opencode/evidence/review-{task}-{reviewer}.json", item)
    return item


def boundaries():
    """Check Python import boundaries from factory.json, including optional cycles."""
    import ast
    rules = config().get("boundaries", [])
    if not rules:
        return {"result": "NOT_TESTED", "reason": "No boundary rules configured"}
    graph, findings = {}, []
    for rule in rules:
        base = safe_path(rule["path"])
        for file in sorted(base.rglob("*.py") if base.is_dir() else [base]):
            safe_path(str(file.relative_to(ROOT)))
            module = ".".join(file.relative_to(ROOT).with_suffix("").parts)
            imports = set()
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    imports.update(a.name for a in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    imports.add(node.module)
            graph[module] = imports
            for forbidden in rule.get("forbid", []):
                if any(x == forbidden or x.startswith(forbidden + ".") for x in imports):
                    findings.append({"file": str(file.relative_to(ROOT)), "forbidden": forbidden})
    if config().get("no_cycles"):
        visiting, visited = set(), set()
        def visit(module):
            if module in visiting:
                findings.append({"cycle": module})
                return
            if module in visited:
                return
            visiting.add(module)
            for dep in graph.get(module, set()) & graph.keys():
                visit(dep)
            visiting.remove(module)
            visited.add(module)
        for module in graph:
            visit(module)
    return {"result": "FAIL" if findings else "PASS", "findings": findings}


def worktree_plan(tasks, limit=2):
    record = safe_path(".opencode/evidence/concurrency.json")
    maximum = json.loads(record.read_text(encoding="utf-8"))["writers"] if record.exists() else 2
    if not isinstance(maximum, int) or maximum < 1 or limit < 1 or limit > maximum:
        raise ValueError("Writer limit exceeds the measured project limit")
    by_id = {}
    for task in tasks:
        key = task["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in by_id:
            raise ValueError("Invalid or duplicate task ID")
        files = task.get("files", [])
        if not files:
            raise ValueError("Exact file scopes required")
        for file in files:
            safe_path(file)
        by_id[key] = task
    done, visiting, layers = set(), set(), []
    def visit(key):
        if key in visiting:
            raise ValueError("Dependency cycle")
        if key not in by_id:
            raise ValueError("Unknown dependency")
        if key in done:
            return
        visiting.add(key)
        for dep in by_id[key].get("depends", []):
            visit(dep)
        visiting.remove(key)
        done.add(key)
    for key in by_id:
        visit(key)
    for a, ta in by_id.items():
        for b, tb in by_id.items():
            if a >= b:
                continue
            for x in ta["files"]:
                for y in tb["files"]:
                    x, y = x.casefold(), y.casefold()
                    if x == y or x.startswith(y + "/") or y.startswith(x + "/"):
                        raise ValueError("Overlapping write scopes")
    done.clear()
    while len(done) < len(by_id):
        ready = sorted(k for k, t in by_id.items() if k not in done and set(t.get("depends", [])) <= done)
        batch = ready[:limit]
        if not batch:
            raise ValueError("No schedulable tasks")
        layers.append(batch)
        done.update(batch)
    return layers


def worktree_create(tasks, writers, apply=False):
    layers = worktree_plan(tasks, writers)
    base = run_git("rev-parse", "HEAD").decode().strip()
    record_path = safe_path(".opencode/evidence/worktrees.json")
    record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {"base": base, "tasks": {}}
    if record["base"] != base:
        raise ValueError("Base commit changed; review the existing worktree record")
    result = []
    for task in tasks:
        key = task["id"]
        path = safe_path(".opencode/worktrees/" + key)
        branch = "factory/" + key
        if key in record["tasks"]:
            old = record["tasks"][key]
            if old["path"] != str(path) or old["branch"] != branch or not path.is_dir():
                raise ValueError("Recorded worktree is missing or inconsistent")
            actual = subprocess.run(["git", "-C", str(path), "branch", "--show-current"], capture_output=True, text=True, check=True).stdout.strip()
            if actual != branch:
                raise ValueError("Worktree branch changed")
            dirty = bool(subprocess.run(["git", "-C", str(path), "status", "--porcelain"], capture_output=True, check=True).stdout)
            result.append({"id": key, "state": "dirty" if dirty else "existing", "path": str(path), "branch": branch})
        else:
            if path.exists():
                raise ValueError("Unrecorded worktree destination exists")
            result.append({"id": key, "state": "planned", "path": str(path), "branch": branch})
    if apply:
        for item in result:
            if item["state"] != "planned":
                continue
            # Persist intent before invoking Git. Interrupted creation requires inspection.
            record["pending"] = item
            save(".opencode/evidence/worktrees.json", record)
            Path(item["path"]).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "worktree", "add", "-b", item["branch"], item["path"], record["base"]], cwd=ROOT, check=True, capture_output=True)
            record["tasks"][item["id"]] = item
            record.pop("pending", None)
            save(".opencode/evidence/worktrees.json", record)
            item["state"] = "created"
    return {"base": record["base"], "layers": layers, "worktrees": result,
            "note": "Worktrees use committed content only. Integrate manually after independent checks."}


def worktree_run(tasks, writers, model, resume_dirty=False):
    """Run explicitly authorized model workers in prepared worktrees."""
    from concurrent.futures import ThreadPoolExecutor
    import shutil
    layers = worktree_plan(tasks, writers)
    record = json.loads(safe_path(".opencode/evidence/worktrees.json").read_text(encoding="utf-8"))
    by_id = {t["id"]: t for t in tasks}
    executable = shutil.which("opencode.cmd") or shutil.which("opencode")
    if not executable or not model:
        raise ValueError("OpenCode and an explicit model are required")
    results = {}
    def worker(key):
        entry = record["tasks"][key]
        path = safe_path(".opencode/worktrees/" + key)
        if str(path) != entry["path"]:
            raise ValueError("Worktree path mismatch")
        branch = subprocess.run(["git", "-C", str(path), "branch", "--show-current"],
                                capture_output=True, text=True, check=True).stdout.strip()
        if branch != entry["branch"]:
            raise ValueError("Worktree branch mismatch")
        ledger = json.loads((path / ".opencode/tasks/ledger.json").read_text(encoding="utf-8"))
        task = ledger["tasks"][key]
        if task["status"] != "active" or set(task["files"]) != set(by_id[key]["files"]):
            raise ValueError("Prepare an active task with matching scope in the worktree")
        if task.get("read_only") or not task.get("role_fit"):
            raise ValueError("A validated writer is required")
        dirty = bool(subprocess.run(["git", "-C", str(path), "status", "--porcelain"],
                                    capture_output=True, check=True).stdout)
        if dirty and not resume_dirty:
            raise ValueError("Dirty worktree requires explicit --resume-dirty")
        try:
            started = time.monotonic()
            proc = subprocess.run([executable, "--standalone", "run", "--model", model, "--agent", "orchestrator",
                "--format", "json", "Use v24_dispatch for active task " + key +
                ". Report the result. Do not integrate or change other tasks."],
                cwd=path, capture_output=True)
            dispatched = b"v24_dispatch" in proc.stdout
            gate_passed = False
            if proc.returncode == 0 and dispatched:
                check = subprocess.run([__import__("sys").executable, str(Path(__file__).resolve()), "gates", key],
                                       cwd=path, capture_output=True, timeout=1900)
                report_path = path / ".opencode/evidence/gates.json"
                if check.returncode == 0 and report_path.exists():
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    gate_passed = report["valid"] and any(g["mandatory"] for g in report["gates"])
            return {"exit_code": proc.returncode, "dispatch_observed": dispatched,
                    "duration_seconds": round(time.monotonic() - started, 3), "gates_passed": gate_passed, "state": "review" if gate_passed else "failed"}
        except (OSError, ValueError, subprocess.SubprocessError):
            return {"state": "failed", "reason": "Worker or gate failed"}
    for layer in layers:
        # A dependency must have independent acceptance in its own worktree ledger.
        ready = []
        for key in layer:
            entry = record["tasks"].get(key)
            if not entry:
                raise ValueError("Create worktrees before running workers")
            path = safe_path(".opencode/worktrees/" + key)
            ledger_path = path / ".opencode/tasks/ledger.json"
            if ledger_path.exists():
                ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
                if ledger.get("tasks", {}).get(key, {}).get("status") == "accepted":
                    results[key] = {"state": "accepted"}
                    continue
            if any(results.get(dep, {}).get("state") != "accepted" for dep in by_id[key].get("depends", [])):
                results[key] = {"state": "blocked"}
            else:
                ready.append(key)
        with ThreadPoolExecutor(max_workers=writers) as pool:
            futures = {key: pool.submit(worker, key) for key in ready}
            for key, future in futures.items():
                try:
                    results[key] = future.result()
                except (OSError, ValueError, KeyError, subprocess.SubprocessError):
                    results[key] = {"state": "failed", "reason": "Worktree preflight failed"}
        save(".opencode/evidence/worktree-runs.json", results)
    return results


def browser_check():
    """Run configured Playwright flows against an explicitly configured local server."""
    settings = config().get("browser")
    if not settings:
        return {"result": "NOT_TESTED", "reason": "Browser configuration missing"}
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return {"result": "NOT_TESTED", "reason": "Python Playwright unavailable"}
    import urllib.request
    url = settings["url"]
    from urllib.parse import urlparse
    if urlparse(url).hostname not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("Browser verification requires a loopback test URL")
    proc = None
    errors = []
    try:
        if settings.get("start"):
            proc = subprocess.Popen(settings["start"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + min(settings.get("timeout", 30), 120)
        while True:
            try:
                with urllib.request.urlopen(url, timeout=2):
                    break
            except OSError:
                if time.monotonic() >= deadline or (proc and proc.poll() is not None):
                    return {"result": "FAIL", "reason": "Application readiness failed"}
                time.sleep(0.3)
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                for width, height in ((1280, 800), (390, 844)):
                    context = browser.new_context(viewport={"width": width, "height": height})
                    capture = settings.get("capture") and settings.get("synthetic_data") is True
                    if capture:
                        context.tracing.start(screenshots=True, snapshots=True, sources=False)
                    page = context.new_page()
                    page.on("pageerror", lambda _: errors.append("page error"))
                    page.on("console", lambda msg: errors.append("console error") if msg.type == "error" else None)
                    page.on("requestfailed", lambda _: errors.append("request failed"))
                    page.on("response", lambda response: errors.append("server error") if response.status >= 500 else None)
                    response = page.goto(url, wait_until="domcontentloaded")
                    if response and response.status >= 400:
                        errors.append("navigation failed")
                    for step in settings.get("steps", []):
                        locator = page.locator(step["selector"])
                        if "fill" in step:
                            locator.fill(step["fill"])
                        elif step.get("click"):
                            locator.click()
                        elif "text" in step:
                            from playwright.sync_api import expect
                            expect(locator).to_contain_text(step["text"])
                        else:
                            locator.wait_for(state="visible")
                    if settings.get("capture") and settings.get("synthetic_data") is True:
                        folder = safe_path(".opencode/evidence/browser")
                        folder.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(folder / f"{width}.png"))
                    if settings.get("accessibility"):
                        if page.locator("html").get_attribute("lang") is None:
                            errors.append("missing document language")
                        if page.locator("button:visible").evaluate_all(
                            """els => els.filter(e => !(e.innerText.trim() || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.getAttribute('title'))).length"""):
                            errors.append("unnamed button")
                    if capture:
                        context.tracing.stop(path=str(folder / f"{width}-trace.zip"))
                    context.close()
            finally:
                browser.close()
        return {"result": "FAIL" if errors else "PASS", "errors": errors, "viewports": [1280, 390]}
    except Exception:
        return {"result": "FAIL", "reason": "Browser launch or flow failed; inspect fixture locally"}
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("detect", "acceptance", "knowledge-list", "browser", "boundaries"):
        sub.add_parser(name)
    g = sub.add_parser("gates")
    g.add_argument("task")
    g.add_argument("--accept-equivalent", action="store_true", help="Orchestrator approves configured equivalent checks")
    r = sub.add_parser("review")
    r.add_argument("task")
    r.add_argument("--owner", required=True)
    r.add_argument("--reviewer", required=True)
    r.add_argument("--result", choices=("PASS", "FAIL"), required=True)
    r.add_argument("--finding", action="append", default=[])
    r.add_argument("--session")
    r.add_argument("--evidence")
    r.add_argument("--resolution", choices=("open", "resolved", "accepted-risk"))
    k = sub.add_parser("knowledge-add")
    k.add_argument("key")
    k.add_argument("--finding", required=True)
    k.add_argument("--evidence", required=True)
    k.add_argument("--files", nargs="+", required=True)
    w = sub.add_parser("worktree-plan")
    w.add_argument("tasks", type=Path)
    w.add_argument("--writers", type=int, default=2)
    w.add_argument("--create", action="store_true", help="Create missing worktrees without modifying existing ones")
    wr = sub.add_parser("worktree-run")
    wr.add_argument("tasks", type=Path)
    wr.add_argument("--writers", type=int, default=2)
    wr.add_argument("--model", required=True)
    wr.add_argument("--run", action="store_true", help="Authorize potentially billable model workers")
    wr.add_argument("--resume-dirty", action="store_true")
    args = parser.parse_args()
    if args.cmd == "worktree-run" and not args.run:
        parser.error("Model workers require --run")
    try:
        if args.cmd == "detect":
            result = detect()
        elif args.cmd == "boundaries":
            result = boundaries()
        elif args.cmd == "review":
            result = review_record(args.task, args.owner, args.reviewer, args.result, args.finding,
                                   args.session, args.evidence, args.resolution)
        elif args.cmd == "gates":
            result = gates(args.task, args.accept_equivalent)
        elif args.cmd == "acceptance":
            result = {"accepted": acceptance()}
        elif args.cmd == "knowledge-add":
            result = knowledge_add(args.key, args.finding, args.files, args.evidence)
        elif args.cmd == "knowledge-list":
            result = knowledge_list()
        elif args.cmd == "browser":
            result = browser_check()
        elif args.cmd == "worktree-run":
            result = worktree_run(json.loads(args.tasks.read_text(encoding="utf-8")), args.writers, args.model, args.resume_dirty)
        else:
            tasks = json.loads(args.tasks.read_text(encoding="utf-8"))
            result = worktree_create(tasks, args.writers, True) if args.create else {"layers": worktree_plan(tasks, args.writers)}
        print(json.dumps(result, indent=2))
        if args.cmd == "worktree-run" and any(r["state"] in ("failed", "blocked") for r in result.values()):
            return 1
        if args.cmd == "acceptance" and not result["accepted"]:
            return 1
        if args.cmd == "gates" and (not result["valid"] or any(g["mandatory"] and g["result"] != "PASS" for g in result["gates"])):
            return 1
        if args.cmd in ("browser", "boundaries") and result["result"] != "PASS":
            return 1
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print("Factory operation failed:", type(exc).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
