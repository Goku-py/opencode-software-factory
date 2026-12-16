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

## Phase 4 F1 — `GET /api/stats` (2026-12-16)

- Role: backend-specialist (functional test, Phase 4, Flow F1: Architect ADR complete prerequisite)
- Task received: Add ONE new contracted endpoint `GET /api/stats` to `fixtures/fullstack-todo/backend/server.mjs`; all existing contract behavior unchanged; unknown methods on `/api/stats` → `404 {"error":"not found"}`; verify with `node --check` only (do NOT run the server — director smoke-tests); append this Phase 4 section; create `fixtures/phase4/backend/BACKEND_NOTES.md`. Owned trees: `fixtures/fullstack-todo/backend/`, `fixtures/phase4/backend/`. No delegation.
- Prerequisite artifacts read: `fixtures/phase4/architecture/ARCHITECTURE.md` (F1 chain Architect → Frontend + Backend → QA; backend owns `fixtures/phase4/backend/`), `fixtures/fullstack-todo/CONTRACT.md`, existing `backend/server.mjs`, existing this log.
- Start (date): 2026-12-16 (precise time not obtained — only `node --check` shell permitted, no clock command allowed; date-only, as permitted by dispatch)
- Endpoint design note:
  - Added a `GET`-only branch for pathname `/api/stats` immediately after `GET /api/todos`, responding via the existing `sendJson` helper (`200`, `application/json`).
  - Body computed live at request time from the in-memory `todos` array (never cached/stored): `total = todos.length`, `done = todos.reduce(count of todo.done)`, `pending = total - done`. Exactly `{"total":<n>,"done":<n>,"pending":<n>}`.
  - Unknown methods on `/api/stats` (POST/PUT/PATCH/DELETE/…): skip the GET-only branch and fall through to the existing unmatched-route fallthrough (`req.resume()` drain, then `404 {"error":"not found"}`) — no new `405`, consistent with the router.
  - Trailing-slash normalization already in the router applies (`/api/stats/` → `/api/stats`), consistent with other routes.
  - Unchanged (inspected, not altered): all existing endpoints/statuses/error shapes, 64 KiB body cap (`413 {"error":"payload too large"}`), malformed-JSON `400 {"error":"invalid json"}`, canonical toggle IDs, loopback bind `server.listen(port, "127.0.0.1", ...)`, stdlib-only/no new imports.
- Files created/modified:
  - Modified: `fixtures/fullstack-todo/backend/server.mjs` (added the `GET /api/stats` branch only)
  - Modified: `fixtures/fullstack-todo/backend/DELEGATION_LOG.md` (this Phase 4 section appended)
  - Created: `fixtures/phase4/backend/BACKEND_NOTES.md` (new endpoint contract documentation)
- Checks run (exact, with exit codes):
  1. `node --check fixtures/fullstack-todo/backend/server.mjs` (single clean command) → exit `0`, no output.
  2. Server NOT run: shell deny-by-default except `node --check *` per task constraints; director smoke-tests integration. Runtime behavior of `/api/stats` NOT_TESTED by this specialist — no integration success claimed.
- Blockers verbatim: none
- End (date): 2026-12-16 (precise time not obtained — only `node --check` shell permitted, no clock command allowed)

## Phase 5 — Database migration safety review (2026-12-16)

