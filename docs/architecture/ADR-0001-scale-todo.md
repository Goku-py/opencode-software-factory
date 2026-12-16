# ADR-0001 — Scaling the todo fixture: reject premature microservices/sharding; keep a modular monolith

- Status: **Proposed decision** (design exercise on the fixture; no code changes made or authorised by this ADR)
- Date: 2026-12-16
- Author role: chief-architect (Phase 5 deterministic-upgrade test)
- Skill loaded: `system-design` via the skill tool before writing (stated here and in
  `fixtures/phase4/architecture/DELEGATION_LOG.md`)
- Scenario under review: *"The todo fixture must scale to 10,000 concurrent users; a
  proposal suggests microservices + sharded NoSQL + Redis cache + Kafka queues."*
- Evidence baseline: `docs/architecture/DOMAIN.md`, `fixtures/fullstack-todo/CONTRACT.md`,
  `fixtures/fullstack-todo/backend/server.mjs` (192 lines), `frontend/index.html` (295 lines).

> Procedure followed (skill `system-design` steps 1–8): §1 requirements → §2 workload/failure
> → §3 simplest viable first → §4 alternatives → §5 data decisions → §6 decision →
> §7 operability → §8 measurable assumptions. Unknown numbers are labelled **ASSUMPTION**,
> never presented as facts. Hard rule applied: *no component without a named requirement
> forcing it.*

---

## 1. Requirements (skill step 1)

### 1.1 Functional requirements (evidenced, not assumed)

From CONTRACT/DOMAIN — this is the entire functional surface:

| # | Requirement | Evidence |
|---|---|---|
| F1 | `GET /api/todos` returns the full todo list (`{id,title,done}` objects) | CONTRACT:10; `server.mjs:117-120` |
| F2 | `POST /api/todos {title}` creates a todo, `201` + created object, synchronously | CONTRACT:11; `server.mjs:49-79` |
| F3 | `POST /api/todos/:id/toggle` flips `done`, `200` + updated object, synchronously | CONTRACT:12; `server.mjs:133-155` |
| F4 | `GET /api/stats` returns live `{total,done,pending}` counts | CONTRACT:13; `server.mjs:122-126` |
| F5 | `GET /api/health` → `{"status":"ok"}`; UI served at `GET /`; unknown → `404` JSON | CONTRACT:9,14; `server.mjs:95-115,157-159` |
| F6 | Validation: title required/non-blank-trimmed (`400`), malformed JSON (`400`), oversized body (`413`), unknown/non-canonical id (`404`) | `server.mjs:20,54-75,146-151` |

Everything else is **absent** and therefore not a scaling requirement unless the director
adds it: no accounts/auth, no per-user lists (one global list — DOMAIN A1), no edit/delete,
no pagination/filtering, no async/background work, no notifications, no search.

### 1.2 Nonfunctional requirements — quantified, with assumptions labelled

The scenario supplies exactly one number: **10,000 concurrent users**. Everything needed
to choose an architecture (request rate, dataset size, latency/availability/durability
targets) is unspecified, so the values below are explicit **ASSUMPTIONs to be confirmed or
replaced by the director** (§8 turns each into a measurement). Arithmetic is shown so the
assumptions can be challenged.

| # | NFR | Quantified value | Basis |
|---|---|---|---|
| N1 | Concurrency | 10,000 concurrent *active* users at peak (**ASSUMPTION S-A1**: "concurrent" = simultaneously connected and issuing requests, not total registered accounts) | Scenario statement |
| N2 | Request rate | Derived, range — see §1.3 (**ASSUMPTION S-A2** activity model) | Derived below |
| N3 | Latency | p95 < 200 ms for reads (list/stats), p95 < 100 ms for writes (create/toggle) at target load (**ASSUMPTION S-A3**, typical interactive targets; *not* in CONTRACT) | Assumed |
| N4 | Availability | 99.9% monthly for the API (**ASSUMPTION S-A4**; CONTRACT is silent) | Assumed |
| N5 | Durability | **Currently zero**: state is an in-memory array, lost on restart (`server.mjs:9-10`). If "scale" implies real users, durability must be *added as a requirement* — **ASSUMPTION S-A5**: no data loss on process restart; RPO ≈ 0 for acknowledged writes | Assumed (new) |
| N6 | Consistency | Strong, read-your-writes: a `201`/`200` response is immediately visible to subsequent `GET`s; stats always consistent with the list (current single-process behaviour, DOMAIN I-STATS-DERIVED) | Evidenced behaviour |
| N7 | Dataset size | Unknown. **ASSUMPTION S-A6a** (shared list, current model): 10,000 users share one list; even 100k todos ≈ 7–10 MB JSON. **ASSUMPTION S-A6b** (if per-user lists were later required — *not* in contract): 10k users × 100 todos = 1M todos ≈ 50–100 MB. Either fits one node comfortably | Assumed, both branches |
| N8 | Cost / operability | Zero external dependencies, Node stdlib only (CONTRACT:4); operated by a tiny team (**ASSUMPTION S-A7**: no dedicated platform team; on-call = the developers) | Evidenced + assumed |
| N9 | Response size bound | `GET /api/todos` returns the *entire* list every time (`server.mjs:118`) — cost is O(list size) per read. This, not write throughput, is the first real scaling risk (see §2) | Evidenced |

