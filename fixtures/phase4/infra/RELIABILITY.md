# Reliability Plan — Todo Fixture Backend (platform-ops)

- **Date:** 2026-12-16 (date-only; no clock tool was used in this session)
- **Owner surface:** `fixtures/phase4/infra/*` (platform-ops). This is a **plan artifact only** —
  no infra code, server code, workflow, or config was changed by this task.
- **Skill applied:** `reliability-engineering` — **loaded via the skill tool in this session**
  (procedure: failure-mode inventory first; timeouts on every wait; bounded retries only with
  idempotency analysis; defined graceful degradation; bounds/backpressure on every buffer;
  monitoring tied to user impact; reversible deployment/rollback; fault-injection verification
  with unexecuted paths labeled **NOT_TESTED**).
- **Status:** PLAN ONLY. Every runtime/deployed behavior below that was not executed in this
  task is labeled **NOT_TESTED**. Nothing here claims the fixture is production-ready.
- **Sources read (current state, before writing):**
  - `fixtures/fullstack-todo/backend/server.mjs` (192 lines) — loopback bind `:188`, 64 KiB body
    cap `:20`, in-memory store `:9-10`, `GET /api/stats` `:122-126`, error handlers `:160-186`.
  - `fixtures/fullstack-todo/CONTRACT.md` (27 lines) — routes `:9-15`, Node stdlib-only runtime `:4`.
  - `fixtures/phase4/security/SECURITY.md` — finding **F2** (unbounded growth) at §2, `:60-65`;
    positive controls (body cap, generic errors) at §3, `:105-118`.
  - `docs/RECOVERY.md` (66 lines) — sandbox-only rule `:3-7`, rollback `:33-41`, partial-install
    procedure `:43-55`.
  - `fixtures/phase4/infra/CI_PLAN.md` — existing pipeline/rollback plan this document complements.
  - Grep evidence: `timeout|requestTimeout|headersTimeout|keepAlive|setTimeout` over
    `server.mjs` = **no matches**; `fetch(|AbortController|timeout|retry` over the frontend =
    3 fetch calls only (`index.html:188, 216/218, 253/266` across log citations), **no**
    AbortController, timeout, or retry logic.

## 1. Failure-mode inventory (per dependency, first — per skill step 1)

**There are no external dependencies today.** The server imports only Node stdlib
(`node:http`, `node:fs/promises`, `node:path`, `node:url` — `server.mjs:1-4`); there is no
database, queue, cache, upstream API, CDN, or third-party service to time out, throttle, or
fail over. That absence is verified by inspection and is the single largest reliability
simplifier in this fixture. The inventory below therefore covers the internal "dependencies"
whose failure modes are real today: the Node process, the loopback listener, the in-memory
store, the local filesystem read for the page, and the browser client.

| # | Dependency (internal; no external deps exist) | How it fails | Blast radius | User-visible effect |
|---|---|---|---|---|
| D1 | **Node process** (`server.mjs` whole file; no supervisor, no signal handlers — grep-verified absence) | Crash / `process.exit(1)` on server `error` event (`:183-186`, e.g. `EADDRINUSE`); OOM from unbounded growth (F2); host kill | **Total.** Single process serves page + all API routes | Everything stops: page, health, todos, stats. On restart the list silently reverts to the seed (`:9`) — see §4 |
| D2 | **Loopback listener / port** (argv port validated `0–65535` else 4173, `:6-7`; bind `127.0.0.1`, `:188`) | Port already in use → `error` → exit 1 (`:185`); wrong port → clients connect to nothing | Total for that port; other ports unaffected | Browser fetch fails / connection refused; page may load from cache but every API call fails |
| D3 | **In-memory store** (`todos` array + `nextId`, `:9-10`; mutated `:76-77`, `:152`) | Volatile by design: process restart = data loss; unbounded push = memory growth to OOM (F2); no persistence, no replication, no backup | All todo data (the only user data) | Restart: list resets to `[{id:1,"Buy milk",done:false}]`. Flood: slowing responses, then process death (D1) |
| D4 | **Local filesystem read for `GET /`** (fixed path `frontend/index.html`, `:12`; `readFile` `:97`) | File missing → `ENOENT` → 404 (`:103-104`); other read errors → 500 (`:106`); slow/hung FS → request waits with **no timeout** (§2) | Page serving only; API routes do not touch this path | Page unavailable (404/500/hang) while `/api/*` may still answer — a partial degradation that already exists by accident, not by design (§4) |
| D5 | **Browser client** (`fetch` calls in `index.html`; no `AbortController`/timeout/retry — grep-verified) | Hung/slow request → UI waits indefinitely; failed request → error state only if the fetch *rejects*; lost response after server commit → user resubmits blind (§3) | One user's view/session | Spinning/loading forever on a hung request; duplicate todo or wrong toggle state on manual resubmit |
| D6 | **Host loopback + OS** (implied by `127.0.0.1` bind `:188`) | Loopback stack down, host sleep/suspend, host resource exhaustion | Total, indistinguishable from D1/D2 to the user | Same as D1/D2: connection failures with no in-app recovery path |

