#!/usr/bin/env python3
"""Reproducible API acceptance test for fixtures/post-release-app (Phase 11 H2).

Stdlib only. Boots ``backend/server.mjs`` on a free loopback port with
``PM_STORE_PATH`` pointing at a temporary store file (created/deleted by this
script via TemporaryDirectory), asserts PM_API_CONTRACT.md section-9 clauses
A1-A15 and A17, then cleans up and exits 1 if any check failed.

A16 (rendered frontend states) is NOT asserted here: it needs a browser and
is covered by ``fixtures/phase4/qa/PM_QA_REPORT.md``. This script prints a
NOTE for A16 and does not count it.

Determinism: fresh store => ids are sequential from 1; timestamps are only
asserted for shape, equality at create, and strict advance on PATCH.

Director run (from repo root):

    python tests/post_release_pm_test.py
"""

import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures" / "post-release-app"
SERVER = FIX / "backend" / "server.mjs"
FRONTEND = FIX / "frontend" / "index.html"

PROJECT_KEYS = {"id", "name", "description", "createdAt", "updatedAt", "taskCounts"}
TASK_KEYS = {"id", "projectId", "title", "description", "status", "createdAt", "updatedAt"}
COUNTS_KEYS = {"total", "todo", "in-progress", "done"}
ENUM_MSG = "status must be one of: todo, in-progress, done"
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    txt = str(detail).strip()
    if len(txt) > 240:
        txt = txt[:240] + "…"
    print("%s  %s  %s" % ("PASS" if ok else "FAIL", name, txt))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def is_iso(value):
    return isinstance(value, str) and ISO_RE.match(value) is not None


def req(base, method, path, body=None, raw=None):
    """Return (status, content_type, text, parsed_json_or_None). Never raises."""
    data = None
    headers = {}
    if raw is not None:
        data = raw.encode() if isinstance(raw, str) else raw
        headers["Content-Type"] = "application/json"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=10) as resp:
            text = resp.read().decode("utf-8", "replace")
            ctype = resp.headers.get_content_type() or ""
            status = resp.status
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace")
        ctype = exc.headers.get_content_type() or ""
        status = exc.code
    except Exception as exc:  # connection refused etc. during readiness probes
        return 0, "", repr(exc), None
    try:
        parsed = json.loads(text) if text else None
    except Exception:
        parsed = None
    return status, ctype, text, parsed


def expect_error(name, base, method, path, want_status, want_msg, body=None, raw=None):
    status, ctype, text, parsed = req(base, method, path, body=body, raw=raw)
    ok = (status == want_status and parsed == {"error": want_msg}
          and ctype == "application/json")
    check(name, ok, "%s %s -> %s ct=%s body=%s (want %s %r)"
          % (method, path, status, ctype, text.strip()[:120], want_status, want_msg))
    return status, parsed


def start_server(port, store_path):
    env = dict(os.environ)
    env["PM_STORE_PATH"] = str(store_path)
    proc = subprocess.Popen(
        [os.environ.get("NODE", "node"), str(SERVER), str(port)],
        cwd=str(FIX), env=env, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True)
    base = "http://127.0.0.1:%d" % port
    deadline = time.time() + 15
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError("server exited early rc=%s" % proc.poll())
        status, _ct, _t, parsed = req(base, "GET", "/api/health")
        if status == 200 and parsed == {"status": "ok"}:
            return proc, base
        time.sleep(0.2)
    raise RuntimeError("server did not become ready")


def stop_server(proc):
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
        try:
            proc.wait(timeout=5)
        except Exception:
            pass


def proj_shape_ok(p):
    return (isinstance(p, dict) and set(p.keys()) == PROJECT_KEYS
            and set(p.get("taskCounts", {}).keys()) == COUNTS_KEYS
            and isinstance(p.get("id"), int) and isinstance(p.get("name"), str)
            and isinstance(p.get("description"), str)
            and is_iso(p.get("createdAt")) and is_iso(p.get("updatedAt")))


def task_shape_ok(t):
    return (isinstance(t, dict) and set(t.keys()) == TASK_KEYS
            and t.get("status") in ("todo", "in-progress", "done")
            and is_iso(t.get("createdAt")) and is_iso(t.get("updatedAt")))


def ids_of(lst):
    if not isinstance(lst, list):
        return None
    return [x.get("id") if isinstance(x, dict) else None for x in lst]


