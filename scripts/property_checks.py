#!/usr/bin/env python3
"""Seeded property-based checks over the live todo API (stdlib only, no hypothesis dep).

Properties (seeded RNG, deterministic):
  P1 create->list: every successfully created todo appears in GET /api/todos with same title
  P2 toggle involution: toggling a todo twice restores done=false; once sets done=true
  P3 stats consistency: GET /api/stats totals always equal list-derived counts
  P4 validation: invalid titles (empty/whitespace/missing/non-string/overlong handled) never create
  P5 id uniqueness/monotonicity across creates
Exit 1 on any property failure. NOTE: P4 overlong (>64KiB body) is checked at transport level via raw body.
"""
import json, random, socket, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures" / "fullstack-todo"
fails = []
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok: fails.append(name)

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

PORT = free_port()
BASE = f"http://127.0.0.1:{PORT}"

def req(method, path, body=None, raw=None):
    data = raw.encode() if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

def main():
    rng = random.Random(42)
    proc = subprocess.Popen(["node", "backend/server.mjs", str(PORT)], cwd=FIX,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        deadline = time.time() + 15
        while time.time() < deadline and proc.poll() is None:
            try:
                s, _ = req("GET", "/api/health")
                if s == 200: break
            except Exception: time.sleep(0.3)
        check("server starts (own process)", proc.poll() is None)

        created = {}  # id -> title
        p1_ok = p2_ok = p3_ok = p4_ok = True
        cov = {"create": 0, "toggle": 0, "stats": 0, "invalid": 0}
        last_id = 0; mono_ok = True
        invalids = [{"title": ""}, {"title": "   "}, {}, {"title": 123}, {"title": None}, {"nope": 1}]
        for i in range(30):
            op = rng.choice(["create", "create", "toggle", "invalid", "stats"])
            cov["create" if op == "create" else op] = cov.get("create" if op == "create" else op, 0) + 1 if op in cov else cov.get(op, 0)
            if op == "create":
                title = f"prop-{rng.randrange(10**6)}"
                s, b = req("POST", "/api/todos", {"title": title})
                if s != 201: p1_ok = False; continue
                t = json.loads(b); created[t["id"]] = title
                if not (t["id"] > last_id): mono_ok = False
                last_id = max(last_id, t["id"])
                s2, b2 = req("GET", "/api/todos")
                lst = {x["id"]: x["title"] for x in json.loads(b2)} if s2 == 200 else {}
                if lst.get(t["id"]) != title: p1_ok = False
            elif op == "toggle" and created:
                tid = rng.choice(list(created))
                s1, b1 = req("POST", f"/api/todos/{tid}/toggle")
                s2, b2 = req("POST", f"/api/todos/{tid}/toggle")
                if not (s1 == 200 and json.loads(b1)["done"] is True and s2 == 200 and json.loads(b2)["done"] is False):
                    p2_ok = False
            elif op == "invalid":
                bad = rng.choice(invalids)
                s, b = req("POST", "/api/todos", bad)
                if s != 400: p4_ok = False
            else:  # stats consistency at every stats op
                s, b = req("GET", "/api/stats"); st = json.loads(b) if s == 200 else {}
                s2, b2 = req("GET", "/api/todos"); lst = json.loads(b2) if s2 == 200 else []
                if not (st.get("total") == len(lst) and st.get("done") == sum(1 for x in lst if x["done"])
                        and st.get("pending") == sum(1 for x in lst if not x["done"])):
                    p3_ok = False
        # final explicit stats check (not only during ops)
        s, b = req("GET", "/api/stats"); st = json.loads(b) if s == 200 else {}
        s2, b2 = req("GET", "/api/todos"); lst = json.loads(b2) if s2 == 200 else []
        if not (st.get("total") == len(lst) and st.get("done") == sum(1 for x in lst if x["done"])):
            p3_ok = False
        print(f"coverage: {cov} (seeded 30 ops)")
        check("P1 create->list visibility (30 seeded ops)", p1_ok)
        check("P2 toggle involution (toggle twice restores)", p2_ok and cov["toggle"] >= 3, f"toggle_ops={cov['toggle']}")
        check("P3 stats consistency (every stats op + final)", p3_ok and cov["stats"] >= 3, f"stats_ops={cov['stats']}")
        check("P4 invalid titles always 400, never create", p4_ok)
        s, b = req("GET", "/api/todos"); ids = [x["id"] for x in json.loads(b)] if s == 200 else []
        check("P5 ids unique AND monotonic in creation order", len(ids) == len(set(ids)) and mono_ok and cov["create"] >= 5,
              f"n={len(ids)} creates={cov['create']} mono={mono_ok}")
        s, b = req("POST", "/api/todos", raw="x" * 200000)
        check("P4b oversized body -> 413", s == 413, f"{s} {b.strip()}")
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except Exception: proc.kill()
    print(f"\n{'PROPERTIES HOLD' if not fails else 'PROPERTY FAILURES: ' + ', '.join(fails)}")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
