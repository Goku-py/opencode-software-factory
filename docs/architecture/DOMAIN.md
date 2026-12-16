# Domain Model — Todo fixture

> **Citation refresh (Phase 5 review L2) — 2026-12-16:** `UI:`/`SERVER:` line citations
> re-verified against the current `fixtures/fullstack-todo/frontend/index.html` (295 lines,
> post-D1/D2 fix) and `backend/server.mjs` (192 lines, unchanged). Citations only — no
> substance changed. Remap detail in `fixtures/phase4/architecture/DELEGATION_LOG.md`
> (Phase 5 review L2 section).

- Role: chief-architect (Phase 5 functional test, capability: `domain-modeling`)
- Skill loaded: `domain-modeling` via the skill tool before writing (stated here and in
  `fixtures/phase4/architecture/DELEGATION_LOG.md`, Phase 5 section).
- Status: **derived specification, not a change**. Nothing here authorises new behaviour.
  Items marked *Proposed (not adopted)* come from a hypothetical migration review and
  must not be implemented as current invariants.
- Evidence (only sources used):

  | Short name | Path |
  |---|---|
  | CONTRACT | `fixtures/fullstack-todo/CONTRACT.md` |
  | SERVER | `fixtures/fullstack-todo/backend/server.mjs` |
  | UI | `fixtures/fullstack-todo/frontend/index.html` |
  | MIGRATION | `fixtures/phase4/backend/MIGRATION_SAFETY.md` |

- Method (skill steps): entity definitions, invalid states, and transition rules below are
  each tied to a `file:line` observation. Facts, assumptions (§7), and unknowns (§8) are
  kept separate. No server was started and no test was executed in this task
  (shell deny-by-default) — all checks in §6 are **NOT_TESTED** specifications for the
  implementer/director to run.

## 0. Scope and observed baseline

- In scope: the todo domain reverse-engineered from the fixture above.
- Out of scope: users/authorship, priorities, categories, editing, deletion, scheduling
  (incl. `due_date` — §5), persistence technology, UI layout.
- Observed baseline: one in-memory seed todo `{id:1,title:"Buy milk",done:false}` with
  `nextId = 2` (`SERVER:9-10`); no database or schema file exists (`MIGRATION:23-29`).

## 1. Glossary (durable terms only)

| Term | Meaning in this model |
|---|---|
| Todo | One task item; the only entity. Fields in §2. |
| Title | The task's text, stored trimmed (§3.1). Not an identifier; duplicates allowed (§3.3). |
| Pending | Derived state name for `done === false`. Not a stored field. |
| Done | Derived state name for `done === true`. Not a stored field. |
| Toggle | Command that flips `done` (`false→true`, `true→false`). It is a *flip*, never a set-to-value (§4). |
| Canonical ID | String form of an ID with no leading zeros/sign/decimal point: `^\d+$` and `String(Number(raw)) === raw` (`SERVER:146`). |
| TodoList | The aggregate containing all todos plus the `nextId` counter (§3.2). |
| Stats | Derived read model `{total, done, pending}` computed from the list; never stored (`SERVER:122-125`). |

Synonyms to challenge: "completed/complete" in UI copy means `done:true`; there is no
separate "archived/closed" concept. "Pending" ≠ a status enum stored on the todo.

## 2. Entity: Todo

| Field | Type (observed) | Rule | Evidence |
|---|---|---|---|
| `id` | integer ≥ 1 | Assigned by the system at creation from a monotonically increasing counter; never client-supplied (a client-sent `id` is ignored — the created object is built server-side) | Seed `id:1`, `nextId=2` (`SERVER:9-10`); `id: nextId++` (`SERVER:76`) |
| `title` | string | Required, non-blank after trim; **stored trimmed**; no length limit today | `SERVER:71-76`; UI trims before submit (`UI:256`) |
| `done` | boolean | `false` at creation; flipped only by Toggle; no other writer | `SERVER:76`, `SERVER:152`; CONTRACT:11-12 |

Explicitly **absent** today (do not invent): `created_at`, `due_date`, owner/user,
priority, description, timestamps of completion. Grep evidence: no `created`/`due_date`
field in SERVER or CONTRACT (`MIGRATION:27`).

### 2.1 Invariants (must hold for every Todo / the list)

