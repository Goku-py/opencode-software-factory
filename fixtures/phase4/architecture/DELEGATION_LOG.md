# Delegation Log — chief-architect, Phase 4 Batch A

- Start (ISO-8601): 2026-12-16T00:00:00Z
- End (ISO-8601): 2026-12-16T00:00:00Z
- Task: Write `fixtures/phase4/architecture/ARCHITECTURE.md` (ADR for Phase 4 cross-department fixture: flows, dependency rules, ownership/isolation, per-flow acceptance evidence) and this log. Owned trees only: `docs/architecture/*`, `fixtures/phase4/architecture/*`. No delegation, file tools only. This log was the first file written, per dispatch.

## Files created

- `fixtures/phase4/architecture/DELEGATION_LOG.md` (this file; written first, then finalised)
- `fixtures/phase4/architecture/ARCHITECTURE.md` (107 lines)

No other files created or edited.

## Checks run (file tools only; no shell — shell deny-by-default, and none dispatched)

- Re-read `fixtures/fullstack-todo/CONTRACT.md` (26 lines) — verified: one-owner-per-tree rule (line 3: frontend → `frontend/`, backend → `backend/`, neither edits the other's tree); contract-before-delegation style; shared evidence requirement (lines 24–26: `DELEGATION_LOG.md` per tree with ISO-8601 start/end, files, checks + exit codes, blockers verbatim).
- Re-read `docs/ARCHITECTURE.md` (53 lines) — verified: style to mirror (principle table, layout, delegation DAG); Phase 3 status stating 11 further specialists specified but **not activated** (lines 47–48) — recorded as a director-decision risk in the ADR, not silently assumed away.
- Read `workflows/delegation-workflow.md` (14 lines) — verified: ready-frontier = dependencies met (§3), launch frontier together (§4), failure path record→narrower retry→BLOCKED/FAIL (§7), per-item PASS/FAIL/BLOCKED/NOT_TESTED reporting (§8). Cited in ADR §§2/4.
- Read repo root (`.`) and `.opencode/agents/` directory — verified actual paths: agents present are `backend-specialist.md`, `chief-architect.md`, `factory-director.md`, `frontend-specialist.md`, `principal-reviewer.md`, `qa-lead.md`, `research-scientist.md` (7 files); no Creative/Data/ML/Platform/Performance/Security agent files observed — noted in ADR Risks.
- Glob `fixtures/**/*` — verified the only existing fixture was `fixtures/fullstack-todo/` (`CONTRACT.md`, `frontend/{index.html,DELEGATION_LOG.md}`, `backend/{server.mjs,DELEGATION_LOG.md}`) before this task.
- Re-read the created `fixtures/phase4/architecture/ARCHITECTURE.md` in full (107 lines) and grep-checked `F1|F2|F3|F4|F5|F6` (31 matches) — verified all six dispatched flows appear in §1 (components/flows), §2 (dependency rules: wait-on-prerequisite, concurrent-if-independent, no cycles/gate-skipping, contention serialises), §3 (ownership/isolation per proposed `fixtures/phase4/<slug>/` tree), and §4 (acceptance evidence per flow).
- Tests / shell commands: NOT_TESTED — not run. Reason: dispatch restricts this role to file tools (no shell per permissions); no code was created, so no executable check applies.

## Blockers (verbatim)

- None blocking delivery of the two files above. Non-blocking limitations encountered, verbatim from tool results:
  - Read of `fixtures/phase4` before creation returned: `File not found: fixtures/phase4` — resolved: `write` created the `fixtures/phase4/architecture/` tree.
  - Glob `.opencode/agents/*` returned: `No files found` — resolved: directory read of `.opencode/agents` listed the 7 agent files above.
  - Exact time-of-day unavailable to this role (no shell/clock tool; system context supplied only the date 2026-12-16) — timestamps above are therefore date-truncated to `T00:00:00Z` rather than an invented clock time; director may substitute real clock times on receipt.
- Open item (not a blocker for this ADR, flagged for director): which Phase 4 roles have activated agents in `.opencode/agents/*.md`, and confirmation of the proposed tree slugs in ADR §3, must be decided before any F1–F6 delegation launches.

---

## Phase 5 — domain-modeling (2026-12-16)

- Date: 2026-12-16 (date-only per dispatch; no clock tool available to this role)
- Skill loaded: `domain-modeling` (exact ID), via the skill tool, as the first action of this phase — before any file reads/writes for this task.
- Task: Write `docs/architecture/DOMAIN.md`, a compact evidence-derived domain model for the todo fixture (entities/invariants, pending/done lifecycle + toggle/validation incl. canonical IDs, aggregate boundary, commands/queries mapped to endpoints, open questions incl. `due_date`), and append this Phase 5 section. Owned trees only: `docs/architecture/*`, `fixtures/phase4/architecture/*`. No delegation, no shell (deny-by-default).

### Files created / edited (Phase 5)

- Created: `docs/architecture/DOMAIN.md`
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section; Phase 4 content above untouched)