def run_checks(base, store_path, tmpdir):
    # ---- A1 health + A2 empty start -------------------------------------
    status, ctype, _t, parsed = req(base, "GET", "/api/health")
    check("A1 GET /api/health", status == 200 and parsed == {"status": "ok"}
          and ctype == "application/json", "%s ct=%s %r" % (status, ctype, parsed))
    status, _c, _t, parsed = req(base, "GET", "/api/projects")
    check("A2 fresh store GET /api/projects == []", status == 200 and parsed == [],
          "%s %r" % (status, parsed))
    check("A2 store file not created before first mutation",
          not Path(store_path).exists(), "store=%s" % store_path)

    # ---- A15 static frontend + bind (rendered/loopback asserted statically)
    status, ctype, text, _p = req(base, "GET", "/")
    check("A15 GET / serves frontend HTML", status == 200
          and ctype.startswith("text/html") and "Northlight Projects" in text,
          "%s ct=%s len=%d" % (status, ctype, len(text)))
    server_src = SERVER.read_text(encoding="utf-8")
    check("A15 bind is 127.0.0.1 in server source",
          "listen(port, '127.0.0.1'" in server_src, "server.listen(..., '127.0.0.1', ...)")

    # ---- A3 create project (trim, shape, counts) -------------------------
    status, ctype, _t, apollo = req(base, "POST", "/api/projects",
                                     body={"name": " Apollo ", "description": "Moon"})
    check("A3 POST project 201 trimmed shape",
          status == 201 and proj_shape_ok(apollo) and apollo.get("name") == "Apollo"
          and apollo.get("description") == "Moon" and apollo.get("id") == 1
          and apollo.get("createdAt") == apollo.get("updatedAt")
          and apollo.get("taskCounts") == {"total": 0, "todo": 0, "in-progress": 0, "done": 0},
          "%s %r" % (status, apollo))

    # ---- A4 project field validation -------------------------------------
    for label, body in [
        ("blank name", {"name": "   "}),
        ("missing name", {"description": "x"}),
        ("non-string name", {"name": 42}),
        ("201-char name", {"name": "n" * 201}),
        ("non-string description", {"name": "Ok", "description": 5}),
        ("2001-char description", {"name": "Ok", "description": "d" * 2001}),
    ]:
        want = ("name must be at most 200 characters" if "201-char" in label
                else "description must be a string" if "non-string description" in label
                else "description must be at most 2000 characters" if "2001-char" in label
                else "name is required")
        expect_error("A4 project validation: " + label, base, "POST", "/api/projects",
                     400, want, body=body)

    # Unknown / server-generated fields ignored on create (second project).
    status, _c, _t, beta = req(base, "POST", "/api/projects", body={
        "name": "Beta", "description": "second", "id": 999, "projectId": 999,
        "createdAt": "2000-01-01T00:00:00.000Z", "updatedAt": "2000-01-01T00:00:00.000Z",
        "taskCounts": {"total": 99, "todo": 99, "in-progress": 99, "done": 99},
        "bogus": 1})
    check("A3/4.1 unknown+server fields ignored on project create",
          status == 201 and proj_shape_ok(beta) and beta.get("id") == 2
          and beta.get("name") == "Beta"
          and beta.get("createdAt") != "2000-01-01T00:00:00.000Z"
          and beta.get("taskCounts") == {"total": 0, "todo": 0, "in-progress": 0, "done": 0},
          "%s %r" % (status, beta))

    # ---- A5 get/patch project --------------------------------------------
    status, _c, _t, got = req(base, "GET", "/api/projects/1")
    check("A5 GET project 1 same object", status == 200 and got == apollo,
          "%s" % (status,))
    prev_updated = (got or {}).get("updatedAt", "")
    status, _c, _t, patched = req(base, "PATCH", "/api/projects/1",
                                  body={"description": "New"})
    check("A5 PATCH description only, updatedAt advances",
          status == 200 and patched.get("name") == "Apollo"
          and patched.get("description") == "New"
          and patched.get("createdAt") == apollo.get("createdAt")
          and isinstance(patched.get("updatedAt"), str)
          and patched.get("updatedAt", "") > prev_updated,
          "%s %r" % (status, patched))
    expect_error("A5 PATCH {} no updatable fields", base, "PATCH", "/api/projects/1",
                 400, "no updatable fields provided", body={})
    expect_error("A5 PATCH unknown-only no updatable fields", base, "PATCH",
                 "/api/projects/1", 400, "no updatable fields provided",
                 body={"bogus": 1})
    expect_error("A5 PATCH blank name", base, "PATCH", "/api/projects/1",
                 400, "name is required", body={"name": ""})
    expect_error("A5 PATCH unknown project", base, "PATCH", "/api/projects/999",
                 404, "project not found", body={"description": "x"})

    # ---- A6 canonical IDs + uncontracted delete --------------------------
    for raw_id in ["01", "+1", "1.0", "1e0", "999"]:
        expect_error("A6 GET project id %r" % raw_id, base, "GET",
                     "/api/projects/" + raw_id, 404, "project not found")
    expect_error("A6 DELETE project uncontracted", base, "DELETE", "/api/projects/1",
                 404, "not found")

    # ---- A7 task create/defaults/list ------------------------------------
    status, _c, _t, t1 = req(base, "POST", "/api/projects/1/tasks", body={
        "title": " Write spec ", "projectId": 999, "id": 999, "bogus": 1})
    check("A7 create task defaults+trim+shape (body projectId ignored)",
          status == 201 and task_shape_ok(t1) and t1.get("id") == 1
          and t1.get("projectId") == 1 and t1.get("title") == "Write spec"
          and t1.get("description") == "" and t1.get("status") == "todo"
          and t1.get("createdAt") == t1.get("updatedAt"),
          "%s %r" % (status, t1))
    status, _c, _t, t2 = req(
        base, "POST", "/api/projects/1/tasks",
        body={"title": "Apollo notes", "description": "Moon detail",
              "status": "in-progress"})
    check("A7 create task2 global id + explicit status",
          status == 201 and task_shape_ok(t2) and t2.get("id") == 2
          and t2.get("status") == "in-progress", "%s %r" % (status, t2))
    status, _c, _t, lst = req(base, "GET", "/api/projects/1/tasks")
    check("A7 list tasks [1,2] sorted", status == 200 and ids_of(lst) == [1, 2],
          "%s %r" % (status, ids_of(lst)))
    expect_error("A7 create task under unknown project", base, "POST",
                 "/api/projects/999/tasks", 404, "project not found",
                 body={"title": "x"})
    # Task field validation (A4 catalogue, title variants).
    for label, body, want in [
        ("blank title", {"title": "  "}, "title is required"),
        ("missing title", {"description": "x"}, "title is required"),
        ("non-string title", {"title": 7}, "title is required"),
        ("201-char title", {"title": "t" * 201}, "title must be at most 200 characters"),
        ("non-string description", {"title": "Ok", "description": 5},
         "description must be a string"),
        ("2001-char description", {"title": "Ok", "description": "d" * 2001},
         "description must be at most 2000 characters"),
        ("bad status on create", {"title": "Ok", "status": "doing"}, ENUM_MSG),
    ]:
        expect_error("A4 task validation: " + label, base, "POST",
                     "/api/projects/1/tasks", 400, want, body=body)

    # ---- A8 transitions + counts ------------------------------------------
    def counts(pid):
        _s, _c, _t, p = req(base, "GET", "/api/projects/%d" % pid)
        return (p or {}).get("taskCounts")

    transitions = [
        ("done", {"total": 2, "todo": 0, "in-progress": 1, "done": 1}),
        ("in-progress", {"total": 2, "todo": 0, "in-progress": 2, "done": 0}),
        ("todo", {"total": 2, "todo": 1, "in-progress": 1, "done": 0}),
        ("todo", {"total": 2, "todo": 1, "in-progress": 1, "done": 0}),  # same->same
    ]
    cur = t1 if isinstance(t1, dict) else {}
    for want_status, want_counts in transitions:
        before = cur.get("updatedAt", "")
        status, _c, _t, cur2 = req(base, "PATCH", "/api/projects/1/tasks/1",
                                   body={"status": want_status})
        ok = (status == 200 and isinstance(cur2, dict)
              and cur2.get("status") == want_status
              and cur2.get("updatedAt", "") > before
              and counts(1) == want_counts)
        check("A8 PATCH task -> %s (updatedAt advances, counts)" % want_status, ok,
              "%s status=%r counts=%r" % (status, (cur2 or {}).get("status"), counts(1)))
        if isinstance(cur2, dict) and cur2:
            cur = cur2
    expect_error("A8 PATCH task bad status", base, "PATCH",
                 "/api/projects/1/tasks/1", 400, ENUM_MSG, body={"status": "doing"})
    expect_error("A8 PATCH task no fields", base, "PATCH", "/api/projects/1/tasks/1",
                 400, "no updatable fields provided", body={})
    expect_error("A8 PATCH task non-canonical id 01", base, "PATCH",
                 "/api/projects/1/tasks/01", 404, "task not found",
                 body={"status": "done"})
    expect_error("A8 PATCH task non-canonical id 1e0", base, "PATCH",
                 "/api/projects/1/tasks/1e0", 404, "task not found",
                 body={"status": "done"})

    # ---- A9 filters ---------------------------------------------------------
    def get_ids(path):
        s, _c, _t, p = req(base, "GET", path)
        return s, ids_of(p), p

    s, got_ids, _p = get_ids("/api/projects?q=apo")
    check("A9 projects q=apo (case-insensitive substring)", s == 200 and got_ids == [1],
          "%s %r" % (s, got_ids))
    s, got_ids, _p = get_ids("/api/projects?" + urllib.parse.urlencode({"q": "SECO"}))
    check("A9 projects q matches description (SECO->Beta)", s == 200 and got_ids == [2],
          "%s %r" % (s, got_ids))
    s, got_ids, _p = get_ids("/api/projects?q=")
    check("A9 projects q= empty -> all", s == 200 and got_ids == [1, 2],
          "%s %r" % (s, got_ids))
    s, got_ids, _p = get_ids("/api/projects?" + urllib.parse.urlencode({"q": "   "}))
    check("A9 projects q=whitespace -> all", s == 200 and got_ids == [1, 2],
          "%s %r" % (s, got_ids))
    s, got_ids, _p = get_ids("/api/projects?q=zzz&q=apo")
    check("A9 projects repeated q first-wins (zzz)", s == 200 and got_ids == [],
          "%s %r" % (s, got_ids))
    for label, path, want in [
        ("status=todo", "/api/projects/1/tasks?status=todo", [1]),
        ("status=in-progress", "/api/projects/1/tasks?status=in-progress", [2]),
        ("status=done", "/api/projects/1/tasks?status=done", []),
        ("status= empty -> all", "/api/projects/1/tasks?status=", [1, 2]),
        ("q=apo", "/api/projects/1/tasks?q=apo", [2]),
        ("q=apo+status=in-progress (AND)", "/api/projects/1/tasks?q=apo&status=in-progress", [2]),
        ("q=apo+status=todo (AND empty)", "/api/projects/1/tasks?q=apo&status=todo", []),
        ("q=spec+status=todo", "/api/projects/1/tasks?q=spec&status=todo", [1]),
        ("unknown param ignored", "/api/projects/1/tasks?bogus=x", [1, 2]),
        ("repeated q first-wins (apo)", "/api/projects/1/tasks?q=apo&q=zzz", [2]),
    ]:
        s, got_ids, _p = get_ids(path)
        check("A9 tasks " + label, s == 200 and got_ids == want,
              "%s got=%r want=%r" % (s, got_ids, want))
    expect_error("A9 tasks bad status filter", base, "GET",
                 "/api/projects/1/tasks?status=bogus", 400, ENUM_MSG)

    # ---- A10 delete semantics ---------------------------------------------
    status, _c, _t, t3 = req(base, "POST", "/api/projects/2/tasks",
                             body={"title": "Other project task"})
    check("A10 create task3 under project2 (global id 3)",
          status == 201 and task_shape_ok(t3) and t3.get("id") == 3
          and t3.get("projectId") == 2, "%s %r" % (status, t3))
    expect_error("A10 delete task under wrong project", base, "DELETE",
                 "/api/projects/1/tasks/3", 404, "task not found")
    status, _c, _t, deleted = req(base, "DELETE", "/api/projects/2/tasks/3")
    check("A10 DELETE returns deleted object", status == 200 and deleted == t3,
          "%s %r" % (status, deleted))
    s, got_ids, _p = get_ids("/api/projects/2/tasks")
    check("A10 re-list project2 tasks empty", s == 200 and got_ids == [],
          "%s %r" % (s, got_ids))
    expect_error("A10 repeat delete 404", base, "DELETE",
                 "/api/projects/2/tasks/3", 404, "task not found")
    status, _c, _t, t4 = req(base, "POST", "/api/projects/2/tasks",
                             body={"title": "After delete"})
    check("A10 ids not reused (next task id 4)",
          status == 201 and (t4 or {}).get("id") == 4, "%s %r" % (status, t4))

    # ---- A11 precedence / error shapes ------------------------------------
    expect_error("A11 malformed JSON", base, "POST", "/api/projects",
                 400, "invalid json", raw="{not json")
    _s, _c, _t, parsed = req(base, "GET", "/api/health")
    check("A11 server responsive after malformed JSON",
          _s == 200 and parsed == {"status": "ok"}, "%s" % _s)
    expect_error("A11 array body invalid json", base, "POST", "/api/projects",
                 400, "invalid json", raw="[]")
    expect_error("A11 blank body on create -> field-required", base, "POST",
                 "/api/projects", 400, "name is required", raw="")
    expect_error("A11 blank body on PATCH -> no updatable", base, "PATCH",
                 "/api/projects/1", 400, "no updatable fields provided", raw="")
    expect_error("A11 parse before existence (malformed PATCH /999)", base, "PATCH",
                 "/api/projects/999", 400, "invalid json", raw="{bad")
    expect_error("A11 existence before field validation (blank title /999/tasks)",
                 base, "POST", "/api/projects/999/tasks", 404, "project not found",
                 body={"title": ""})
    expect_error("A11 existence before query validation (bad status /999/tasks)",
                 base, "GET", "/api/projects/999/tasks?status=bogus",
                 404, "project not found")
    expect_error("A11 oversized body 413", base, "POST", "/api/projects",
                 413, "payload too large", raw="x" * 65537)
    expect_error("A11 exactly-65536 body allowed (parse fails 400)", base, "POST",
                 "/api/projects", 400, "invalid json", raw="x" * 65536)
    for label, method, path, body in [
        ("unknown route", "GET", "/api/nope", None),
        ("GET /api/tasks uncontracted", "GET", "/api/tasks", None),
        ("GET /api/stats uncontracted", "GET", "/api/stats", None),
        ("GET single task uncontracted", "GET", "/api/projects/1/tasks/1", None),
        ("PUT uncontracted", "PUT", "/api/projects/1", {"name": "x"}),
    ]:
        expect_error("A11 " + label, base, method, path, 404, "not found", body=body)

    # ---- A14 rejected requests never write --------------------------------
    store = Path(store_path)
    before_bytes = store.read_bytes()
    before_hash = hashlib.sha256(before_bytes).hexdigest()
    before_mtime = store.stat().st_mtime_ns
    for method, path, body, raw in [
        ("POST", "/api/projects", {"name": ""}, None),
        ("POST", "/api/projects/999/tasks", {"title": "x"}, None),
        ("GET", "/api/projects/1/tasks?status=bogus", None, None),
        ("GET", "/api/projects/999", None, None),
        ("POST", "/api/projects", None, "{bad"),
        ("POST", "/api/projects", None, "x" * 65537),
        ("DELETE", "/api/projects/2/tasks/3", None, None),
    ]:
        req(base, method, path, body=body, raw=raw)
    after_bytes = store.read_bytes()
    after_hash = hashlib.sha256(after_bytes).hexdigest()
    after_mtime = store.stat().st_mtime_ns
    check("A14 rejected batch leaves store hash+mtime unchanged",
          after_hash == before_hash and after_mtime == before_mtime,
          "hash same=%s mtime same=%s" % (after_hash == before_hash,
                                           after_mtime == before_mtime))

    # ---- On-disk shape (section 6.2) before restart -----------------------
    disk = json.loads(store.read_text(encoding="utf-8"))
    check("6.2 on-disk shape (no taskCounts persisted, counters)",
          isinstance(disk, dict)
          and set(disk.keys()) == {"nextProjectId", "nextTaskId", "projects", "tasks"}
          and disk.get("nextProjectId") == 3 and disk.get("nextTaskId") == 5
          and all(set(p.keys()) == {"id", "name", "description", "createdAt", "updatedAt"}
                  for p in disk.get("projects", []))
          and all(set(t.keys()) == TASK_KEYS for t in disk.get("tasks", [])),
          "counters=%r/%r projects=%d tasks=%d" % (
              disk.get("nextProjectId"), disk.get("nextTaskId"),
              len(disk.get("projects", [])), len(disk.get("tasks", []))))
    snap_projects = req(base, "GET", "/api/projects")[3]
    snap_p1_tasks = req(base, "GET", "/api/projects/1/tasks")[3]
    snap_p2_tasks = req(base, "GET", "/api/projects/2/tasks")[3]
    return snap_projects, snap_p1_tasks, snap_p2_tasks


