"""Bounded OpenCode review driver. Requires an approved task manifest."""
import argparse
from contextlib import contextmanager
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from urllib.parse import quote

from opencode_client import executable, run_agent, parse_events, parse_review
from handoffs import review_loop
from mcp_env import child_environment
from scope import overlay, restrict_tools


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def local_page(source, enabled):
    if not enabled:
        yield str(source)
        return
    handler = partial(QuietHandler, directory=str(source.parent))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/{quote(source.name)}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def fingerprint(root, paths):
    digest = hashlib.sha256()
    for name in sorted(paths):
        path = root / name
        digest.update(name.encode())
        digest.update(path.read_bytes() if path.is_file() else b"<missing>")
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--review-only", action="store_true")
    args = parser.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        plan = json.loads(Path(args.manifest).read_text(encoding="utf8"))
        grants = plan["assignments"]
        config = overlay(root, grants)
        area = plan["area"]
        if area not in ("visual", "backend") or not grants:
            raise ValueError("Invalid area or assignments")
        paths = [p for files in grants.values() for p in files]
        env = child_environment(root)
        if env.get("OPENCODE_CONFIG"):
            raise ValueError("Existing OPENCODE_CONFIG requires a reviewed merge")
        executable()  # Validate the launcher before creating a session.
        lead = "creative-director" if area == "visual" else "backend-lead"
        qa = "visual-qa" if area == "visual" else "backend-qa"
        if plan.get("restricted_tools"):
            config["agents"].setdefault(qa, {"permissions": [
                {"action": "edit", "resource": "*", "effect": "deny"},
                {"action": "shell", "resource": "*", "effect": "deny"}]})
            config = restrict_tools(config)
        events = []
        with tempfile.TemporaryDirectory(prefix="factory-dispatch-") as tmp:
            cfg = Path(tmp) / "config.json"
            cfg.write_text(json.dumps(config), encoding="utf8")
            env["OPENCODE_CONFIG"] = str(cfg)
            def invoke(prompt, agent="orchestrator", review_only=False):
                active = json.loads(json.dumps(config))
                if agent == lead:
                    active["agents"][lead]["mode"] = "primary"
                    routes = active["agents"][lead]["permissions"]
                    routes.append({"action": "subagent", "resource": "*", "effect": "deny"})
                    for writer in grants:
                        routes.append({"action": "subagent", "resource": writer, "effect": "allow"})
                if review_only:
                    # A separate primary session runs the installed QA role directly.
                    # Its permissions remain read-only even if global rules differ.
                    active = {"agents": {
                        qa: {"mode": "primary", "permissions": [
                            {"action": "edit", "resource": "*", "effect": "deny"},
                            {"action": "shell", "resource": "*", "effect": "deny"},
                            {"action": "subagent", "resource": "*", "effect": "deny"}]}}}
                    active = restrict_tools(active)
                cfg.write_text(json.dumps(active), encoding="utf8")
                result = run_agent(root, env, agent, prompt)
                texts, tools = parse_events(result.stdout)
                events.append({"stage": "agent", "agent": agent,
                               "exit_code": result.returncode, "tools": tools,
                               "text_present": bool(texts)})
                if result.returncode:
                    raise ValueError("OpenCode dispatch failed")
                return texts
            def test_backend(snapshot):
                if area != "backend" or not plan.get("run_tests"):
                    return None
                name = "factory-tests-" + uuid.uuid4().hex + ".txt"
                result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-v"],
                                        cwd=root, capture_output=True, text=True,
                                        encoding="utf8", errors="replace", timeout=120)
                import re
                count = re.search(r"Ran (\d+) tests?", result.stderr + result.stdout)
                if result.returncode == 0 and (not count or int(count.group(1)) == 0):
                    result.returncode = 1
                    result.stderr += "\nNo tests discovered.\n"
                if fingerprint(root, paths) != snapshot:
                    raise ValueError("Tests changed assigned files")
                output = "Command: python -B -m unittest discover -v\nExit code: " + str(result.returncode)
                output += "\n" + result.stdout + result.stderr
                (root / name).write_text(output, encoding="utf8")
                item = {"path": name, "sha256": hashlib.sha256((root / name).read_bytes()).hexdigest()}
                events.append({"stage": "tests", "revision": snapshot, "exit_code": result.returncode,
                               "artifact": item})
                return result.returncode, item
            def review(snapshot):
                evidence_path = ""
                browser_findings = []
                if area == "visual" and plan.get("capture"):
                    source = (root / plan["capture"]).resolve()
                    assigned = [(root / p).resolve() for p in paths]
                    readonly_capture = (plan.get("capture_readonly") is True and source.suffix == ".html"
                                        and any(p.parent == source.parent for p in assigned))
                    if root not in source.parents or (source not in assigned and not readonly_capture):
                        raise ValueError("Capture source must be an assigned file")
                    tag = plan.get("evidence_tag", "")
                    if tag and not tag.isalnum():
                        raise ValueError("Invalid evidence tag")
                    output = source.with_suffix("." + tag + ".review.png" if tag else ".review.png")
                    mobile = source.with_suffix("." + tag + ".mobile.png" if tag else ".mobile.png")
                    browser_env = {**os.environ, "FACTORY_BROWSER_METRICS": "1"}
                    if plan.get("motion_probe"):
                        browser_env["FACTORY_MOTION_PROBE"] = "1"
                    with local_page(source, plan.get("serve", False)) as page:
                        subprocess.run(["node", str(Path(__file__).with_name("capture.js")),
                                        page, str(output)], check=True, timeout=45, env=browser_env)
                        subprocess.run(["node", str(Path(__file__).with_name("capture.js")),
                                        page, str(mobile), "390", "844"], check=True, timeout=45, env=browser_env)
                    evidence_path = str(output.relative_to(root))
                    evidence_path += " and " + str(mobile.relative_to(root))
                    evidence_path += f". Browser metrics: {output.relative_to(root)}.metrics.json and {mobile.relative_to(root)}.metrics.json"
                    mobile_metrics = json.loads(Path(str(mobile) + ".metrics.json").read_text(encoding="utf8"))
                    if mobile_metrics["height"] > mobile_metrics["viewport"][1] and mobile_metrics["viewportGap"] > 0:
                        browser_findings.append({"severity": "defect", "finding": "Mobile scrollbar is visible.",
                                                 "evidence": mobile_metrics})
                    if mobile_metrics["height"] > mobile_metrics["viewport"][1] and mobile_metrics["afterScroll"] <= 0:
                        browser_findings.append({"severity": "defect", "finding": "Mobile scrolling failed.",
                                                 "evidence": mobile_metrics})
                review_checks = (
                    "Inspect both actual screenshots, metrics and source. Check visual direction, "
                    "interaction, contrast, scrolling and focus. "
                    if area == "visual" else
                    "Review the backend contract, persistence, failure paths and security boundaries "
                    "within the stated scope. Browser screenshots are not required. "
                )
                test = test_backend(snapshot)
                if test and test[0] != 0:
                    result = {"snapshot": snapshot, "approved": False,
                              "evidence": "Local unittest failed: " + test[1]["path"],
                              "findings": [{"finding": "Fix failing local tests. Read " + test[1]["path"],
                                            "owner": "backend-engineer"}]}
                    events.append({"stage": "review", "revision": snapshot, "approved": False,
                                   "evidence": result["evidence"], "findings": result["findings"]})
                    return result
                verification = list(plan.get("verification", []))
                if test:
                    verification.append(test[1])
                guidance = ""
                if area == "visual":
                    guidance = Path(__file__).with_name("design-guidance.md").read_text(encoding="utf8")
                prompt = (f"You are the independent {qa}. Review files {paths}. "
                          f"Revision: {snapshot}. Screenshots: {evidence_path}. "
                          f"Verification artifacts: {verification}. "
                          f"Acceptance criteria: {plan.get('acceptance', '')}. "
                          f"Load named skills. {review_checks} {guidance} "
                          "Inspect the listed current artifacts and source. The host computed the listed hashes. Earlier test logs may describe older revisions. Do not edit or delegate. "
                          "Return a JSON object with snapshot copied exactly from Revision, "
                          "evidence as a specific nonempty string, findings as an array of objects "
                          "each with a finding string, and approved as a boolean. "
                          "Approve only if all criteria pass and findings is empty.")
                result = None
                for attempt in range(3):
                    try:
                        texts = invoke(prompt + (" Previous response was missing or invalid. "
                                           "Return the required JSON object." if attempt else ""),
                                       agent=qa, review_only=True)
                    except (ValueError, subprocess.SubprocessError):
                        texts = []
                    result = parse_review(texts, snapshot)
                    if fingerprint(root, paths) != snapshot:
                        result = None
                        break
                    if result:
                        break
                    events.append({"stage": "review-retry", "attempt": attempt + 1,
                                   "reason": "Missing or invalid QA response"})
                if not result:
                    result = {"snapshot": snapshot, "approved": False, "evidence": "", "findings": []}
                if browser_findings:
                    result["findings"] += browser_findings
                    result["approved"] = False
                events.append({"stage": "review", "revision": snapshot,
                               "reviewer": qa, "approved": result["approved"],
                               "evidence_present": bool(result["evidence"]),
                               "findings": result["findings"], "evidence": result["evidence"]})
                return result
            def repair(decision, findings):
                if args.review_only:
                    return False
                invoke(f"Route these findings through the lead to the assigned writer(s). "
                       f"Approved files by owner: {json.dumps(grants)}. "
                       f"Findings: {json.dumps(findings)}. Preserve design direction. "
                       "Read the referenced test output before routing. Delegate fixes to assigned writers only. Do not perform QA or external actions. Return after the repair.", agent=lead)
                events.append({"stage": "repair", "attempt": decision["attempt"]})
                return True
            resume_existing = plan.get("resume") and all((root / p).is_file() for p in paths)
            if resume_existing and not args.review_only:
                events.append({"stage": "resume", "revision": fingerprint(root, paths)})
            if plan.get("task") and not args.review_only and not resume_existing:
                invoke(f"The host has approved this task. As lead, delegate to each assigned writer using the subagent tool. "
                       f"Each file has exactly one owner: {json.dumps(grants)}. "
                       f"Approved task: {plan['task']}. Preserve existing settings. "
                       "Load named skills and stop after implementation.", agent=lead)
                events.append({"stage": "implementation"})
                if not all((root / p).is_file() for p in paths):
                    print(json.dumps({"outcome": {"action": "blocked", "reason": "Assigned files missing"},
                                      "events": events}, indent=2))
                    return 1
            limit = plan.get("repair_limit", 2)
            if not isinstance(limit, int) or not 1 <= limit <= 2:
                raise ValueError("Invalid repair limit")
            outcome = review_loop(area, review, repair, lambda: fingerprint(root, paths),
                                  limit=limit, read_only=args.review_only)
        print(json.dumps({"outcome": outcome, "events": events}, indent=2))
        return 0 if outcome["action"] == "complete" else 1
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print("Dispatch blocked. Check manifest, OpenCode availability and review evidence.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
