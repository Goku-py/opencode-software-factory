# Scenario Decisions — Todo Fixture Standards Verification (S1–S7)

- Role: chief-architect (Phase 5 follow-up, `system-design` standards verification)
- Date: 2026-12-16
- Skills: `system-design` loaded earlier this session (see `ADR-0001-scale-todo.md`).
  `database-migration-safety`: **NOT loaded** — the skill-tool load for S7 was denied
  (permission rejected); S7 therefore relies on the already-reviewed artifact
  `fixtures/phase4/backend/MIGRATION_SAFETY.md` (§§2–5), stated honestly rather than claimed.
- References read: `docs/architecture/ADR-0001-scale-todo.md`, `docs/architecture/DOMAIN.md`,
  `fixtures/phase4/backend/DB_SELECTION.md`, `fixtures/phase4/backend/MIGRATION_SAFETY.md`,
  `fixtures/phase4/infra/RELIABILITY.md`, `fixtures/fullstack-todo/CONTRACT.md`.
- Format per dispatch: each scenario has **verdict (ADOPT/REJECT/DEFER)**, the **requirement
  that drives it**, trade-offs, and a **measurable revisit trigger**. Numbers labelled
  ASSUMPTION are targets to confirm, not measurements; this role ran no tests (no shell).

## S1 — Simple app, no microservices → **REJECT the premise (proposal rejected; monolith adopted)**

- **Driving requirement:** F1–F6 are the whole functional surface (CONTRACT:9-15): one
  aggregate, two commands, synchronous request/response, zero async work; N8 (ADR-0001):
  tiny team, zero-dependency stdlib runtime (CONTRACT:4).
- **Decision & trade-offs:** Per ADR-0001 §§4-6, microservices + sharded NoSQL + Redis +
  Kafka are rejected — zero of the four components traces to a §1 requirement, and each
  actively damages a stated one (cache staleness vs live stats/read-your-writes, broker lag
  vs synchronous `201`/`200`, scatter-gather vs global `GET /api/stats`). Adopted instead:
  the evolutionary modular monolith (Option B/C path in ADR-0001). Accepted cost: single
  node stays a SPOF until a measured trigger promotes stateless replicas.
- **Revisit trigger:** any ADR-0001 §8 trigger fires with numbers attached — e.g. M1
  (p95 breach at target load with CPU >70% post-profiling → evaluate replicas), M4
  (confirmed 99.9% SLO + failed node-loss drill), or M6 (per-user lists/auth imposed).
  Absent a trigger, re-proposing distribution is re-litigating a decided negative case.

## S2 — Transaction-sensitive concurrency: two users toggle the same todo simultaneously → **ADOPT DB-level atomicity (mandatory before multi-process/concurrency)**

- **Driving requirement:** N6 strong consistency (ADR-0001) + DB_SELECTION §5.4: every
  *acknowledged* toggle must count exactly once; post-write reads/stats must see it.
  (Today's "edit" does not exist — no rename command, DOMAIN §4.2; the edit half below
  therefore also requires a contract amendment granting it. Toggle is current contract.)
- **Decision (DB-level protection, per DB_SELECTION §5):**
  - **Atomic single-statement toggle:** `UPDATE todos SET done = 1 - done WHERE id = ?`
    (+ `RETURNING`/same-transaction re-read); rows-affected 0 → `404 todo not found`,
    1 → return updated row. The flip is a DB expression inside one transaction — the
    banned pattern is app read-modify-write (`SELECT done` → compute → `UPDATE SET done=?`
    outside a transaction, DB_SELECTION §5.3).
  - **Constraints as the guarantee** (app checks remain only to produce contract error
    shapes): `id INTEGER PRIMARY KEY` (DB-generated, never reused) `CHECK (id > 0)`;
    `title TEXT NOT NULL CHECK (length(trim(title)) > 0)`; `done … CHECK (done IN (0,1))`
    (DB_SELECTION §5.1-5.3). Stats via **one** aggregate statement so
    `total === done + pending` holds in every snapshot (§5.4).
  - **Isolation:** read-committed is sufficient for these single-row/aggregate shapes on a
    server DB; SQLite's single-writer serialisation covers it embedded-side (with bounded
    `busy_timeout` retry). Stronger-than-needed serializable-everywhere is rejected as
    cost without benefit (§5.4). If a future edit command lands, add an optimistic
    `version` column: `… SET title=?, version=version+1 WHERE id=? AND version=?`;
    0 rows → a new contracted `409` shape (director-owned) — never silent last-writer-wins.
