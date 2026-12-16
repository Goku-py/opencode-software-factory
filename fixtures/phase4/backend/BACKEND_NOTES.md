# Phase 4 Backend Notes — Flow F1 (`GET /api/stats`)

- Role: backend-specialist
- Date: 2026-12-16 (date-only — precise time not obtained; only `node --check` shell is permitted, no clock command allowed)
- Prerequisite read: `fixtures/phase4/architecture/ARCHITECTURE.md` (F1: Architect → Frontend + Backend → QA), `fixtures/fullstack-todo/CONTRACT.md`
- Implementation file: `fixtures/fullstack-todo/backend/server.mjs` (in the backend-owned tree `fixtures/fullstack-todo/backend/`)
- Owned trees for this task: `fixtures/fullstack-todo/backend/`, `fixtures/phase4/backend/`

## New endpoint contract

### `GET /api/stats`

- Success: `200`, `Content-Type: application/json` (via the existing `sendJson` helper)
- Body: `{"total":<n>,"done":<n>,"pending":<n>}` — exactly these three numeric fields, in this order.
- Semantics (computed live from the in-memory `todos` array at request time, never cached/stored):
  - `total` = `todos.length`
  - `done` = count of todos with `done === true`
  - `pending` = `total - done` (invariant: `total === done + pending`, `pending >= 0`)
- Seed-state example (derived from the seeded todo `{"id":1,"title":"Buy milk","done":false}`; not live-tested by the backend specialist — director smoke-tests): `GET /api/stats` → `{"total":1,"done":0,"pending":1}`
- Routing: matches the existing router's trailing-slash normalization (`/api/stats/` routes like `/api/stats`), consistent with `/api/todos`.

### Unknown methods on `/api/stats`

- Any non-GET method on `/api/stats` (e.g. `POST`, `PUT`, `PATCH`, `DELETE`) → `404`, `application/json`, `{"error":"not found"}`
- Mechanism: the new branch is `GET`-only; other methods fall through to the existing unmatched-route fallthrough, which drains/discards any request body (`req.resume()`) before responding — same shape and behavior as other unknown routes/methods. No `405` is introduced.

## Unchanged existing behavior (verified by code inspection, not re-run)

- All existing contract endpoints, statuses, and error shapes unchanged (`/api/health`, `GET|POST /api/todos`, `POST /api/todos/:id/toggle`, unknown routes `404 {"error":"not found"}`).
- Body cap unchanged: `MAX_BODY_BYTES = 64 * 1024`, oversized → `413 {"error":"payload too large"}` on body-reading routes.
- Canonical-ID check for toggle unchanged (`/^\d+$/` + `String(Number(rawId)) === rawId`).
- Loopback bind unchanged: `server.listen(port, "127.0.0.1", ...)`.
- Malformed JSON handling unchanged (`400 {"error":"invalid json"}`, no stack traces to clients).
- Zero dependencies; stdlib only; no new imports added by this change.

## Verification

- `node --check fixtures/fullstack-todo/backend/server.mjs` → exit `0`, no output.
- Server NOT run by the backend specialist (shell denied for that; director smoke-tests integration). Runtime behavior of `/api/stats` is therefore NOT_TESTED by this role — director/QA verification required.
- Blockers: none.