No other files created or edited.

### Checks run (file tools only; no shell, no server, no tests executed)

- Read in full: `fixtures/fullstack-todo/CONTRACT.md` (27 lines), `fixtures/fullstack-todo/backend/server.mjs` (192 lines), `fixtures/fullstack-todo/frontend/index.html` (282 lines), `fixtures/phase4/backend/MIGRATION_SAFETY.md` (163 lines), and this log (30 lines, pre-append).
- Attempted read of `docs/architecture/` returned `File not found: docs/architecture` — resolved: `write` created the tree with `DOMAIN.md` inside it.
- Grep-verified the created `docs/architecture/DOMAIN.md` for `due_date|Canonical|ToggleTodo|NOT_TESTED` (26 matches) — confirming the canonical-ID rule, toggle lifecycle, commands catalogue, proposed-extension section, and NOT_TESTED labelling are present.
- Tests / server runs: NOT_TESTED — not run. Reason: dispatch restricts this role to file tools (no shell); the invariant tests in DOMAIN.md §6.2 (T1–T12) are specifications for the director/implementer to execute, marked NOT_TESTED in the artifact.

### Blockers (verbatim)

- None blocking delivery of `docs/architecture/DOMAIN.md` and this log section.
- Open modeling questions recorded in DOMAIN.md §8 for the director (not blockers for this artifact; blockers for *adopting* the §5 extension): `due_date` backfill source (`created_at` does not exist today), `due_date` type/timezone/client-supply, title ≤200 error shape + remediation policy + authorisation (per `MIGRATION_SAFETY.md` §§1.4, 3), list-order guarantee, toggle idempotency, empty-list legality, duplicate-title intent.
- Exact time-of-day unavailable (no shell/clock tool) — date-only timestamp used, per dispatch allowance.

---

## Phase 5 review L2 — citation refresh (2026-12-16)

- Date: 2026-12-16 (date-only; no clock tool available to this role)
- Task: Step-10 review L2 cure — re-read current `fixtures/fullstack-todo/frontend/index.html` (now 295 lines, post-D1/D2 fix) and `fixtures/fullstack-todo/backend/server.mjs` (192 lines); update every `UI:`/`SERVER:` line citation in `docs/architecture/DOMAIN.md` to current locations, verified by reading + grep. Citations only, substance unchanged, plus a dated "Citation refresh (Phase 5 review L2)" note at the top of `DOMAIN.md`. Owned trees only (`docs/architecture/*`, `fixtures/phase4/architecture/*`).

### Files edited (this section)

- Edited: `docs/architecture/DOMAIN.md` (citation-refresh note at top + citation remaps below)
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section)

No other files created or edited.

### Checks run (file tools only; no shell, no server, no tests executed)

- Re-read in full: current `frontend/index.html` (295 lines), current `backend/server.mjs` (192 lines), `docs/architecture/DOMAIN.md` (pre-edit, 296 lines), and this log's Phase 5 section.
- Grepped `docs/architecture/DOMAIN.md` for `UI:[0-9]` (12 lines / 14 citation tokens pre-edit) and `SERVER:[0-9]` (35 lines) — enumerated every token before editing.
- Grep-verified anchors in current sources, e.g. frontend: `titleInput.value.trim()` :256, `checkbox.checked` :136, `Array.isArray` :196, toggle fetch :218, success `loadTodos(id, action)` :229, failure resync `loadTodos(id, action, true)` :241, `empty.hidden = todos.length !== 0` :129, `.title-done` CSS :55, `id="empty"` :96, `id="todo-title"` :86, toggle listeners :162-163; server: seed/nextId :9-10, `MAX_BODY_BYTES` :20, canonical-ID :146, flip :152, stats :122-124, raw list send :118.
- Post-edit grep: `UI:[0-9]` in `DOMAIN.md` shows only the new numbers (12 lines); stale-token grep (`UI:245|UI:216|UI:231|UI:132|UI:226|UI:237|UI:141|UI:194|UI:127`) returns no stale UI citation (sole hit is the new, correct `UI:134-163`, matched on its `UI:134` prefix).
- Tests / server runs: NOT_TESTED — not run (no shell for this role; citations-only change).

### Citations remapped (11 changed; old → new)