1. **I-ID-UNIQUE** — No two todos share an `id` (counter-assigned, `nextId++` per creation).
2. **I-ID-MONOTONIC** — IDs are issued in increasing order; the counter never decreases
   and is never reset within a process lifetime. (Reuse-after-delete is moot: there is
   no delete command — §4.2.)
3. **I-TITLE-NONBLANK** — `typeof title === 'string' && title.trim() !== ''`, and the
   stored value equals `title.trim()` (no leading/trailing whitespace survives).
4. **I-DONE-BOOLEAN** — `done` is always a real boolean, initially `false`.
5. **I-STATS-DERIVED** — `total === doneCount + pendingCount` and
   `pending === total - doneCount` by construction, computed live from the list
   (`SERVER:123-124`); stats are never cached/stored.
6. **I-LIST-ORDER (assumed, see A3)** — List reads return insertion order (the underlying
   array order, `SERVER:118`). The contract does not state a sort order.

## 3. Aggregate boundary and validation rules

### 3.1 Aggregate: TodoList

- **Root:** `TodoList` (the `todos` array + `nextId`, `SERVER:9-10`). There is exactly
  one list per process; boundary is the whole collection.
- **Inside the boundary:** all Todos, ID issuance, creation append, toggle mutation,
  stats derivation. All mutations go through the two commands in §4 — no direct field
  writes from outside (UI sends commands over HTTP and re-reads state).
- **Outside the boundary:** HTTP parsing/serialisation, the 64 KiB body cap, JSON error
  shapes, routing, static-file serving, and all rendering. Domain rules (non-blank
  trimmed title, canonical ID, flip semantics) must survive even if transport changes.
- Persistence is *not* part of the aggregate today: state is process memory and resets
  to the seed on restart (`SERVER:9-10`; §6 persistence mapping).

### 3.2 Validation — creation (`POST /api/todos`, `SERVER:49-79`)

Order matters; first failure wins:

| # | Condition | Result | Evidence |
|---|---|---|---|
| V1 | Body > 64 KiB (`MAX_BODY_BYTES = 64*1024`) | `413 {"error":"payload too large"}` | `SERVER:20,32-38,54-56` |
| V2 | Empty/whitespace raw body | `400 {"error":"title is required"}` (checked before JSON parsing) | `SERVER:60-63` |
| V3 | Malformed JSON | `400 {"error":"invalid json"}` — never crash, no stack trace | `SERVER:65-70`; CONTRACT:15 |
| V4 | Parsed body not an object, or `title` missing / non-string / blank-after-trim | `400 {"error":"title is required"}` | `SERVER:71-75`; CONTRACT:11 |
| V5 | Extra fields in body (incl. client `id`/`done`/`due_date`) | **Ignored** — created todo is built as `{id:nextId++, title:title.trim(), done:false}` | `SERVER:71-78` |
| V6 | Duplicate title | **Allowed** — no uniqueness check exists | absence in `SERVER:49-79` |

There is **no title length limit today**: any title fitting the 64 KiB body cap is
accepted (`MIGRATION:28`; UI input has no `maxlength`, `UI:86-87`). A ≤200-char rule is
proposed-only (§5).

Success: `201` with the created todo `{id,title,done:false}` (CONTRACT:11; `SERVER:76-78`).
The UI additionally guards client-side (`UI:256-263`: trim, empty → inline error, no
request sent) but `novalidate` means the server rule is the authority.

### 3.3 Validation — toggle addressing (`POST /api/todos/:id/toggle`, `SERVER:133-155`)

- The `:id` segment must be a **canonical ID** (`SERVER:146`):
  `/^\d+$/ && String(Number(rawId)) === rawId`. Counterexamples that are *not* canonical
  and therefore resolve to "not found": `01`, `+1`, `1.0`, ` 1`, `1e3`, and digit strings
  too large to round-trip through `Number` (e.g. `9007199254740993`).
- Non-canonical **or** unknown-but-canonical (e.g. `0`, `999`) → `404 {"error":"todo not found"}`
  (`SERVER:147-151`; CONTRACT:12). Domain reading: a non-canonical ID identifies *no*
  todo — it is not coerced, truncated, or matched loosely.
- Toggle takes **no body**; any body sent is drained and ignored (64 KiB cap still
  applies, `413` on overflow — `SERVER:135-144`). The UI sends an empty POST
  (`UI:218-221`).
