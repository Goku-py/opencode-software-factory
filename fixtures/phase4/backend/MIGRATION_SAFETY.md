# Migration Safety Review — `todos`: optional `due_date`, backfill `created + 7d`, `title` NOT NULL + length check ≤200

- Role: backend-specialist (Phase 5 functional test, capability: database migration safety)
- Skill loaded: `database-migration-safety` (exact ID), via the skill tool, before writing this review
- Scope of this artifact: review only. No code changes to `server.mjs` or any other file were made for this change under review.
- Status: **HYPOTHETICAL / NOT EXECUTED.** No database exists in the current fixture (see §1), no migration was run, nothing below is approved to run.
- Evidence read: `fixtures/fullstack-todo/CONTRACT.md`, `fixtures/fullstack-todo/backend/server.mjs` (current in-memory model), frontend title usage (grep/read-only context).

---

## 1. Change statement and blast radius (skill step 1)

### 1.1 Hypothetical change under review

Three coupled changes, which must **not** land as one irreversible step (skill hard rule):

1. Add optional `due_date` column to `todos` (NULL allowed).
2. Backfill `due_date = created date + 7 days` for existing rows.
3. Put `title` under `NOT NULL` with a length check `<= 200` chars.

### 1.2 Current schema — evidence, not memory

There is **no database, no schema/migration file, and no persistence** in the current fixture:

- `CONTRACT.md:10-13` (in-memory seed data explicitly fine): `GET /api/todos` → `[{"id":1,"title":"Buy milk","done":false}]`; `POST /api/todos {"title":"..."}` → `201 {"id":<n>,"title":"...","done":false}`; toggle → updated todo; `GET /api/stats` → live counts.
- `server.mjs:9-10`: the entire "table" is `const todos = [{ id: 1, title: 'Buy milk', done: false }]; let nextId = 2;`
- There is **no `created_at` / created date anywhere** in `server.mjs` or `CONTRACT.md` (grep for `created`/`due_date` over `fixtures/fullstack-todo/` finds neither as a data field). **This is a blocker for execution of step 2 as worded** — see §1.4.
- `title` today is constrained only by the API layer, not a column constraint: `server.mjs:71-76` rejects missing/non-string/blank-after-trim (`400 {"error":"title is required"}`) and stores `title.trim()`. There is **no length limit**: any title up to the 64 KiB body cap (`MAX_BODY_BYTES`, `server.mjs:20`) is currently accepted and persisted (in memory). Rows violating the proposed ≤200 check can therefore legitimately exist.
- `id`, `done` are the only other fields. `done` is flipped in place (`server.mjs:152`).

### 1.3 Affected readers / writers (blast radius)

| Surface | Evidence | Impact of the hypothetical change |
|---|---|---|
| Writer: `POST /api/todos` (`handlePostTodo`, `server.mjs:49-79`) | Pushes `{id: nextId++, title: title.trim(), done: false}` | Must learn to (optionally) accept/set `due_date`, and — only after the contract step — reject titles >200 chars. Before that, reject must **not** surprise existing clients. |
| Writer: toggle (`server.mjs:133-155`) | Mutates `todo.done` only | Unaffected by `due_date`/`title` constraints; included in smoke tests to prove no regression. |
| Reader: `GET /api/todos` (`server.mjs:117-120`) | Returns the raw `todos` objects (`sendJson(res, 200, todos)`) | Any object field added (e.g. `due_date`) is automatically exposed. Contract shape changes unless the serializer explicitly whitelists fields — director must amend `CONTRACT.md` before any exposure. |
| Reader: `GET /api/stats` (`server.mjs:122-126`) | Computes `total/done/pending` from the array | Unaffected, unless a future "overdue" count is added (out of scope here). Smoke-test anyway. |
| Reader: frontend (`frontend/index.html`, read-only) | Renders `todo.title`, checkbox/label per todo; `POST {"title": ...}` only | Reads `title`/`done`/`id`; grep shows no use of `due_date`/`created`. Extra response fields should be ignored, but this is **NOT_TESTED** against a real `due_date`-bearing payload — verify in the gate (§5). Frontend has no `maxlength`, so >200-char titles can be submitted from the UI today. |
| Seed / restart | In-memory seed resets on restart | In a real DB this maps to: existing-row count, NULL/violating-`title` count, and `created_at` completeness must be measured before any step (none of these numbers exist today; current "volume" is the 1-row seed). |

