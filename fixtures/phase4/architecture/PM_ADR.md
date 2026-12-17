# PM ADR — Post-Release Real-World Benchmark: Project-Management Dashboard

Status: Proposed for Factory Director approval; normative detail lives in `PM_API_CONTRACT.md`
(same directory). Skill: `system-design` (loaded first, per dispatch). Precedent:
`fixtures/fullstack-todo/{CONTRACT.md,backend/server.mjs}` (192 lines, re-read in full).

## 1. Requirements (system-design step 1)

Functional (from dispatch; quantified where the decision depends on it):

- F1 Project CRUD minus delete: create/list/get/update-name+description (dispatch scope `create/list/get/update`).
- F2 Task CRUD including delete: create/list/update (any field incl. status)/delete, nested under projects.
- F3 `?q=` substring search + `?status=` filter on the relevant lists.
- F4 Persistence to a local JSON file; **restart survival is a hard requirement** (unlike fullstack-todo's in-memory seed).
- F5 Responsive dashboard frontend, same-origin, with loading/empty/error states per view.

Nonfunctional, with ASSUMPTIONS labelled (unknowns are assumptions, not facts):

- N1 Single local user, loopback only (`127.0.0.1`), no auth — fixture scope, explicitly accepted risk.
- N2 ASSUMPTION S-A1 scale: ≤ low hundreds of projects/tasks total (demo/benchmark data). Drives §3 choice.
- N3 ASSUMPTION S-A2 load: one interactive user; read-heavy; ≤ a few requests/second. No concurrency SLO is claimed.
- N4 Durability: a committed mutation (2xx sent) must be on disk before the response (§6.4 of contract);
  a crash mid-write must never yield a torn file. No multi-process writers.
- N5 Operability for a disposable fixture: zero dependencies to install, one command to run, log line + exit code suffice.

Workload/failure shapes (step 2): dominant failure is process restart (must survive — F4) and
corrupt/torn store file (must fail fast, never overwrite — contract §6.3); secondary: oversized/malformed
bodies (reuse fullstack-todo 64 KiB/`invalid json` handling); disk-full on save (500 + in-memory rollback).
No network-partition, replication, or auth failures exist in scope.

## 2. Options considered (steps 3–4)

| Option | Consistency | Ops cost | Failure blast radius | Verdict |
|---|---|---|---|---|
| A. In-memory only (fullstack-todo style) | Strong in-process | Lowest | Total loss on restart — violates F4 | Rejected (requirement) |
| **B. In-memory state + whole-file JSON store, save-before-response, temp-rename (chosen)** | Strong (single process, disk-before-ack) | One file; `node:fs` only; matches fixture's zero-deps ethos | Corrupt file ⇒ fail-fast at boot; mid-write crash ⇒ previous file intact | **Chosen** |
| C. Embedded SQLite (`node:sqlite`) | Strong, transactional | Extra engine semantics/version risk in a stdlib-disposable fixture; schema/migration surface | Smaller torn-write risk; larger code surface today | Rejected for now — revisit trigger below |
| D. External DB/service | Strong | Server to run/backup; breaks "disposable, one-command" benchmark setup | Dependency loss = feature loss | Rejected (no requirement earns it) |

Simplest-viable-first (step 3, skill hard rule): B is the minimal design meeting F4; C/D complexity is
not earned by any quantified requirement at S-A1/S-A2. "JSON file" is not fashion — it is the only
option satisfying {zero-deps, restart survival, single-user scale} simultaneously.

## 3. Data decision (step 5)

Whole-file JSON at `PM_STORE_PATH` (default `fixtures/post-release-app/data/store.json`), shape and
load/save semantics in contract §6. Query patterns are: list-all + in-memory filter (§4.4), point
get/update/delete by id — an O(n) scan per request is correct at S-A1 scale and keeps one code path.
Counters persisted (`nextProjectId`/`nextTaskId`, global task ids) so ids are never reused across
restarts — the property A12 tests. No caching/queues/replicas: no named bottleneck exists to relieve.

## 4. Decision

Adopt Option B exactly as specified in `PM_API_CONTRACT.md`; reuse fullstack-todo conventions for
port parsing, loopback bind, 64 KiB body cap with drain-on-reject, canonical-id check, `{"error":…}`
shape, same-origin `GET /` static serving, bare-array lists, and `DELEGATION_LOG.md` evidence.
Deliberate divergences from the precedent, each requirement-driven: **persistent** store (F4;
precedent is in-memory), **no seed data** (deterministic empty-state/ids for QA), `PATCH` partial
updates (status-only edits from a dashboard; precedent toggle is POST-only), nested tasks with
global ids, and **`DELETE` task included / `DELETE` project excluded** (dispatch scope reads
projects as create/list/get/update; task delete is the one "?" in dispatch, resolved *yes* —
CRUD completeness + testable removal, at trivial cost; project deletion would add cascade
semantics the dispatch did not ask for).

## 5. Consequences, risks, operability (steps 6–7)

Positive: restart-proof demo data; torn-write-safe via temp-rename; rejected requests provably
side-effect-free (A14); frontend needs no sync/offline logic beyond error states.
Negative/risks (accepted, fixture scope): whole-file rewrite per mutation O(n) — fine at S-A1,
visible only at revisit-trigger scale; two backends on one store is unsupported (§6.4.4) and could
corrupt counters — QA runs one backend per temp store; corrupt store = hard fail (by design — data
is disposable-fixture data, silent reset would fake success); no auth (loopback-only mitigation).
Operability: recovery = fix/remove the corrupt file and restart (empty store); rollback = revert
`backend/server.mjs` (store shape is versioned only by this contract — no migrations in scope);
signal = process liveness + `/api/health`. No monitoring stack is earned by a loopback fixture.

## 6. Revisit triggers — what would change this decision (step 8)

Re-open toward Option C (SQLite) or beyond if any measured fact replaces an assumption: >~10k
records or save latency visible to users (S-A1 false); a second concurrent writer/process (N4
false); per-user isolation/auth required (N1 false); or field-level query/reporting needs beyond
`?q=`/`?status=`. Until then, each added mechanism must name the requirement forcing it.
Assumptions S-A1/S-A2 are unmeasured — marked as such; the riskiest (scale) is bounded by
construction: the fixture creates its own data via the API, so QA's A12 restart check measures
persistence directly rather than a load claim. No load testing is claimed by this ADR (NOT_TESTED
for the implementers' runs; this role ran none — no shell).

## 7. Open items for the director (not blockers to implementation against the contract)

- Copy/link `PM_API_CONTRACT.md` into `fixtures/post-release-app/` at integration (per dispatch).
- Confirm QA's integration script location (A1–A17 table names `tests/post_release_pm_test.py` as example).
- If the director wants project deletion later: contract amendment adding cascade rule + `DELETE`
  endpoint + A-checks, before any implementer guesses at cascade semantics.
