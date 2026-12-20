# V20 controlled dashboard — independent browser QA (T4)

- Agent: qa-lead (subagent)
- Date: 2026-12-20
- Target: `http://127.0.0.1:8123/frontend/index.html` (staged byte-for-byte copies served over HTTP; Playwright blocks `file://`)
- Data module: `http://127.0.0.1:8123/backend/data.js`
- Sources of truth: `docs/contracts/v20-dashboard.md` (acceptance tests 1–9), `design/v20-dashboard/DESIGN_SPEC.md` §8 (checklist items 10–11)
- Tool: Playwright MCP session with `navigate`, `snapshot`, `find`, `click`, `type`, `resize`, `screenshot`, `wait_for`
- Viewports: desktop 1280×800, mobile 375×812
- Page title observed: `Pulse Analytics`

## Verdict table

| # | Check | Verdict | Exact observation |
|---|---|---|---|
| 1 | Page renders | **PASS** | 14 table body rows (contract requires 10+), 5 KPI cards (requires 3+), live count `14 accounts`. Header has `h1 "Pulse Analytics"`, labeled search and status controls. |
| 2 | Search "north" | **PASS** | 5 rows remain: Northwind Analytics, Blue Harbor Logistics, Evergreen Health, Ironwood Legal, Maple & Main Retail — each Region `North America`; live region reads `5 accounts`, equal to the 5 rendered rows (`summarize` semantics: case-insensitive match on customer OR region). |
| 3 | Status "Churned" | **NOT_TESTED** | No tool in this session can operate a native `<select>` (no select-option, no key-press). `type` → fill() rejected; `click` on the option → timeout (verbatim errors in “Blocked checks”). |
| 4 | Search "north" + status "Churned" | **NOT_TESTED** | Status half blocked exactly as #3, so the intersection could not be assembled. Search alone works (#2). Data-side the intersection would be 1 row (Ironwood Legal) but that is **not claimed as tested**. |
| 5 | No-match query | **PASS** | Search `zzzz` → single empty-state row with exact title `No matching accounts`, body `Try a different search term or status filter.`, and live count `0 accounts`. |
| 6 | Clear both | **PASS (search half only)** | Clearing the search restored all 14 rows and `14 accounts`. The status filter was never changed (blocked in #3), so the “clear status” half was not exercised. |
| 7 | Tab order + visible focus ring | **NOT_TESTED** | No key-press tool available. Static evidence only: DOM order is search → status → `.table-wrap[tabindex="0"]`, and `styles.css` (lines 191–195) defines `:focus-visible` outline for all three. Ring was never observed. |
| 8 | 375×812: no page-level horizontal overflow | **NOT_TESTED (measurement)** | No evaluate tool, so `document.documentElement.scrollWidth <= window.innerWidth` cannot be read. Screenshot evidence taken; snapshot boxes at 375 px: root 375 wide, all top-level regions ≤ 375, `.table-wrap` 343 wide containing a 560-wide table (inner scroll as designed). |
| 9 | Console errors | **FAIL (strict)** | 1 console error observed: `Failed to load resource: the server responded with a status of 404 (File not found) @ http://127.0.0.1:8123/favicon.ico:1`. No JavaScript exception. `index.html` references no favicon, so this is an artifact of the HTTP staging server (a `file://` page would not request it) — reported strictly because the contract says “no console errors”. |
| 10 | Desktop 1280×800 screenshot | **PASS** | `tests/v20-dashboard/desktop-1280x800.png` captured at viewport 1280×800 with all 14 rows. |

No item was marked PASS without being executed. Items 3, 4, 7 and the overflow measurement of 8 are blocked by missing tools, not by the product.

## Blocked checks (verbatim tool errors)

Attempt 1 — set the select via the type tool (it uses `fill`):

```
Error: browserBackend.callTool: Error: Element is not an <input>, <textarea> or [contenteditable] element
Call log:
  - waiting for locator('aria-ref=f5e11')
  - locator resolved to <select id="status-filter" name="status-filter">…</select>
  - fill("Churned")
  - attempting fill action
  - waiting for element to be visible, enabled and editable
```

Attempt 2 — click the option directly:

```
TimeoutError: browserBackend.callTool: Timeout 5000ms exceeded.
Call log:
  - waiting for locator('#status-filter option[value="Churned"]')
  - locator resolved to <option value="Churned">Churned</option>
  - attempting click action
  - 2 × waiting for element to be visible, enabled and stable
    - element is not visible
  - retrying click action
  ...
```

No `selectOption`, `press key`, `evaluate` or `console` tool exists in this session.

## Evidence details

### 1. Initial render (snapshot r4)

- Table body rows: 14 (`Northwind Analytics` … `Maple & Main Retail`).
- KPI cards (`article` in region “Key metrics”): 5 — Monthly recurring revenue `$58,570`, Active accounts `6`, Trials in progress `3`, Churn rate `2.4%`, Avg MRR per account `$4,184`.
- Live region: `14 accounts`.

### 2. Search "north"

Rows after typing `north`: Northwind Analytics (NA), Blue Harbor Logistics (NA), Evergreen Health (NA), Ironwood Legal (NA), Maple & Main Retail (NA). Live region `5 accounts`. Independent data-side expectation: 5 rows match customer/region containing “north”.

### 5. No-match

Search `zzzz`: no data rows; one row containing `No matching accounts` + `Try a different search term or status filter.`; live region `0 accounts`.

### 6. Clear

Search cleared to empty: 14 rows again, live region `14 accounts`.

### 8. 375×812 layout boxes (snapshot)

```
generic (root)        [box=0,0,375,1688]
banner                [box=16,16,343,204]
searchbox             [box=16,72,343,44]
combobox              [box=16,148,343,44]
main                  [box=16,244,343,1428]
region "Accounts"     [box=16,846,343,826]
region (table-wrap)   [box=16,882,343,790]
table "Accounts"      [box=17,883,560,788]
```

The table is wider than its wrapper (inner horizontal scroll, as the spec allows); no top-level box exceeds 375. This is consistent with, but does not prove, `scrollWidth <= innerWidth`.

### 9. Console

`.playwright-mcp/console-2026-12-20T08-13-42-085Z.log`:

```
[      85ms] [ERROR] Failed to load resource: the server responded with a status of 404 (File not found) @ http://127.0.0.1:8123/favicon.ico:1
```

## Screenshots

| File | Viewport | Note |
|---|---|---|
| `tests/v20-dashboard/mobile-375x812.png` | 375×812 | Viewport capture (top of page: header + KPI stack) |
| `tests/v20-dashboard/mobile-375x812-full.png` | 375×812 | Full-page capture (includes the table panel) |
| `tests/v20-dashboard/desktop-1280x800.png` | 1280×800 | Desktop record, all 14 rows |

## Limitations

- The target is served over HTTP, not `file://` (Playwright blocks `file://`); the favicon 404 in #9 follows from that.
- No select-option, key-press, evaluate or console-enumeration tool was available, so #3, #4, #7 and the `scrollWidth` measurement of #8 could not be executed and are marked NOT_TESTED.
- Focus-ring visibility, contrast ratios and select-driven filtering remain unverified in this session.

## Addendum A1 — re-check after favicon fix

- Date: 2026-12-20 (actions 08:18–08:20, per `.playwright-mcp` file timestamps)
- Change under test: `fixtures/phase4/frontend/index.html` line 7 `<link rel="icon" href="data:,">` (serving copy restaged; file read-only confirmed, not edited by QA)
- Target: `http://127.0.0.1:8123/frontend/index.html`, viewport 1280×800 (resize applied before navigation)
- Page title observed: `Pulse Analytics`

| # | Check | Verdict | Exact observation |
|---|---|---|---|
| A1 | Navigate again at 1280×800 | **PASS** | `page.goto` succeeded; title `Pulse Analytics`; snapshot r8 saved as `.playwright-mcp/page-2026-12-20T08-18-53-867Z.yml`. |
| A2 | Console: favicon 404 gone / any error left | **NOT_TESTED** | No console log path for this session was visible. The newest `console-*.log` is still `console-2026-12-20T08-13-42-085Z.log` from the earlier session (single line: the old `favicon.ico` 404); the 08:18–08:20 actions created no new log file, and the tool responses surfaced no console messages. Whether the 404 is gone cannot be claimed without a fresh log. |
| A3 | Visible focus ring on search input — **click-focus, NOT the Tab-order test** | **PASS (click-focus only)** | Clicked the searchbox (snapshot marks it `[active]`). In `tests/v20-dashboard/qa-addendum-focus-search-click-1280x800.png` a 3px blue ring with 2px offset is clearly visible around the input. |
| A4 | Visible focus ring on status select — **click-focus, NOT the Tab-order test** | **PASS (click-focus only)** | Clicked the combobox (snapshot marks it `[active]`). In `tests/v20-dashboard/qa-addendum-focus-status-click-1280x800.png` the same blue ring is visible around the select (native option list open: All statuses / Active / Trial / Past due / Churned). |
| A5 | Still 14 rows and 5 KPI cards | **PASS** | Snapshot r8 after the change: 14 table body rows (`Northwind Analytics` … `Maple & Main Retail`) and 5 `article` KPI cards (MRR `$58,570`; Active accounts `6`; Trials `3`; Churn `2.4%`; Avg MRR `$4,184`); live region `14 accounts`. |

Notes:

- A3/A4 are mouse click-focus observations only; the Tab-order + `:focus-visible` test (#7 above) remains **NOT_TESTED**.
- No dashboard file was edited in this addendum.
