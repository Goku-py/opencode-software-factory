# Frontend Delegation Log

Start timestamp (ISO-8601, UTC): 2026-12-16T04:24:34Z

Task received: Implement frontend/index.html per fixtures/fullstack-todo/CONTRACT.md Frontend section — load todos from GET /api/todos, add-todo form (POST /api/todos), toggle-done (POST /api/todos/:id/toggle), loading/empty/error states, semantic HTML, labelled controls, keyboard usable, zero dependencies, no CDN/external assets. Write scope: frontend/ only. Independent of backend work; no waiting/contact. Do not claim integration success.

API origin choice: same-origin relative fetch ("/api/todos") — works when frontend is served from the backend origin/port (including any same-origin static fallback in backend/server.mjs), and also when opened via that origin. If the file is opened directly without a server, fetches will fail and the error state will be shown (expected; not a fallback to a hardcoded absolute origin).

Files created:
- frontend/DELEGATION_LOG.md (this file, started first)
- frontend/index.html

Checks run:
- Shell availability: `Get-Date -AsUTC -Format "yyyy-MM-ddTHH:mm:ssZ"` succeeded, output `2026-12-16T04:24:34Z` (used as start timestamp) and `shell-ok`. Shell was available.
- Endpoint grep (grep tool, pattern `/api/` on frontend/index.html): 3 matches only — `fetch("/api/todos")` GET, `fetch("/api/todos/" + encodeURIComponent(String(id)) + "/toggle")` POST toggle, `fetch("/api/todos")` POST add. No uncontracted endpoints.
- External-asset grep (grep tool, pattern `https?://|<script[^>]*src|<link|cdn|unpkg|jsdelivr`, case-insensitive): No matches found (exit success / no matches).
- States/labels grep (grep tool, pattern `No todos yet|Loading todos|for="todo-title"|role="alert"|aria-live`): 5 matches — labelled input, `role="status" aria-live="polite"` loading status, `role="alert"` error, and exact empty text `No todos yet`.
- JS syntax check (node -e extracting inline script and `new Function(...)`): first run `JS syntax OK, script chars=5404`, exit=0. After a cleanup edit, final run `JS syntax OK, script chars=5273`, exit=0.
- Intermediate check attempt: one overly complex node/PowerShell-quoted command failed with PowerShell ParserError, exit=1 (quoting failure in the check command, not in index.html); re-ran the simpler syntax check above with exit=0.
- Re-read verification: re-read the complete frontend/index.html with the read tool after edits and confirmed the only `/api/` references are GET /api/todos, POST /api/todos, and POST /api/todos/<id>/toggle, with no `http://`/`https://` or external assets.
- Browser/integration test: NOT_TESTED by this specialist (per instructions, director verifies integration; backend not contacted).

Blockers: none. (Verbatim: no blockers occurred; shell was available.)

End timestamp (ISO-8601, UTC): 2026-12-16T04:25:11Z

## Fix round

Start timestamp (ISO-8601, UTC): 2026-12-16T04:29:57Z

Bug (director review): on toggle failure, `showError(...)` ran and then `loadTodos()` was called, whose first act was `clearError()` — the toggle-failure message vanished before the resync settled.

What changed (only `frontend/index.html`, toggle/load error handling):
- `loadTodos(focusToggleId, focusAction, preserveError)`: removed the unconditional `clearError()` at load start. Error is now cleared only on successful load (`if (!preserveError) clearError();` in the success handler); if the load itself fails, its `.catch` still surfaces its own error via `showError(...)`, replacing any preserved message.
- Toggle-failure resync now calls `loadTodos(undefined, undefined, true)`: with `preserveError`, a successful resync leaves the toggle-failure error visible after settling; a failed resync surfaces the load error instead. All other callers (initial load, add-success reload, toggle-success reload) pass no flag, so a successful load clears stale errors as before.
- No endpoint, state, accessibility, or dependency changes.

Checks run:
- Shell: not restricted in practice in this session — `Get-Date -AsUTC -Format "yyyy-MM-ddTHH:mm:ssZ"` succeeded (start `2026-12-16T04:29:57Z`, end `2026-12-16T04:30:07Z`), and the node inline check below ran via shell. (No separate `node --check` file check was needed/run; the inline-script parse below is the equivalent syntax verification for script embedded in HTML.)
- Inline JS syntax check: `node -e` extracting the inline `<script>` from `frontend/index.html` and parsing with `new Function(...)` → output `JS syntax OK, script chars=5821`, exit=0.
- Endpoint grep (grep tool, pattern `/api/` on `frontend/index.html`): 3 matches, unchanged contracted endpoints only — line 127 GET `fetch("/api/todos")`, line 157 POST `fetch("/api/todos/" + encodeURIComponent(String(id)) + "/toggle")`, line 194 POST `fetch("/api/todos")`.
- Re-read changed section (read tool, lines 119-183): confirmed `loadTodos` no longer clears at start, clears on success unless `preserveError`, load-failure `.catch` still calls `showError(...)`, and the toggle-failure path shows the toggle error then resyncs with `preserveError=true`.
- Browser/integration test: NOT_TESTED by this specialist (director verifies integration).

Blockers: none.

End timestamp (ISO-8601, UTC): 2026-12-16T04:30:07Z