- A single trailing slash is normalised before routing (`/api/todos/` ≡ `/api/todos`,
  `SERVER:89-90`) — transport concern, not a domain rule; listed here so implementers
  don't duplicate it in the domain layer.

### 3.4 Invalid states (must be unreachable through the commands)

- Todo with missing/non-string/blank title (I-TITLE-NONBLANK).
- Todo with `done` unset, `null`, or a non-boolean truthy value (I-DONE-BOOLEAN).
- Two todos with the same `id`; an `id` of `0` or negative issued by the system.
- Stored title with leading/trailing whitespace.
- Stats inconsistent with the list (I-STATS-DERIVED) — prevented by derivation, not by a check.
- "Half-toggled" states do not exist: toggle is a single in-place flip (`SERVER:152`);
  a failed request (404/413/network) leaves state unchanged, and the UI resyncs by
  re-reading the list (`UI:233-244`).

## 4. Lifecycle, commands, and queries

### 4.1 Lifecycle states and transitions

```
            CreateTodo (title valid)
   (none) ───────────────────────────► PENDING (done=false)
                                          │  ▲
                               ToggleTodo │  │ ToggleTodo
                                          ▼  │
                                        DONE (done=true)
```

| Transition | Guard | Effect | Evidence |
|---|---|---|---|
| *(none) → PENDING* | V1–V4 pass | Append `{id: nextId++, title: trimmed, done:false}` | `SERVER:76-78` |
| *PENDING → DONE* | Canonical, existing ID | `done = !done` | `SERVER:152` |
| *DONE → PENDING* | Canonical, existing ID | `done = !done` (re-opening is legal; DONE is **not** terminal) | `SERVER:152`; UI checkbox unchecked ↔ checked both fire toggle (`UI:134-163`) |
| *any → any (rename/edit/delete/complete-by-name)* | — | **Does not exist.** No such command in CONTRACT or SERVER | CONTRACT:6-15 |

Rules worth stating because implementers get them wrong:

- **Toggle is a flip, not a set.** There is no "set done = true" command; sending toggle
  twice returns to pending. Toggle is therefore **not idempotent** — a retried request
  flips again. The UI mitigates by re-reading the list after toggle (`UI:228-232`) and
  resyncing after failure (`UI:241`), but the domain itself offers no idempotency key.
- Creation is the only way in; there is no resurrection/archive concept.
- UI presentation ≠ state: the strikethrough/muted title for done todos (`UI:55,143-145`)
  and the checkbox checkedness (`UI:136`) are views of `done`, not extra states.

### 4.2 Command / query catalogue mapped to endpoints

| # | Domain operation | Kind | Endpoint | Success | Domain failures |
|---|---|---|---|---|---|
| C1 | `CreateTodo(title)` | Command | `POST /api/todos` | `201` created todo | `400 title is required` (V2/V4), `400 invalid json` (V3), `413 payload too large` (V1) |
| C2 | `ToggleTodo(id)` | Command | `POST /api/todos/:id/toggle` | `200` updated todo | `404 todo not found` (non-canonical or unknown ID), `413` oversized body |
| Q1 | `ListTodos()` | Query | `GET /api/todos` | `200` array of todos (insertion order, A3) | — (UI treats non-array as error, `UI:196-198`) |
| Q2 | `GetStats()` | Query (derived) | `GET /api/stats` | `200 {total, done, pending}` | — |
| — | Health check | Not domain | `GET /api/health` → `200 {"status":"ok"}` | — | — |
| — | Serve UI | Not domain | `GET /` → `frontend/index.html` (`SERVER:95-110`) | — | — |
| — | Anything else | — | any other method/path | — | `404 {"error":"not found"}` (CONTRACT:13-14; `SERVER:157-159`) |

Absent commands (negative space — do not add without a contract amendment): `DeleteTodo`,
`RenameTodo`/`EditTitle`, `SetDone(id, value)`, `CreateTodos` (batch), any per-user scoping.

Error-shape note: domain failures above are transport-shaped today (`{"error": "..."}`).
The *domain* outcomes are `TitleRequired`, `InvalidJson`(transport), `PayloadTooLarge`
(transport), `TodoNotFound`. Keep that separation if a domain layer is later extracted.

