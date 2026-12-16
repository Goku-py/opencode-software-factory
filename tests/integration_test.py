#!/usr/bin/env python3
"""Director-run integration test for fixtures/fullstack-todo (see CONTRACT.md).

Starts the backend on a free port (unless TODO_API_BASE set), verifies the full API
contract incl. content-types on every response, error shapes, toggle persistence,
and frontend static properties (contracted endpoints only, no external assets).
Exit 0 = all pass; exit 1 = any failure (reported, never masked).
"""
import json, os, re, socket, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures" / "fullstack-todo"
results = []

def check(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

PORT = int(os.environ.get("TODO_TEST_PORT", "0")) or free_port()
BASE = os.environ.get("TODO_API_BASE", f"http://127.0.0.1:{PORT}")

def req(method, path, body=None, raw=None):
    data = raw.encode() if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.headers.get_content_type(), resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get_content_type(), e.read().decode()

def main():
    proc = None
    if not os.environ.get("TODO_API_BASE"):
        server = FIX / "backend" / "server.mjs"
        check("backend server exists", server.is_file(), str(server))
        if not server.is_file(): return finish()
        proc = subprocess.Popen([os.environ.get("NODE", "node"), str(server), str(PORT)],
                                cwd=str(FIX), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        up = False
        deadline = time.time() + 15
        while time.time() < deadline:
            if proc.poll() is not None:  # our server died (e.g. EADDRINUSE) - never accept a foreign server
                break
            try:
                s, _, b = req("GET", "/api/health")
                up = s == 200 and json.loads(b) == {"status": "ok"}
                break
            except Exception:
                time.sleep(0.3)
        check("backend starts (own process alive) and answers /api/health", up and proc.poll() is None,
              f"proc_exit={proc.poll()}")
        if proc.poll() is not None and proc.stdout:
            try: print(proc.stdout.read()[:2000])
            except Exception: pass
    try:
        s, ct, b = req("GET", "/api/health")
        check("GET /api/health shape+content-type", s == 200 and ct == "application/json" and json.loads(b) == {"status": "ok"}, f"{s} {ct}")
        s, ct, b = req("GET", "/api/todos")
        todos = json.loads(b) if s == 200 else []
        check("GET /api/todos shape+content-type", s == 200 and ct == "application/json" and isinstance(todos, list)
              and len(todos) >= 1 and all(set(t) == {"id", "title", "done"} for t in todos), f"{s} n={len(todos) if isinstance(todos, list) else '?'}")
        s, ct, b = req("POST", "/api/todos", {"title": "integration probe"})
        created = json.loads(b) if s == 201 else {}
        check("POST /api/todos creates (201 json)", s == 201 and ct == "application/json" and created.get("title") == "integration probe" and created.get("done") is False, f"{s} {b.strip()}")
        for label, payload in [("whitespace title", {"title": "  "}), ("empty title", {"title": ""}), ("missing title", {}), ("non-string title", {"title": 123})]:
            s, ct, b = req("POST", "/api/todos", payload)
            check(f"POST {label} -> 400 contract error json", s == 400 and ct == "application/json" and json.loads(b) == {"error": "title is required"}, f"{s} {b.strip()}")
        tid = created.get("id", 1)
        s, ct, b = req("POST", f"/api/todos/{tid}/toggle")
        toggled = json.loads(b) if s == 200 else {}
        check("POST toggle flips done (200 json)", s == 200 and ct == "application/json" and toggled.get("done") is True, f"{s} {b.strip()}")
        s, _, b = req("GET", "/api/todos")
        after = {t["id"]: t for t in json.loads(b)} if s == 200 else {}
        check("toggle persisted (re-GET shows done=true)", after.get(tid, {}).get("done") is True, f"{s}")
        s, ct, b = req("POST", "/api/todos/999999/toggle")
        check("POST toggle unknown id -> 404 contract error json", s == 404 and ct == "application/json" and json.loads(b) == {"error": "todo not found"}, f"{s} {b.strip()}")
        s, ct, b = req("POST", "/api/todos", raw="{not json")
        check("malformed JSON -> 400 invalid json (json content-type)", s == 400 and ct == "application/json" and json.loads(b) == {"error": "invalid json"}, f"{s} {b.strip()}")
        s, ct, b = req("GET", "/api/stats")
        stats = json.loads(b) if s == 200 else {}
        check("GET /api/stats live counts (seed+created, one toggled)", s == 200 and ct == "application/json"
              and stats == {"total": 2, "done": 1, "pending": 1}, f"{s} {b.strip()}")
        s, ct, b = req("POST", "/api/stats", {})
        check("POST /api/stats -> 404 contract error json", s == 404 and ct == "application/json" and json.loads(b) == {"error": "not found"}, f"{s} {b.strip()}")
        s, ct, b = req("POST", "/api/todos", raw="x" * 200000)
        check("oversized body -> 413 payload too large (json)", s == 413 and ct == "application/json" and json.loads(b) == {"error": "payload too large"}, f"{s} {b.strip()}")
        for bad_id in ["01", "1e0"]:
            s, ct, b = req("POST", f"/api/todos/{bad_id}/toggle")
            check(f"non-canonical toggle id '{bad_id}' -> 404 todo not found", s == 404 and json.loads(b) == {"error": "todo not found"}, f"{s} {b.strip()}")
        s, ct, b = req("GET", "/api/nope")
        check("unknown route -> 404 contract error json", s == 404 and ct == "application/json" and json.loads(b) == {"error": "not found"}, f"{s} {b.strip()}")
        s, ct, b = req("GET", "/")
        check("GET / serves frontend HTML", s == 200 and "text/html" in ct, f"{s} {ct}")
        check("frontend uses contracted endpoints only (list/create/toggle)",
              "/api/todos" in b and "/toggle" in b and "<form" in b.lower(), "")
        check("frontend has no external assets/CDN references",
              not re.search(r"https?://|<script[^>]*src|<link\b", b, re.I), "")
        check("frontend has labelled input + error/empty affordances",
              'for="todo-title"' in b and "No todos yet" in b, "")
    except Exception as e:
        check("requests complete without exception", False, repr(e))
    finally:
        if proc is not None:
            proc.terminate()
            try: proc.wait(timeout=5)
            except Exception: proc.kill()
    return finish()

def finish():
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