| # | Old (`UI:`) | New (`UI:`) | Anchor verified in current `index.html` |
|---|---|---|---|
| 1 | `UI:245` | `UI:256` | `var title = titleInput.value.trim();` (submit handler) |
| 2 | `UI:245-250` | `UI:256-263` | trim :256; empty-title block :257-263 (incl. D2 `aria-invalid`/`aria-describedby` :259-260) |
| 3 | `UI:216-219` | `UI:218-221` | toggle `fetch(.../toggle)` POST, no body :218-221 |
| 4 | `UI:231-240` | `UI:233-244` | toggle-failure `.catch` + resync `loadTodos(...)` :233-244 |
| 5 | `UI:132-161` | `UI:134-163` | checkbox creation :134 → `change`/`click` toggle listeners :162-163 |
| 6 | `UI:226-230` | `UI:228-232` | toggle-success `.then` → `return loadTodos(id, action)` :228-232 |
| 7 | `UI:237` | `UI:241` | failure-resync call `loadTodos(id, action, true)` :241 |
| 8 | `UI:141-143` (in `UI:55,141-143`) | `UI:143-145` (in `UI:55,143-145`) | `if (todo.done) { title.className = "title-done"; }` :143-145 |
| 9 | `UI:134` | `UI:136` | `checkbox.checked = Boolean(todo.done);` :136 |
| 10 | `UI:194-196` | `UI:196-198` | `if (!Array.isArray(todos))` error guard :196-198 |
| 11 | `UI:127` (in `UI:96,127`) | `UI:129` (in `UI:96,129`) | `empty.hidden = todos.length !== 0;` :129 |

Unchanged after verification (3 `UI:` tokens): `UI:86-87` (title input, no `maxlength`), `UI:55` (`.title-done` CSS), `UI:96` (`#empty` "No todos yet" element) — all still at those lines (insertions are below them in the script).

`SERVER:` citations: **0 remapped** — `backend/server.mjs` is unchanged at 192 lines and every cited anchor verified at its existing line (seed/counter :9-10, body cap :20, empty-body :60-63, JSON parse :65-70, title validation :71-76, canonical ID :146, not-found :147-151, flip :152, stats :122-125, raw send :118, trailing-slash :89-90, root serve :95-110, catch-all 404 :157-159, etc.).

### Substance discrepancy check

- **None affecting `DOMAIN.md` substance.** The D1/D2 frontend additions observed while re-reading (`aria-invalid`/`aria-describedby` set on empty submit :259-260, removed in `clearError` :118-119 and on `input` :247-252; failure-resync now passes `id, action` to restore focus :239-241) are accessibility/focus presentation changes. DOMAIN's cited claims remain true as worded (trim-then-inline-error with no request sent; toggle success/failure re-reads/resyncs the list; checkbox/`title-done` are views of `done`). No domain entity, invariant, transition, validation rule, endpoint, or open question required change; edit was citations-only plus the dated note, per dispatch.
- Blockers: none. Exact time-of-day unavailable — date-only used.

---

## Phase 5 deterministic-upgrade tests — Steps 1–2 (2026-12-16)

- Date: 2026-12-16 (date-only per dispatch)
- Sequential order honoured: Step 1 (`system-design`) completed and written before Step 2 skill (`feature-map-statechart`) was loaded.
- Skills loaded (via skill tool, in order): (1) `system-design` — stated here and at the top of `docs/architecture/ADR-0001-scale-todo.md`; (2) `feature-map-statechart` — stated here and at the top of `docs/architecture/FEATURE_MAP.md`.
- Owned trees only worked in: `docs/architecture/*`, `fixtures/phase4/architecture/*`. No code changed (design exercise). No delegation, no shell.

### Step 1 — System design scenario → `docs/architecture/ADR-0001-scale-todo.md`

- Scenario: scale the todo fixture to 10,000 concurrent users; proposal = microservices + sharded NoSQL + Redis cache + Kafka queues.
- Evidence re-read before writing: `docs/architecture/DOMAIN.md`, `fixtures/fullstack-todo/CONTRACT.md`, `backend/server.mjs`, `frontend/index.html`.
- ADR contents per `system-design` steps 1–8: quantified functional requirements (F1–F6 from CONTRACT, evidenced) and nonfunctional requirements (N1–N9, unknowns labelled ASSUMPTION S-A1…S-A7 with workload arithmetic: ~330 reads/s + ~85 writes/s at 10k users under stated activity model, ~3,000 rps aggressive branch); workload/failure table (process crash = total in-memory loss today, event-loop/O(n)-payload saturation, toggle-retry parity hazard, etc.); simplest-viable-first Option B; 4-option trade-off table (A status-quo in-memory, B monolith + durable single-node relational store, C stateless replicas + shared DB, D the proposal); explicit data decisions (§5 of ADR).
- **Decision: REJECT the proposal as premature; adopt Option B** (existing modular monolith + exact contract, state externalised to one durable single-node store; Option C pre-approved only if measured triggers fire). Requirement-based rejection recorded per component: microservices (no split-forcing requirement; one aggregate/two commands, list-wide invariants), sharded NoSQL (S-A6 dataset ≤~100 MB / ~85–500 writes/s derived — nowhere near single-node limits; sharding breaks live global stats), Redis (no measured bottleneck; payload-O(n) risk unrelieved, staleness breaks strong consistency), Kafka (no async workload exists; all ops synchronous, broker adds lag/redelivery hazard to non-idempotent toggle).
- Operability upfront (ADR §7): monitoring signals tied to NFRs, recovery (restart on durable store, rehearsed restore), rollback (single binary + expand/contract schema, prior-binary redeploy). Measurable assumptions M1–M6 with numeric revisit triggers (ADR §8); all load testing marked NOT_TESTED by this design exercise.
- One self-correction during writing: an arithmetic typo in the sharding justification (`~85–8,000 writes/s`) was caught and edited to `~85–500 writes/s` (consistent with §1.3 derivation) before this log was written.