**Data volume / lock risk (hypothetical real DB):** unknown until introspected on a disposable copy — record row count and the violating-row counts in §5 before approving anything. Nullable `ADD COLUMN` is usually cheap; adding `NOT NULL` + `CHECK` requires a table scan to validate and may lock depending on dialect — plan for a low-traffic window and a validated (non-blocking where supported) constraint strategy per dialect. Do not assume; measure on the copy.

### 1.4 Open questions that block execution (not this review)

1. **Backfill source missing:** there is no `created` date in the current model. Backfilling `due_date = created + 7d` is impossible-to-verify until the director decides the source: (a) a real `created_at` column in the future DB (then backfill as §4.2), (b) migration-run timestamp (semantically different — every row gets the same due date), or (c) leave pre-existing rows' `due_date` NULL (optional column → perfectly legal). **Do not invent option (b) silently.**
2. **Violating titles:** policy for existing titles >200 chars (reject-migration vs truncate vs exempt) is a data-loss decision → §3 authorization flag.
3. **API error shape for >200:** current contract has no 400 shape for over-length titles. A new shape (e.g. `{"error":"title too long"}`) needs a `CONTRACT.md` amendment by the director before the contract step ships app-level validation.
4. **`due_date` semantics:** date vs timestamp, timezone, and whether client-supplied `due_date` is accepted at all in `POST` are unspecified. Keep the column optional and nullable in all steps below regardless.

---

## 2. Rollback plan (skill step 5 — stated before the forward plan)

Every forward step in §4 names its rollback here. General rules: rollback of code/schema is tested on a **disposable copy first, never first-run against live data**; data written during a rolled-back window (new `due_date` values, new titles ≤200) must be accounted for, not silently discarded.

| Step (§4) | Rollback | Data-loss statement |
|---|---|---|
| 0. Pre-flight inventory on a copy | Nothing deployed. Discard the copy. | None. |
| 1. Expand: add nullable `due_date`; dual-shape code | Redeploy previous code version; `DROP COLUMN due_date` **only if** no deployed reader depends on it and the director accepts losing values written in the window — otherwise leave the nullable column in place (harmless to old code) and roll back code only. | Column-drop loses `due_date` values written since expand. Leaving the column loses nothing. |
| 2. Backfill `due_date = created + 7d` where NULL | Stop the batch job (idempotent/resumable, §4.2). Optionally null-out exactly the rows it touched: `UPDATE todos SET due_date = NULL WHERE due_date = created_at + …` **only rows the backfill itself set** (track by batch/id-range log) — or simply leave them: a backfilled due date is a superset of NULL and old code ignores it. | None if left in place. Null-out is safe only if manual/API-set due dates are excluded (batch log proves which ids were touched). |
| 3. Pre-contract validation / remediation | No schema change yet. Abort and fix data/code; bad remediation writes are undone from the pre-remediation copy/backup. | Depends entirely on remediation policy (§1.4.2). Truncation/deletion is **irreversible without a backup** — hence §3. |
| 4. Contract: `title NOT NULL` + `CHECK (length(title) <= 200)` (+ matching API validation) | Drop the check / drop the NOT NULL (dialect syntax), redeploy previous app version. Constraint removal is itself a schema change — rehearse on the copy first. | Removing constraints loses no data. **The risk is forward-only:** after contract, over-length writes are rejected, so rolling back the *code* without the *constraint* (or vice versa) must be sequenced constraint-first. Any titles deleted/truncated during remediation (§4.3) are **not** restored by this rollback. |

**Explicitly irreversible (if ever approved):** deletion or truncation of >200-char titles during remediation; `DROP COLUMN due_date` after users rely on it. Both are listed under the authorization flag in §3 and are **not** approved by this review.

---

## 3. Destructive-step authorization flag (skill step 7)