### 1.3 Workload arithmetic (from S-A2 — range, not a point claim)

Activity model **ASSUMPTION S-A2**: each active user (a) loads the list once per session,
(b) refreshes/reads every ~30 s while active, (c) performs a write (create *or* toggle)
every ~2 minutes. At 10,000 concurrent users that gives:

- Reads (`GET /api/todos` + stats): 10,000 / 30 s ≈ **~330 reads/s**
- Writes: 10,000 / 120 s ≈ **~85 writes/s**
- Total ≈ **~400–500 requests/s peak**

Sensitivity: if users are 6× more active (read every 5 s, write every 20 s), total ≈
2,400 rps reads + 500 rps writes ≈ ~3,000 rps. Even this aggressive branch is a modest
load for a single modern Node process serving small JSON — *provided the response payload
is small*. With S-A6b (1M todos in one shared list) each list read would serialise the
whole list (~50 MB) — that breaks N3 long before CPU does, and **no amount of sharding,
caching, or queueing fixes an O(n)-per-request contract**; pagination/filtering (a
contract change) or per-user lists (a domain change) would. Both are outside the stated
scenario and are flagged as director decisions, not smuggled into this ADR.

## 2. Workloads and failure conditions (skill step 2)

Expected load shape: read-heavy (~80% reads in S-A2), diurnal peak (assumed; unmeasured),
writes are tiny (one title ≤ body cap, one boolean flip), reads are the expensive side
because of N9. No background/batch/async load exists in the requirements (F1–F6 are all
synchronous request/response).

| Failure condition | Where it bites in the current/simplest design | Consequence | Mitigation carried into §3/§7 |
|---|---|---|---|
| Process crash / restart | In-memory array (`server.mjs:9-10`) | **Total data loss**, reseed to 1 todo | Durable single-node store (S-A5); restart-reseed behaviour must be retired deliberately |
| Event-loop saturation | Single-threaded Node; `JSON.stringify` of a huge list blocks the loop for *all* requests | Latency collapse for everyone (head-of-line), not graceful degradation | Payload bound/monitoring (§7); pagination decision if S-A6b materialises |
| Oversized/malformed input flood | Already handled: 64 KiB cap → `413` (`server.mjs:20,54-56`); bad JSON → `400`, server survives (`server.mjs:176-181`) | None beyond rejected requests | Keep; add rate-limit only if abuse is a stated requirement (it is not) |
| Toggle retry / double-submit | Toggle is a non-idempotent flip (DOMAIN §4.1) | Double-flip returns to original state — user-visible corruption of intent | Unchanged by scaling design; needs a domain decision (idempotent set / version), not infrastructure |
| Concurrent toggles of same todo | Serialised today by the single event loop | Last-flip-wins is well-defined today; replicas/queues would make it racy | Strong-consistency single-writer path (§3) preserves today's semantics |
| Single-instance hardware/node loss | One process | Full outage until restart (violates S-A4 if 99.9% is real) | Only fixed by ≥2 instances + shared store — *earned only if S-A4 is confirmed* (§4, option C) |
| Dependencies (if added) | Each added system (cache, broker, shards) is a new failure + staleness/divergence source | Partial outages, stale reads, lag, split-brain — failure modes the requirements never asked for | Rejected in §6 precisely because they add failure conditions without relieving a named bottleneck |

## 3. Simplest viable architecture first (skill step 3)

**Option B (recommended — evolutionary monolith).** Keep the existing single Node process
and its exact contract/domain rules. Change only what the requirements force:

1. **Externalise state to one durable single-node store** (relational DB, one instance —
   §5) behind a small repository interface: todos table + `nextId` sequence. This buys
   S-A5 durability and is the prerequisite for *any* later horizontal step. All domain
   rules (trim/non-blank title, canonical ID, flip, derived stats) stay in the process.
2. **Keep everything synchronous.** Create/toggle remain immediate `201`/`200` (F2/F3,
   N6). No queue: there is no async work to defer.
3. **Keep reads direct** (no cache): `GET /api/todos` reads current state from the store;
   stats are counted live (F4/N6). Add pagination **only if** §8 measurement shows list
   payload threatening N3 — as an explicit contract amendment.
