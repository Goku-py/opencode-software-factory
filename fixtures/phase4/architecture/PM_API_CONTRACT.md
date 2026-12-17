# Post-Release PM Dashboard — API + Persistence + Frontend Contract

Status: contract for backend/frontend implementers of the disposable app at
`fixtures/post-release-app/`. Director copies/links this file into the fixture root at integration;
this owned original is normative meanwhile. Precedents reused verbatim where stated:
`fixtures/fullstack-todo/CONTRACT.md`, `fixtures/fullstack-todo/backend/server.mjs`.

Owners: backend → `fixtures/post-release-app/backend/`, frontend → `fixtures/post-release-app/frontend/`.
Neither owner edits the other's tree. Runtime: Node.js standard library only, zero dependencies, no build step.
Decision rationale: `fixtures/phase4/architecture/PM_ADR.md`.

## 1. Backend entry, binding, static serving

- Entry: `backend/server.mjs` — `node backend/server.mjs [port]`; port arg parsed like fullstack-todo
  (`Number.parseInt`, integer 0–65535 else default **4173**; 0 = ephemeral, log actual port).
- Bind: **127.0.0.1 only** (`server.listen(port, "127.0.0.1", …)`), log `listening on http://localhost:<actual>`.
- `GET /` → 200 `text/html` body of `../frontend/index.html` (relative to `server.mjs`); missing file → 404 `{"error":"not found"}`, other read error → 500 `{"error":"internal error"}` (fullstack-todo pattern).
- No other static routes, no CORS requirement (frontend is same-origin), no external assets/CDNs anywhere.
- All `/api/…` responses: `Content-Type: application/json`. One trailing slash normalised (`/api/projects/` ≡ `/api/projects`, except root). Unmatched route **or method+path combination** → 404 `{"error":"not found"}` (no 405 anywhere, e.g. `DELETE /api/projects/:id` is uncontracted → this 404).
- Malformed HTTP → 400 `{"error":"invalid json"}` without stack trace, never crash (fullstack-todo `clientError` pattern). Unexpected handler error → 500 `{"error":"internal error"}`, no stack trace in body.
- **No auth** — fixture scope: loopback single-user demo only. This is a stated non-goal, not an oversight; do not add auth/session/cookie logic.

## 2. Entities and JSON shapes

### 2.1 Project

```json
{"id":1,"name":"Apollo","description":"Moonshot","createdAt":"2026-12-16T10:00:00.000Z","updatedAt":"2026-12-16T10:00:00.000Z","taskCounts":{"total":0,"todo":0,"in-progress":0,"done":0}}
```

| Field | Type | Rules |
|---|---|---|
| `id` | integer ≥1 | Server-assigned, canonical ( §5.3), never reused |
| `name` | string | Required, trimmed on store, 1–200 chars after trim |
| `description` | string | Optional, default `""`, trimmed on store, ≤2000 chars, empty allowed |
| `createdAt` / `updatedAt` | string | ISO-8601 UTC (`new Date().toISOString()`); equal at creation; `updatedAt` changes **only** on successful project `PATCH` — task create/update/delete does not touch it |
| `taskCounts` | object | Derived at read time, keys exactly `total`, `todo`, `in-progress`, `done`; never stored, never accepted in requests (ignored if sent) |

On disk ( §6) a project has the same fields **except** `taskCounts` (derived, not persisted).

### 2.2 Task

```json
{"id":1,"projectId":1,"title":"Write spec","description":"","status":"todo","createdAt":"2026-12-16T10:00:00.000Z","updatedAt":"2026-12-16T10:00:00.000Z"}
```

| Field | Type | Rules |
|---|---|---|
| `id` | integer ≥1 | Server-assigned from the **global** task counter (unique across all projects), never reused |
| `projectId` | integer | The owning project's id; set from the path, never from the body (body value ignored) |
| `title` | string | Required, trimmed on store, 1–200 chars after trim |
| `description` | string | As project `description` |
| `status` | string enum | Exactly one of `todo` \| `in-progress` \| `done` (case-sensitive); default `todo` on create |
| `createdAt` / `updatedAt` | string | As project; `updatedAt` changes on every successful task `PATCH` (even same-status, §4.3) |

