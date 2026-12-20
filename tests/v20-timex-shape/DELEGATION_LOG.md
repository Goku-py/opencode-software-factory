# Delegation log — V20 Timex-shaped single-src fixture browser QA

- Agent: qa-lead
- Task: browser QA of `dist/v20-timex-shape/` served at `http://127.0.0.1:8124/index.html`
- Contract: `docs/contracts/v20-src-ownership.md` (acceptance items 1–2)
- Write scope: `tests/` only
- Date: 2026-12-20

## Files changed

| File | Action | Notes |
|---|---|---|
| `tests/v20-timex-shape/QA_REPORT.md` | created | Verdict table + evidence |
| `tests/v20-timex-shape/DELEGATION_LOG.md` | created | This log |
| `tests/v20-timex-shape/desktop-1280x800.png` | created | 1280×800 viewport screenshot |
| `tests/v20-timex-shape/mobile-375x812.png` | created | 375×812 viewport screenshot |

No fixture file was edited.

## Checks run

| Check | Tool action | Result |
|---|---|---|
| Render | navigate + snapshot | PASS — 12 rows, 3 KPI cards |
| KPI values | snapshot text | PASS — `$9,640`, `6` (Past due `2`) |
| Desktop screenshot | resize 1280×800 + screenshot | PASS (artifact exists) |
| 375×812 overflow | resize + screenshot + boxes | NOT_TESTED for `scrollWidth`; box evidence: all right edges ≤ 375 |
| Console | harness-captured log only | NOT_TESTED (no console tool) — 1 entry: favicon.ico 404, no JS exception |
| Status column | snapshot text + boxes | PASS — 12/12 status cells non-empty and visible |
| Contract item 1 | `node --check` per JS file | PASS (syntax half) — all 3 files exit 0; styles.css present |
| Contract item 2 | read-only inspection of index.html/overview.js + rendered output | PASS — rendered from the src files |

## Notes

- Missing tools (evaluate, console enumeration) are the only blockers; none is a product failure.
- Ownership (which agent authored the fixture files) cannot be verified from the QA side; only presence, syntax and rendering were checked.
- Fixture served over HTTP, not `file://` (Playwright blocks `file://`); the favicon 404 follows from that.