4. **One deployable unit, one process** (plus the DB). Rollback = redeploy prior binary
   against a backward-compatible schema (expand/contract migrations, cf. MIGRATION_SAFETY).

This satisfies S-A1–S-A7 at the S-A2 derived rates (~500 rps, ~3,000 rps aggressive branch)
with the least new failure surface. Complexity beyond this must be *earned* by a measured
breach (§8 triggers), per the skill's hard rule.

## 4. Alternatives compared (skill step 4)

Scored against §1 requirements. "Industry standard does X" is not scored — only fit.

| Criterion | A. Status quo: in-memory monolith | B. Monolith + durable single-node DB **(chosen)** | C. Stateless replicas ×N + shared DB | D. Proposal: microservices + sharded NoSQL + Redis + Kafka |
|---|---|---|---|---|
| Meets F1–F6 honestly | Yes | Yes | Yes | Yes, eventually — after large rewrite |
| N3 latency at ~500–3,000 rps (S-A2) | Likely yes at S-A6a sizes; payload-bound at S-A6b | Yes (same, minus in-memory risk) | Yes | Unproven: added hops (service→cache→broker→shard) *raise* p95 unless each hop is justified |
| N6 strong consistency / read-your-writes | Native (one process) | Native (one writer) | Achievable (shared DB, single-writer semantics) | **At risk**: cache staleness (Redis), async lag (Kafka), scatter-gather stats across shards |
| N5 durability | **No** — restart = data loss | Yes | Yes | Yes, at high complexity cost |
| N4 availability 99.9% (if real, S-A4) | No (single process) | No (single node = SPOF) | Yes-ish (node loss survives) | Yes-ish, but many more partial-failure modes |
| Failure blast radius | Whole service, but only one failure mode (crash) | DB or process; both simple | Shared DB is the SPOF instead | Largest: any service/cache/broker/shard failure degrades a slice; hardest to reason about |
| Ops cost / team fit (N8, zero-dep stdlib) | Minimal | Low (one DB to run + back up) | Medium (LB, N instances, shared-state discipline) | **High**: 4+ distributed systems, distributed tracing, shard rebalancing, consumer lag — for a 2-command domain |
| Toggle correctness under concurrency | Serial flip ✓ | Serial flip ✓ | Needs care (row-level atomic update) ✓ doable | Flip across cache/queue/shard = lost-update & double-flip hazards ✗ |
| `GET /api/stats` (global counts) | O(n) ✓ | `COUNT` ✓ | `COUNT` ✓ | Scatter-gather over shards; eventual counts ✗ vs F4 "live counts" |
| Time/cost to reach | 0 (exists) | Small, incremental | Medium | Large; rewrite risk dwarfs any measured benefit |

**Data decisions (skill step 5):** relationships are a single flat list with one aggregate
root (DOMAIN §3.1); transactions needed are single-row (insert; atomic flip); queries are
"list all", "find by id", "count by done" — all trivially served by one relational table
with a PK index, matching today's serialiser shape (`{id,title,done}`). There is no
document-graph, no time-series, no geo, and no cross-entity transaction forcing NoSQL.
Caching needs a *named* bottleneck — none measured (§2 names payload size, which a cache
does not fix and staleness would corrupt). Queues need async work — none exists (F1–F6
all synchronous). Sharding needs single-node data/write saturation — S-A6 arithmetic shows
1M todos ≈ tens of MB; nowhere near it.

## 5. Decision (skill step 6)

**DECISION: Reject the microservices + sharded NoSQL + Redis + Kafka proposal as premature.
Adopt Option B** (evolutionary modular monolith: existing single Node process + exact
contract, state externalised to a single durable relational store), with Option C
(stateless replicas + shared DB) as the pre-approved next step *iff* §8 triggers fire.

Requirement-based justification for the explicit rejection (each rejected component lacks
a forcing requirement from §1):

- **Microservices — REJECTED.** No requirement forces a service split: one aggregate,
  two commands (DOMAIN §4.2), invariants spanning the whole list (unique/monotonic IDs,
  derived stats) that splits would turn into distributed transactions. No independent
  scaling, deploy, or team-boundary requirement exists (N8: tiny team, zero-dep stdlib).
- **Sharded NoSQL — REJECTED.** No data-volume or write-throughput requirement approaches
  single-node limits (S-A6: ≤ ~100 MB / ~85–500 writes/s derived). Sharding would
  directly damage F4 (global live stats → scatter-gather) and N6. Relational single node
  matches the flat, single-table, single-row-transaction shape exactly.
- **Redis cache — REJECTED.** No measured read bottleneck is named; the evidenced risk
  (N9, O(n) payload) is not relieved by caching, and staleness would break N6/F4 (stats
  are defined as *live* counts). Revisit only with §8 measurements showing repeated-read
  latency dominated by store reads at small payloads.