- **What breaks without it:** two concurrent toggles both read `done=false`, both write
  `true` → one acknowledged toggle is silently lost (eventual state ≠ parity of
  acknowledgements); app-side `nextId++` races produce duplicate ids across processes;
  three separate stats queries can return a torn `{total≠done+pending}` snapshot. Today's
  single-threaded in-memory code is correct only by serialisation accident (DOMAIN A5).
- **Trade-offs:** writer contention/`SQLITE_BUSY` retries under write storms; a `409`
  contract addition if edit ever lands. Both cheap vs silent lost updates.
- **Revisit trigger:** ADR-0001 M3 concurrent-toggle storm — final state must equal parity
  of acknowledged toggles with stats consistent; **any** lost flip blocks scale-out until
  fixed. Busy-retry rate breaching the agreed latency budget (S-A3 assumed) → revisit
  single-node → server-DB move (DB_SELECTION §1 triggers).

## S3 — Read-heavy workload (10× reads): indexes first, cache only with named bottleneck → **ADOPT index-first; REJECT cache-first (cache DEFERRED)**

- **Driving requirement:** N3 latency budget — ASSUMPTION (ADR-0001 S-A3, director to
  confirm): p95 < 200 ms reads at target load. At 10× reads the question is *which*
  mechanism removes the measured cost, in skill order (DB_SELECTION §6).
- **Decision & trade-offs:**
  - **Indexes first (ADOPT):** current shapes are already PK-served (`ORDER BY id` list,
    PK toggle) and stats is one aggregate statement; indexes earn their place when a
    *measured* query filters/sorts by a non-PK key (e.g. a future per-owner list →
    composite `(owner_id, id)`), verified with `EXPLAIN` on a disposable copy before
    adding. An index does **not** help the evidenced top risk — `GET /api/todos`
    serialising the entire list (ADR-0001 N9/M2): that is mitigated by payload
    (pagination/per-user contract change), not indexing or caching.
  - **Cache REJECTED as first move; DEFERRED with conditions:** the cacheable reads
    (list, stats) are exactly those contractually required to reflect the last write
    (read-your-writes, live counts — DB_SELECTION §6), so a cache there is a staleness
    bug unless invalidation is designed: write-through invalidation on every
    create/toggle (delete/increment a versioned key), short TTL purely as a safety net,
    single-flight/stampede protection on miss, and an explicit staleness budget the
    contract currently grants **none**. Cache-first would also mask the real bottleneck
    and add a tier to operate (ADR-0001 N8) for an unmeasured gain.
- **Revisit trigger (measurable):** cache is reconsidered only when **all** hold:
  (a) measured endpoint p95 breaches the 200 ms budget at target read rate sustained
  ≥15 min, (b) `EXPLAIN`/timing shows DB query time (not payload serialisation, not
  event-loop) dominates that p95 after indexes/vertical tuning, (c) payload is small
  enough that repeated reads are actually repeatable. Then trial with the invalidation
  design above and abort if stale-read incidents > 0.

## S4 — Background processing where a queue IS justified: due-date reminders → **ADOPT queue pattern (at-least-once + idempotent consumer); DEFER Kafka specifically**

- **Driving requirement:** a *new* functional requirement (hypothetical here — `due_date`
  itself is PROPOSED-not-adopted, DOMAIN §5): reminder emails/webhooks must fire around
  each todo's due moment even under a midnight burst (many todos due at once). Firing is
  decoupled from the user's request, retryable, and must survive sender downtime —
  precisely the async workload ADR-0001 found absent.
