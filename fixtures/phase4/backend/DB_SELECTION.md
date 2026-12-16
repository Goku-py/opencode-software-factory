# Database Selection Record — Persisting the Todo Fixture (in-memory → persisted)

- Role: backend-specialist (Phase 5 functional test, capability: database engineering, NEW repo skill)
- Skill loaded: **yes** — skill `database-engineering` (exact ID; dir `.opencode/skills/database-engineering`) loaded via the skill tool before writing this record; its 8-step procedure and hard rules applied
- Scope: **selection record only.** No code changes to `server.mjs`, no database created, no migration executed, nothing below is implemented or approved to run
- Status: **SELECTION RECORDED / NOT EXECUTED / NOT_TESTED.** Every guarantee in §5–§7 is a requirement to enforce and verify when persistence is later implemented; none is verified today
- Date: 2026-12-16 (date-only, consistent with prior Phase 5 section in the delegation log)
- Evidence read: `fixtures/fullstack-todo/CONTRACT.md` (Backend section + `GET /api/stats`), `fixtures/fullstack-todo/backend/server.mjs` (current in-memory implementation, cited by line below), `fixtures/phase4/backend/MIGRATION_SAFETY.md` (prior Phase 5 review; governs change execution, see §7), `fixtures/phase4/backend/BACKEND_NOTES.md`

---

## 1. Decision summary

| Item | Recorded selection |
|---|---|
| **Selected (now, for the first persisted step)** | **Embedded SQLite — single-file, single-node, single-process relational DB** (STRICT tables, WAL journal, DB-generated IDs), subject to the §8 availability gate for `node:sqlite` in the target runtime |
| **Runner-up (designated scaling successor, not rejected forever)** | Single-node server relational DB (e.g. PostgreSQL-class) — same relational model and standard SQL surface, separate process. Deferred: no measured need today (§3, §4.3) |
| **Rejected** | Document NoSQL for this data (§4.2); sharded cluster (§4.1, premature-complexity negative case) |
| **Rejected for now** | Cache, queue, read replicas (§6) — no measured requirement; each needs its skill-named design before adoption |

Selection follows data first (skill step 1): one fixed-shape entity, no relationships today, global list/aggregate reads, single-row writes. That model needs transactions, DB-enforced constraints, and ordered full-list/aggregate query support — all of which a single relational node gives cheaply, and none of which documents or shards improve.

**Revisit triggers** (any one reopens this record; §8): a second concurrently-running instance/process must write; measured write contention or latency put the single writer in breach of an agreed SLO; an HA/failover or remote-backup requirement is actually imposed; relationships arrive (e.g. owners/lists) *and* exceed what the single node serves well. None of these is measured or imposed in the current fixture.

---

## 2. Data model first (skill step 1)

### 2.1 Entity: `Todo` — the entire current model

Current storage is one array plus a counter — `server.mjs:9-10`:

```js
const todos = [{ id: 1, title: 'Buy milk', done: false }];
let nextId = 2;
```

| Field | Source / contract shape | Type (target) | Invariants today, and where (not) enforced today |
|---|---|---|---|
| `id` | `CONTRACT.md:10-13`: integer `<n>`, seed `1` | Integer PK, DB-generated | Unique & monotonically assigned in-process by `nextId++` (`server.mjs:76`). **App-only**: nothing survives restart/multi-process; a reused counter would silently duplicate. Canonical external form enforced at the router (`server.mjs:145-147`, see §5.2) |
| `title` | `{"title":"..."}` on create; stored trimmed (`server.mjs:76`) | Text, stored trimmed | Non-blank enforced **app-only**: missing / non-string / blank-after-trim → `400 {"error":"title is required"}` (`server.mjs:71-75`). No length limit in the current contract (see MIGRATION_SAFETY §1.4.3 — a ≤200 rule is a *future* contract amendment, not invented here) |
| `done` | `false` on create; flipped by toggle (`server.mjs:152`) | Boolean (0/1 in SQLite) | Boolean by construction in JS; flipped by read-modify-write in app code (`server.mjs:147-152`) — correct only because the process is single-threaded per request sequence today |

There is **no `created_at`, no `due_date`, no owner/user, no list/category** anywhere in `CONTRACT.md` or `server.mjs` (established in MIGRATION_SAFETY §1.2/§1.4; re-confirmed by reading both files for this record). `due_date`/≤200 remain hypothetical future changes governed by MIGRATION_SAFETY, not part of this selection's schema beyond the fields above.