### Step 2 — Feature map → `docs/architecture/FEATURE_MAP.md`

- Evidence re-read before writing: `DOMAIN.md`, `CONTRACT.md`, current `server.mjs` (192 lines), current `index.html` (295 lines), plus `tests/integration_test.py` (120 lines, read in full for verbatim check names). Glob `**/architecture_check.py` → no file found (also `scripts/architecture_check.py` absent); only unrelated `tests/contrast_check.py` exists — recorded in FEATURE_MAP §5 as a gap source, not invented.
- Note on current frontend: the `input` handler (@ :247-252) now dismisses the error via `clearError()` (:251) rather than the removeAttribute-only form seen in an earlier session read; line count and all DOMAIN-cited anchors are unchanged, and FEATURE_MAP cites the current form. No DOMAIN.md citation was affected (none covers :247-252).
- FEATURE_MAP contents per skill deliverable shape: (1) feature inventory FM-1…FM-7 with UI/API entry points, owners, evidence ( incl. FM-4 stats as API-only, no UI entry); (2) statechart table SC-1…SC-6 (∄→Pending on valid create; Pending⇄Done on toggle; guard-failure no-op transitions; unknown routes) + accompanying Mermaid `stateDiagram` (table is authoritative); (3) error/recovery per transition table (validation shapes, non-idempotent create/toggle retry hazards with parity/duplication consequences, UI resync paths, no terminal states); (4) persistence behaviour (in-memory only, nothing survives restart, `nextId` resets per process, no schema/migrations, `due_date` PROPOSED-not-adopted); (5) invariants table (below); §6 maintenance/drift rule.
- **Invariants: 9 rows** (I-1…I-9: DOMAIN's six — I-ID-UNIQUE, I-ID-MONOTONIC, I-TITLE-NONBLANK, I-DONE-BOOLEAN, I-STATS-DERIVED, I-LIST-ORDER — plus I-CANONICAL-ID, I-TOGGLE-FLIP, I-REJECTED-NO-EFFECT from DOMAIN §3.3/§4.1/§3.4). Each linked to verbatim `tests/integration_test.py` check names/lines or marked gap. Result: **3 NOT_TESTED-gap** (I-1 unique, I-2 monotonic, I-6 order — no executable check; spec-only in DOMAIN §6.2 T2/T8), **6 PARTIAL** (I-3 trim-on-store unasserted, I-4 all-items boolean type, I-5 single-scenario stats, I-7 extra non-canonical forms, I-8 reverse flip, I-9 toggle-rejection list-equality). 0 fully covered end-to-end as general invariants; adjacent contract checks listed separately in FEATURE_MAP §5. Suggested closure: extend director-owned `tests/integration_test.py` with multi-create/property checks (outside this role's owned trees). Nothing in this section was executed by this role (no shell) — coverage means "check exists and asserts", execution status NOT_TESTED here.

### Files created / edited (Steps 1–2)

- Created: `docs/architecture/ADR-0001-scale-todo.md`
- Created: `docs/architecture/FEATURE_MAP.md`
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section)

No other files created or edited.

### Checks run (file tools only)

- Full reads listed above for both steps, before each write; sequential skill loads verified in order.
- Grep-verified FEATURE_MAP invariant rows: pattern `^\| I-[0-9] \|` → 9 matches (I-1…I-9), confirming the reported count.
- Glob-verified absence of `architecture_check.py` (both `scripts/architecture_check.py` and `**/architecture_check.py`).
- Tests / load tests / server runs: NOT_TESTED — not run (no shell for this role; both artifacts are documentary/design, and all execution claims are explicitly marked NOT_TESTED therein).

### Blockers (verbatim)

- None blocking delivery of either artifact.
- Open director decisions carried forward (recorded in ADR §8 / FEATURE_MAP §6, not blockers for these documents): confirm/deny assumed NFRs S-A3/S-A4 (latency/availability SLOs) and the meaning of "10,000 concurrent" (M6, incl. shared-vs-per-user lists); pagination/per-user decision if payload measurement (M2) breaches; toggle idempotency decision (DOMAIN §8 Q5).
- Exact time-of-day unavailable (no shell/clock tool) — date-only used, per dispatch.

