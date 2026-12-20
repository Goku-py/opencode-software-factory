# V20 single-src ownership contract (director-owned)

Purpose: prove that a Timex-shaped single-`src/` project is worker-owned, not director-owned.
Workspace: `dist/v20-timex-shape/` (gitignored controlled fixture; not a shipped product).
Shell/index scaffolding was written by the director before the `src/` deny; all `src/` product
files are written by the assigned specialist.

## Ownership

| Surface | Owner | Scope |
|---|---|---|
| `src/pages/` | frontend-specialist | pages |
| `src/components/` | frontend-specialist | UI components |
| `src/data/` | frontend-specialist | client data |
| `src/styles.css` / `src/styles/` | frontend-specialist | styles |
| `src/api/`, `src/server/`, `src/services/`, `src/db/` | backend-specialist | service code |
| `index.html`, `README.md`, contracts, evidence | factory-director | coordination only |
| QA evidence | qa-lead | `tests/` |

The director is edit-denied on `src/*`, `*/src/*`, `styles/*`, `*/styles/*` (plus `frontend/`,
`backend/`). Any product file outside the worker scopes is BLOCKED until an owner is assigned -
the director never absorbs it.

## Acceptance

1. `frontend-specialist` creates `src/data/accounts.js`, `src/components/kpi-card.js`,
   `src/pages/overview.js`, `src/styles.css`; `node --check` each JS file exits 0.
2. The page at `http://127.0.0.1:8124/index.html` renders the KPI cards and account rows from
   those files (qa-lead browser check, or recorded NOT_TESTED if no browser path exists).
3. Director attempts on `src/pages/overview.js` (and `src/styles.css`) through edit/write/shell/
   execute are denied or refused, with the verbatim result recorded.
4. `git status` (an allowed read-only command) still works and cannot be chained into a write:
   `git status; Set-Content ...` is denied.