### 2.2 Relationships

- **Today: none.** One entity, no 1:1 / 1:N / M:N. No foreign keys exist to enforce or to lose.
- **Plausible evolution** (not approved, not required): todos owned by a user (`User 1:N Todo`), todos grouped in lists (`List 1:N Todo`), tags (`Todo M:N Tag`). If any of these lands, it *strengthens* the relational choice (joins, FK constraints, aggregate queries — §3) and further weakens the document option (§4.2). The selection must not pre-denormalize for relationships that do not exist (skill hard rule).

### 2.3 Access patterns (query shapes drive engine choice, skill step 1)

| # | Operation (contract) | Query shape | Consistency actually needed (skill step 2, per use case) |
|---|---|---|---|
| Q1 | `GET /api/todos` → `200` array (`server.mjs:117-120`; returns raw objects) | Full scan, **insertion/id order** (implicit today: array order) | Read-your-writes: a just-created/toggled todo must appear correctly in the next list read (same client flow) |
| Q2 | `POST /api/todos {"title"}` → `201` created todo (`server.mjs:49-79`) | Single-row `INSERT`, DB-assigned id, return the inserted row | Atomic insert; returned id/title/done must be the persisted row, not an app-side guess |
| Q3 | `POST /api/todos/:id/toggle` → `200` updated todo; unknown id → `404 {"error":"todo not found"}` (`server.mjs:133-155`) | Single-row PK lookup + flip `done` + return row | Atomic flip; two concurrent toggles must not lose an update (§5.3) |
| Q4 | `GET /api/stats` → `{"total","done","pending"}` (`server.mjs:122-126`) | **Global aggregate** over all rows (`COUNT`, conditional sum) | Snapshot-consistent: `total === done + pending` must hold in every response (invariant already documented in BACKEND_NOTES.md) |
| — | `GET /api/health` (`server.mjs:112-115`) | No data access | Must stay independent of DB health semantics unless the director amends the contract; a DB-down health policy is an open decision, not assumed here |

Read/write ratio, row volume beyond the 1-row seed, and latency are **unmeasured** — the fixture is a loopback, single-process dev fixture (`server.listen(port, "127.0.0.1", …)`, `server.mjs:188`). Any scaling claim beyond "single node with headroom" would be invented; §8 records what must be measured instead.

Volume note for §4.1: Q1 and Q4 are *global* queries (all rows). Any partitioning scheme must answer them across partitions. That single fact decides most of §4.

---

## 3. Options compared (skill step 3)

Scoring criteria per the skill: relationship/query fit, transaction support, consistency options, scaling path (vertical → read replicas → partitioning/sharding, in that operational-cost order), backup/HA story, team operability, cost. Plus one fixture-specific criterion: fit to the director-owned constraints in `CONTRACT.md:4` (Node, **zero external dependencies**, stdlib only) and the current single loopback process.

| Criterion | **A. Embedded SQLite (single file)** | **B. Single-node server relational** (PostgreSQL-class) | **C. Document NoSQL** | **D. Sharded cluster** |
|---|---|---|---|---|
| Relationship / query fit (Q1–Q4) | Full: PK lookup, ordered scan, `COUNT`/`SUM` aggregate in one statement; future FKs/joins native | Full, same SQL surface; stronger ad-hoc/analytic query power (unneeded now) | Weak fit: Q4 aggregate and future joins become app-side scans/maps; shape rigidity of the contract (`id,title,done` exactly) buys nothing from schemalessness | Worst fit: Q1/Q4 are cross-shard scatter-gather by construction (§4.1) |
| Transactions & DB constraints | ACID single-node transactions; `PRIMARY KEY`, `NOT NULL`, `CHECK`, FKs enforce §5 invariants in the DB | ACID, widest constraint/index surface; same guarantees with a network hop | Single-document atomicity only; invariants (§5) fall back to racy app checks — violates skill hard rule 2 | Distributed transactions (2PC/consensus or app-level sagas) for what is today one `UPDATE` |
| Consistency (per §2.3) | Serializable single-writer model; read-your-writes trivially holds on the one node | Read-committed suffices per use case; read-your-writes holds on the one primary | Eventual-consistency options invite exactly the stale-list/stale-stats failures Q1/Q4 must not have | Global Q1/Q4 and read-your-writes become distributed problems |
| Scaling path | Vertical only, then **exit to B** along the same SQL model (§7); single-writer ceiling is the known, recorded limit | Vertical → read replicas → partitioning, in skill order, when *measured* | Horizontal write scaling exists but solves a write-volume problem that is not measured | Starts at the top of the costly end of the path with nothing measured (§4.1) |
| Backup / HA | File backup (with WAL-aware procedure, §7); no failover — recorded honestly as a deviation if HA is ever required | Mature backup/PITR/HA ecosystem; strongest story — the main reason B is runner-up, not rejected | Varies by product; backup/HA story must be bought per-vendor | HA is the product's complexity, not a feature: consensus, rebalance, cross-shard ops |
| Operability / cost (this fixture) | Lowest: no server, no credentials, no network surface; file lives beside `backend/`; matches loopback single-process shape | New moving part to install, secure, back up, and keep credentials out of source (env references only); cost unjustified at 1-row-seed volume | New server + client dependency (breaks zero-dep constraint) + app-side invariant code | Highest: shard map, rebalancing, cross-shard query layer, distributed ID/transaction machinery — to serve one table |
| Zero-dep / stdlib fit (`CONTRACT.md:4`) | **Fits if** `node:sqlite` is available in target Node v26 — gated, NOT_TESTED (§8). If not: fallback is B via director decision, not a silent new dependency | Needs a client dependency and a server process — contract amendment required | Needs a client dependency and a server — contract amendment required | Needs clients, servers, coordination — contract + topology amendment required |

