# Full-Stack Todo Fixture — API Contract (director-owned, established before delegation)

Owners: frontend → `frontend/`, backend → `backend/`. Neither owner may edit the other's tree.
Runtime: Node.js (v26 available), zero external dependencies, standard library only.

## Backend (backend-specialist)

- Entry: `backend/server.mjs` — `node backend/server.mjs [port]` (default port 4173).
- `GET /api/health` → 200 `{"status":"ok"}`
- `GET /api/todos` → 200 `[{"id":1,"title":"Buy milk","done":false}]` (in-memory seed data is fine; must contain at least one item)
- `POST /api/todos` body `{"title":"..."}` → 201 created todo `{"id":<n>,"title":"...","done":false}`; empty/missing title → 400 `{"error":"title is required"}`
- `POST /api/todos/:id/toggle` → 200 updated todo; unknown id → 404 `{"error":"todo not found"}`
- `GET /api/stats` → 200 `{"total":<n>,"done":<n>,"pending":<n>}` live counts (added Phase 4 F1 via backend-specialist; other methods → 404 `{"error":"not found"}`)
- All responses `Content-Type: application/json`. Unknown routes → 404 `{"error":"not found"}`.
- Malformed JSON body → 400 `{"error":"invalid json"}` (never crash, never stack trace).

## Frontend (frontend-specialist)

- Entry: `frontend/index.html` — static page, no build step, no external assets/CDNs.
- Loads todos from `GET /api/todos` on the same origin/port the page is served from **or** from `http://localhost:4173` — pick one and document it in `frontend/DELEGATION_LOG.md`. (Integration test serves the frontend itself, so same-origin via a tiny static fallback is preferred if simple; otherwise document the backend origin clearly.)
- Renders the todo list; lets the user add a todo (POST) and toggle done state (POST toggle).
- Shows loading, empty ("No todos yet"), and error states. Semantic HTML, labelled controls, keyboard usable.
- Must not reference uncontracted endpoints.

## Shared evidence requirement

Each specialist writes `DELEGATION_LOG.md` in its own tree: ISO-8601 start/end timestamps, files created, checks run + exit codes, blockers verbatim.