### 2.3 Lists, ordering, creation

- List endpoints return a **bare JSON array** (fullstack-todo precedent), sorted by `id` ascending (= insertion order). No envelope/meta/pagination in this fixture.
- **Empty store at first start — no seed data.** First project id is 1, first task id is 1. (Empty-state testing depends on this.)
- Create returns 201 with the created object (including derived `taskCounts` for projects). Update returns 200 with the updated object. Delete-task returns 200 with the deleted task object ( §3).

## 3. REST endpoints (complete — no others)

| # | Method + path | Auth/body | Success | Errors ( §5) |
|---|---|---|---|---|
| E1 | `GET /api/health` | — | 200 `{"status":"ok"}` | — |
| E2 | `POST /api/projects` | body §4.1 | 201 project | 400, 413 |
| E3 | `GET /api/projects?q=<text>` | — | 200 `[project…]` filtered §4.4 | — |
| E4 | `GET /api/projects/:id` | — | 200 project | 404 project |
| E5 | `PATCH /api/projects/:id` | body §4.2 | 200 project | 400, 404 project, 413 |
| E6 | `POST /api/projects/:id/tasks` | body §4.1 | 201 task | 400, 404 project, 413 |
| E7 | `GET /api/projects/:id/tasks?q=<text>&status=<enum>` | — | 200 `[task…]` filtered §4.4 | 400 (bad `status`), 404 project |
| E8 | `PATCH /api/projects/:id/tasks/:taskId` | body §4.2 | 200 task | 400, 404 project/task, 413 |
| E9 | `DELETE /api/projects/:id/tasks/:taskId` | no body needed (body if sent is drained/ignored) | 200 deleted task object | 404 project/task |

Explicitly **uncontracted** (→ 404 `{"error":"not found"}`): `DELETE /api/projects/:id`, `GET` single task, `PUT` anywhere, `GET /api/tasks`, `GET /api/stats`. Frontend must not call these (§7).

## 4. Request semantics

### 4.1 Create bodies

- Project create: `{"name":"…","description":"…"}` — `description` optional.
- Task create: `{"title":"…","description":"…","status":"todo"}` — `description` and `status` optional.
- Unknown/`id`/`createdAt`/`updatedAt`/`projectId`/`taskCounts` fields in any request body: **ignored** (server-generated wins).

### 4.2 Update bodies (`PATCH` = partial)

- Project: at least one of `name`, `description` **present** (key present, even if `""`); omitted fields unchanged. Present `description:""` clears it; present `name:""` → 400.
- Task: at least one of `title`, `description`, `status` present; same presence rules.
- No recognised updatable field present → 400 `{"error":"no updatable fields provided"}`.

### 4.3 Status transitions

All 9 combinations allowed — there are **no forbidden transitions and no 409** in this fixture:
`todo ↔ in-progress ↔ done`, plus same→same (idempotent success, `updatedAt` advances). Rationale: dashboard columns must be freely reorderable; conflict detection is out of fixture scope (PM_ADR revisit triggers).

### 4.4 Search/filter (`q`, `status`)

- `?q=` (projects: matches `name` **or** `description`; tasks: `title` **or** `description`): value trimmed, case-insensitive substring (`toLowerCase()` both sides). Missing/empty/whitespace-only `q` ⇒ no filtering, never an error.
- `?status=` (tasks only): must be exactly `todo|in-progress|done` ⇒ filter; any other non-empty value → 400 `{"error":"status must be one of: todo, in-progress, done"}`. Empty `status=` ⇒ no filtering.
- Combined `q` + `status` = AND. Repeated parameter: first value wins (`URLSearchParams.get`). Unknown query params ignored. Filters never affect counts/order otherwise; filtering happens in memory after load.

### 4.5 Evaluation precedence (deterministic for combined-error cases)

For every request, in this exact order: **(1)** route/method match else 404 `not found` → **(2)** body size while reading, >64 KiB → 413 → **(3)** JSON parse / non-object body → 400 `invalid json` (exceptions: blank body on project/task create ⇒ the field-required 400; blank body on `PATCH` ⇒ `no updatable fields provided`) → **(4)** path entity existence (project, then task) → 404 → **(5)** query-param validation (`status`) → 400 → **(6)** field validation → 400. GET/DELETE bodies are drained and ignored.