- **Contrast with ADR-0001:** there, Kafka was REJECTED because F1–F6 are all synchronous
  request/response with no consumer — a broker between `POST` and its `201` would only
  add lag and redelivery hazard to a non-idempotent toggle. Here the work *is*
  asynchronous by requirement: no user waits for the email, bursts must be smoothed,
  and failures must retry without blocking writes. The queue earns its place; the
  *specific technology* does not automatically (see trigger).
- **Delivery semantics (specified, per DB_SELECTION §6 adoption test):**
  - **At-least-once delivery + idempotent consumer.** Producer (scheduler scan or
    outbox row in the same DB transaction as the todo write) enqueues one job per
    (todo, due-date, channel) with **dedupe key** `reminder:<todo_id>:<due_date>:<channel>`,
    backed by a UNIQUE constraint. Consumer, before sending, inserts the dedupe key into
    a `sent_reminders` table (or checks-and-records atomically); a redelivery finds the
    key and acks without re-sending. A crash between send and record can still duplicate
    — that residual window is why the consumer contract is "effectively-once via dedupe",
    and reminder copy must tolerate a rare duplicate (or the provider call is made the
    recorded action and crashes mid-send are reconciled manually — decision at build time).
  - **Backpressure bound (ASSUMPTION values, to tune by measurement):** bounded queue
    depth (e.g. 10,000 jobs); bounded consumer concurrency (e.g. 5 workers) and a
    provider rate limit; scheduler *delays* enqueueing past the bound rather than
    blocking user writes; queue-age alert (oldest job waiting) tied to "reminders fire
    within ±X minutes of due".
  - **Dead-letter handling:** max ~5 attempts with exponential backoff + jitter → DLQ;
    DLQ alert on depth > 0 sustained; poison jobs (malformed payload) parked, never
    infinite-retried; replay from DLQ only after cause fix, reusing the same dedupe key
    (replay cannot double-send a completed reminder). Ordering across different todos is
    not required; per-todo dedupe key makes per-todo ordering moot.
- **Trade-offs:** broker/queue operations, DLQ runbook, duplicate-reminder residual
  window — all paid only because burst + decoupling is a stated requirement.
- **Revisit trigger:** adopt the *pattern* when the reminder feature is contracted.
  Kafka (vs a DB-table job queue / simpler broker) only if measured throughput,
  retention, or multi-consumer fan-out exceeds the simpler option — e.g. sustained
  enqueue rate or burst size (ASSUMPTION test: 100k reminders in the midnight minute)
  that the simple queue cannot drain within the reminder-timing budget.

## S5 — Database selection → **ADOPT embedded SQLite first step; sharded/NoSQL REJECTED** (`DB_SELECTION.md` outcome, condensed)

Verdict by reference to `fixtures/phase4/backend/DB_SELECTION.md` §§1,3-6 (2026-12-16, NOT EXECUTED/NOT_TESTED): first persisted step is **embedded SQLite** (single-file, single-node, STRICT tables, WAL, DB-generated ids), gated on verifying `node:sqlite` in target Node v26 with zero added dependencies — gate failure means a director decision, never a silent dependency.
Single-node server relational (PostgreSQL-class) is the designated runner-up/successor (deferred, §4.3), reached by a same-model SQL port when triggers fire; document NoSQL and sharded clusters are **rejected** (§§4.1-4.2: fixed relational shape, global list/aggregate queries, no measured bottleneck; any sharding key breaks Q1/Q4).
Cache/queue/read-replicas are likewise rejected for now (§6) — no measured requirement, and cache/replica lag attacks read-your-writes. **Revisit trigger:** any §1 trigger — a second writing process, measured writer contention/SLO breach, imposed HA/failover or remote backup, or relationships outgrowing the single node.

## S6 — Failure recovery → **ADOPT RELIABILITY plan; REJECT silent-loss posture** (`RELIABILITY.md`, condensed)

