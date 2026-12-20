# Delegation log — T4 (V20 controlled dashboard browser QA)

- Agent: qa-lead
- Task: T4 — independent browser QA of the staged dashboard
- Contract: `docs/contracts/v20-dashboard.md` (acceptance tests 1–9)
- Design checklist: `design/v20-dashboard/DESIGN_SPEC.md` §8 (items 10–11)
- Write scope: `tests/` only
- Date: `2026-12-20`

## Target

- App: `http://127.0.0.1:8123/frontend/index.html`
- Data module: `http://127.0.0.1:8123/backend/data.js`
- Served over HTTP because Playwright blocks `file://`; the copies are staged byte-for-byte.

## Files changed

| File | Action | Notes |
|---|---|---|
| `tests/v20-dashboard/QA_REPORT.md` | created | Verdict table + evidence |
| `tests/v20-dashboard/DELEGATION_LOG.md` | created | This log |
| `tests/v20-dashboard/mobile-375x812.png` | created | 375×812 viewport screenshot |
| `tests/v20-dashboard/mobile-375x812-full.png` | created | 375×812 full-page screenshot |
| `tests/v20-dashboard/desktop-1280x800.png` | created | Desktop record |

No dashboard, design or backend file was edited.

## Checks run

| Check | Tool action | Result |
|---|---|---|
| Render | navigate + snapshot | PASS — 14 rows, 5 KPI cards, `14 accounts` |
| Search "north" | type into searchbox | PASS — 5 rows, `5 accounts` |
| Status "Churned" | type → fill error; click option → timeout | NOT_TESTED (blocked, verbatim errors in report) |
| Search + status | n/a | NOT_TESTED (status half blocked) |
| No-match | type `zzzz` | PASS — `No matching accounts`, `0 accounts` |
| Clear | type `` (empty) | PASS for search half — 14 rows restored |
| Tab order / ring | no key-press tool | NOT_TESTED |
| 375×812 overflow | resize + screenshot + boxes | NOT_TESTED for `scrollWidth` measurement; screenshot evidence recorded |
| Console | navigate output / console log | FAIL (strict) — 1 error, favicon.ico 404, no JS exception |
| Desktop screenshot | resize 1280×800 + screenshot | PASS (artifact exists) |

## Notes

- Counts were cross-checked against `fixtures/phase4/backend/data.js` semantics (read-only context): 14 rows total, 5 matching “north”, 2 Churned, 1 “north” ∩ Churned.
- The favicon 404 comes from the HTTP staging server, not from `app.js`; it is reported rather than hidden because the contract says “no console errors”.
- Missing tools (select-option, key press, evaluate, console) are the only blockers; none is a product failure.

## Addendum A1 (favicon-fix re-check)

| File | Action | Notes |
|---|---|---|
| `tests/v20-dashboard/QA_REPORT.md` | appended | Addendum A1 |
| `tests/v20-dashboard/qa-addendum-focus-search-click-1280x800.png` | created | Search input click-focus ring |
| `tests/v20-dashboard/qa-addendum-focus-status-click-1280x800.png` | created | Status select click-focus ring |

Checks: navigate at 1280×800 PASS; console NOT_TESTED (no fresh log path visible for this session); click-focus ring observable on both controls (not the Tab test); 14 rows / 5 KPI cards PASS. No dashboard file edited.