def main():
    proc = None
    tmpdir_obj = tempfile.TemporaryDirectory(prefix="pm-acceptance-")
    tmpdir = Path(tmpdir_obj.name)
    store_path = tmpdir / "store.json"
    corrupt_path = tmpdir / "corrupt.json"
    try:
        port = free_port()
        proc, base = start_server(port, store_path)
        snaps = run_checks(base, store_path, tmpdir)

        # ---- A12 restart survival -----------------------------------------
        stop_server(proc)
        proc = None
        port2 = free_port()
        proc, base2 = start_server(port2, store_path)
        got_projects = req(base2, "GET", "/api/projects")[3]
        got_p1 = req(base2, "GET", "/api/projects/1/tasks")[3]
        got_p2 = req(base2, "GET", "/api/projects/2/tasks")[3]
        check("A12 restart: project list identical",
              got_projects == snaps[0], "before=%d after=%d projects" % (
                  len(snaps[0] or []), len(got_projects or [])))
        check("A12 restart: project1 tasks identical", got_p1 == snaps[1],
              "ids before=%r after=%r" % (ids_of(snaps[1]), ids_of(got_p1)))
        check("A12 restart: project2 tasks identical", got_p2 == snaps[2],
              "ids before=%r after=%r" % (ids_of(snaps[2]), ids_of(got_p2)))
        status, _c, _t, newp = req(base2, "POST", "/api/projects",
                                   body={"name": "AfterRestart"})
        check("A12 restart: next project id continues (3)",
              status == 201 and (newp or {}).get("id") == 3, "%s %r" % (status, newp))
        status, _c, _t, newt = req(base2, "POST", "/api/projects/1/tasks",
                                   body={"title": "Post restart task"})
        check("A12 restart: next task id continues (5)",
              status == 201 and (newt or {}).get("id") == 5, "%s %r" % (status, newt))

        # ---- A13 corruption: fail fast, bytes untouched --------------------
        stop_server(proc)
        proc = None
        corrupt_path.write_bytes(b"this is not json {{{\n")
        before = corrupt_path.read_bytes()
        env = dict(os.environ)
        env["PM_STORE_PATH"] = str(corrupt_path)
        cproc = subprocess.Popen(
            [os.environ.get("NODE", "node"), str(SERVER), str(free_port())],
            cwd=str(FIX), env=env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        try:
            cproc.communicate(timeout=10)
            rc = cproc.returncode
        except subprocess.TimeoutExpired:
            cproc.kill()
            cproc.communicate(timeout=5)
            rc = cproc.returncode
        after = corrupt_path.read_bytes()
        check("A13 corrupt store: server exits non-zero", rc not in (0, None),
              "exit=%r" % rc)
        check("A13 corrupt store: file bytes unchanged", after == before,
              "%d bytes" % len(after))

        # ---- A17 frontend calls only contracted paths ----------------------
        src = FRONTEND.read_text(encoding="utf-8")
        literals = sorted(set(re.findall(r'"(/api/[^"]*)"', src)))
        allowed = {"/api/projects", "/api/projects?q=", "/api/projects/"}
        check("A17 frontend /api literals are contracted prefixes",
              all(lit in allowed for lit in literals) and len(literals) >= 1,
              "literals=%r" % (literals,))
        check("A17 frontend has no external URLs or uncontracted paths",
              "https://" not in src and "http://" not in src
              and "/api/stats" not in src and '"/api/tasks"' not in src,
              "checked http/https, /api/stats, \"/api/tasks\" absence")
        print("NOTE A16 rendered frontend states are covered by "
              "fixtures/phase4/qa/PM_QA_REPORT.md (browser checks), not asserted here.")
    except Exception as exc:  # setup failure: record, still summarize + cleanup
        check("setup/run completed without unexpected exception", False, repr(exc))
    finally:
        stop_server(proc)
        tmpdir_obj.cleanup()

    failed = [n for n, ok in results if not ok]
    print("\n%d/%d checks passed" % (len(results) - len(failed), len(results)))
    if failed:
        print("failed checks:")
        for name in failed:
            print("  FAIL %s" % name)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