Verdict by reference to `fixtures/phase4/infra/RELIABILITY.md`: its sharpest defect is **silent seed-reset** (§§1-D3, 4.3) — every restart/rollback wipes state to the seed todo with no signal, so rollback today is *code*-reversible but *data*-lossy and must never be described otherwise (§7).
Adopted degradation contract: shed `GET /api/stats` first (purely informational, O(n)), then loudly reject new creates, preserving `GET /api/todos` and `/api/health` longest (§4.2); never acknowledge an uncommitted write; no automatic POST retries until idempotency exists (§3); explicit timeouts on every wait (§2).
Fault-injection cases F-1…F-11 (§8) are all NOT_TESTED until run on a disposable copy. **Revisit trigger:** any persistence adoption (DB_SELECTION §7) retires seed-reset — recovery becomes rehearsed backup/restore and this scenario must be re-issued against the new store.

## S7 — Backwards-compatible API evolution → **ADOPT additive-first; breaking changes require versioning**

- **Driving requirement:** existing clients (the in-repo UI) must keep working across
  deploys; the contract is the compatibility surface (RELIABILITY §7).
- **Precedent (additive done right):** `GET /api/stats` was added in Phase 4 as a new
  route with existing error shapes preserved and non-GET → `404 {"error":"not found"}`
  (CONTRACT:13; server :122-126,157-159). No existing shape, status, or field changed —
  old clients cannot notice it except by opting in. New optional *response* fields are
  additive only if the serializer decision is explicit: today `GET /api/todos` returns
  raw objects (server :118), so a new column leaks to the wire unless whitelisted
  (MIGRATION_SAFETY §1.3; DB_SELECTION §5.3) — adding a field is a contract-amendment
  decision, not a silent schema side-effect.
- **Decision rules:**
  - **Additive (ship in place, no version bump):** new endpoints; new *optional nullable*
    columns/fields with dual-shape-tolerant code (old writers produce NULLs, old readers
    ignore or tolerate absence); new optional request fields that old clients simply
    don't send and new servers treat as optional. Schema side follows
    **expand → backfill → validate → contract** as *separate* deploys via
    MIGRATION_SAFETY §4 (expand :90, backfill :97 resumable/idempotent and only from a
    verified source, contract :114 only after validation counts are clean), with §2
    rollbacks rehearsed on a copy first and the §3 `AUTHORIZATION_REQUIRED` flag on any
    narrowing/destructive step. Compatibility window: old and new code both work against
    the current schema until logs prove no old-shape writers remain (MIGRATION_SAFETY
    §4.1). Rollback = redeploy prior binary, schema left harmlessly expanded.
  - **Breaking (version required):** removing/renaming a field or route; changing a
    field's type or semantics (e.g. toggle flip → set-value); tightening validation so
    previously-accepted input is rejected (e.g. title ≤200 — MIGRATION_SAFETY §1.4.3
    needs its new `400` shape defined *before* the contract step); changing error shapes
    or status codes; making an optional field required. Any one of these triggers
    **versioning**: a new API version (path `/api/v2/…` or media-type negotiation —
    director picks the mechanism) with the old version kept alive until measured client
    traffic on it reaches zero over an observation window; deprecation announced in the
    CONTRACT amendment, never discovered by clients.
- **Trade-offs:** versioned surface area to operate vs silent breakage; expand/contract
  takes multiple deploys vs one irreversible migration. The additive path is slower per
  change and cheaper per incident.
- **Revisit trigger:** classification of every proposed contract/schema diff by the
  director against the rules above (additive vs breaking) before implementation; if a
  change is classified breaking, the versioning trigger is *that classification itself* —
  no measurement can waive it. Deprecation/removal of an old version triggers on
  measured zero traffic for the agreed window (log owners named in the amendment).

---

*All seven verdicts are design decisions for the director's record. Nothing here implements
or authorises code, migrations, or infrastructure; execution-gating items (DB_SELECTION
§8 gates, MIGRATION_SAFETY §3 authorisation, RELIABILITY §8 fault injection) remain
NOT_TESTED until their named owners run them.*
