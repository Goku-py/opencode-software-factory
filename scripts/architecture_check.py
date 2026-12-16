#!/usr/bin/env python3
"""Deterministic architecture enforcement for the fullstack-todo fixture.

Executable policies — parsed constructs, not substring presence (Step-10 re-review H1):
  A1 backend imports are node-stdlib only (static + dynamic import()/require() scanned; empty list fails; child_process anywhere fails)
  A2 every server.listen(...) call binds host "127.0.0.1" as its host argument (parsed call args)
  A3 body cap: MAX_BODY_BYTES defined as 64*1024 AND used in a size comparison
  A4 frontend references no external URLs/scripts/styles/@import (incl. protocol-relative)
  A5 frontend uses no innerHTML/outerHTML/insertAdjacentHTML/eval/new Function/document.write
  A6 frontend /api/ refs match contract endpoint shapes exactly (digits included; /api/todos2 fails)
  A7 hygiene: no console.log in frontend; at most the startup log in backend
Usage: python scripts/architecture_check.py [--root <dir>]
Exit 1 if any policy fails.
"""
import re, sys
from pathlib import Path

fails = []
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok: fails.append(name)

def main():
    args = sys.argv[1:]
    root = Path(args[args.index("--root") + 1]).resolve() if "--root" in args else Path(__file__).resolve().parent.parent
    srv = root / "fixtures" / "fullstack-todo" / "backend" / "server.mjs"
    fe = root / "fixtures" / "fullstack-todo" / "frontend" / "index.html"
    check("fixture files exist", srv.is_file() and fe.is_file(), f"root={root}")
    if not (srv.is_file() and fe.is_file()):
        print("ABORT missing fixture files"); return 1
    s, f = srv.read_text(encoding="utf-8"), fe.read_text(encoding="utf-8")

    # A1: static + dynamic module specifiers, all node:, non-empty, no child_process token anywhere
    specs = [a or b for a, b in re.findall(r"(?:from|import)\s+['\"]([^'\"]+)['\"]|import\s+['\"]([^'\"]+)['\"]", s)]
    dyn = re.findall(r"(?:import|require)\s*\(\s*['\"]([^'\"]+)['\"]", s)
    allspecs = specs + dyn
    check("A1 backend imports node-stdlib only (static+dynamic), no child_process",
          len(allspecs) > 0 and all(x.startswith("node:") for x in allspecs) and "child_process" not in s,
          f"specs={allspecs}")

    # A2: parse every .listen(...) call; each must include host arg "127.0.0.1"
    listens = re.findall(r"\.listen\((.*?)\)\s*(?:,|;|\{)", s, re.S)
    def host_ok(call):
        return '"127.0.0.1"' in call or "'127.0.0.1'" in call
    check("A2 every listen() binds 127.0.0.1 host arg", len(listens) >= 1 and all(host_ok(c) for c in listens),
          f"listen_calls={len(listens)} hosts_ok={[host_ok(c) for c in listens]}")

    # A3: cap defined as 64*1024 AND compared against accumulated size
    defined = re.search(r"MAX_BODY_BYTES\s*=\s*64\s*\*\s*1024", s) is not None
    used = re.search(r"(?:total|size|length|received|bytes)[^;\n]{0,40}>\s*MAX_BODY_BYTES|MAX_BODY_BYTES\s*<", s) is not None
    check("A3 body cap defined (64*1024) and enforced in comparison", defined and used,
          f"defined={defined} used={used}")

    check("A4 frontend no external URLs/scripts/styles/@import/protocol-relative",
          not re.search(r"https?://|<script[^>]*\ssrc\s*=|<link\b|@import\s+(?:url\s*\()?\s*['\"]?\s*(?:https?:)?//|src\s*=\s*['\"]//", f, re.I))
    check("A5 frontend no innerHTML/outerHTML/insertAdjacentHTML/eval/new Function/document.write",
          not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|eval\s*\(|new\s+Function|document\.write", f))
    refs = sorted(set(re.findall(r"/api/[A-Za-z0-9_/]*", f)))
    def ref_ok(r):
        return r in {"/api/todos", "/api/todos/", "/api/stats"} or re.fullmatch(r"/api/todos/[^/]+/toggle", r) is not None
    check("A6 frontend /api refs match contract shapes exactly", bool(refs) and all(ref_ok(r) for r in refs), f"refs={refs}")
    check("A7 hygiene: frontend console.log=0, backend <=1 (startup)",
          f.count("console.log") == 0 and s.count("console.log") <= 1,
          f"frontend={f.count('console.log')} backend={s.count('console.log')}")

    print(f"\n{'ARCHITECTURE OK' if not fails else 'ARCHITECTURE VIOLATIONS: ' + ', '.join(fails)}")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