> **⛔ AUTHORIZATION_REQUIRED — NOT APPROVED. No step in this review is self-approved.**
>
> Destructive / narrowing elements requiring **explicit human authorization via the Factory Director**, with §1 blast radius presented first:
>
> 1. `title SET NOT NULL` + `CHECK length(title) <= 200` — type/constraint narrowing. Blocked until §4.3 proves zero violating rows (or remediation is separately authorized).
> 2. Any remediation that truncates or deletes existing >200-char (or NULL/blank) titles — **data loss, irreversible without backup**.
> 3. Any `DROP COLUMN`/`DROP TABLE` (e.g. rolling back expand by dropping `due_date`, or a future contract cleanup).
> 4. Any backfill overwrite of a non-NULL `due_date`.
>
> Non-destructive elements (still requiring director go-ahead to execute against any real data): adding the nullable column, backfilling only `IS NULL` rows from a verified `created_at`, and adding app-level length validation *after* the contract amendment in §1.4.3.
>
> This review grants no authorization. The flag clears only when the director records approval for the named destructive step(s) above.

---

## 4. Forward plan: expand / backfill / contract (skill steps 2–4)

Compatibility window principle throughout: at every deploy boundary, **both** the old and new code shapes must work against the current schema. Old code ignores `due_date`; new code tolerates `due_date IS NULL` and pre-constraint titles until step 4.

### 4.1 Step 1 — Expand (separate deploy; never bundled with steps 2–4)

- Schema (dialect-neutral sketch; final syntax per chosen DB): `ALTER TABLE todos ADD COLUMN due_date DATE NULL;` (optional column stays NULLable in every later step — the contract step does **not** make it NOT NULL).
- Code (future `server.mjs` equivalent, not written here): accept an optional `due_date` on `POST /api/todos` if the director's amended contract says so; otherwise always insert NULL. Readers tolerate missing/NULL (`due_date ?? null`). Existing response shapes unchanged unless the contract amendment (§1.4.3) explicitly adds the field.
- **Compatibility window:** from this deploy until **all** running instances are on the expand-aware version **and** one observation period (logs/traffic) shows no old-shape writers — minimum one release. Old writers inserting without `due_date` produce NULLs, which is legal — that is the point of the window.
- Rollback: §2, row 1.

### 4.2 Step 2 — Backfill (resumable, idempotent; only if §1.4.1 is resolved to a verified `created_at`)

- Batch by primary-key range (e.g. 100–1000 ids/batch, tuned on the disposable copy): `UPDATE todos SET due_date = created_at + 7 days WHERE id BETWEEN ? AND ? AND due_date IS NULL AND created_at IS NOT NULL;`
- Idempotent by construction: re-running a batch touches 0 rows (`due_date IS NULL` guard); manually/API-set due dates are never overwritten. Resumable: progress = highest fully-verified id range, recorded per batch.
- Keep old data until verified: do not touch `created_at` or `title` during backfill; do not delete anything.
- Per-batch verification before advancing: affected-row count equals expected NULL-count for that range; spot-check `due_date - created_at = 7 days`; checksum/counts recorded (§5). Pause on any mismatch — do not proceed to §4.3 on a partial backfill.
- Pre-condition halt: if `created_at IS NULL` rows exist, stop and escalate (§1.4.1) — do not substitute migration time.
- Rollback: §2, row 2.

### 4.3 Step 3 — Pre-contract validation (no schema change yet)

Run on live-as-copy data and record exact counts (commands in §5):

- `title IS NULL` count, `length(title) = 0` / blank-after-trim count, `length(title) > 200` count — all must be **0** before step 4.
- If any count is non-zero: **stop.** Remediation (fix-up, truncate, delete, exempt) is a director decision under §3 — never silent truncation, never bundled into the contract deploy.
- Equivalently, app-side: audit current writers can still emit >200 (today they can — no length check at `server.mjs:72`) — so step 3 also includes shipping the *warning* version of validation (log/reject only if the amended contract defines the shape) **before** the DB constraint, or accepting that the constraint deploy may start rejecting writes the same day. Prefer validation-first, constraint-second.

### 4.4 Step 4 — Contract (separate release, after §4.3 is clean)

- Schema (sketch): `ALTER TABLE todos ALTER COLUMN title SET NOT NULL; ALTER TABLE todos ADD CONSTRAINT todos_title_len CHECK (length(title) <= 200);` — dialect-specific syntax and validated-constraint strategy decided at execution time on the copy. (`length` semantics — chars vs bytes for multibyte titles — must be pinned: use a character-count function, not byte length, to match "≤200 chars".)
- App code in the **same** release as the constraint (this pairing is safe because step 3 proved the data already complies): `POST /api/todos` rejects missing/blank (existing `400 {"error":"title is required"}`) and >200 chars (new shape only per §1.4.3 amendment).
- Cleanup of dual-shape compatibility code (e.g. tolerating pre-constraint writes) belongs to a **later** release, after logs prove no old-shape writers remain (skill step 4: prove by grep/logs where feasible). `due_date` remains optional/NULLable — there is no drop in this change.
- Rollback: §2, row 4.