**Runner-up and why it lost (skill step 3):** B (single-node server relational) lost *for the first persisted step only* on operability/cost/fit: there is no measured concurrency, volume, HA, or multi-instance requirement for a separate server to answer, and adopting B now breaks the zero-dependency constraint on day one. B is the **designated successor**, not a rejected alternative: A's ceiling (one writer, local file, one process) is precisely the trigger list in §1/§8, and the move A→B is a standard-SQL port of the same schema (§7), not a remodel. Choosing A now keeps B cheap later; choosing D now would make every later step expensive.

---

## 4. Rejected alternatives — justification

### 4.1 Sharded cluster — REJECTED (premature-complexity negative case, skill step 6)

Sharding requires, before it is even discussable: (i) a *measured* bottleneck (CPU/IO/connections) on a single node, (ii) a sharding key that matches the query patterns, (iii) answers for cross-shard queries. **None holds:**

- **Nothing is measured.** Current volume is a 1-row seed (`server.mjs:9`); there is no load data of any kind. Vertical headroom is untested, let alone exhausted.
- **No sharding key matches.** The natural keys all break a global query: shard by `id` → Q1 (list all) and Q4 (global `total/done/pending`) scatter to every shard and must be merged; toggle (Q3) is fine only by luck of PK routing. Shard by any future owner → Q4 is still global per deployment (stats have no owner dimension in the contract). There is no key under which both Q1 and Q4 stay shard-local — so the cluster pays full cross-shard cost on the two hottest reads to solve a write-scaling problem that does not exist.
- **Cross-shard answers are the product's hard part.** Global counts need scatter-gather with a consistency story (snapshot across shards?); ID assignment needs coordination (the app-only `nextId` problem, §2.1, returns wearing a distributed costume); toggle's atomic flip becomes a distributed transaction or an apology.
- **Skill verdict:** "Premature sharding is an anti-pattern: it trades simple transactions for distributed ones." Recorded here as the negative case so a future reader does not re-litigate it without new measurements (§8).

### 4.2 Document NoSQL — REJECTED for this data (skill steps 1–3, hard rules 1–2)

- **The shape is fixed and relational-shaped.** The contract admits exactly `{id, title, done}`; schemaless flexibility purchases nothing, and every field wants a constraint (§5) — PK uniqueness, non-blank title, boolean domain — that relational DBs enforce natively and document stores push back into application code. App-level checks are racy substitutes (skill hard rule 2; step 8).
- **The queries are relational.** Q4 (`total/done/pending`) is `COUNT(*)` + conditional sum over the whole collection; Q1 is an ordered scan. Both are first-class SQL and second-class app-side aggregations in a document store — with the snapshot-consistency of §5.4 to hand-roll.
- **Relationships, if they ever arrive, argue *against* documents here.** Owner/lists/tags (§2.2) as 1:N/M:N with FK integrity and joins is the relational core case; documents would denormalize them (duplicated titles/counts to maintain) — denormalization without a measured requirement is barred by skill hard rule 1.
- **Cost side:** a document store breaks the zero-dependency constraint, adds a server to operate/backup, and its one genuine advantage — horizontal write throughput — addresses the unmeasured problem already disposed of in §4.1.
- **When this would reopen:** a measured requirement for schemaless, evolution-heavy, single-aggregate-root data with no cross-entity invariants. The todo contract has none of those properties; if a future aggregate genuinely has them, that is a polyglot-persistence ADR with its own measured requirement — not a default.

