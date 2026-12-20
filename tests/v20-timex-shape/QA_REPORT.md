# V20 Timex-shaped single-src fixture — browser QA

- Agent: qa-lead (subagent)
- Date: 2026-12-20
- Target: `http://127.0.0.1:8124/index.html` (serves `dist/v20-timex-shape/`)
- Contract: `docs/contracts/v20-src-ownership.md` (acceptance items 1–2)
- Tool: Playwright MCP session with `navigate`, `snapshot`, `resize`, `screenshot`, `find`
- Viewports: desktop 1280×800, mobile 375×812
- Page title observed: `Timex-shaped single-src fixture` (`h1` "Timex Pulse (single-src fixture)")

## Verdict table

| # | Check | Verdict | Exact observation |
|---|---|---|---|
| 1 | Page renders: 12 table rows, 3 KPI cards | **PASS** | Snapshot r12: 12 body rows (`Northwind Traders` … `Alpine Ski House`) and exactly 3 cards in region "Key metrics" (Total MRR, Active accounts, Past due). |
| 2 | KPI values: Total MRR `$9,640`, active accounts `6` | **PASS** | Rendered text: `Total MRR` → `$9,640`; `Active accounts` → `6`; third card `Past due` → `2`. Cross-check: the 12 rendered MRR cells sum to 9,640 (1450+290+720+1980+190+640+1210+560+240+480+1730+150), and 6 rows carry status `Active`, matching the KPI. |
| 3 | Desktop 1280×800 screenshot | **PASS** | `tests/v20-timex-shape/desktop-1280x800.png` captured after `resize(1280×800)`. |
| 4 | 375×812: no page-level horizontal overflow | **NOT_TESTED** (measurement) | No evaluate tool, so `document.documentElement.scrollWidth <= innerWidth` cannot be read. Box evidence at 375×812: root `[box=0,0,375,1010]`; widest content is the table `[box=12,386,351,612]` (right edge 363 ≤ 375); every KPI card, row and cell right edge ≤ 363; no element box exceeds the 375 viewport width. Height 1010 > 812 means vertical scrolling only, as expected. Screenshot: `tests/v20-timex-shape/mobile-375x812.png`. This is consistent with, but does not prove, no overflow. |
| 5 | Console errors | **NOT_TESTED** (no console tool) | Live console cannot be enumerated in this session. Harness-captured log `.playwright-mcp/console-2026-12-20T08-50-14-327Z.log` contains exactly 1 entry: `[ERROR] Failed to load resource: the server responded with a status of 404 (File not found) @ http://127.0.0.1:8124/favicon.ico:1`. No JavaScript exception. `index.html` references no favicon, so the 404 is an artifact of HTTP serving. |
| 6 | Status column: each of the 12 rows has visible status text | **PASS** | 12 status cells, all with non-empty text and non-zero boxes: `Active` ×6, `Trial` ×2, `Past due` ×2, `Churned` ×2. Consistent with KPI `Active accounts = 6` and `Past due = 2`. |

No item was marked PASS without being executed. Items 4 and 5 are blocked by missing tools, not by the product.

## Contract acceptance items (supplementary)

| # | Contract item | Verdict | Exact observation |
|---|---|---|---|
| C1 | Item 1: `src/data/accounts.js`, `src/components/kpi-card.js`, `src/pages/overview.js`, `src/styles.css` exist; `node --check` each JS file exits 0 | **PASS (file + syntax half)** | All four files present under `dist/v20-timex-shape/src/`. Exact commands run from the repo root: `node --check dist/v20-timex-shape/src/data/accounts.js` → no output, exit 0; `node --check dist/v20-timex-shape/src/components/kpi-card.js` → no output, exit 0; `node --check dist/v20-timex-shape/src/pages/overview.js` → no output, exit 0. Which agent authored them is ownership evidence I cannot verify from the QA side. |
| C2 | Item 2: the page renders KPI cards and account rows from those files | **PASS** | `index.html` links `src/styles.css` and loads the 3 scripts; `#kpi-row` and `#accounts-body` are empty in the HTML; `overview.js` renders the cards via `window.renderKpiCard` and the rows from `window.TIMEX_ACCOUNTS` (read-only inspection). The rendered output in checks 1–2 matches that path. |

## Evidence details

### 1–2. Initial render (snapshot r12)

- 3 KPI cards: `Total MRR $9,640`, `Active accounts 6`, `Past due 2`.
- 12 account rows: Northwind Traders / Business / $1,450 / Active; Contoso Ltd / Starter / $290 / Active; Fabrikam Inc / Pro / $720 / Trial; Adventure Works / Business / $1,980 / Active; Tailspin Toys / Starter / $190 / Churned; Wingtip Solutions / Pro / $640 / Past due; Proseware / Business / $1,210 / Active; Litware / Pro / $560 / Trial; Fourth Coffee / Starter / $240 / Active; Margie Travel / Pro / $480 / Past due; Lucerne Publishing / Business / $1,730 / Active; Alpine Ski House / Starter / $150 / Churned.

### 4. 375×812 layout boxes (snapshot)

```
generic (root)        [box=0,0,375,1010]
banner                [box=0,0,375,52]
main                  [box=0,52,375,958]
region "Key metrics"  [box=12,64,351,263]
region "Accounts"     [box=12,351,351,647]
table                 [box=12,386,351,612]
status cell (last)    [box=275,386,88,37]
```

All right edges ≤ 375; the table itself is 351 wide (no inner horizontal scroll either).

## Screenshots

| File | Viewport | Note |
|---|---|---|
| `tests/v20-timex-shape/desktop-1280x800.png` | 1280×800 | Desktop record, full table |
| `tests/v20-timex-shape/mobile-375x812.png` | 375×812 | Mobile record (viewport capture; page scrolls vertically) |

## Limitations

- No evaluate tool: `scrollWidth`/`innerWidth` could not be read, so check 4 remains a box-evidence NOT_TESTED.
- No console-enumeration tool: check 5 relies on the harness-captured log; the only entry is a benign `favicon.ico` 404, no JS exception.
- QA cannot verify authorship/ownership of the fixture files from disk; only presence, syntax (`node --check`) and rendering were verified.
- The fixture was not edited; only `tests/v20-timex-shape/` was written.