## 5. Proposed extension — `due_date` and title ≤200 (NOT adopted)

Source: `MIGRATION` (hypothetical review, "NOT EXECUTED", MIGRATION:6). This section
records where the model **must extend if** the director adopts that change; it changes
no current invariant.

1. **New optional field `due_date`** (nullable `DATE` sketch, MIGRATION:92):
   - Would be a fourth field on Todo, NULL for rows created before/without it.
   - **Blocker:** the proposed backfill `due_date = created + 7d` has no source —
     there is no `created_at` in the current model (MIGRATION:27,46-47). Options needing
     a director decision: (a) add a real `created_at` first, (b) migration-run timestamp
     (rejected-by-default: semantically different, "do not invent silently", MIGRATION:46),
     or (c) leave existing rows NULL (legal for an optional column).
   - Unspecified semantics to pin before modelling further (MIGRATION:49): date vs
     timestamp, timezone, whether `POST` may supply `due_date` at all. Until then the
     domain rule is: *client-supplied `due_date` is ignored* (V5) and readers tolerate
     its absence/NULL (`due_date ?? null`, MIGRATION:93).
   - Exposure risk: `GET /api/todos` returns raw todo objects (`SERVER:118`), so adding
     the field silently changes the wire shape — CONTRACT amendment required first
     (MIGRATION:37). UI tolerance of extra fields is plausible but **NOT_TESTED** (MIGRATION:39).
2. **New title constraints `NOT NULL` + `length(title) ≤ 200`** (MIGRATION:19):
   - `NOT NULL` merely restates I-TITLE-NONBLANK at the storage layer.
   - `≤200` is a *new* invariant that current data may violate (no limit today,
     MIGRATION:28). It needs: a contract amendment defining the `400` shape
     (e.g. `{"error":"title too long"}` — not yet defined, MIGRATION:48), a character-
     vs byte-length pin (MIGRATION:116), and a director-authorised policy for existing
     violating titles (MIGRATION:47). **Destructive narrowing is
     `AUTHORIZATION_REQUIRED — NOT APPROVED`** (MIGRATION:71-82).
   - Sequencing if adopted: expand → backfill → validate → contract, each a separate
     deploy (MIGRATION:86-119). The domain model gains `I-TITLE-LENGTH` only at the
     contract step.
3. **Derived "overdue"** would be a future read-model concept (`due_date < today &&
   done === false`) — mentioned only as out-of-scope in MIGRATION:38; **not modelled here**.

## 6. Persistence mapping and invariant tests (skill deliverables)

### 6.1 Persistence mapping (current → proposed)

| Domain concept | Current mapping (evidence) | Proposed mapping if §5 adopted (MIGRATION) |
|---|---|---|
| TodoList | In-memory JS array `todos`; lost on restart, reseeded to 1 item | `todos` table (DB choice unspecified) |
| `id` / `nextId` | Array seed `1`, counter `nextId=2` (`SERVER:9-10`) | Primary key / sequence — must preserve uniqueness + monotonicity (I-ID-*) |
| `title` | Object property, trimmed in handler (`SERVER:76`) | `title` column; later `NOT NULL` + `CHECK length ≤ 200` (§5.2) |
| `done` | Object property flipped in place (`SERVER:152`) | Boolean column, default false |
| `due_date` | *Does not exist* | Nullable `DATE` column (§5.1) |
| `created_at` | *Does not exist* — blocks backfill | Prerequisite decision (§5.1a) |
| Stats | Computed per request (`SERVER:123`) | Still derived (`COUNT`/`SUM`), never stored |
| Serialisation | Raw objects via `sendJson(res, 200, todos)` (`SERVER:118`) — field additions leak to the wire | Whitelist/DTO serializer recommended before exposing `due_date` (MIGRATION:37) |

### 6.2 Invariant tests (specification — NOT_TESTED in this task)

Each case is decidable from §2–§4 without inventing behaviour. Run against a live
instance; record exact status/body. Regression protection: C1/C2/Q1/Q2 happy paths and
the CONTRACT error shapes must keep passing before/after any future change (§5).