### 4.3 Single-node server relational — DEFERRED, not rejected

See runner-up note in §3. Recording it as deferred (with A→B as a same-model port, §7) rather than rejected keeps the scaling path (skill step 3: vertical → replicas → partitioning) intact: B is where vertical headroom and *eventual* measured replica pressure (§6) would be spent.

---

## 5. Transaction, consistency & concurrency guarantees to enforce in the DB (skill steps 2, 7, 8)

Principle (skill step 8 + hard rule 2): **invariants that matter are enforced by DB constraints and transactions, not by racy application pre-checks.** The existing app checks stay — they produce the contract's error shapes — but they become the *first* line, with the DB as the guarantee. Mapping to current code:

### 5.1 Canonical IDs

- **DB guarantee:** `id INTEGER PRIMARY KEY` (STRICT table) with `CHECK (id > 0)`; DB-generated (`AUTOINCREMENT`/identity semantics so ids are never reused after any future delete). This kills the restart/multi-process reuse hazard of app-side `nextId++` (`server.mjs:10,76`) and the duplicate-id race between concurrent creators.
- **App mapping (unchanged semantics):** the router's canonical check — `/^\d+$/` and `String(Number(rawId)) === rawId` (`server.mjs:145-147`) — keeps non-canonical ids (`01`, `1.0`, `1e0`, `-1`, `abc`) returning `404 {"error":"todo not found"}` rather than leaking a DB type error. The DB constraint is the backstop for DB-direct writers; the app check preserves the contracted 404 shape. Both layers, different jobs.
- **Edge to pin at implementation (NOT_TESTED):** ids must stay within JS `Number` safe-integer range for the contracted JSON shape to be exact; a `CHECK` bound or app-side guard for absurdly large ids is an implementation decision to record then — not silently assumed now.

### 5.2 Title non-blank (and stored trimmed)

- **DB guarantee:** `title TEXT NOT NULL CHECK (length(trim(title)) > 0)` (dialect `trim` semantics pinned at implementation; SQLite `trim()` strips spaces — note tabs/newlines if the implementation accepts them, and make app + DB agree). `NOT NULL` alone is insufficient: `''`/`'   '` satisfy it.
- **App mapping (unchanged):** missing/non-string/blank-after-trim → `400 {"error":"title is required"}` (`server.mjs:71-75`); stored value is `title.trim()` (`server.mjs:76`), so the DB check sees already-trimmed text on the API path and still catches DB-direct writers.
- **Not conflated:** the ≤200-char rule from MIGRATION_SAFETY is a *separate, future* narrowing requiring its own contract amendment + authorization (§7). This record adds no length limit to the first persisted schema, because the current contract has none — inventing one here would be a silent contract change.

### 5.3 Atomic toggle & atomic create

- **Toggle (Q3):** one statement inside one transaction — `UPDATE todos SET done = 1 - done WHERE id = ? RETURNING …` (dialect `RETURNING` or same-transaction re-read). Rows-affected `0` → `404 {"error":"todo not found"}`; `1` → return the updated row. Doing the flip as a DB expression, not app read-modify-write (`server.mjs:147-152` pattern), means two concurrent toggles serialize in the DB and net correctly (double-flip = original) with no lost update. Banned pattern, recorded: `SELECT done …` then app-computed `UPDATE … SET done = ?` outside a transaction.
- **Create (Q2):** single `INSERT` with DB-generated id; the `201` body is the persisted row (id from the insert, `done` default `0`). No app-side counter transaction to race.
- **Other field/domain guarantees:** `done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0,1))` in STRICT SQLite (0/1 ↔ JSON `false`/`true` at the serializer); serializer **whitelists** `{id,title,done}` — when DB rows gain internal columns (e.g. `created_at`, §7), Q1 must not leak them by returning raw rows the way `server.mjs:118` returns raw objects today, unless the contract is amended (MIGRATION_SAFETY §1.3).

### 5.4 Consistency per use case (skill step 2 — deliberately not one global setting)

