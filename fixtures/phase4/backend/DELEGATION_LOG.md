# Delegation log - backend-specialist

## Task
- ID: V20 controlled dashboard task T2
- Objective: shared data/filter module for the SaaS analytics dashboard
- Input contract: `docs/contracts/v20-dashboard.md` (read first)
- Write scope: `fixtures/phase4/backend/` only

## Timestamps
- Start: 2026-12-20
- End: 2026-12-20
- Note: recorded at ISO 8601 date precision. Wall-clock time and UTC offset were not
  observable in this session (shell access is restricted to `node --check`, so no clock
  command could be run); no time was invented.

## Files created
- `fixtures/phase4/backend/data.js`
- `fixtures/phase4/backend/DELEGATION_LOG.md` (this file)

## Files changed
- None outside the two files above. No frontend files were read or written.

## Checks run
| Command | Exit code | Output |
|---|---|---|
| `node --check fixtures/phase4/backend/data.js` | 0 | (no output) |

## Manual verification (traced by hand, NOT executed)
Runtime execution was not possible: the only permitted shell command is `node --check`,
which parses without running. Expected values computed from the static rows:

- `byStatus(rows, "all")` -> 14 rows
- `byStatus(rows, "Churned")` -> 2 rows (`acct-005`, `acct-010`), `summarize` -> `{ count: 2, mrrTotal: 2240 }`
- `byQuery(rows, "  north  ")` -> 5 rows (`acct-001`, `acct-003`, `acct-006`, `acct-010`, `acct-014`), `summarize` -> `{ count: 5, mrrTotal: 16130 }`
- `byQuery(rows, "")` -> 14 rows
- `byQuery(byStatus(rows, "Active"), "north")` -> 3 rows (`acct-001`, `acct-006`, `acct-014`)
- `summarize(rows)` -> `{ count: 14, mrrTotal: 58570 }`

NOT_TESTED: runtime smoke test of the filter functions and browser behavior. The director
runs integration/smoke execution and qa-lead verifies filtering in the browser.

## Contract ambiguities and decisions
- The contract does not type KPI `value`/`delta`. Decision: display-ready strings
  (e.g. `"$58,570"`, `"+4.8%"`) so the no-build frontend can render them without a
  formatter; table `mrr` stays a number because `summarize` must total it.
- The contract only specifies `byStatus` `"all"`. Decision: an empty/absent status also
  returns every row; matching is trimmed and case-insensitive (same normalization as
  `byQuery`).
- Dataset size: 5 KPIs and 14 rows, exceeding the contract minimums (3 KPIs / 10 rows) and
  the task minimums (4 KPIs / 12 rows), covering all four statuses and four regions.

## Blockers
None.