### 4.6 Field validation catalogue (step 6)

| Condition | Status | Body |
|---|---|---|
| `name` missing / not a string / blank after trim | 400 | `{"error":"name is required"}` |
| `title` missing / not a string / blank after trim | 400 | `{"error":"title is required"}` |
| `name`/`title` >200 chars after trim | 400 | `{"error":"name must be at most 200 characters"}` / `{"error":"title must be at most 200 characters"}` |
| `description` present but not a string | 400 | `{"error":"description must be a string"}` |
| `description` >2000 chars after trim | 400 | `{"error":"description must be at most 2000 characters"}` |
| `status` present but not exactly an enum value | 400 | `{"error":"status must be one of: todo, in-progress, done"}` |
| `PATCH` with no updatable field | 400 | `{"error":"no updatable fields provided"}` |

## 5. Errors, body cap, canonical IDs

### 5.1 Error shape (all errors, no exceptions)

Exactly one field: `{"error":"<message>"}` with `Content-Type: application/json`. Messages used: `invalid json`, `name is required`, `title is required`, `name must be at most 200 characters`, `title must be at most 200 characters`, `description must be a string`, `description must be at most 2000 characters`, `status must be one of: todo, in-progress, done`, `no updatable fields provided`, `project not found`, `task not found`, `payload too large` (413), `not found` (404 unmatched), `internal error` (500). No stack traces, no HTML error pages, no extra fields.

### 5.2 Body cap — reuse pattern

Copy the fullstack-todo `readBody` pattern verbatim in spirit: `MAX_BODY_BYTES = 64 * 1024`; count bytes; on exceeding, reject with code `PAYLOAD_TOO_LARGE` → 413 `{"error":"payload too large"}`, and keep draining-and-discarding the remainder so the connection completes cleanly. Exactly 65536 bytes is allowed; 65537 is not. Unread bodies on every route are drained (`req.resume()` or read-and-discard) before responding.

### 5.3 Canonical IDs

Path ids are canonical iff `/^\d+$/.test(raw) && String(Number(raw)) === raw && Number(raw) >= 1 && Number.isSafeInteger(Number(raw))` (fullstack-todo check, plus safe-integer bound). Non-canonical (`01`, `+1`, ` 1`, `1.0`, `1e0`, overflow digits) is treated as **not found** — same 404 as a well-formed unknown id, at the deepest contracted segment (`project not found` vs `task not found`). A task id that exists under a *different* project likewise → 404 `task not found`.

## 6. Persistence — local JSON file store

### 6.1 Location

- Env override **`PM_STORE_PATH`** wins when set (non-empty). Relative values resolve against the process **cwd**; absolute values used as-is.
- Default: `../data/store.json` relative to `backend/server.mjs` (i.e. `fixtures/post-release-app/data/store.json`), independent of cwd. Tests **must** set `PM_STORE_PATH` to a temp file — never share the default file between runs/processes.
- Parent directory is created recursively at startup/save if missing.

### 6.2 On-disk shape (exact)

```json
{"nextProjectId":2,"nextTaskId":3,"projects":[{"id":1,"name":"Apollo","description":"Moonshot","createdAt":"…","updatedAt":"…"}],"tasks":[{"id":1,"projectId":1,"title":"Spec","description":"","status":"todo","createdAt":"…","updatedAt":"…"}]}
```

`nextProjectId`/`nextTaskId` are the persisted monotonic counters (start at 1). `taskCounts` is **not** stored. File is rewritten wholesale on each mutation (expected scale: hundreds of records, PM_ADR).

### 6.3 Load-on-start semantics

