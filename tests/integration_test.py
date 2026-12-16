#!/usr/bin/env python3
"""Director-run integration test for fixtures/fullstack-todo (see ../fixtures/fullstack-todo/CONTRACT.md).

Starts the backend on a test port (unless TODO_API_BASE is set), then verifies the API
contract and that the served frontend references the contracted endpoints.
Exit 0 = all checks pass; exit 1 = at least one check failed (failure is reported, never masked).
"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures" / "fullstack-todo"
PORT = int(os.environ.get("TODO_TEST_PORT", "43173"))
BASE = os.environ.get("TODO_API_BASE", f"http://127.0.0.1:{PORT}")
results = []

def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())

def req(method, path, body=None, raw=None):
    data = raw.encode() if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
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
        if not server.is_file():
            return finish()
        proc = subprocess.Popen([os.environ.get("NODE", "node"), str(server), str(PORT)],
                                cwd=str(FIX), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        deadline = time.time() + 15
        up = False
        while time.time() < deadline:
            try:
                s, _, _ = req("GET", "/api/health")
                up = s == 200
                break
            except Exception:
                time.sleep(0.3)
        check("backend starts and answers /api/health", up)
        if not up and proc.poll() is not None:
            print(proc.stdout.read() if proc.stdout else "")
    try:
        s, ct, b = req("GET", "/api/health")
        check("GET /api/health shape", s == 200 and json.loads(b) == {"status": "ok"}, f"{s} {b.strip()}")
        s, ct, b = req("GET", "/api/todos")
        todos = json.loads(b) if s == 200 else []
        check("GET /api/todos shape", s == 200 and ct == "application/json" and isinstance(todos, list)
              and len(todos) >= 1 and all(set(t) == {"id", "title", "done"} for t in todos), f"{s} n={len(todos) if isinstance(todos, list) else '?'}")
        s, _, b = req("POST", "/api/todos", {"title": "integration probe"})
        created = json.loads(b) if s == 201 else {}
        check("POST /api/todos creates", s == 201 and created.get("title") == "integration probe" and created.get("done") is False, f"{s} {b.strip()}")
        s, _, b = req("POST", "/api/todos", {"title": "  "})
        check("POST empty title -> 400 contract error", s == 400 and json.loads(b) == {"error": "title is required"}, f"{s} {b.strip()}")
        tid = created.get("id", 1)
        s, _, b = req("POST", f"/api/todos/{tid}/toggle")
        check("POST toggle flips done", s == 200 and json.loads(b).get("done") is True, f"{s} {b.strip()}")
        s, _, b = req("POST", "/api/todos/999999/toggle")
        check("POST toggle unknown id -> 404 contract error", s == 404 and json.loads(b) == {"error": "todo not found"}, f"{s} {b.strip()}")
        s, _, b = req("POST", "/api/todos", raw="{not json")
        check("malformed JSON -> 400 invalid json", s == 400 and json.loads(b) == {"error": "invalid json"}, f"{s} {b.strip()}")
        s, _, b = req("GET", "/api/nope")
        check("unknown route -> 404 contract error", s == 404 and json.loads(b) == {"error": "not found"}, f"{s} {b.strip()}")
        s, ct, b = req("GET", "/")
        check("GET / serves frontend HTML referencing contract endpoints",
              s == 200 and "text/html" in ct and "/api/todos" in b and "<form" in b.lower(), f"{s} {ct}")
    except Exception as e:
        check("requests complete without exception", False, repr(e))
    finally:
        if proc is not None:
            proc.terminate()
            try: proc.wait(timeout=5)
            except Exception: proc.kill()
    return finish()

def finish():
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