---

## Phase 5 follow-up — SCENARIOS.md standards verification (2026-12-16)

- Date: 2026-12-16 (date-only)
- Task: Write `docs/architecture/SCENARIOS.md` — seven scenario decisions (S1–S7), each with verdict (ADOPT/REJECT/DEFER), driving requirement, trade-offs, measurable revisit trigger; S1 cites ADR-0001, S5 cites `DB_SELECTION.md`, S6 cites `RELIABILITY.md`, S2 references DB_SELECTION §5 guarantees, S7 uses the `/api/stats` additive precedent + expand/backfill/contract. Owned tree only this section: `docs/architecture/*` (+ this log append in `fixtures/phase4/architecture/*` per dispatch).
- Skills: `system-design` already loaded earlier this session (ADR-0001). `database-migration-safety` (optional for S7): **NOT loaded** — skill-tool load returned `Permission denied: skill`; proceeded on `fixtures/phase4/backend/MIGRATION_SAFETY.md` artifact evidence and stated NOT-loaded in SCENARIOS.md header. No substitute skill was claimed.

### Files created / edited

- Created: `docs/architecture/SCENARIOS.md`
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section)

No other files created or edited. No code changes.

### Evidence read / checks run (file tools only; no shell, nothing executed)

- Read in full: `fixtures/phase4/backend/DB_SELECTION.md` (189 lines), `fixtures/phase4/infra/RELIABILITY.md` (272 lines), `docs/architecture/ADR-0001-scale-todo.md` (225 lines); grep-verified expand/backfill/contract anchors in `MIGRATION_SAFETY.md` (:90 expand, :97 backfill, :114 contract, :155 separate-deploys rule).
- Verdicts written: S1 REJECT premise (monolith adopted per ADR-0001); S2 ADOPT DB-level atomicity (single-statement toggle `UPDATE … done=1-done … RETURNING`, PK/title/done CHECK constraints, read-committed; lost-update/read-modify-write breakage specified; optional-version `409` only if edit is ever contracted); S3 ADOPT index-first, REJECT cache-first/cache DEFERRED (cache only with write-through invalidation + measured p95 breach trigger, 200 ms assumed budget labelled); S4 ADOPT queue pattern (at-least-once + dedupe-key idempotent consumer, bounded depth/concurrency backpressure, ~5-attempt backoff → DLQ/replay), DEFER Kafka specifically — contrasted with ADR-0001 rejection (no async workload there vs genuine midnight-burst async workload here; `due_date` itself remains PROPOSED-not-adopted); S5 ADOPT embedded SQLite first step / REJECT sharded+NoSQL (condensed to 3 long lines, by reference); S6 ADOPT RELIABILITY plan / REJECT silent seed-reset (shed order stats→creates, preserve list/health; rollback code-reversible/data-lossy; condensed 3 long lines); S7 ADOPT additive-first (`/api/stats` Phase-4 precedent, expand→backfill→validate→contract separate deploys), breaking changes trigger API versioning + measured-zero-traffic deprecation.
- Tests / servers / load tests: NOT_TESTED — not run (no shell for this role; all numeric budgets labelled ASSUMPTION).

### Blockers (verbatim)

- None blocking delivery of `docs/architecture/SCENARIOS.md`.
- Skill-load refusal recorded verbatim from tool result: `Permission denied: skill` for `database-migration-safety` — mitigated by artifact-based evidence (above), no silent substitution.
- Open director decisions referenced (not blockers): confirm S-A3 latency budget used in S2/S3 triggers; contract any rename/edit command + `409` shape for S2's edit half; adopt `due_date` (DOMAIN §5 / MIGRATION_SAFETY gates) before S4's reminder feature exists; pick versioning mechanism (path vs media-type) for S7.
- Exact time-of-day unavailable (no shell/clock tool) — date-only used.

---

## Phase 5 follow-up — Step-10 re-review M2 cure: FEATURE_MAP §5 status refresh (2026-12-16)

- Date: 2026-12-16 (date-only)
- Task: Update **only** the status/linkage parts of `docs/architecture/FEATURE_MAP.md`: correct the now-false "`scripts/architecture_check.py` absent" claims (it landed mid-flight, director-owned `scripts/`, validator-required — policies A1–A7) and re-derive §5 statuses against the three current gates. No other FEATURE_MAP section was changed.
- Evidence re-read in full: `scripts/architecture_check.py` (70 lines, A1–A7 at :37-64), `scripts/property_checks.py` (108 lines, P1–P5/P4b incl. seeded RNG-42/coverage asserts), `tests/integration_test.py` check names (grep-reverified, unchanged), current `docs/architecture/FEATURE_MAP.md`.

### Files edited