Corrupt-data failure mode (skill step 1): no on-disk state exists to corrupt. The closest
analogues are (a) in-memory state mutated by concurrent requests (§3, toggle race) and
(b) a body that parses as JSON but fails contract validation, which is rejected before any
mutation (`:71-75`). There is no checksum, version, or audit trail — restart erases evidence
of any corruption, which SECURITY.md §4 already flags as fixture-acceptable only.

## 2. Timeouts — every wait, and the gaps found by reading

Skill rule: *timeouts everywhere a wait exists; a missing timeout is a bug found in review.*
Waits in the current code, and their timeout state:

| Wait | Location | Timeout today | Gap / risk |
|---|---|---|---|
| Client sends request headers | implicit in `createServer` (`:169`) | **None set explicitly.** No `headersTimeout` anywhere (grep: no matches) | Slow-header trickle holds a connection. Node-version defaults may exist but are **NOT_TESTED** and version-dependent — relying on them is timeout-by-omission, which the skill forbids |
| Client sends body (`readBody`) | `:22-47`, used `:52` (create) and `:137` (toggle drain) | **None.** No timer in `readBody`; a client can trickle <64 KiB indefinitely and the handler promise never settles | Slowloris-style connection holding; each held request holds handler state. The 64 KiB cap bounds *size*, not *duration* |
| Oversize-body drain | `:27-39` (discard after reject), `:157-159` (`req.resume()` on fallthrough) | **None.** Drain continues at the client's pace | A slow drain after a 413 keeps the socket busy; no deadline forces close |
| `readFile(frontendIndex)` | `:97` | **None** (no `AbortSignal`, no race with timer) | Hung FS = hung `GET /` (§1 D4) |
| Server response / keep-alive lifecycle | `createServer` (`:169`), `listen` (`:188`) | **None set explicitly:** no `requestTimeout`, `headersTimeout`, `keepAliveTimeout`, `timeout`, or `maxConnections` (grep: no matches) | Idle/held connections accumulate without bound under flood (compounds F2) |
| Frontend `fetch` (GET todos `:188`, POST toggle `:218`, POST create `:266`) | `index.html` | **None:** no `AbortController`/`signal`/client timeout (grep-verified) | A hung server-side wait (§2 rows above) becomes a hung UI (D5); user cannot distinguish "slow" from "dead" |

**Plan (backend-specialist owns `server.mjs`; platform-ops does not edit it):** set explicit
server timeouts on the `http.createServer` options / server properties — request, headers,
and keep-alive — sized from *measured* latency on a disposable copy, not guessed (skill step
2). Indicative shape only, values **NOT_TESTED** until measured: headers and whole-request
deadlines in the low tens of seconds at most for a loopback fixture, keep-alive short.
Add a body-read deadline inside `readBody` so a trickling client is rejected, not waited on
forever; on expiry respond with the existing generic error shape (`:162`-style 500 or a
contract-decided 408 — contract owner decides; do not invent silently). Add a frontend
`AbortController` timeout so the UI fails into its existing error state instead of hanging.
Until these land, every timeout row above is an open gap, and Node defaults are **NOT_TESTED**.

## 3. Retry / idempotency analysis (POST create and POST toggle)

Skill rule: *no retries without idempotency analysis; retry storms are a failure mode.*
There is **no automatic retry anywhere today** (frontend grep: no retry logic; server: no
retry). That is safe by accident. The analysis below is what must hold *before* any retry is
added — manually by the user, or automatically by a future client change.

