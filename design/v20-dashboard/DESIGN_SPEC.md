# V20 Dashboard — Visual / UX Specification

Owner: creative-director (T1). Contract: `docs/contracts/v20-dashboard.md`.
Consumer: frontend-specialist (T3). Verifier: qa-lead (T4), principal-reviewer (T5).

Purpose: a small SaaS analytics dashboard (header filters → KPI cards → accounts table)
that renders over `file://` with no build step, no network and no dependencies.

Reference direction (not copied): dense-but-calm analytics tooling (Linear-style information
density) with plain, labeled form controls and a visible focus system (GOV.UK-style
accessibility discipline). No gradients, glassmorphism, animated backgrounds or icon-only
controls.

---

## 1. Scope decisions (read before building)

| Item | Decision |
|---|---|
| Loading state | **NOT REQUIRED.** Data is synchronous. Do **not** render skeletons, spinners or a fake delay. A loading state is a review failure, not a nice-to-have. |
| Empty state | Required when the filtered row set is empty. Exact title: `No matching accounts`. |
| Error state | Required when `window.DASHBOARD_DATA` is missing. |
| Dark mode | Out of scope. |
| Icons | Text and status dots only. No icon-only buttons. |
| Interactive rows | None. Table rows are not clickable and are not focusable. |

---

## 2. Layout regions