- Edited: `docs/architecture/FEATURE_MAP.md` — header source note (absence claim corrected, mid-flight landing recorded), §5 legend + table header + 9 invariant rows' check pointers/statuses, adjacent-checks paragraph (gates added), gap-summary paragraph. Sections 1–4 and 6 untouched.
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section)

No other files created or edited. Tests NOT run by this role (no shell) — statuses assert that checks *exist and assert as read*, execution remains NOT_TESTED here.

### Status changes old → new (per invariant)

| Invariant | Old status | New status | Evidence for change (as read) |
|---|---|---|---|
| I-1 I-ID-UNIQUE | NOT_TESTED-gap | **COVERED** (seeded) | `property_checks.py` P5 final assert `len(ids)==len(set(ids))`, coverage-guarded `creates>=5` (:96-97) |
| I-2 I-ID-MONOTONIC | NOT_TESTED-gap | **COVERED** (seeded, within-process) | P5 per-create `id > last_id` monotonic tracking (:64-65) folded into P5 check (:96-97); cross-restart reset remains out of invariant scope, unasserted by any gate |
| I-3 I-TITLE-NONBLANK | PARTIAL | **PARTIAL** (linkage widened) | Rejection now also P4 incl. `None`/`{"nope":1}` (:55,75-78,94); stored-trim equality still unasserted — all successful creates in both suites use unpadded titles |
| I-4 I-DONE-BOOLEAN | PARTIAL | **PARTIAL** (linkage widened) | P2 adds `is True`/`is False` identity asserts on toggle responses (:73); arbitrary list items/seed boolean *type* still never asserted |
| I-5 I-STATS-DERIVED | PARTIAL | **COVERED** (seeded property) | P3 asserts stats↔list equality at every seeded stats op (incl. pending, :82-83) + final check (:86-89), coverage-guarded `stats>=3` (:93) |
| I-6 I-LIST-ORDER | NOT_TESTED-gap | **GAP** (unchanged, verified) | No upgrade made: integration folds re-GET to id-dict (:78); P1 folds list to id-dict (`property_checks.py:67`); P5 asserts final-list uniqueness only, never list-order == creation-order. No sequence-equality assert exists in any gate |
| I-7 I-CANONICAL-ID | PARTIAL | **PARTIAL** (unchanged) | Integration `01`/`1e0` + unknown-id 404s only; P1–P5 toggle only server-issued ids; architecture A6 polices frontend ref shapes, not server canonical parsing. `+1`/` 1`/overflow forms still untested |
| I-8 I-TOGGLE-FLIP | PARTIAL | **COVERED** (seeded property) | P2 double-toggle involution asserts `True` then `False` (:69-74), coverage-guarded `toggle>=3` (:92) — covers SC-2 and SC-3 (reverse flip) |
| I-9 I-REJECTED-NO-EFFECT | PARTIAL | **PARTIAL** (evidence widened, status unchanged) | Added P4/P4b status asserts over seeded invalids (:75-78,98-99), interleaved P1/P3 observations, and architecture A3 (cap defined+used, `architecture_check.py:49-52`); still no before/after list-equality snapshot around any rejection, so a spurious create would pass all three gates |

Counts: old = 0 COVERED / 6 PARTIAL / 3 GAP → new = **4 COVERED / 4 PARTIAL / 1 GAP**. Architecture gate A1–A7 supports no direct domain-invariant upgrade (structural policies; A3/A6 cited as adjacency only in I-9/I-7 notes).

### Remaining gaps (precise)

- **I-6 GAP:** no creation-order sequence-equality assert anywhere.
- **I-3:** no padded-title success case asserting stored trimmed equality.
- **I-4:** no `isinstance(done, bool)` sweep over list items incl. seed.
- **I-7:** `+1`, ` 1`, overflow-digit canonical forms untested.
- **I-9:** no list-snapshot equality around 400/404/413 rejections.
- Closure path (director-owned gates, outside this role's trees): extend `scripts/property_checks.py` / `tests/integration_test.py` with the five asserts above; FEATURE_MAP §5 gap summary updated accordingly.

### Checks run (file tools only)

- Full reads of both gate scripts + FEATURE_MAP (pre-edit); grep-reverified integration check names (15 matches, unchanged).
- Post-edit grep of FEATURE_MAP: `^\| I-[0-9] \|` → 9 rows with new statuses; stale-claim sweep (`absent|NOT_TESTED-gap|does not exist`) → only correct-context hits remain (superseded-absence note in header, I-6 "verified still absent", `∄` state symbol).
- Tests / gates executed: NOT_TESTED by this role (no shell) — statuses reflect read-and-assert logic only.

### Blockers (verbatim)

- None blocking this cure.
- Remaining verification debt is the five precision gaps above — recorded in FEATURE_MAP §5 as GAP/PARTIAL, not upgraded without evidence. Exact time-of-day unavailable — date-only used.

---

## Post-release benchmark DEEP step 1 — PM dashboard architecture (2026-12-16)

- Date: 2026-12-16 (date-only per precedent in this log; no clock tool available to this role — director may substitute real clock times)
- Skill loaded: `system-design` via the skill tool, as the FIRST action of this task, before any file reads/writes. Contents applied: requirements/assumptions first, simplest-viable-first, ≥2 options compared, explicit data decision, ADR with revisit triggers, operability upfront.
- Task: Write ADR + API contract for the disposable responsive PM dashboard at `fixtures/post-release-app/` (backend Node stdlib, frontend, local JSON store), in owned trees only: `fixtures/phase4/architecture/PM_ADR.md` + `PM_API_CONTRACT.md` (NOT under post-release-app; director copies/links at integration). Append this log section. No delegation, no shell.

### Files created / edited (this step)

- Created: `fixtures/phase4/architecture/PM_ADR.md`
- Created: `fixtures/phase4/architecture/PM_API_CONTRACT.md`
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section; prior content untouched)