---

## 5. Verification gate (skill step 6) — exact checks; all NOT_TESTED by this review

This review executed no migration, started no server, and touched no data. Each check below must be run (on a disposable copy with production-like volume, or the smaller stated volume recorded) and its exact command + exit code/output recorded before the corresponding step is declared done. Unexecuted = **NOT_TESTED**.

**Gate A — before Expand (step 1):**
1. Schema introspection on the copy (dialect-appropriate `information_schema` query): record current columns, nullability, constraints; confirm whether `created_at` exists (resolves §1.4.1).
2. Baseline counts on the copy: `SELECT count(*) FROM todos;` and `SELECT count(*) FROM todos WHERE title IS NULL OR length(title) > 200;` — record both numbers.

**Gate B — after Expand, before/with Backfill (step 2):**
3. Row-count identity: total rows before = after; id-set checksum (e.g. `sum(id)`, `count(*)`) unchanged.
4. Per-batch: affected rows = expected `due_date IS NULL AND created_at IS NOT NULL` count for the range; post-batch `SELECT count(*) … WHERE due_date IS NULL AND created_at IS NOT NULL` decreases to 0 at completion.
5. Backfill correctness: `SELECT count(*) FROM todos WHERE due_date IS NOT NULL AND due_date <> created_at + 7 days;` → must be `0` for backfilled rows (rows with user-set dates excluded by the batch log). Dialect date arithmetic to be pinned at execution.

**Gate C — before Contract (step 4), entry criteria:**
6. `SELECT count(*) FROM todos WHERE title IS NULL;` → `0`.
7. `SELECT count(*) FROM todos WHERE length(title) > 200;` → `0` (character length, per §4.4).
8. `SELECT count(*) FROM todos WHERE length(title) = 0;` → recorded and dispositioned under §3 if non-zero (API today guarantees non-blank for API-created rows at `server.mjs:72-75`, but DB-direct rows are unproven).

**Gate D — after Contract (step 4), app smoke (director-run; NOT_TESTED here):**
9. `node --check backend/server.mjs` → exit `0`.
10. `GET /api/health` → `200 {"status":"ok"}`; `GET /api/todos` → `200` array; `GET /api/stats` → `200` counts consistent with the array.
11. `POST /api/todos` with a 200-char title → `201`; with a 201-char title → `400` (shape per §1.4.3 amendment) and row count unchanged; with empty/missing title → `400 {"error":"title is required"}` (unchanged).
12. `POST /api/todos/:id/toggle` (valid + unknown id) → `200` / `404 {"error":"todo not found"}` (unchanged).
13. Frontend regression: list renders with a `due_date`-bearing (and a NULL `due_date`) payload; add/toggle still work. (Frontend is read-only context for backend; director verifies.)
14. Query-plan sanity if any index is added on `due_date` (none proposed here — if added later, `EXPLAIN` on the copy and record it).

**Rollback rehearsal (skill step 5):** each §2 rollback executed once on the disposable copy before its forward step touches real data; record exit codes. NOT_TESTED here.

---

## 6. Hard-rule compliance notes

- No migration is bundled with feature code in one irreversible step: §4 splits expand, backfill, validation, contract into separate deploys/releases.
- No ad-hoc scripts against live data: all execution described here is a logged, gated run on a disposable copy first (§5).
- Secrets/credentials: none used, none recorded; any future connection details must be environment references only, never pasted into artifacts or logs.
- This fixture run: review artifact only — `server.mjs` unchanged, no server started, no data touched.

## 7. Blockers / NOT_TESTED summary

- Blocker for *execution* (not for this review): §1.4.1 backfill source (`created_at` does not exist in the current model) and §1.4.2/§1.4.3 policy + contract-amendment decisions; §3 authorization must clear before any destructive/narrowing step.
- NOT_TESTED: every check in §5 (Gates A–D), all rollback rehearsals, frontend tolerance of `due_date` payloads, and any live behavior of the hypothetical schema. Director verifies integration/execution.