```
┌──────────────────────────────────────────────────────────────────────┐
│ [Pulse Analytics]      [Search accounts…] [Status ▾]   12 accounts   │  header
├──────────────────────────────────────────────────────────────────────┤
│ [ KPI card ]  [ KPI card ]  [ KPI card ]                              │  KPI row
│                                                                      │
│ Accounts                                                             │  section heading
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │ Customer       Plan       MRR      Status     Region             │ │  table panel
│ │ … rows …                                                         │ │
│ └──────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

Regions and landmarks:

1. **Header** (`<header>`): product name `h1` ("Pulse Analytics"), search field, status
   filter, live result count. Controls sit in one filter group on desktop; they stack on
   mobile.
2. **KPI row** (`<section aria-label="Key metrics">`, no visible heading): one card per
   `DASHBOARD_DATA.kpis` entry (≥3).
3. **Accounts section** (`<section aria-labelledby="accounts-heading">`): visible `h2`
   "Accounts", table inside a scroll wrapper.
4. **Empty state**: rendered inside the table body (one row spanning all columns) so the
   column headers and page layout do not jump.
5. **Error state**: a panel in place of KPI row + table; header controls become disabled
   but stay visible.

DOM order is the visual order: header → KPI row → accounts section → (empty/error inside).

---

## 3. Tokens (concrete values)

### 3.1 Color

```css
:root {
  /* surfaces and ink */
  --color-bg: #F6F7F9;
  --color-surface: #FFFFFF;
  --color-ink: #1B1F24;
  --color-ink-muted: #5A6472;
  --color-ink-disabled: #8A93A0;

  /* borders */
  --color-border: #E3E6EB;            /* decorative dividers, card edges */
  --color-control-border: #7A828E;    /* functional control boundary, ≥3:1 on white */
  --color-control-border-hover: #4A5260;

  /* accent / focus */
  --color-accent: #1D4ED8;
  --color-accent-hover: #1E40AF;
  --color-accent-soft: #E8EEFF;

  /* status (text on tint) */
  --color-status-active-ink: #0B5D2A;
  --color-status-active-bg: #E8F5EC;
  --color-status-trial-ink: #1D4ED8;
  --color-status-trial-bg: #E8EEFF;
  --color-status-churned-ink: #B42318;
  --color-status-churned-bg: #FDECEA;
  --color-status-paused-ink: #92400E;
  --color-status-paused-bg: #FEF3C7;
  --color-status-neutral-ink: #3F4752;
  --color-status-neutral-bg: #EEF0F3;

  /* semantic */
  --color-positive: #0B5D2A;
  --color-negative: #B42318;
  --color-danger-ink: #7A271A;
  --color-danger-bg: #FDECEA;
  --color-danger-border: #F3B5AE;

  /* table */
  --color-row-hover: #F6F7F9;
}
```

Contrast intent (QA measures and records actual ratios — see §8):
text pairs target **≥4.5:1**; large text (28px KPI value) **≥3:1**; control boundaries and
focus ring **≥3:1** against adjacent colors. `--color-ink-disabled` is used only for
disabled controls, which WCAG exempts from contrast minimums.

### 3.2 Typography

```css
:root {
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --text-2xs: 12px;  --leading-2xs: 16px;   /* table head, badges, count, KPI label */
  --text-sm: 14px;   --leading-sm: 20px;    /* body, table cells, controls */
  --text-md: 16px;   --leading-md: 24px;    /* h2, empty/error titles, h1 */
  --text-lg: 20px;   --leading-lg: 28px;    /* reserved */
  --text-2xl: 28px;  --leading-2xl: 32px;   /* KPI value */
  --weight-regular: 400;
  --weight-semibold: 600;
  --tracking-caps: 0.04em;
}
```

Rules: body 14/20; KPI value 28/32 semibold with `font-variant-numeric: tabular-nums`;
KPI label and column headers 12/16 uppercase with `letter-spacing: var(--tracking-caps)`;
MRR column right-aligned with tabular numerals; no text below 12px.

### 3.3 Spacing, radius, shadow, motion

```css
:root {
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-5: 20px; --space-6: 24px; --space-8: 32px; --space-10: 40px;

  --radius-sm: 6px;    /* controls */
  --radius-md: 10px;   /* cards, panels */
  --radius-pill: 999px;

  --shadow-card: 0 1px 2px rgba(16, 24, 40, 0.04);
  --ring-width: 3px;
  --ring-offset: 2px;
  --ring: var(--ring-width) solid var(--color-accent);

  --motion-fast: 120ms;
  --ease-out: cubic-bezier(0.2, 0, 0, 1);

  --layout-max: 1120px;
  --layout-pad: var(--space-6);
}
```

Page shell: `max-width: var(--layout-max); margin-inline: auto; padding: var(--space-6)`.
Sections separated by `--space-6`; KPI grid gap `--space-4`; card padding `--space-4`.

Motion: only `background-color`, `border-color` and `box-shadow` transitions at
`var(--motion-fast) var(--ease-out)`. No entrance animations. Under
`@media (prefers-reduced-motion: reduce)` all transitions are `none`.

---

## 4. Components and states

State matrix legend: D = default, H = hover, F = focus-visible, X = disabled,
E = empty, R = error. "n/a" means the state does not apply; do not invent it.

### 4.1 Search input (`input[type="search"]`, id `account-search`)

| State | Spec |
|---|---|
| D | height 44px; `padding: 0 var(--space-3)`; bg surface; 1px `--color-control-border`; radius `--radius-sm`; 14/20 ink; placeholder `--color-ink-muted` ("Customer or region") |
| H | border `--color-control-border-hover` |
| F | `outline: var(--ring); outline-offset: var(--ring-offset)` (keep border color) |
| X | in error state only: `disabled`; bg `--color-bg`; text `--color-ink-disabled`; border `--color-border`; `cursor: not-allowed` |
| E | n/a (input itself is never empty-styled; the empty result set is §4.6) |
| R | n/a (invalid input is not an error; no validation) |

Always has a visible `<label for="account-search">Search accounts</label>` (12/16,
semibold, `--color-ink-muted`, margin-bottom `--space-1`). The placeholder is not a label.

### 4.2 Status filter (`select`, id `status-filter`)

| State | Spec |
|---|---|
| D | height 44px; native select (no custom dropdown); padding 0 12px; same border/radius/bg as search; 14/20 ink |
| H | border `--color-control-border-hover` |
| F | same focus ring as §4.1 |
| X | same disabled treatment as §4.1 |
| E/R | n/a |

Visible label `Status` (`for="status-filter"`). Options: `All statuses` (value `all`,
matching the contract sentinel) plus each status present in the rows (Active, Trial,
Churned, Paused in reference data). Filtering is synchronous on `change`.

### 4.3 Result count (live region)

`<p id="result-count" role="status" aria-live="polite" aria-atomic="true">`:
`12 accounts` / `1 account` / `0 accounts` (exact pluralization). 12/16,
`--color-ink-muted`, tabular numerals. Desktop: end of the filter row. Mobile: own row
under the controls. It announces on every search/filter change, including `0 accounts`.

### 4.4 KPI card (non-interactive)

- Container: surface, 1px `--color-border`, radius `--radius-md`, padding `--space-4`,
  `box-shadow: var(--shadow-card)`.
- Label: 12/16 uppercase, tracking caps, `--color-ink-muted`.
- Value: 28/32 semibold ink, tabular numerals, `margin-top: var(--space-1)`.
- Delta: 12/16 semibold; positive `--color-positive` with a leading `+`; negative
  `--color-negative` with a leading `−`/`-`; zero `--color-ink-muted` ("0.0%"). The sign is
  the meaning carrier, color is reinforcement (never color alone).
- Hover/focus: none (not interactive). No pointer cursor.

### 4.5 Table

- Wrapper `.table-wrap`: `overflow-x: auto;` `role="region"`,
  `aria-labelledby="accounts-heading"`, `tabindex="0"` (keyboard-scrollable), radius
  `--radius-md`, border 1px `--color-border`, background surface. Focus-visible on the
  wrapper uses the standard ring.
- `table { width: 100%; min-width: 560px; border-collapse: collapse; }`
- Header row: 12/16 uppercase, tracking caps, `--color-ink-muted`, text left except MRR
  right; padding `var(--space-3) var(--space-4)`; bottom border 1px `--color-border`.
- Body row: 14/20 ink; padding `var(--space-3) var(--space-4)`; bottom border 1px
  `--color-border` (none on last); min-height 44px.
- Column order: Customer, Plan, MRR, Status, Region. MRR right-aligned, tabular numerals,
  formatted from `DASHBOARD_DATA.currency` (USD → `$1,200`). Region plain text.
- Status badge: pill, `padding: 2px 8px`, 12/16 semibold, tinted bg + ink per §3.1, plus a
  6px dot in the ink color. The text label is always present; the dot is `aria-hidden`.
  Unknown status → neutral pair.
- Row hover (H): background `--color-row-hover`. Rows are not focusable (F n/a).

### 4.6 Empty state (filter matches nothing)

Rendered as one table row: `<td colspan="5">` containing:

- Title `No matching accounts` (16/24 semibold ink).
- Body `Try a different search term or status filter.` (14/20, `--color-ink-muted`).
- Padding `--space-8 var(--space-4)`; centered text; no illustration.
- The count region simultaneously reads `0 accounts`; announce it via the live region
  (do not add a second `aria-live`).

### 4.7 Error state (`DASHBOARD_DATA` missing)

Panel with `role="alert"`, background `--color-danger-bg`, border 1px
`--color-danger-border`, radius `--radius-md`, padding `--space-4`:

- Title `Dashboard data unavailable` (16/24 semibold, `--color-danger-ink`).
- Body `The dashboard data could not be loaded. Check that data.js is present, then reload the page.` (14/20, `--color-danger-ink`).
- Search and filter are `disabled`; KPI row and table are not rendered.
- No spinner, no retry animation. A plain reload is the recovery path.
- If `DASHBOARD_DATA` is missing but filters exist, still render the error panel only.

### 4.8 Header brand

`h1` "Pulse Analytics", 16/24 semibold ink. Product name may be changed by frontend; the
reference name is used for screenshots.

---

## 5. Responsive rules

Base styles target 375px (mobile first); one enhancement breakpoint at 720px.

| Rule | < 720px (375 is the acceptance width) | ≥ 720px |
|---|---|---|
| Page padding | `--space-4` (16px) | `--space-6` (24px) |
| Header | stacked: brand, then search (full width, 44px), then select (full width, 44px), then count | single flex row: brand left; search 280px; select 180px; count at end; gap `--space-3` |
| KPI grid | 1 column, gap `--space-3` | `repeat(3, minmax(0, 1fr))`, gap `--space-4` |
| Table | wrapper scrolls horizontally; table keeps `min-width: 560px` | table fits; no wrapper scroll |
| Count | own row, left aligned | inline chip at end of filter row |

Hard requirements at exactly 375px:

- No page-level horizontal overflow:
  `document.documentElement.scrollWidth <= window.innerWidth`. The only horizontal
  scroll is inside `.table-wrap`.
- Every flex/grid child that can contain long text has `min-width: 0`; long customer
  names wrap (`overflow-wrap: anywhere`) inside the table cell rather than widening the page.
- Interactive controls are full width and at least 44px tall (touch target).
- Text is not smaller than 12px; body stays 14px.
- Content remains usable at 200% zoom (no fixed heights on text containers).

---

## 6. Accessibility criteria

1. **Labels**: every control has a programmatic visible label (`<label for>`): search
   `Search accounts`, filter `Status`. Placeholder is supplementary only.
2. **Live count**: `role="status"` + `aria-live="polite"` + `aria-atomic="true"` on
   `#result-count`; updated text includes the number and the pluralized word.