| Endpoint | Idempotent? | Evidence | What a retry (auto or manual resubmit after a lost response) does today |
|---|---|---|---|
| `GET /api/health` (`:112-115`), `GET /api/todos` (`:117-120`), `GET /api/stats` (`:122-126`), `GET /` (`:95-110`) | **Yes** (safe reads; snapshot semantics) | No mutation on these paths | Harmless. These are the **only** endpoints where bounded automatic retry is acceptable *now*: max ~2–3 attempts, exponential backoff with jitter, total retry budget capped so a down server is not hammered (skill step 3). Not implemented today — **proposed, NOT_TESTED** |
| `POST /api/todos` (`:128-131` → handler `:49-79`) | **No** | Server assigns `nextId++` and pushes a new object per call (`:76-77`); no idempotency key, no dedup token, no `Idempotency-Key` handling anywhere | **Duplicates.** Response lost after commit (201 sent, never received) + client/user retry = a second todo with a new id. Double-click has the same effect. This is the classic at-least-once-without-dedup failure |
| `POST /api/todos/:id/toggle` (`:133-155`) | **No — relative operation** | `todo.done = !todo.done` (`:152`); the request expresses "flip", not a target state | **Flips back.** Retry after a lost 200 toggles the todo to its original state — net effect zero, but the user *sees* the opposite of what they intended. Two rapid toggles (e.g. double-click or two tabs) race on the same flip with no version check |

**Required before any automatic retry of a POST (backend-specialist design, routed via director):**
- Create: accept an idempotency key (client-generated per intent, not per attempt); server
  deduplicates on `(key)` within the process lifetime and replays the original 201 body.
  State the retention window honestly — in-memory means the dedup table also dies on restart.
- Toggle: replace relative flip with an explicit desired-state operation (e.g. set
  `done` to a client-supplied boolean, optionally with an expected-version precondition),
  which is naturally idempotent and retry-safe; **or** keep flip semantics and forbid
  automatic retry, relying on read-after-write reconciliation. Either is defensible; silently
  retrying a flip is not.
- Until one of those lands: **no automatic retries on either POST**; the frontend's current
  no-retry behavior is the correct posture and must be preserved. Retry-storm guard for any
  future GET retry: cap attempts and total added load; a fleet of clients retrying a dead
  loopback server is harmless at fixture scale but the budget rule still applies.

## 4. Graceful degradation — definition

Skill step 4: define what the user sees when a dependency is down, and what must never happen.
With no external dependencies, degradation is about D1–D6 (§1). Defined behavior:

**Today (observed by inspection; runtime NOT_TESTED):**
- Filesystem/page failure is the one partial degradation that exists: `GET /` can 404/500
  (`:103-106`) while `/api/*` still answers, because the API never reads the file. Users with
  the page already loaded can keep using the API; new page loads fail explicitly (generic
  `{"error":...}` JSON, no stack trace — `:104,106`).
- Process/listener failure (D1/D2/D6) is **total**: no cached or stale reads are possible —
  the store *is* the process memory. There is no queued-write mode and no offline mode.
- Internal errors degrade to a generic 500 (`:160-166`, `:169-174`) or static 400 on
  `clientError` (`:176-181`) — explicit failure, never a crash of the handler, never a stack leak.

**Required definition (target, for backend/frontend owners — NOT implemented by this plan):**
1. **Reads may go stale, writes may not go silent.** If a future persistence/cache layer is
   added: serve stale reads with a visible stale indicator; never acknowledge a write that
   was not committed. (Today there is no such layer, so this binds any future change.)
2. **Feature shed order under overload:** shed `GET /api/stats` first (purely informational,
   O(n) per call `:123`), then reject new creates with an explicit bounded error, preserve
   `GET /api/todos` and `GET /api/health` longest. Shedding must be *loud* (error response),
   never silent dropping.
3. **Restart data loss must be visible, not silent.** Today a restart resets to the seed todo
   with no signal to the user (§1 D3) — this is the fixture's sharpest degradation defect.
   Minimum honest behavior within current scope: document it (this section does); any
   persistence proposal must state its durability guarantee explicitly rather than implying one.