1. Before listening, load the file once. Missing file (`ENOENT`) ⇒ empty store (`next*Id = 1`, no projects/tasks); file is **not** created until the first successful mutation.
2. Present file must be valid JSON matching §6.2: top-level object; counters safe integers ≥1 and strictly greater than every existing id of their kind; `projects`/`tasks` arrays; each record's fields present with correct types (`status` in enum, ids canonical-positive, any task's `projectId` references an existing project). Any violation ⇒ **fail fast**: write one stderr line (no stack trace required), exit non-zero, and **do not overwrite** the file.
3. State lives in memory thereafter; GETs never write.

### 6.4 Save-on-mutation semantics (persist-then-respond)

1. Apply validation first; rejected requests (400/404/413) **never** write the file and never change in-memory state.
2. On a valid mutation: snapshot current state (deep clone), apply the mutation in memory, then save: write full JSON to `` `${storePath}.tmp` `` (same directory), then `rename` over `storePath` (atomic-ish: a reader/crash sees old or new, never partial).
3. Only after the rename resolves, send the 2xx response. If save fails: restore the snapshot, send 500 `{"error":"internal error"}` — memory and disk stay consistent, client sees failure.
4. Saves are serialised by the single-threaded event loop (one process assumption, PM_ADR): no file locking, no multi-process/multi-instance support — running two backends on one store is unsupported and may corrupt counters; QA runs one backend per store file.
5. **Restart survival (acceptance-critical):** kill and restart the backend with the same `PM_STORE_PATH` ⇒ projects, tasks, statuses, timestamps and both counters (hence no id reuse) are exactly preserved.

## 7. Frontend requirements (`frontend/index.html`, no build, no external assets)

Same-origin API only: relative URLs (`/api/projects…`). Must not call uncontracted endpoints (§3). No `localStorage` state — the server is the only source of truth; **no optimistic updates**: every mutation waits for the server response, then renders from that response and/or a re-GET of the affected list.

### 7.1 Views and endpoint usage

| UI action | Call |
|---|---|
| Dashboard load / project search (debounce ≥250 ms or on submit) | `GET /api/projects?q=…` (omit `q` when blank) |
| Open project | `GET /api/projects/:id` + `GET /api/projects/:id/tasks` (plus `?status=`/`?q=` from task filters) |
| Create/edit project | `POST`/`PATCH /api/projects…` |
| Create/edit task, change status (a labelled `<select>` per task) | `POST`/`PATCH …/tasks…` |
| Delete task (plain button + explicit confirm step, e.g. inline "Confirm delete?" or `confirm()`) | `DELETE …/tasks/:taskId`, remove row only after 200 |

### 7.2 Required states (per view — project list, task list — mutually exclusive rules)

- **Loading:** shown from fetch start until the first fetch for that view settles; text e.g. "Loading projects…"/"Loading tasks…", `aria-busy="true"` on the container; empty/error markup hidden meanwhile.
- **Empty (unfiltered):** only after a successful 200 with zero results and no active filter — "No projects yet" / "No tasks yet" (+ create affordance). Rendered distinctly from loading and error.
- **No results (filtered):** successful 200, zero results, filter/search active — "No projects match your search" / "No tasks match…" (must differ from the unfiltered empty text).
- **Error (initial load):** error view with `role="alert"`, human-readable message, and a **Retry** button re-issuing the same request. Triggered by network failure, non-2xx, or non-JSON response.
- **Error (refresh/mutation):** keep the last good list rendered; show a `role="alert"` banner with Retry (re-GET). For a failed status change, the control reverts to the server's value via that re-GET — never leave a displayed value the server rejected.
- **Mutation validation:** client-side checks mirror §4.6 (blank name/title blocked before sending; `maxlength` 200/2000 on inputs); server 400s are shown inline in `role="alert"`, user input preserved, no navigation/reset.
- Results counts (`taskCounts` on each project card) rendered from the server payload, not recomputed client-side.

### 7.3 Structure / accessibility / responsiveness