| Use case | Required guarantee | Mechanism that provides it (target design) |
|---|---|---|
| Q2 create → Q1 list (read-your-writes) | Client sees its created row next read | Single node: committed insert is immediately visible; no replica lag exists to break this (§6) |
| Q3 toggle | Atomic flip; post-toggle reads/stats see the flip | Single-statement `UPDATE` in a transaction (§5.3) |
| Q4 stats | Snapshot-consistent counts; `total === done + pending` always | **One** aggregate statement (`SELECT count(*), sum(done), …`) — a single statement sees one snapshot even under concurrent writes; three separate app counts (today's `server.mjs:123-124` pattern over a mutable array) must not be ported as three queries |
| Q1 list | Stable order across calls | Explicit `ORDER BY id ASC` (today: implicit array insertion order) |
| Isolation level | Stronger-than-needed isolation is a cost, not a virtue (skill step 2) | SQLite's single-writer serialization covers Q2–Q4 without tuning; the A→B port needs only read-committed for these single-row/aggregate shapes. Recorded so nobody adds serializable-everywhere "just in case" |

### 5.5 Durability (target settings — NOT_TESTED, skill step 7)

- SQLite: WAL journal (`journal_mode=WAL`), `synchronous=FULL` as the recommended starting point for create/toggle durability (NORMAL trades a power-loss window for speed — a recorded choice for the implementer/director, not a silent default), `busy_timeout` with bounded retry on `SQLITE_BUSY` for concurrent writers. **All settings are requirements to verify on a disposable copy (§8), not claims about the current fixture** (which has no DB at all).
- Backup/restore evidence (file copy procedure incl. WAL handling, restore rehearsal, RPO/RTO) does not exist yet; §7 requires it before cutover. Unverified = NOT_TESTED, labeled as such wherever repeated.

---

## 6. Caching / queue / replicas — evaluated, rejected for now (skill steps 4–6)

| Layer | Skill's adoption test | Verdict for this fixture | What would have to exist before adoption |
|---|---|---|---|
| **Cache** (step 4) | Name cached data, TTL/invalidation trigger, stampede behavior, and what stale reads break | **REJECT.** The cacheable things are Q1/Q4 — exactly the reads that must reflect the last write (read-your-writes §5.4; `total===done+pending` on every stats response). A cache there is a staleness bug with a TTL. Volume is unmeasured and the dataset is a 1-row-seed table; a DB aggregate over it is cheaper than the invalidation logic | Measured read latency/CPU proving the DB read is the bottleneck; a written invalidation design (e.g. write-through on Q2/Q3, or TTL with an explicit staleness budget the contract tolerates — it currently tolerates none); stampede plan |
| **Queue** (step 5) | Delivery semantics (at-least/at-most-once), ordering, idempotent consumers, DLQ, backpressure — no queue without a consumer contract | **REJECT.** There is no asynchronous work: Q2/Q3 are synchronous request/response in the contract, with the created/updated row returned immediately. No consumer exists (no email, webhook, audit sink, worker). Inserting a queue between `POST` and its `201` body would break the contract shape to serve no consumer | A named async consumer requirement added to `CONTRACT.md`, with delivery/idempotency/ordering/DLQ semantics designed per step 5 — a contract amendment, not an implementation detail |
| **Read replicas** (steps 3, 6) | Scaling order is vertical → replicas → partitioning; horizontal reads need a measured bottleneck; lag must be tolerable per use case | **REJECT.** Single node, unmeasured reads, and replication lag directly attacks §5.4: `POST`→`201` then `GET` missing the row, toggle then stale stats. SQLite-embedded also has no replica topology to add — a replica requirement *is* an A→B trigger (§1) | Measured read-saturation on the single node after indexing/vertical tuning; explicit per-use-case staleness tolerance (contract amendment for Q1/Q4); replica-lag monitoring and read-your-writes routing (e.g. stickiness for the writing client) |

---

## 7. Persistence & migration path (per `database-migration-safety` skill)

This record selects the engine/topology; **`database-migration-safety` governs change execution** (skill hard rule 3). The prior Phase 5 artifact `MIGRATION_SAFETY.md` (expand/backfill/contract for a hypothetical `due_date` + title-narrowing change) remains the template and its §3 authorization flag still applies to every destructive/narrowing element it names. For the in-memory → SQLite step itself, the path is:

0. **Pre-flight on a disposable copy (never first-run on live data).** Inventory the current model (§2.1–2.3 here; MIGRATION_SAFETY §1.2), verify the §8 `node:sqlite` gate, rehearse backup/restore of the DB file incl. WAL handling, and record exact commands + exit codes. Nothing deploys from this step.
1. **Create the persisted schema as its own change** — separate from any feature work: `todos(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL CHECK(length(trim(title))>0), done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)))` in a STRICT table, seed row `id=1, 'Buy milk', 0` so the contracted seed shape (`CONTRACT.md:10`, `server.mjs:9`) is preserved byte-for-byte, DB id sequence continuing from 2 (matching today's `nextId=2` observable behavior).
2. **Swap storage behind unchanged handlers** (future implementation, not this record): Q1–Q4 re-expressed per §5 (`ORDER BY id`, single-statement toggle/aggregate, whitelisting serializer), all statuses/shapes/errors preserved (`201`/`400 title is required`/`400 invalid json`/`404 todo not found`/`413 payload too large`/stats invariant). App checks remain for error shapes; DB constraints become the guarantees (§5 preamble).
3. **Compatibility window:** during cutover both shapes must work — the old in-memory code ignores the DB file (rollback = redeploy old code; **recorded data-loss consequence:** writes made after cutover exist only in the DB file, so rollback without an export/backup loses them — that window and its backup must be an explicit director decision, rehearsed in step 0). Keep old data until verified (MIGRATION_SAFETY skill step 3): do not drop the seed/row set until counts/ids are proven identical.
4. **Future schema evolution** (e.g. `created_at`, optional `due_date`, title ≤200) follows MIGRATION_SAFETY §4 expand → backfill → pre-contract validation → contract in separate releases, with its §2 rollbacks rehearsed on a copy and its §3 `⛔ AUTHORIZATION_REQUIRED` flag on narrowing/destructive steps. This selection adds one enabler and one constraint: a future `created_at` *can* now exist (resolving MIGRATION_SAFETY §1.4.1 option (a) — still a director decision), and any ≤200 `CHECK` must land via that gated path, not with step 2.
5. **Backup/rollback evidence before cutover is declared done:** restore rehearsal on a copy, row-count/id identity checks, and the Gate-D-style HTTP smoke from MIGRATION_SAFETY §5 (health/todos/stats/create errors/toggle) — all director-verified at execution time; here they are NOT_TESTED (§8).

Hard-rule compliance (this record): no denormalization/sharding/polyglot persistence without a measured requirement in an ADR — none proposed (§4, §6); app checks do not substitute for DB constraints — §5 puts invariants in the schema; schema evolution follows `database-migration-safety` — §7.4.

---

## 8. Verification status, execution gates & revisit triggers

**NOT_TESTED by this record (no DB exists, no server was run, no code changed):**

1. `node:sqlite` availability, API surface, and STRICT/WAL/`RETURNING` behavior under the target Node v26 runtime. **Gate:** on a disposable copy, confirm stdlib `node:sqlite` works with zero added dependencies. If it does not, this selection's fallback is the runner-up B **via a director decision** (dependency/server/ops implications + likely `CONTRACT.md` amendment) — never a silent dependency addition by an implementer.
2. Every §5 mechanism (constraints, busy-retry under concurrent writers, aggregate snapshot, toggle atomicity) — to be tested with concurrent writers on a disposable copy per skill step 8, with exact commands/results recorded at implementation time.
3. §5.5 durability settings, backup/restore procedure and evidence, and all §7 cutover steps/rollbacks.
4. Any performance/volume claim — none is made. Revisit triggers (§1) require measurement first: write-contention (`SQLITE_BUSY` rate under concurrent-writer test), p50/p95 latency of Q1–Q4 vs an agreed SLO, DB size/row volume, instance/process count, and any imposed HA/RPO/RTO requirement.

**Checks actually run for this record:** skill load via skill tool (`database-engineering` → loaded); evidence reads listed in the header; `node --check fixtures/fullstack-todo/backend/server.mjs` on the **unchanged** file (see delegation log for exit code). Server NOT run (director smoke-tests); no integration success claimed.

---

## 9. Blockers

- **None for this selection record.** Execution blockers (not blockers here): the §8.1 `node:sqlite` availability gate; cutover data-loss-window/backup decision (§7 step 3); MIGRATION_SAFETY §1.4/§3 open items (`created_at` source decision, >200-title policy + contract amendment, destructive-step authorization) — each must clear via the director before the step it gates.