4. **Must never happen:** silent data loss presented as success; a 201 for a todo that was not
   stored; duplicate creation presented as a single intent (§3); unbounded queue/buffer growth
   as a "degradation" strategy (skill hard rule); corrupt partial state after a failed write
   (today writes are single synchronous pushes/flips `:76-77,152`, so partial-write corruption
   does not arise — preserve that atomicity in any future change).

## 5. Bounds and backpressure (skill step 5)

**Bounds that exist today (verified by inspection):**
- Per-request body cap: `MAX_BODY_BYTES = 64 * 1024` (`:20`), enforced in `readBody`
  (`:22-47`) with drain-and-discard past the cap; oversize → `413 {"error":"payload too large"}`
  (`:55`, `:140`). Memory *per request* is bounded. (SECURITY.md §3.)
- Port range `0–65535` with fallback 4173 (`:6-7`) — a bound on config, not on load.

**Bounds that do NOT exist — finding F2 (SECURITY.md §2, `:60-65`):**
- **Todo-count: unbounded.** `todos.push` (`:77`) has no cap; the array, its serialized JSON
  on every `GET /api/todos` (`:118`), and the `/api/stats` O(n) `reduce` (`:123`) all grow
  without limit. Overflow behavior today is undefined-then-fatal: memory growth → degradation
  → OOM/process death (§1 D1/D3), i.e. the overflow *behavior* is total data loss.
- **Title length: unbounded** (up to the ~64 KiB body cap, trimmed at `:71-76`). One maximal
  title also becomes UI/layout abuse in every client.
- **Connection/request rate: unbounded.** No `maxConnections`, no rate limit, no per-client
  throttle on `POST /api/todos` (`:128-131`); no request-duration bound (§2), so held
  connections are a second unbounded buffer alongside the array.
- **`nextId` (`:10`):** practically unbounded for a fixture; noted for completeness, not a
  near-term risk at fixture scale.

**Plan (backend-specialist owns the fix; values are proposals for the contract owner, NOT_TESTED):**
cap trimmed title length (hundreds of characters — product decision), cap total todos with a
loud, contract-shaped rejection (never silent eviction of existing todos), bound in-flight
connections/duration per §2, and consider a simple creation rate limit. Every new bound must
define its overflow behavior in the contract *before* implementation; "reject with 4xx and
keep serving reads" is the recommended shape (§4 shed order). Unbounded growth remains a
defect until these land — F2 is Medium in security terms and, in reliability terms, the
fixture's primary availability risk.

## 6. Monitoring signals tied to user impact (skill step 6)

**Today:** almost no signals exist. The process logs only the listen line (`:191`) and
server error codes before exiting (`:184`). `GET /api/stats` (`:122-126`) exposes live
`{total, done, pending}` counts — a genuine user-impact-adjacent signal (list size = the F2
saturation gauge), but nothing polls it, thresholds it, or alerts on it. There are no metrics,
logs of request outcomes, or latency measurements. Any claim about current latency/error
rates would be fabrication; none is made.

**Proposed signals (each tied to a user-visible failure, each needing an owner + runbook link
before it is wired — an alert nobody acts on is noise to delete, per skill step 6):**

| Signal | User impact it detects | Source | Alert owner / runbook |
|---|---|---|---|
| `GET /api/health` success/failure (synthetic probe) | "Is the app up at all?" (D1/D2/D6) | Existing route `:112-115` | platform-ops / this file §7–§8 |
| Request latency percentiles (esp. p95) vs budget, per route class (read vs POST) | "Adds/toggles feel hung" before they fail (§2 waits) | **Does not exist yet** — needs server-side timing; budgets must be set from measured baseline, not invented | backend-specialist proposes; budget **NOT_TESTED** until measured |
| 5xx rate + `clientError` rate | Server faulting on real traffic (`:160-174`, `:176-181` paths) | **Does not exist yet** (errors are answered, not counted/logged) | backend-specialist / §8 fault cases |
| 413 rate | Clients/floods hitting the one existing bound (`:55,140`) — early F2 pressure signal | **Does not exist yet** | platform-ops watches; links §5 |
| `total` todos + growth rate (via `/api/stats` `:124`) vs proposed count cap | Approaching F2 saturation/OOM before users feel it | Exists (`/api/stats`) but unpolled | platform-ops / §5 |
| Process restart count + resident memory | D1 crash loops and F2 memory growth | OS/supervisor level — **no supervisor exists today** | platform-ops / §7 |
| In-flight connections & body-read duration | Slowloris/held-connection saturation (§2) | **Does not exist yet** | backend-specialist |
| Frontend fetch failures/timeouts (once §2 client timeout lands) | User-visible hangs (D5) | **Does not exist yet** | frontend-specialist |

