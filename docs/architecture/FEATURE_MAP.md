# Feature Map & Statechart — Todo fixture

- Role: chief-architect (Phase 5 deterministic-upgrade functional test)
- Skill loaded: `feature-map-statechart` via the skill tool before writing Step 2 (Step 1
  `system-design` loaded and applied separately — see `ADR-0001-scale-todo.md`).
- Artifact type: documentary statechart linked to executable tests (skill deliverable shape:
  inventory → statechart → error/recovery → persistence → invariants). Formal methods
  (TLA+/Lean) are **not** used: no justified high-risk invariant (money/safety/security core)
  exists in this fixture; executable checks are the default per skill rules.
- Sources (re-read this task; citations current as of 2026-12-16):
  `docs/architecture/DOMAIN.md` (296 lines + L2 note), `fixtures/fullstack-todo/CONTRACT.md`,
  `fixtures/fullstack-todo/backend/server.mjs` (192 lines), `fixtures/fullstack-todo/frontend/index.html`
  (295 lines), `tests/integration_test.py` (120 lines; check names quoted verbatim in §5).
  Gates added mid-flight by the director (Step-10 re-review M2 cure, 2026-12-16; an earlier
  draft of this map's "absent" claim predates them and is superseded): `scripts/architecture_check.py`
  (70 lines, policies A1–A7, director-owned `scripts/` tree; validator-required) and
  `scripts/property_checks.py` (108 lines, seeded properties P1–P5/P4b). §5 statuses below
  were re-derived from those files as they currently read.
- Behaviour evidence rule (skill): every transition traces to `file:line` or is labelled PROPOSED.

## 1. Feature inventory

Owners follow CONTRACT:3 — frontend tree owns `frontend/`, backend tree owns `backend/`,
the contract above them is director-owned. "Owner" below = tree that implements the feature.

| # | User-visible feature | Entry points (UI → API) | Owner | Evidence |
|---|---|---|---|---|
| FM-1 | View the todo list (loading / list / empty / error states) | Page load & after every mutation → `GET /api/todos` | frontend (render) + backend (data) | UI `loadTodos` :182-213, initial call :291; render :127-180; empty state :96,129; loading :91,187; server :117-120 |
| FM-2 | Add a todo | Form submit (`#add-form`, `novalidate`) → `POST /api/todos` | frontend (form) + backend (create) | UI form :84-89, submit handler :254-289 (trim :256, empty guard :257-263); server `handlePostTodo` :49-79 |
| FM-3 | Toggle done/pending (checkbox *and* "Toggle done" button, keyboard-usable) | Checkbox `change` / button `click` → `POST /api/todos/:id/toggle` (then re-read list) | frontend (controls) + backend (flip) | UI controls :134-163, `toggleTodo` :215-245; server toggle :133-155 |
| FM-4 | View live counts `{total,done,pending}` | **API-only** — no UI entry point (frontend never calls it) | backend | CONTRACT:13; server :122-126; absence from UI (full read: fetches are only `/api/todos` :188,266 and `…/toggle` :218) |
| FM-5 | Health probe | `GET /api/health` → `{"status":"ok"}` (system/integration use, not user-visible) | backend | CONTRACT:9; server :112-115 |
| FM-6 | Serve the page itself | `GET /` → `frontend/index.html` | backend (static fallback) | server :12,95-110 |
| FM-7 | Validation & error feedback | Inline form error + `aria-invalid`/`aria-describedby` (empty title); error banner + list resync on failed toggle/load | frontend presentation of backend `400/404/413` shapes | UI :92,110-120,233-244,254-263,284-288; server :54-75,139-151 |

Explicitly **not** features (negative space, DOMAIN §4.2): delete, rename/edit, set-done-by-value,
per-user lists/auth, pagination/filtering, `due_date`/scheduling (PROPOSED only, DOMAIN §5).

## 2. Statechart — Todo lifecycle

Entities/states (valid states only): the single entity **Todo** with states
`Pending (done=false)` and `Done (done=true)` — derived names for the boolean, not stored
enums (DOMAIN §1). `∄` = does not exist. There are **no terminal states**: `Done` exits via
toggle; nothing is archived/deleted. The list aggregate additionally is only ever
*seeded-nonempty* in practice (1 seed todo) — the empty-list state is reachable only via
the UI's error rendering, not via any command (DOMAIN §8 Q6).

| # | From | Event / command | Guard | To | Side effects | Evidence |
|---|---|---|---|---|---|---|
| SC-1 | ∄ | `CreateTodo(title)` — `POST /api/todos` | Body ≤64 KiB; JSON parses to an object; `title` is a string, non-blank after trim (V1–V4) | Pending | Append `{id: nextId++, title: title.trim(), done:false}`; list grows by 1; stats total +1 | server :20,49-79 (append :76-78); CONTRACT:11 |
| SC-2 | Pending | `ToggleTodo(id)` — `POST /api/todos/:id/toggle` | `id` is canonical (`/^\d+$/` ∧ round-trips) **and** exists | Done | `done` flips in place; stats done+1/pending−1 | server :146-153; CONTRACT:12 |
| SC-3 | Done | `ToggleTodo(id)` | Same as SC-2 (re-opening is legal) | Pending | `done` flips in place; stats done−1/pending+1 | server :152; UI checkbox/button both fire toggle :159-163 |
| SC-4 | ∄ (no-op) | `CreateTodo` with failing guard | Body >64 KiB → `413`; empty body / missing / non-string / blank title → `400 title is required`; malformed JSON → `400 invalid json` | ∄ (unchanged) | No append; `nextId` not consumed (increment is after validation) | server :32-38,54-75 (push at :76-77 is unreachable on failure) |
| SC-5 | Pending/Done (no-op) | `ToggleTodo` with failing guard | Non-canonical id (`01`, `1e0`, `+1`…) **or** unknown canonical id → `404 todo not found`; body >64 KiB → `413` | Same state (unchanged) | No flip (404 check precedes mutation at :148-152) | server :135-151; CONTRACT:12 |
| SC-6 | any | Any other route/method (rename, delete, set-done, …) | No such transition in contract | — | `404 {"error":"not found"}`; state unchanged | CONTRACT:13-14; server :157-159 |

```mermaid
stateDiagram-v2
    [*] --> Pending: CreateTodo(title) [valid: SC-1]
    Pending --> Done: ToggleTodo(id) [canonical ∧ exists: SC-2]
    Done --> Pending: ToggleTodo(id) [canonical ∧ exists: SC-3]
    Pending --> Pending: ToggleTodo [unknown/non-canonical id → 404: SC-5]
    Done --> Done: ToggleTodo [unknown/non-canonical id → 404: SC-5]
    note right of Done: no terminal state — Done exits only via ToggleTodo
```

(UI-side states — Loading / Loaded / Empty / Error — are presentation states of FM-1,
`UI:91-96,182-213`, not domain states; they never write domain state on failure: a failed
load renders `[]` with the empty hint suppressed, `UI:206-212`.)

## 3. Error & recovery per transition (skill step 3)

| Transition | Validation / conflict / partial failures | Retry & idempotency | Recovery path (evidenced) |
|---|---|---|---|
| SC-1 create success | — (guards passed). Client-supplied `id`/`done`/extra fields silently ignored (server builds the object) | **Not idempotent**: no idempotency key/dedup; a retried POST creates a *second* todo with a new id | UI clears the input only after success (`UI:277-279`) and re-reads the list (`UI:279`); if the `201` response is lost in transit the user cannot distinguish "created" from "failed" — retry may duplicate. Accepted fixture behaviour; fix = domain decision (idempotency key), not present |
| SC-1 create failure (SC-4) | `413 payload too large` / `400 title is required` / `400 invalid json` (exact shapes §2) | Safe to retry after correcting input — failed attempt consumed nothing | UI: keeps typed input, shows error, sets `aria-invalid`+`aria-describedby` on empty title (`UI:257-263`), returns focus to input (`UI:284-288`); typing again dismisses the error atomically via `clearError()` (`UI:247-252`) |
| SC-2/SC-3 toggle success | Flip is one in-place mutation (`server:152`); no version/conflict check exists — two rapid toggles = two flips (parity) | **Not idempotent** (flip, not set): a network retry flips *again*. This is the sharpest partial-failure hazard in the fixture | UI re-reads the whole list after success and restores focus to the same control (`UI:228-232,170-179`); if that re-read fails, `loadTodos` surfaces its own error — server state has still flipped, UI shows error state, next successful load resyncs |
| SC-2/SC-3 toggle failure (SC-5) | `404 todo not found` (non-canonical/unknown id), `413` oversized toggle body; network failure | Retry is *safe by parity only if the first attempt truly never reached the server* — indistinguishable in general; no dedup exists | UI resyncs checkboxes from server state via `loadTodos(id, action, true)` — error stays visible, focus restored to the same control (`UI:233-244`). Server state provably unchanged on 404/413 (check precedes flip) |
| FM-1 load failure | Non-OK status or non-array body → UI throws (`UI:189-197`) | Re-load is a safe, idempotent read | Error banner shown, list rendered empty *without* the "No todos yet" hint (`UI:206-212`); initial-load failure swallowed after rendering error (`UI:291`); next mutation-triggered reload resyncs |
| SC-6 unknown route/method | `404 {"error":"not found"}` JSON | n/a | No state touched (`server:157-159` drains body, responds) |

Terminal-state exits: none — `Done` is non-terminal (SC-3); there is no delete/archive exit
from any state. Partial-failure atomicity: each command is a single in-memory mutation
followed by serialisation, so within one process a command either completes fully or
(not on validation failure) not at all; the only partial window is *response lost after
mutation* (create-duplicate / toggle-parity hazards above).

## 4. Persistence behaviour (skill step 4)

| Aspect | Current behaviour | Evidence |
|---|---|---|
| Where stored | Process memory only: `const todos = [{…seed}]` + `let nextId = 2` (`server.mjs:9-10`). No database, file, or browser storage (full reads of server/UI: no persistence API used) | server :9-12; DOMAIN §6.1 |
| Survives restart/redeploy | **Nothing.** Restart reseeds the 1-item list and resets `nextId` to 2 — IDs can therefore repeat *across* restarts (monotonicity is per-process only, DOMAIN I-ID-MONOTONIC) | server :9-10 |
| Survives a failed request | Yes — validation failures mutate nothing (§3); a crashed request handler is caught and answered `500 {"error":"internal error"}` without leaking a stack trace, and `clientError` (malformed HTTP) gets a JSON `400` without crashing | server :160-181; CONTRACT:15 |
| Ordering | Insertion (array) order; reads return the array as-is | server :118 (DOMAIN A3) |
| Schema / migration | No schema, no migrations exist. The only proposed schema change (`due_date`, title ≤200) is documented, **NOT adopted**, in DOMAIN §5 / `MIGRATION_SAFETY.md`; if adopted it must follow expand→backfill→contract with rollback rehearsal (`database-migration-safety` skill territory) | DOMAIN §5-6 |
| Concurrency | Serial mutations on the single event loop; no locking/versioning (DOMAIN A5) | server :169-174 |

## 5. Invariants → executable checks (skill step 5)

Legend: **COVERED** = an existing executable check asserts it · **PARTIAL** = asserted for
some cases only (gap stated) · **GAP** = no executable check exists (documentation debt
per skill rules — never report these as verified). Check names are verbatim from the three
gates: `tests/integration_test.py`, `scripts/property_checks.py` (seeded RNG 42, 30 ops,
coverage-asserted), and `scripts/architecture_check.py` (A1–A7 structural policies:
stdlib-only imports, loopback bind, `MAX_BODY_BYTES` defined+used, no external assets,
no `innerHTML`/`eval`-class sinks, exact frontend `/api/` ref shapes, log hygiene).
Note honestly: A1–A7 police *structure*, not domain behaviour — no I-* invariant is
upgraded on A-policy evidence alone (A3/A6 are cited only as adjacent support in I-9).
DOMAIN §6.2 tests T1–T12 remain specifications, **not** executable checks.
This chief-architect task ran no tests (no shell) — "COVERED" means *a check exists and
asserts this*, not that it was executed here (**NOT_TESTED** by this task). Property
coverage is seeded/deterministic, not exhaustive proof.

| # | Invariant (I-*) | Source | Executable check(s) | Status |
|---|---|---|---|---|
| I-1 | **I-ID-UNIQUE** — no two todos share an `id` | DOMAIN §2.1 | `scripts/property_checks.py` **P5** `ids unique AND monotonic in creation order` (`property_checks.py:96-97`): final list ids asserted `len(ids)==len(set(ids))`, coverage-guarded (`creates>=5`); per-create id recorded in `created` dict (:63). (Integration alone never asserted this — superseded.) | **COVERED** (seeded, single-process scope) |
| I-2 | **I-ID-MONOTONIC** — ids issued strictly increasing; counter never resets within a process lifetime | DOMAIN §2.1 | `scripts/property_checks.py` **P5** (:64-65,96-97): every created id asserted `> last_id` (`mono_ok`) across seeded creates, coverage-guarded `creates>=5`. Scope caveat stands: per-process only — no check restarts the server, so cross-restart reset (FEATURE_MAP §4) remains unasserted by design of the invariant | **COVERED** (seeded, within-process) |
| I-3 | **I-TITLE-NONBLANK** — title is a non-blank-after-trim string; stored value equals trimmed title | DOMAIN §2.1, §3.2 | Rejection half strengthened, still **covered**: integration `POST {whitespace\|empty\|missing\|non-string} -> 400` (:70-72) **plus** property **P4** `invalid titles always 400, never create` (`property_checks.py:55,75-78,94`) incl. `None`/`{"nope":1}` shapes. Stored-trimmed half: **still gap** — every successful create in both suites uses an unpadded title (`"integration probe"`; P1 `f"prop-{n}"` :60), so trim-on-store equality is never asserted | **PARTIAL** (trim-storage gap; spec: DOMAIN T2) |
| I-4 | **I-DONE-BOOLEAN** — `done` is always a real boolean; `false` at creation | DOMAIN §2.1 | Strengthened, still partial: integration `created.done is False` (:69), toggle `is True` (:76); property **P2** asserts identity `done is True` then `is False` on toggle responses (`property_checks.py:73`). Gap unchanged in kind: no check asserts boolean *type* for arbitrary list items (seed included) — P3/P1 use truthiness/title extraction only, integration list check tests key presence (:65) | **PARTIAL** |
| I-5 | **I-STATS-DERIVED** — `{total,done,pending}` always consistent with the list | DOMAIN §2.1 | **P3** `stats consistency (every stats op + final)` (`property_checks.py:79-93`): at every seeded stats op asserts `total==len(list)`, `done==count(done)`, `pending==count(not done)` (:82-83), plus a final explicit check (:86-89), coverage-guarded `stats>=3`; integration exact-scenario check (:86-87) retained as a second witness. Seeded sequences, not exhaustive proof | **COVERED** (seeded property) |
| I-6 | **I-LIST-ORDER** — reads return insertion order | DOMAIN §2.1 (A3, assumed) | **None — verified still absent.** Integration folds re-GET into a dict by id (:78); property P1 folds the list into a dict by id (`property_checks.py:67`) and P5's final `ids` list (:95) is asserted only for uniqueness (`len==len(set)`), never compared against creation order — `mono_ok` tracks creation order separately (:64-65) but no check equates the two sequences | **GAP** (unchanged; do not upgrade without a sequence-equality assert) |
| I-7 | **I-CANONICAL-ID** — a non-canonical id (`01`, `1e0`, `+1`, …) identifies no todo: `404`, never coerced/matched | DOMAIN §3.3 | Unchanged linkage: `non-canonical toggle id '01'/'1e0' -> 404` (:92-94) + unknown-id `404` (:81). Neither new gate touches server-side canonical parsing (P1–P5 only toggle server-issued ids; architecture **A6** polices *frontend* `/api/` ref shapes, a different surface). Gap: `+1`/` 1`/overflow-digit forms still untested | **PARTIAL** (unchanged) |
| I-8 | **I-TOGGLE-FLIP** — toggle flips both ways (Pending→Done→Pending); it is never a set-to-value | DOMAIN §4.1 | **P2** `toggle involution (toggle twice restores)` (`property_checks.py:69-74,92`): toggles a created todo twice, asserting first `done is True` then `done is False` — both SC-2 and SC-3 directions, coverage-guarded `toggle>=3`; integration forward+persisted checks (:76,:79) retained | **COVERED** (seeded property) |
| I-9 | **I-REJECTED-NO-EFFECT** — a rejected create/toggle (400/404/413) leaves list, states and stats unchanged | DOMAIN §3.2-3.4 | Evidence strengthened, still indirect: integration exact stats `{total:2,…}` (:86-87) asserted after the four `400` creates + malformed-JSON `400`; property **P4/P4b** assert `400`/`413` statuses over seeded invalid ops (`property_checks.py:75-78,94,98-99`) interleaved with P1/P3 list/stats observations; architecture **A3** proves the 64 KiB cap is defined *and* compared. Gap: no check snapshots the list before/after a rejection and asserts equality (a spurious create would still satisfy P3's stats↔list self-consistency and P4's status-only assert) — toggle-`404`/`413` no-effect likewise unasserted directly | **PARTIAL** (unchanged status, wider evidence) |

Adjacent contract checks (not I-* invariants, recorded for completeness):
`GET /api/health shape+content-type` (:62), `POST /api/stats -> 404 contract error json`
(:89), `oversized body -> 413 payload too large (json)` (:91), `unknown route -> 404
contract error json` (:96), `GET / serves frontend HTML` (:98), `frontend uses contracted
endpoints only` (:100), `frontend has no external assets/CDN references` (:102),
`frontend has labelled input + error/empty affordances` (:104). Property-gate neighbours:
P1 `create->list visibility` (:91), P4b `oversized body -> 413` (:99). Architecture gate
A1–A7 (`scripts/architecture_check.py:37-64`) covers structural policies only — stdlib
imports, loopback bind, body-cap presence/use, no external/sink frontend constructs,
exact frontend `/api/` shapes, log hygiene — and is the validator-required gate for those
surfaces; it asserts no domain invariant above beyond A3's adjacency to I-9.

**Gap summary (documentation debt, per skill rule) — revised 2026-12-16 (M2 cure):**
4 invariants now **COVERED** by seeded executable properties (I-1 unique and I-2 monotonic
via P5; I-5 stats via P3 over seeded sequences; I-8 both-direction flip via P2 involution),
within their stated scopes (single process; seeded RNG-42 sequences with coverage asserts,
not exhaustive proof; execution itself still NOT_TESTED by this role). 1 invariant remains
a **GAP** with no executable check: I-6 list order (both suites fold lists into id-dicts;
P5 never equates list order with creation order). 4 remain **PARTIAL** with precision gaps:
stored-trim equality (I-3 — no padded-title success case anywhere), all-items `done`
boolean *type* incl. seed (I-4), extra non-canonical id forms `+1`/` 1`/overflow (I-7),
and direct before/after list-equality around rejections (I-9). Closing the remainder
means extending the director-owned gates in `scripts/`/`tests/` (outside this role's
owned trees): a padded-title create asserting stored equality, an `isinstance(done, bool)`
sweep, extra canonical-form probes, list-snapshot equality around 400/404/413, and a
creation-order sequence-equality assert for I-6. Until then: I-6 is **NOT_TESTED**, the
four PARTIALs are verified only to the extent stated.

## 6. Maintenance rule

Per skill: behaviour changes must update this map in the same task or the map is wrong and
drift is a review defect. Known pending drift risks: adoption of `due_date`/title-≤200
(DOMAIN §5) adds states/guards/invariants; a pagination or per-user decision (ADR-0001
§8-M2/M6) rewrites FM-1/FM-4 and I-6; an idempotent-set decision rewrites SC-2/SC-3 and I-8.