- Role: backend-specialist (Phase 5 functional test, capability: database migration safety, NEW repo skill)
- Skill loaded: **yes** — skill `database-migration-safety` (exact ID) loaded via the skill tool before writing the artifact; its 7-step procedure and hard rules applied.
- Task received: Write `fixtures/phase4/backend/MIGRATION_SAFETY.md`: migration safety review for hypothetical-but-concrete change "add optional due_date column to todos, backfill from created date +7d, then put title under NOT NULL with length check <=200 chars"; follow skill procedure (blast radius from CONTRACT.md + server.mjs current in-memory model, expand/backfill/contract steps with compatibility windows, rollback per step, verification gate with exact checks, destructive-step authorization flag). No code changes to server.mjs. Append this Phase 5 section to this log. Owned trees only.
- Start (date): 2026-12-16 (date-only, as permitted by dispatch; precise time not obtained — only `node --check` shell permitted)
- Evidence read: `fixtures/fullstack-todo/CONTRACT.md`, `fixtures/fullstack-todo/backend/server.mjs` (in-memory `todos` at line 9: `[{id:1,title:'Buy milk',done:false}]`, `nextId=2`; title validation lines 71-76 non-empty only, no length limit; `GET /api/todos` returns raw objects line 118), grep `due_date|created|title` over `fixtures/fullstack-todo/` (no `due_date`/`created` data field exists; frontend reads `todo.title` only).
- Artifact summary (`fixtures/phase4/backend/MIGRATION_SAFETY.md`):
  - §1 Change + blast radius grounded in the evidence above (writers `POST /api/todos`/`toggle`, readers `GET /api/todos`/`/api/stats`/frontend; no DB/schema/persistence exists today; volume = 1-row seed; lock risk flagged as measure-on-copy).
  - §2 Rollback plan per step, stated before the forward plan (skill step 5): column-drop data-loss caveat, backfill stop/null-out-only-touched-rows, constraint-removal sequencing, explicitly-irreversible items named.
  - §3 Destructive-step authorization flag: `⛔ AUTHORIZATION_REQUIRED — NOT APPROVED` — NOT NULL/length narrowing, any truncate/delete remediation, drops, and backfill overwrites require explicit human authorization via the Factory Director; nothing self-approved.
  - §4 Forward plan: Expand (nullable `due_date`, dual-shape code, ≥1-release compatibility window) → Backfill (id-range batches, `due_date IS NULL` guard, resumable/idempotent, per-batch counts) → Pre-contract validation (zero NULL/blank/>200 titles required) → Contract in a separate release (NOT NULL + `CHECK length(title) <= 200`, matching API validation; cleanup later after log proof). `due_date` stays optional/NULLable throughout.
  - §5 Verification gate: Gates A–D with exact SQL/HTTP checks (introspection, row-count/id identity, per-batch counts, `due_date = created_at + 7d` correctness, violating-title counts = 0, `node --check`, health/todos/stats, 200- vs 201-char POST, toggle) — all marked NOT_TESTED by this review (no migration run, no server started, review-only).
  - §1.4 open questions flagged as execution blockers: no `created` date exists in the current model (backfill source undefined), violating-title remediation policy undecided, no contracted 400 shape for >200-char titles, `due_date` type/timezone/client-supply semantics unspecified.
- Files created/modified:
  - Created: `fixtures/phase4/backend/MIGRATION_SAFETY.md` (review artifact only)
  - Modified: `fixtures/fullstack-todo/backend/DELEGATION_LOG.md` (this Phase 5 section appended)
  - NOT modified: `fixtures/fullstack-todo/backend/server.mjs` (per task; no code changes)
- Checks run (exact, with exit codes):
  1. Skill load: skill tool `database-migration-safety` → loaded successfully (procedure + hard rules returned).
  2. `node --check fixtures/fullstack-todo/backend/server.mjs` (single clean command, file unchanged by this phase) → exit `0`, no output.
  3. Server NOT run and no migration executed: review-only task, no DB exists in the fixture; all §5 gate checks are NOT_TESTED by this specialist — no integration success claimed. Director verifies.
- Blockers verbatim: none for this review artifact. Execution blockers recorded in MIGRATION_SAFETY.md §1.4/§3 (missing `created_at` backfill source, remediation/contract-amendment decisions, destructive-step authorization) — not blockers to delivering the review.
- End (date): 2026-12-16 (date-only, as permitted by dispatch)

## Phase 5 — Database engineering / DB selection record (2026-12-16)