Explicitly **not** proposed: vanity counters (total requests served, titles content — titles
must never be logged, SECURITY.md §3 privacy row) and any signal without a threshold an owner
acts on. For this loopback fixture, "monitoring" realistically means the probe + stats-count
watch above; scaling this table up is a scope change requiring re-assessment.

## 7. Deployment / rollback safety (skill step 7)

**Deployment today:** there is none, and that is a deliberate fixture property. The contract
entry is `node backend/server.mjs [port]` (`CONTRACT.md:8`), binding loopback only (`:188`),
with no build, no artifact packaging, no supervisor, no graceful-shutdown handling (no
`SIGTERM`/`SIGINT` handler — grep-verified absence), and no migration surface (no database, no
schema). CI (per `CI_PLAN.md`) validates and integration-tests but deploys nothing.

- **Reversibility:** a code change to the fixture rolls back by reverting the file(s) and
  restarting the process. There is no data migration to unwind — because there is no persisted
  data. The unavoidable corollary: **every restart, rollback included, resets state to the
  seed** (§4.3). Rollback in this fixture is therefore *code*-reversible and *data*-lossy, and
  must be described that way wherever it is invoked.
- **Kill switch:** stopping the process *is* the kill switch — total and immediate, with the
  §4 data-loss consequence. No feature flag exists or is warranted at fixture scope.
- **Compatibility window:** the contract (`CONTRACT.md:9-15`) is the compatibility surface.
  The one precedent — `GET /api/stats` added Phase 4 with non-GET → 404 (`:122-126`,
  `:157-159`) — shows the safe pattern: additive route, existing error shapes preserved.
  Any §2/§3/§5 fix (timeouts, idempotency, caps) must preserve contracted shapes or amend
  the contract via the director first; rejection codes for new caps are a contract decision.
- **Repo-config rollback (distinct path):** installing/rolling back the *agent configuration*
  is governed by `docs/RECOVERY.md` — sandbox targets only (`:3-7`), backup-before-overwrite
  with manifest (`:27-31`), verify-before-restore rollback (`:33-41`), and the tested
  partial-install procedure (`:43-55`: do not delete `.factory-backup/<ts>/`, fix the cause,
  `python scripts/rollback.py --target <dir>`, re-hash before reinstall). That procedure was
  sandbox-tested in Phase 3 per `RECOVERY.md:46-49`; it is **NOT_TESTED in this task**
  (platform-ops ran no install/rollback here). Do not conflate it with fixture-server rollback
  above — different artifacts, different state, different blast radius.
- **Blast radius of this plan itself:** documentation only; no runtime surface changes.
  Rollback of this artifact = revert/delete the file. One-way doors: none.

## 8. Fault-injection verification plan (skill step 8) — all NOT_TESTED

Skill rule: *verify by fault injection on disposable systems; untested recovery paths are
hypotheses labeled NOT_TESTED.* **No fault injection was executed in this task.** The only
command run was the allowed validator (see DELEGATION_LOG.md). Every case below is
**NOT_TESTED** until executed on a disposable copy with a free loopback port, by an owner with
shell permission for the fixture (not platform-ops, whose shell is validate-only). Expected
behavior is the *designed* target from §2–§5; "today" notes state current inspection findings.

