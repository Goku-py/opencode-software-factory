# Backend Delegation Log

- Role: backend-specialist (Phase 2 delegation acceptance test)
- Contract read: `fixtures/fullstack-todo/CONTRACT.md`
- Task received: Implement `backend/server.mjs` (Node >=18, stdlib only, zero dependencies, `node:http`) per contract Backend section, plus serve `frontend/index.html` at `GET /` if present; write this log; verify with `node --check` and live curl checks if shell allows. Owned write scope: `fixtures/fullstack-todo/backend/` only.
- Start (ISO-8601, UTC): 2026-12-16T04:24:34Z
  - Source: `(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')` in PowerShell; same command reported Node `v26.15.0`.
- Files created:
  - `backend/DELEGATION_LOG.md` (this file, written first with start timestamp before implementing)
  - `backend/server.mjs` (Node >=18 stdlib only: `node:http`, `node:fs/promises`, `node:path`, `node:url`; zero dependencies, no `package.json`)
- Checks run (exact, with exit codes):
  1. `node --check backend/server.mjs` (workdir `fixtures/fullstack-todo`) → exit `0` (`node_check_exit=0`); Node `v26.15.0` observed.
  2. Live server test: started `node backend/server.mjs 4187` via PowerShell `Start-Process` (pid `3828`, stdout `listening on http://localhost:4187`, stderr empty), then `curl.exe` checks — every curl exited `0`:
     - `GET /api/health` → `200`, `Content-Type: application/json`, `{"status":"ok"}`
     - `GET /api/todos` → `200`, `[{"id":1,"title":"Buy milk","done":false}]`
     - `POST /api/todos {"title":"Write tests"}` → `201`, `{"id":2,"title":"Write tests","done":false}`
     - `POST /api/todos {"title":""}` → `400`, `{"error":"title is required"}`
     - `POST /api/todos {}` → `400`, `{"error":"title is required"}`
     - `POST /api/todos {not json` (malformed) → `400`, `{"error":"invalid json"}`
     - `POST /api/todos/1/toggle` → `200`, `{"id":1,"title":"Buy milk","done":true}`
     - `POST /api/todos/9999/toggle` → `404`, `{"error":"todo not found"}`
     - `GET /nope` (unknown route) → `404`, `{"error":"not found"}`
     - `GET /` → `200`, `Content-Type: text/html` (frontend file existed by test time; served `../frontend/index.html` relative to `server.mjs`; not claiming integration success — director verifies integration)
     - `GET /api/todos` after mutations → `[{"id":1,"title":"Buy milk","done":true},{"id":2,"title":"Write tests","done":false}]`
     - Server stopped via `Stop-Process`; verified `still_running=false`.
  3. Import audit: `Select-String "^import" backend/server.mjs` showed only `node:` stdlib imports (`node:http`, `node:fs/promises`, `node:path`, `node:url`); `Test-Path backend/package.json` → `False`.
  - Shell was available, so no unavailable-shell fallback was needed.
- Blockers verbatim: none
- End (ISO-8601, UTC): 2026-12-16T04:25:08Z

## Fix round (2026-12-16)

- Scope: `backend/server.mjs` only; no contract response shapes/statuses changed for existing cases; title trimming unchanged.
- Start (ISO-8601, UTC): 2026-12-16T04:29:56Z
- Changes:
  1. Body cap: `MAX_BODY_BYTES = 64 * 1024`. `readBody` stops accumulating once the cap is exceeded (draining/discarding the rest without storing it), rejects with code `PAYLOAD_TOO_LARGE`; `POST /api/todos` and toggle respond `413 {"error":"payload too large"}` (`application/json`, no stack trace).
  2. Toggle ID: replaced `Number(...)` coercion with canonical check `/^\d+$/` plus `String(Number(rawId)) === rawId`; non-canonical ids (`01`, `1.0`, `1e0`, `-1`, `abc`) fall through to `404 {"error":"todo not found"}`.
- Checks run (exact, with exit codes):
  1. `node --check backend/server.mjs` → exit `0` (`node_check_exit=0`).
  2. Live test: started `node backend/server.mjs 4188` from `fixtures/fullstack-todo` via PowerShell `Start-Process` (pid `11376`, stdout `listening on http://localhost:4188`, stderr empty), then `curl.exe` — every curl exited `0`:
     - `GET /api/health` (before) → `200`, `{"status":"ok"}`
     - `POST /api/todos {"title":"Fix round"}` → `201`, `{"id":2,"title":"Fix round","done":false}`
     - `POST /api/todos/01/toggle` → `404`, `{"error":"todo not found"}`
     - `POST /api/todos/1e0/toggle` → `404`, `{"error":"todo not found"}`
     - `POST /api/todos/1.0/toggle` → `404`, `{"error":"todo not found"}`
     - `POST /api/todos/-1/toggle` → `404`, `{"error":"todo not found"}`
     - `POST /api/todos/abc/toggle` → `404`, `{"error":"todo not found"}`
     - `POST /api/todos/1/toggle` (canonical sanity) → `200`, `{"id":1,"title":"Buy milk","done":true}`
     - Oversized garbage: 200000-byte file (`big_file_bytes=200000`, > 64 KiB), `curl --data-binary` POST to `/api/todos` → `413`, `Content-Type: application/json`, `{"error":"payload too large"}`, curl exit `0` (no hang/crash)
     - `GET /api/health` (after oversized) → `200`, `{"status":"ok"}` (server still alive)
     - `GET /api/todos` final → `[{"id":1,"title":"Buy milk","done":true},{"id":2,"title":"Fix round","done":false}]` (oversized request created no todo)
     - Server stopped via `Stop-Process`; verified `still_running=false`.
- Blockers verbatim: none
- End (ISO-8601, UTC): 2026-12-16T04:30:14Z

## Phase 3 review fix L2 (2026-12-16)

- Scope: `fixtures/fullstack-todo/backend/` only. Director task: bind explicitly to loopback; change nothing else (no contract shapes/statuses/behavior changes).
- Change: `backend/server.mjs` line 182: `server.listen(port, () => {` → `server.listen(port, "127.0.0.1", () => {` (previously no host, binding all interfaces; unauthenticated state-changing POSTs were LAN-reachable).
- Checks run (exact, with exit codes):
  1. `node --check fixtures/fullstack-todo/backend/server.mjs` → exit `0` (no output).
  2. Grep `server\.listen` in `backend/server.mjs` → 1 match, line 182: `server.listen(port, "127.0.0.1", () => {`.
  3. Server not run: shell deny-by-default except `node --check *` per task constraints; director re-verifies via integration test. Integration NOT_TESTED by this specialist.
- Blockers verbatim: none. Note: a chained shell command (`node --check ...; echo EXIT:$LASTEXITCODE`) was permission-denied; the plain allowed `node --check` form succeeded with exit 0.
- End (date): 2026-12-16 (precise time not obtained — only `node --check` shell permitted, no clock command allowed).