No other files created or edited. `fixtures/post-release-app/` does not exist yet (read returned `File not found`) — implementers create it under director-created fixture root at integration; contract already specifies `backend/server.mjs`, `frontend/index.html`, `data/store.json` layout and env override, so nothing is blocked.

### Decisions resolving dispatch ambiguities (no silent invention — each stated in-contract with rationale)

- Task delete: **included** (`DELETE` → 200 deleted task object); project delete: **excluded** (dispatch scope `create/list/get/update`; uncontracted → 404 `not found`). ADR §4 + contract §3.
- Update method: `PATCH` partial for both projects and tasks; any→any status transitions incl. same→same, no 409 (contract §§4.2–4.3).
- No seed data (empty store ⇒ first ids 1 — deterministic for QA empty-state/id checks); global (not per-project) task ids; derived `taskCounts` on project representations (not persisted); list = bare array sorted by id asc.
- Persistence: `PM_STORE_PATH` override (relative ⇒ cwd; default `../data/store.json` rel. to `server.mjs`), load-on-start fail-fast-on-corrupt-without-overwrite, persist-then-respond via `<path>.tmp`+rename with snapshot rollback on save failure, rejected requests never write, restart survival acceptance-critical (contract §6).

### Checks run (file tools only; no shell, no server, no tests executed)