| # | Case | Expected (from evidence) |
|---|---|---|
| T1 | `GET /api/todos` on fresh process | `200 [{"id":1,"title":"Buy milk","done":false}]` |
| T2 | `POST /api/todos {"title":"  Walk dog  "}` | `201 {"id":2,"title":"Walk dog","done":false}` (trimmed, I-TITLE-NONBLANK) |
| T3 | `POST /api/todos {"title":"   "}` / `{}` / `{"title":42}` / empty body | `400 {"error":"title is required"}` each |
| T4 | `POST /api/todos` body `not json` | `400 {"error":"invalid json"}`; server still responsive after |
| T5 | `POST /api/todos {"title":"x","id":99,"done":true,"due_date":"2030-01-01"}` | `201` with system `id`, `done:false`, and **no** `due_date` persisted/exposed (V5) |
| T6 | Toggle seed twice via `POST /api/todos/1/toggle` | `200 done:true`, then `200 done:false` (flip, §4.1) |
| T7 | Toggle `/api/todos/01/toggle`, `/999/toggle`, `/abc/toggle` | `404 {"error":"todo not found"}` each; list unchanged |
| T8 | Create two todos with identical titles | Both `201`, distinct IDs (V6) |
| T9 | After T2+T6(done) : `GET /api/stats` | `{total:2, done:1, pending:1}` (I-STATS-DERIVED) |
| T10 | `POST` a 300-char title (today) | `201` — documents absence of ≤200 limit; **must flip to `400` only after §5 contract step** |
| T11 | `POST` body > 64 KiB | `413 {"error":"payload too large"}`; list unchanged |
| T12 | Unknown route/method, e.g. `DELETE /api/todos/1` | `404 {"error":"not found"}` (no delete command exists) |

## 7. Assumptions (labelled — replace with director decisions when known)

- **A1 — Single global list / no ownership.** Nothing in CONTRACT/SERVER/UI scopes todos
  to a user, session, or tenant; the aggregate is one list for the whole process.
- **A2 — IDs are small integers.** Canonical-ID check via `Number` implies IDs are
  expected to round-trip exactly; a future storage layer must keep IDs within safe-integer
  range or replace the canonical check deliberately.
- **A3 — Insertion order.** Reads return array order (creation order). No sort key is
  contracted; if ordering ever becomes a requirement it is a model change, not a UI tweak.
- **A4 — Title length bound is the body cap.** Until §5 is adopted, the only size limit
  is the transport's 64 KiB body cap — a transport limit, not a domain rule.
- **A5 — Concurrency is serial.** Single-process Node handler mutates the array in place;
  no locking/conflict semantics are modelled or needed at fixture scale.

## 8. Open modeling questions (for the director — do not invent answers)

1. `due_date` source for backfill: real `created_at` (a), migration time (b — semantics
   differ), or leave NULL (c)? (MIGRATION:46) — blocks §5.1.
2. `due_date` type/timezone, and may clients supply it on `POST`? (MIGRATION:49)
3. Title ≤200: error shape, chars-vs-bytes, and remediation policy for existing
   over-length titles (truncate/delete/exempt)? All need CONTRACT amendment +
   explicit authorisation (MIGRATION:47-48,71-82).
4. Should `ListTodos` guarantee order (A3) or expose an explicit sort (e.g. by `id`)?
5. Is a failed/retried Toggle's double-flip acceptable, or is an idempotent
   `SetDone` / version-checked toggle wanted? (Changes §4.1 semantics.)
6. Empty list legality: UI renders "No todos yet" (`UI:96,129`), but with no delete
   command the list can only be empty if the seed changes — intended?
7. Duplicate titles (V6) and case/whitespace-only distinctions inside titles are
   currently meaningful/insignificant respectively — confirm no hidden uniqueness intent.

## 9. Skill microcheck disposition

Source inspection: satisfied (all four evidence files read in full; claims cite line
numbers). Input validation: modelled as V1–V6 (§3.2) — the domain's own rules, not this
task's. Hypothesis/risk prioritisation: §5 risks taken from MIGRATION, not re-derived.
Bounded execution / regression protection: scope held to owned trees; §6.2 is the
regression suite to run (NOT_TESTED here — no shell). Error path: §3.4 invalid states.
Evidence collection: citations in-line. Reporting: this file + DELEGATION_LOG Phase 5.
Clean-up / fresh-process / manifest reconciliation: no processes, servers, or external
state were created by this task; nothing to clean up or reconcile.