Semantic HTML (`header/main/section/nav`, headings), every input/select/button labelled, keyboard-usable native controls, `lang` + viewport meta. Responsive: default multi-column dashboard (project list beside/with task board per implementer's layout); at viewport width ≤720px everything stacks to a single column, task cards full-width — no horizontal scrolling at 360px width. No web fonts/CDNs/images/audio.

## 8. Ownership boundaries inside the fixture

- Backend owns `backend/` (entry `backend/server.mjs`; other files in `backend/` allowed). Frontend owns `frontend/` (entry `frontend/index.html`).
- `data/` is runtime-owned: backend creates/writes it; neither implementer hand-edits `store.json` nor commits a pre-seeded one.
- Each specialist writes `DELEGATION_LOG.md` in its own tree (ISO-8601 start/end, files, checks + exit codes, blockers verbatim — fullstack-todo precedent).

## 9. Acceptance mapping — executable checks QA must implement

QA's integration script (director-owned, e.g. `tests/post_release_pm_test.py`, plus a restart step) starts the backend with `PM_STORE_PATH=<temp>` on a chosen free port and asserts at least:

| ID | Clause | Executable check (request → exact expectation) |
|---|---|---|
| A1 | E1 health | `GET /api/health` → 200 `{"status":"ok"}`, JSON content-type |
| A2 | §2.3 empty start + order | fresh store: `GET /api/projects` → 200 `[]` |
| A3 | E2 create | `POST {"name":" Apollo ","description":"Moon"}` → 201, stored name `"Apollo"`, `id:1`, `createdAt==updatedAt` ISO strings, `taskCounts` all 0 |
| A4 | §4.6 validation | blank/missing/non-string `name` → 400 `name is required`; 201-char name → 400 length msg; 2001-char description → 400; non-string description → 400 `description must be a string` |
| A5 | E4/E5 | `GET /api/projects/1` → 200 same object; `PATCH {"description":"New"}` → 200, name unchanged, `updatedAt` changed; `PATCH {}`/unknown-only → 400 `no updatable fields provided`; `PATCH {"name":""}` → 400 |
| A6 | §5.3 canonical + 404s | `GET /api/projects/01`, `/+1`, `/1.0`, `/999` → 404 `project not found`; `DELETE /api/projects/1` → 404 `not found` |
| A7 | E6/E7 tasks | create task under project 1 (defaults: `status:"todo"`, `description:""`, `projectId:1`, global id); list → `[task]`; create under `/999/tasks` → 404 `project not found` |
| A8 | §4.3/§4.2 transitions | `PATCH` status `todo→done→in-progress→todo` and same→same each → 200 with new status; `PATCH {"status":"doing"}` → 400 enum msg; project `taskCounts` reflects each step |
| A9 | §4.4 filters | `?q=apo` matches case-insensitively; `?q=` ⇒ all; tasks `?status=done`, combined `?q=&status=`, `?status=bogus` → 400 enum msg; unknown param + repeated `q` (first wins) |
| A10 | E9 delete | `DELETE` task → 200 deleted object; re-list empty; repeat delete → 404 `task not found`; delete id under wrong project → 404 `task not found`; ids not reused by next create |
| A11 | §4.5 precedence + §5.1/5.2 | malformed JSON → 400 `invalid json` (server still responsive after); array body → 400 `invalid json`; unknown route → 404 `not found`; >65536-byte body → 413 `payload too large`; every error body has exactly one `error` key |
| A12 | §6 restart survival | after A3–A10 mutations: kill backend, restart same `PM_STORE_PATH` → identical project/task lists, counts, statuses; next created ids continue counters (no reuse) |
| A13 | §6.3 corruption | garbage (non-JSON) store file → backend exits non-zero, file bytes unchanged |
| A14 | §6.4 rejected ⇒ no write | hash/`mtime` of store unchanged across a 400 and a 404 request |
| A15 | §1 bind/static | `GET /` → 200 HTML containing the app; server unreachable on non-loopback (bind address asserted in log/code: `127.0.0.1`) |
| A16 | §7 frontend states | rendered-page checks (QA/DOM): loading text present pre-response; "No projects yet" on empty store; distinct no-results text under a non-matching search; error + Retry on backend-down load; labelled controls; ≤720px stacking/no h-scroll at 360px (manual/screenshot evidence acceptable where DOM check is impractical — mark PARTIAL, never silently PASS) |
| A17 | §3 no uncontracted calls | grep frontend source: only contracted paths appear |

All checks NOT_TESTED until QA executes them; this contract asserts expectations, not results.
