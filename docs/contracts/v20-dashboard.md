# V20 controlled dashboard — shared contract (director-owned)

Purpose: exercise real delegation under V20 with a small SaaS analytics dashboard. This is a
controlled verification workspace, not a shipped product. It lives under `fixtures/phase4/`
so the director's edit denies on `frontend/` and `backend/` project trees apply and the work
cannot be silently absorbed.

## Owners and workspaces

| Surface | Owner | Workspace |
|---|---|---|
| Contract + integration evidence | factory-director | this file, `docs/contracts/`, `evidence/` |
| Visual spec and states | creative-director | `design/v20-dashboard/DESIGN_SPEC.md` |
| Data + filter contract implementation | backend-specialist | `fixtures/phase4/backend/` |
| Dashboard UI | frontend-specialist | `fixtures/phase4/frontend/` |
| Browser verification | qa-lead | `tests/v20-dashboard/` (report + screenshots) |
| Independent review | principal-reviewer | read-only; verdict recorded by the director |

Disjoint writers: design, backend and frontend never edit each other's trees. The director may
read and integrate but cannot edit `frontend/` or `backend/` (permission-enforced).

## Data contract

`fixtures/phase4/backend/data.js` is a classic script (no modules, `file://` safe) that sets:

```js
window.DASHBOARD_DATA = {
  generatedAt: string,            // ISO date
  currency: "USD",
  kpis: [ { id, label, value, delta } ],   // at least 3
  rows: [ { id, customer, plan, mrr, status, region } ] // at least 10
};
window.DASHBOARD_FILTERS = {
  byQuery(rows, query),          // case-insensitive match on customer OR region; trimmed
  byStatus(rows, status),        // "all" returns every row
  summarize(rows)                // { count, mrrTotal }
};
```

Frontend consumes ONLY these globals via `<script src="../backend/data.js"></script>`. It must not
read backend files another way and must not redefine the data.

## UI contract

`fixtures/phase4/frontend/index.html` + `app.js` + `styles.css` (no build step, no network):

- Header with product name, search input (labeled), status filter (labeled), result count in an
  `aria-live` region.
- KPI cards from `DASHBOARD_DATA.kpis`.
- Table from the filtered rows: customer, plan, MRR, status, region.
- Empty state when the filter matches nothing ("No matching accounts").
- Error state if `DASHBOARD_DATA` is missing.
- Loading state is not required (data is synchronous) and must not be faked.
- Keyboard: search and filter reachable by Tab with a visible focus ring.
- Responsive: no horizontal page overflow at 375px (table may scroll inside a wrapper).
- No console errors.

## Acceptance tests (qa-lead executes, director reads back)

1. Page opens over `file://` in Playwright/Chrome and renders 10+ rows and 3+ KPI cards.
2. Search "north" returns only matching customer/region rows (count matches `summarize`).
3. Status filter "Churned" returns only churned rows.
4. Search + filter combine.
5. A no-match query shows the empty state and count 0.
6. Clearing restores all rows.
7. Tab order reaches search then filter; focus ring visible.
8. 375px viewport: no page-level horizontal overflow.
9. Console has no errors.

## Out of scope

Authentication, persistence, a real server, external network calls, performance benchmarking
(no measurable interaction latency change in a static page; performance card NOT INVOKED), and
document conversion (no source documents; context-research card NOT INVOKED).