| # | Injection (disposable copy only) | Designed expected behavior | Today (by inspection) | Status |
|---|---|---|---|---|
| F-1 | Kill the server process mid-`POST /api/todos` (after body sent, before/without 201 received); client retries | No duplicate: idempotency key dedups (§3) | Duplicate on retry (no key, `:76-77`) | **NOT_TESTED** |
| F-2 | Send `POST /toggle` twice with the first response deliberately dropped | Second call is a no-op or explicit conflict (set-state semantics, §3) | Flips back to original (`:152`) | **NOT_TESTED** |
| F-3 | Trickle a request body at <64 KiB over > the proposed request deadline | Server aborts at deadline with loud error (§2) | Waits indefinitely\* | **NOT_TESTED** |
| F-4 | Send body > 64 KiB | `413 {"error":"payload too large"}`, connection completes cleanly (`:32-39,55`) | Implemented by inspection | **NOT_TESTED** (runtime) |
| F-5 | Flood creates (max-size titles) toward/past the proposed count cap | Loud rejection past cap; reads/health keep serving (§4 shed order) | Unbounded growth → OOM → total loss (F2) | **NOT_TESTED** — disposable only; never run against a valued instance |
| F-6 | Rename/remove `frontend/index.html` on the disposable copy; `GET /` and `GET /api/todos` | Page fails explicitly; API unaffected (§4) | 404/500 on `/` (`:103-106`), API independent | **NOT_TESTED** (runtime) |
| F-7 | Start a second instance on the same port | Loud startup failure, first instance unaffected | `error` → `process.exit(1)` (`:183-186`) | **NOT_TESTED** (runtime) |
| F-8 | Restart the process after creating todos | State loss is documented/visible (§4.3); seed-only list | Silent reset to seed (`:9`) | **NOT_TESTED** (runtime) |
| F-9 | Malformed HTTP / truncated headers | Static 400, no crash (`clientError` `:176-181`) | Implemented by inspection | **NOT_TESTED** (runtime) |
| F-10 | `SIGTERM` during in-flight requests | Graceful drain: in-flight complete or fail loudly; listener closes | No handler — abrupt death (grep-verified); in-flight fate undefined | **NOT_TESTED** |
| F-11 | Repo-config partial install in a sandbox target | `RECOVERY.md:43-55` procedure restores seed hashes, prints `rollback verified` | Phase-3 tested per `RECOVERY.md:46-49`; not re-run here | **NOT_TESTED in this task** |

\* F-3 "today": subject to Node-version default request/header timeouts, which are
version-dependent and were **NOT_TESTED** — the point of the injection is to measure them.

Pass criteria (for whoever executes): observed = designed for the case; any deviation is a
finding routed via the director to the owning specialist (server fixes → backend-specialist;
client timeout/retry → frontend-specialist; procedure → platform-ops). Until a case is run,
its row stays **NOT_TESTED** and must not be cited as verified in any release claim.

## 9. Summary of open reliability gaps (for the director — no fixes made here)

| Gap | § | Severity in fixture scope | Fix owner (via director) |
|---|---|---|---|
| No explicit server/client timeouts on any wait (headers, body, drain, file read, fetch) | §2 | Medium — hung-connection/hung-UI exposure; loopback confines blast radius | backend-specialist (server), frontend-specialist (fetch `AbortController`) |
| POST create not idempotent — retry/resubmit duplicates | §3 | Medium — certain under any future auto-retry; possible today on lost response | backend-specialist (idempotency key) + frontend-specialist (key per intent) |
| Toggle is relative flip — retry flips back | §3 | Medium — same conditions | backend-specialist (set-state semantics or retry ban + reconcile) |
| Unbounded todo-count/title-length/connections (F2) | §5 | Medium (Low–Medium in loopback demo scope per SECURITY.md) | backend-specialist (caps + defined overflow in contract) |
| Restart silently resets all data to seed | §4.3 | Low in fixture scope (disposable data by design); blocks any durability claim | director/product decision if persistence is ever scoped |
| No latency/error/413 metrics; `/api/stats` unpolled | §6 | Low — fixture scale; prerequisite for sizing §2 timeouts | backend-specialist (instrumentation), platform-ops (probe/watch) |
| No graceful shutdown / supervisor / drain on termination | §7, F-10 | Low at fixture scale | backend-specialist if lifecycle scope is ever added |

**Counts:** 7 open gaps — 0 Critical, 0 High (loopback, single-user, disposable-data scope),
3 Medium (§2 timeouts, §3 retries, §5 bounds/F2), 4 Low. All severity judgements inherit the
fixture contract's scope; every gap escalates materially if the bind address, user count, or
data value ever changes — at which point this plan must be re-issued, not amended silently.