- Read in full before writing: `fixtures/fullstack-todo/CONTRACT.md` (27 lines) and `fixtures/fullstack-todo/backend/server.mjs` (192 lines) — reused patterns verified: 64 KiB cap + drain-on-reject (:20, :22-47), canonical-ID check (:146), loopback bind (:188), `{"error":…}` shapes, same-origin `GET /` (:95-110), default port 4173 (:7).
- Read `fixtures/phase4/architecture/ARCHITECTURE.md` + this log (pre-append) for style/ownership consistency; attempted read of `fixtures/post-release-app` → `File not found` (recorded above).
- Post-write grep of the architecture tree for `PM_STORE_PATH|in-progress|A1[0-9]? \|` → 22 matches: confirmed store path/env, status enum, and acceptance rows A1–A17 present in `PM_API_CONTRACT.md`, and `PM_STORE_PATH` cited in `PM_ADR.md`.
- Tests / server runs: NOT_TESTED — not run (no shell for this role; contract §9 A1–A17 is the executable checklist for QA/director to run against implementers' code).

### Blockers (verbatim)

- None blocking delivery of `PM_ADR.md`, `PM_API_CONTRACT.md`, and this log section.
- Open items for director (recorded in PM_ADR §7, not blockers): copy/link contract into `fixtures/post-release-app/` at integration; confirm QA integration-script location/name; project-delete requires a future contract amendment (cascade semantics undecided — implementers must not guess).
- Exact time-of-day unavailable (no shell/clock tool) — date-only used, per precedent above.

---

## Phase 12 — V18 → V19 global config migration contract (2026-12-17)

- Timestamp (ISO-8601, date-truncated per precedent; no clock tool): 2026-12-17T00:00:00Z
- Task: Write `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` — normative contract for a controlled,
  merge-based migration of the live V18 global OpenCode config to V19, executed later only after explicit
  user authorization; shared agreement for QA harness `tests/migration_dryrun_test.py` and director
  execution/verification. Owned trees only (`docs/architecture/*`, `fixtures/phase4/architecture/*`); no
  live/global reads or writes, no execution, no delegation.
- Execution status: **NOT_EXECUTED** — no install, merge, migration, rollback, doctor, or runtime probe
  was run by this role (shell deny-by-default; read-only file tools only). All commands in the contract
  are specifications for QA/director.

### Files created / edited

- Created: `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` (stages 0–6, exact merge union rule,
  assertion catalogue A-M1…A-M25 = 25 assertions, boundaries/non-goals, risks/rollback triggers, QA
  harness interface, doctor merge-profile expected health).
- Edited (append only): `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section; prior content
  untouched).

No other files created or edited.

### Checks run (file tools only; no shell)

- Read in full: `scripts/install.py` (172 lines), `scripts/rollback.py` (77 lines), `scripts/doctor.py`
  (83 lines), `scripts/backup-config.py` (55 lines), `.opencode/opencode.jsonc` (12 lines), and
  `.opencode/plugins/factory-runtime/index.js` (66 lines) — verified installer backup/snippet/containment
  contract, rollback hash-verify/added-hash behavior and its non-reversion of manual edits, clean-profile
  doctor checks, snapshot+redaction behavior, and plugin runtime-events output schema.
- Read `.opencode/agents/factory-director.md` (266 lines) and `.opencode/agents/performance-engineer.md`
  (first 40 lines) — verified sole-primary frontmatter, subagent allowlist/denies, `git push` shell deny,
  specialist cross-tree denies; agent directory read confirmed 15 V19 agent files; skills directory read
  confirmed 8 repo skills; plugins directory confirmed `factory-runtime` only.
- Read `docs/ORCHESTRATION.md` (migration section lines 60–78), `POST_RELEASE_VALIDATION_REPORT.md`
  (lines 60–96), `docs/RELEASE.md` (lines 1–40), `docs/VERIFICATION_CONTRACT.md` (27 lines) and prior
  log entries for style/precedent; confirmed merge-into-existing-global is the supported path and
  clean-slate is not ready.
- Grep-verified the created contract: `^\| A-M[0-9]+ \|` → 25 matches (A-M1…A-M25), covering every
  dispatched assertion area; sections §§0–7 present.
- Tests / migration / rollback / doctor / CLI probes: **NOT_TESTED / NOT_EXECUTED** by this role (no
  shell; live global config not read/written per dispatch and boundary).

### Blockers (verbatim)

- None blocking delivery of `MIGRATION_CONTRACT.md` and this log section.
- Open questions for director (non-blocking for the contract; decisions before execution/harness):
  1. Confirm `--profile merge --phase pre-retirement|post-retirement` CLI shape (and optional
     `--baseline <manifest.json>`) for `scripts/doctor.py`, or specify alternate flag names for QA harness.
  2. Confirm QA harness staging: synthetic V18 baseline fixture vs authorized Temp byte copy for
     A-M17/A-M18 delegation/parallel smoke (credentials and model access needed for live-style probes);
     specify how the owner's model selection is supplied to isolated sandboxes without copying credentials.
  3. Confirm retired naming: `retired/performance-engineer.v18.md`, `retired/engineering-manager.md`
     (and whether `retired/` is removed on rollback if absent at baseline — contract assumes yes).
  4. Confirm private byte-copy retention window and deletion owner after verified migration/Stage 5.
  5. Confirm merge-profile treatment of pre-existing literal MCP headers (contract: INFO inside unchanged
     `mcp` block, FAIL for any credential-shaped string outside it or in snippet/new files).
- Exact time-of-day unavailable (no shell/clock tool) — date-truncated ISO timestamp used, per precedent.

---

## Phase 12C reviewer cure M1 — MIGRATION_CONTRACT path-probe carve-out (2026-12-18)

- Timestamp (ISO-8601, date-truncated per precedent; no clock tool) — 2026-12-18T00:00:00Z
- Task — amend `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` minimally for demonstrated
  Phase 12C evidence covering v2.5.1 and v2.6.3 where the flagged local path-only `debug paths`
  selector command is rejected, retaining the flag for server-backed probes. Owned tree only.

### Files edited

- Edited — `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` (baseline/version note extended for
  v2.6.3 evidence with v2.x range unchanged; dated Phase 12C amendment note added near the top;
  sandbox probe rule in section 0 carved out for the unflagged local path-only command; A-M1 method
  given the same carve-out; fail-closed containment wording and every other assertion untouched)
- Edited (append only) — `fixtures/phase4/architecture/DELEGATION_LOG.md` (this section)

No other files created or edited.

### Checks run (file tools only; no shell execution)

- Read `MIGRATION_CONTRACT.md` in full and this log tail before editing; verified the three anchored
  sites (baseline note near line 7, sandbox rule near line 18, A-M1 method near line 135) pre-edit.
- Post-edit re-read done for the amended regions — amendment note at lines 13–22 of the contract,
  sandbox carve-out at lines 30–32, A-M1 method at line 149 (grep-confirmed single match).
- Runtime verdicts — NOT_TESTED by this role (inspection only, no shell). The director fresh-run
  evidence and `tests/cli_path_gate_test.py` exit 0 outcome are cited as supplied in the dispatch,
  not re-executed here.

### Blockers (verbatim)

- None blocking delivery of the two edited files above.
- Exact time-of-day unavailable (no shell/clock tool) — date-truncated ISO timestamp used, per precedent.