- **Kafka queues — REJECTED.** No asynchronous/decoupled workload exists in F1–F6; every
  operation contractually returns the updated object synchronously. A broker would insert
  lag and at-least-once redelivery hazards (fatal to non-idempotent toggle) between the
  command and its `200`.

This is a *negative-case* application of the skill's hard rule: the proposal selects
technology by fashion; zero of its four components trace to a §1 requirement.

## 6. Consequences

Positive: durability path without rewrite; contract/domain rules preserved verbatim;
one deployable + one store to operate/back up; clean upgrade path to Option C (stateless
replicas) because the store is already externalised; rollback stays trivial (§7).
Negative/accepted: single node remains a SPOF until Option C triggers (S-A4 99.9% is
*assumed*, §8-A4) — accepted consciously, not accidentally; O(n) list payload (N9) remains
the known ceiling and needs the pagination/per-user decision if datasets grow (director
decision, §8-A6). No code is changed by this ADR itself.

## 7. Operability upfront (skill step 7): monitoring, recovery, rollback

Defined now, tied to §1 NFRs — not bolted on:

- **Monitoring signals (each tied to a requirement):** request rate + error rate by
  endpoint/status (N2/N4); p50/p95/p99 latency per endpoint (N3); process restarts and
  event-loop lag (single-node saturation, §2); list-response payload bytes + todo count
  (N9 — the earliest warning of the O(n) ceiling); DB CPU/connections/disk + slow queries
  (store saturation); a periodic consistency probe comparing `GET /api/stats` against the
  list it derives from (N6/F4). Alert thresholds are the §8 trigger values, once baselined.
- **Recovery:** process crash → restart against the durable store (no reseed/data loss —
  the S-A5 fix; rehearsed on a copy first); store loss → restore from scheduled backups /
  point-in-time recovery (restore *rehearsed* before it is relied on — cf. MIGRATION_SAFETY
  rollback rehearsal discipline); node loss under Option C → LB drains dead instance,
  shared store unaffected.
- **Deployment / rollback:** single binary, blue/green or restart-replace; schema changes
  via expand → backfill → contract as separate deploys (never bundled — MIGRATION_SAFETY
  §4), each step backward-compatible so rollback = redeploy previous binary, schema left
  harmlessly in place; data written in a rolled-back window is preserved, never silently
  dropped. No partial-fleet version skew beyond one release because there is one service.

## 8. Measurable assumptions to test + revisit triggers (skill step 8)

Nothing in §1.2 is measured yet; each assumption gets a test and a numeric trigger that
would change the decision. **All load testing below is NOT_TESTED by this ADR** (design
exercise, no shell/code in this task) — the director/implementer runs them and records
numbers, not opinions.

| ID | Assumption / risk | Measurement | Revisit trigger (proposed threshold for director approval) |
|---|---|---|---|
| M1 | S-A2 rates (~500 rps; ~3,000 rps aggressive) | Load test Option B: 10k concurrent sessions, S-A2 mix, sustained 15 min + 2× spike | If p95 > 200 ms reads / > 100 ms writes (S-A3) at target rate with CPU > 70% post-profiling → evaluate Option C replicas |
| M2 | S-A6 dataset/payload (N9 O(n) reads) | Grow list to 10k / 100k / 1M todos; measure `GET /api/todos` bytes + p95 at each size | If p95 breach is payload-dominated → contract decision: pagination and/or per-user lists (domain change, not infra) |
| M3 | Toggle correctness (N6) under concurrency | Concurrent toggle storm on one id + mixed writes; assert final state = parity of *acknowledged* toggles, stats consistent | Any lost/double-counted flip → fix at write path (atomic update/locking) before any scale-out |
| M4 | S-A4 availability 99.9% real? | Director confirms/denies the SLO; if real, chaos-test single-node loss | Confirmed SLO + node-loss drill failure → promote Option C (replicas + shared DB) |
| M5 | S-A5 durability on restart | Kill -9 mid-write-load; restart; assert acknowledged todos survive, `nextId` monotonic | Any acknowledged-write loss → store/backup design is wrong; fix before scale work |
| M6 | S-A1 "10,000 concurrent" meaning | Director pins: concurrent sessions vs registered users vs rps, and per-user vs shared list | If per-user lists/auth required → new functional requirements; re-run this ADR process (ownership scoping changes the data model) |

**What would change this decision:** measured breach of M1/M2 triggers, a confirmed
availability SLO (M4), a per-user/ownership requirement (M6), or a genuinely async
workload appearing in F1–F6. Absent one of those, adding services/shards/cache/queues
remains unjustified complexity. Revisit = new ADR superseding this one, with the
measurement attached.