3. **Focus ring**: `outline: 3px solid #1D4ED8; outline-offset: 2px` on
   `:focus-visible` for search, select and the table wrapper. Never `outline: none`
   without a replacement. Ring contrast against `#FFFFFF` and `#F6F7F9` must be ≥3:1.
4. **Keyboard**: Tab order is search → status filter → table wrapper (at 375px). Filtering
   works from the keyboard (`input`/`change` events); no keyboard trap; no custom key
   handling required.
5. **Table semantics**: `<table>` with a caption or `aria-labelledby` to the "Accounts"
   heading; `<th scope="col">` for all five headers; no layout tables.
6. **Error announcement**: error panel has `role="alert"`; disabled controls are marked
   with the native `disabled` attribute (not `aria-disabled` alone).
7. **Not color alone**: status text labels, delta signs and count text carry meaning.
8. **Contrast targets**: text ≥4.5:1, large text (KPI value) ≥3:1, UI boundary/focus
   ≥3:1; disabled text exempt.
9. **Motion**: transitions only; disabled under `prefers-reduced-motion: reduce`.
10. **Language**: `<html lang="en">`; page `<title>Pulse Analytics</title>`.
11. **Zoom/reflow**: usable at 200% zoom and 375px width without loss of content.

---

## 7. Handoff notes for frontend-specialist