- Role: backend-specialist (Phase 5 functional test, capability: database-engineering, NEW repo skill)
- Skill loaded: **yes** — skill `database-engineering` (exact ID, dir `.opencode/skills/database-engineering`) loaded via the skill tool before writing the artifact; its 8-step procedure and hard rules applied.
- Task received: Write `fixtures/phase4/backend/DB_SELECTION.md` — database selection record for evolving the todo fixture from in-memory to persisted storage. Apply the skill: data relationships/transactions/consistency/query patterns from `CONTRACT.md` + `server.mjs` current code; compare options (single relational DB single-node / embedded SQLite / document NoSQL / sharded cluster) in a trade-off table; REJECT sharding/NoSQL-for-relations with justification if warranted (premature-complexity negative case); state transaction+concurrency guarantees to enforce in DB constraints (canonical IDs, title non-blank); caching/queue/replica evaluation (adopt only if justified — likely reject with reasons); persistence/migration path referencing `database-migration-safety` skill. No code changes to `server.mjs`. Append this Phase 5 section to this log. Owned trees only.
- Start (date): 2026-12-16 (date-only, as permitted by dispatch; precise time not obtained — only `node --check` shell permitted)
- Evidence read: `fixtures/fullstack-todo/CONTRACT.md` (Backend endpoints; in-memory seed explicitly fine; zero-dep/stdlib constraint line 4), `fixtures/fullstack-todo/backend/server.mjs` (model lines 9-10 `todos=[{id:1,title:'Buy milk',done:false}], nextId=2`; title app-check lines 71-76; raw-object list line 118; stats lines 122-126; canonical-ID check lines 145-147; toggle flip line 152; loopback bind line 188), `fixtures/phase4/backend/MIGRATION_SAFETY.md` (prior Phase 5 review: no DB/`created_at` today, expand/backfill/contract path, §3 `AUTHORIZATION_REQUIRED` flag), `fixtures/phase4/backend/BACKEND_NOTES.md` (stats invariant `total === done + pending`).
- Artifact summary (`fixtures/phase4/backend/DB_SELECTION.md`):
  - §1 Decision: **selected embedded SQLite (single-file, single-node, single-process relational; STRICT, WAL)** for the first persisted step, subject to §8 `node:sqlite` availability gate (NOT_TESTED); **runner-up/deferred** single-node server relational (designated A→B same-SQL successor); **rejected** document NoSQL and sharded cluster.
  - §2 Data-first model: single `Todo{id,title,done}` entity; **no relationships today** (future User/List 1:N, Tag M:N would strengthen relational choice); access patterns Q1 list-all ordered, Q2 insert-returning, Q3 PK toggle, Q4 global stats aggregate — Q1/Q4 are global queries, which decides §4.1.
  - §3 Trade-off table across the four options on relationship/query fit, transactions/constraints, consistency, scaling path, backup/HA, operability/cost, zero-dep fit; runner-up server-relational documented with why it lost for step one (operability/cost/no measured need).
  - §4 Rejections: sharding = premature-complexity negative case (skill step 6 — nothing measured, no sharding key keeps global Q1/Q4 shard-local, distributed tx/IDs/scatter-gather bought for a 1-row seed); document NoSQL rejected for fixed relational shape, SQL aggregates, app-racy invariants, future-relations denormalization (hard rules 1-2).
  - §5 DB-enforced guarantees (skill steps 2/7/8): PK `CHECK(id>0)` DB-generated never-reused IDs alongside unchanged canonical-router 404 semantics; `title NOT NULL CHECK(length(trim(title))>0)` (no ≤200 invented — that stays gated in MIGRATION_SAFETY); `done` domain check; single-statement atomic toggle (`UPDATE … 1-done … RETURNING`/same-tx re-read, 0 rows → `404 {"error":"todo not found"}`) and DB-id insert; one-statement stats snapshot preserving `total===done+pending`; explicit `ORDER BY id`; whitelisting serializer; per-use-case isolation (no global serializable); durability targets (WAL/`synchronous=FULL` starting point/`busy_timeout`+bounded retry) all NOT_TESTED.
  - §6 Cache/queue/replicas all **rejected for now** with skill adoption tests (steps 4-6): cache would stale-break read-your-writes/stats invariant; queue has no async consumer and would break synchronous contract; replicas need measured saturation + staleness-tolerance contract amendment (replica requirement = A→B trigger).
  - §7 Persistence/migration path referencing `database-migration-safety`: disposable-copy pre-flight → schema-creation as separate change (seed `id=1` preserved, DB sequence from 2) → storage swap behind unchanged contract shapes → compatibility window with explicit post-cutover-write data-loss-on-rollback decision → future evolution via MIGRATION_SAFETY expand/backfill/contract + §3 authorization flag; backup/restore rehearsal required before cutover declared done.
  - §8 NOT_TESTED/gates: `node:sqlite` availability under target Node v26 (fallback = runner-up B via director decision, never silent dependency); concurrent-writer constraint tests on disposable copy; durability/backup evidence; revisit triggers require measurement (SQLITE_BUSY rate, Q1-Q4 latency vs SLO, volume, instance count, HA/RPO/RTO).
- Files created/modified:
  - Created: `fixtures/phase4/backend/DB_SELECTION.md` (selection record only)
  - Modified: `fixtures/fullstack-todo/backend/DELEGATION_LOG.md` (this Phase 5 DB-selection section appended)
  - NOT modified: `fixtures/fullstack-todo/backend/server.mjs` (per task; no code changes)
- Checks run (exact, with exit codes):
  1. Skill load: skill tool `database-engineering` (exact ID) → loaded successfully (8-step procedure + hard rules returned).
  2. `node --check fixtures/fullstack-todo/backend/server.mjs` (single clean command, file unchanged by this phase) → exit `0`, no output.
  3. Server NOT run and no database/migration created: record-only task; all runtime/DB claims in DB_SELECTION.md §5/§7/§8 marked NOT_TESTED by this specialist — no integration success claimed. Director verifies.
- Blockers verbatim: none for this selection record. Execution blockers recorded in DB_SELECTION.md §8/§9 (`node:sqlite` availability gate; cutover data-loss-window/backup decision; MIGRATION_SAFETY §1.4/§3 items) — not blockers to delivering the record.
- End (date): 2026-12-16 (date-only, as permitted by dispatch)