- Suggested structure: `<header class="app-header">` → `<main>` with
  `<section class="kpi-row">` and `<section class="accounts">` → `.table-wrap` → table.
- Use the exact copy strings in §4; the empty title and error title are contract-visible.
- Filtering runs on `input` (search, case-insensitive, trimmed via `DASHBOARD_FILTERS.byQuery`)
  and `change` (status, `byStatus(rows, status)`, sentinel `all`). Combine by applying both.
- Row count in the live region must equal `DASHBOARD_FILTERS.summarize(filteredRows).count`.
- Consume only the globals from `data.js`; do not re-implement the filter logic.
- No external fonts, icons or CSS frameworks. One stylesheet, one script, no modules.
- No console errors: `app.js` must not throw when data is present or missing; no network
  requests are made from a `file://` page.
- Do not add features the contract does not ask for (sorting, pagination, export, dark mode).

---

## 8. Acceptance checklist (executable by qa-lead)

Each item: command/action → expected result. Mark PASS/FAIL with evidence.

| # | Check | Method | Expected |
|---|---|---|---|
| 1 | Artifacts exist | `ls design/v20-dashboard` | exactly `DESIGN_SPEC.md`, `DELEGATION_LOG.md` |
| 2 | Required sections | `grep -E "^## " design/v20-dashboard/DESIGN_SPEC.md` | contains Layout, Tokens, Components, Responsive, Accessibility, Acceptance |
| 3 | Tokens are concrete | `grep -E "^\s+--[a-z0-9-]+:" design/v20-dashboard/DESIGN_SPEC.md` | every matched token has a literal value (hex, px, ms, weight, font stack) or a `var()` alias; no adjective-only values like "primary color" |
| 4 | State coverage | count state rows in §4 for search, select, row, KPI, empty, error | search/select have D,H,F,X; row has D,H; empty and error have full specs; loading is explicitly NOT REQUIRED |
| 5 | Empty state | `grep "No matching accounts" ...` | exact string present, with count `0 accounts` behavior |
| 6 | Error state | `grep 'role="alert"' ...` | present, with disabled controls and no fake loading |
| 7 | 375px rules | `grep -n "375" ...` | explicit no-page-overflow rule + table wrapper `overflow-x: auto` |
| 8 | A11y criteria | `grep -E "aria-live|focus-visible|4.5|3:1|scope=\"col\"" ...` | all present |
| 9 | Contrast measured | measure each text/bg pair from §3.1 with a contrast checker | text ≥4.5:1, large ≥3:1, boundary/ring ≥3:1; record ratios in QA report (NOT_TESTED until run) |
| 10 | Built page at 375px | Playwright 375×812: `document.documentElement.scrollWidth <= window.innerWidth` | true; `.table-wrap` scrolls instead |
| 11 | Focus order + ring | Tab from page top at 375px | search → select → table wrapper, each with visible 3px ring (screenshot) |
| 12 | No product code in design | `git status --porcelain design/` (untracked dirs may collapse to `?? design/`) | only `DESIGN_SPEC.md` and `DELEGATION_LOG.md` under `design/v20-dashboard/`; no `.html`/`.js`/`.css` |

Mapping to contract acceptance tests: #10 → test 8; #11 → test 7; #5/#6 → tests 5 and 9
(empty/error). Remaining contract tests (1–4, 6, 9) are executed against the built page by
qa-lead and do not depend on this document beyond the copy strings and states above.
