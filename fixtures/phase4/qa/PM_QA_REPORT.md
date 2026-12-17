# QA Report — Post-Release PM Dashboard Benchmark (browser, server 127.0.0.1:43193)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Server: `http://127.0.0.1:43193/` RUNNING per dispatch (fresh empty store;
  first snapshot confirmed empty). Frontend served at `/`.
- Specs read first: `fixtures/phase4/architecture/PM_API_CONTRACT.md` §9
  (lines 197–221, acceptance A1–A17) and `fixtures/design-studio/PM_BRIEF.md`
  §9 (lines 372–442, must-pass criteria). This report covers the dispatched
  browser checks 1–9 and the §9 frontend-state subset they exercise
  (contract A16 / brief §9.2–3,7,9 as observed). API-level A1–A15/A17,
  brief §9.6 contrast measurements, touch-target/zoom/motion checks were
  **not** in this dispatch and are NOT_TESTED here (see §3).
- Tools: Playwright MCP for checks 1–7 (+ reload verification); chrome-devtools
  for check 8 (Tab walk), the check-4 status change (see deviation note), and
  check 9 console. No product code edited. No shell commands run by QA.
- Evidence: `evidence/post-release/pm-desktop-empty.png`,
  `evidence/post-release/pm-noresults.png`,
  `evidence/post-release/pm-mobile.png`,
  `evidence/post-release/pm-tab-focus.png`, plus snapshot refs r1–r13 quoted
  inline.

## 1. Per-check results (dispatch steps 1–9)

### 1. Desktop empty state — PASS (evidence: pm-desktop-empty.png, snapshot r1)

1280×800, fresh store. Rail: "No projects yet. / Create your first project to
start tracking tasks."; main: `No project selected` region with "Create your
first project to start tracking tasks." + New project button; Edit project
disabled. Distinct unfiltered-empty copy per contract §7.2 / brief §8
(no-projects empty).

### 2. Create project via UI — PASS (snapshot r3)

Rail "New project" → Create project form (Name (required), Description
(optional), heading focused on open) → filled `QA Project` /
`Post-release benchmark QA project` → Save project. Result: rail list item
`QA Project. No tasks yet. Selected project`, main `h1 QA Project` with
description, counts `0 tasks: 0 to do, 0 in progress, 0 done`, summary strip
0/0/0, `role="status"` **"Project created: QA Project"**, focus returned to
the invoking New project button. Counts consistent (brief §9.9 spot-check).

### 3. Create task via UI — PASS (snapshot r5)

New task → Create task form (Title (required), Description (optional),
Status default To do) → title `QA task one` → Save task. Result: task card
in **To do (1)** column with labelled combobox `Status for QA task one`
(To do selected), Edit/Delete labelled buttons; rail `0 of 1 tasks done
(0%)`; counts `1 tasks: 1 to do, 0 in progress, 0 done`; status
"Task created: QA task one"; summary strip To do 1 / In progress 0 / Done 0;
toolbar "Showing 1 tasks". Counts consistent across rail/summary/columns.

### 4. Status → Done via labelled select — PASS (tool deviation disclosed)

- Playwright sub-attempt: `browser_type` on the status `<select>` failed
  verbatim: `Error: Element is not an <input>, <textarea> or [contenteditable]
  element` (locator resolved to `select#task-status-1 aria-label="Status for
  QA task one"`). Clicking the select focused it (active in snapshot r6) but
  this Playwright toolset has no select-option/press-key tool.
- Completion via chrome-devtools keyboard in the check-8 session (same
  running server/store): Tab walk reached the select at Tab 9
  (`Status for QA task one`, value To do), screenshot taken, then
  ArrowDown → In progress (announcement "Task moved to In progress", counts
  updated, focus stayed on the moved card's select), ArrowDown → **Done**
  (announcement "Task moved to Done", rail `1 of 1 tasks done (100%)`,
  counts `0 to do, 0 in progress, 1 done`, card now in Done (1) with Done
  selected, focus still on its status select — brief §7 focus rule held).
- Cross-verified in Playwright after reload at 1280 (snapshot r13): QA
  Project `1 of 1 tasks done (100%)`, Done (1) contains QA task one with
  Done selected — change persisted server-side.
- Verdict recorded as PASS via chrome keyboard completion, with the
  Playwright-tool limitation disclosed above (not silently substituted).

### 5. Gibberish search → no-results; clear — PASS (evidence: pm-noresults.png, r7–r8)

Search tasks = `zzzqqq-no-match-123` → toolbar counter "Showing 0 of 1
tasks", summary counts unchanged (unfiltered totals preserved), board
replaced by distinct filtered-empty state: heading **"No tasks match your
filters"** + "No tasks match your search or status filter." + Clear filters
button (contract §7.2/brief §8 distinct copy). Clear filters → search empty,
"Showing 1 tasks", task back in To do, status announcement "Filters cleared
— showing all 1 tasks".

### 6. Validation: empty task title — PASS (snapshot r10; describedby sub-note NOT_TESTED)

New task form submitted with empty Title → inline `alert` **"Title is
required."**, Title textbox `[active] [invalid]` (focus moved to the invalid
field), form stays open with values retained (no navigation/reset). Cancel
then closed the form and returned focus to New task (r11). Note: snapshot
exposes `invalid` state + adjacency of alert text; the `aria-describedby`
attribute linkage itself is not visible in a11y snapshot text — that
attribute-level detail is NOT_TESTED by snapshot (no DOM-attribute tool used).

### 7. Mobile 375 — PASS layout; h-scroll numeric NOT_TESTED (evidence: pm-mobile.png, r12)

375×667 snapshot + screenshot: top bar with wordmark + Menu button, labelled
`Project` combobox (QA Project selected), main stacked single-column
(header, toolbar, summary, board sections full-width); screenshot image-read
shows stacked layout with nothing clipped at the right edge in the viewport.
Per dispatch, no numeric horizontal-scroll claim is made from snapshot:
`scrollWidth` measurement was NOT_TESTED (no evaluate tool in session).
Drawer-open state on mobile was not opened in this Playwright pass
(Escape/drawer behaviour was verified on the Phase 7 dashboard last dispatch;
PM drawer open/close is NOT_TESTED here).

### 8. TAB WALK (chrome-devtools) — PASS, target reached at Tab 9

Desktop 1280×800, `http://127.0.0.1:43193/`, snapshot after every Tab.
Focus sequence:

1. Skip to content (link, uid 1_1)
2. New project (button, 1_5)
3. Search projects (searchbox, 1_7)
4. QA Project rail item (button, 1_8)
5. Edit project (button, 1_14)
6. Search tasks (searchbox, 1_17)
7. Status filter (combobox, 1_19)
8. New task (button, 1_24)
9. **Status for QA task one (combobox, 1_40, value To do) — task status select**
   ← stop target reached (≤18)

Screenshot `evidence/post-release/pm-tab-focus.png` at Tab 9 (deepest point
before the check-4 ArrowDown completion): image shows the focus outline on
the "To do" status select of QA task one. Every stop showed the focused
marker in snapshot; no focus loss to `<body>` observed.

### 9. Console errors — PASS (favicon only, known-acceptable)

- Playwright session: 1 error on load — verbatim from console log
  `.playwright-mcp/console-2026-12-16T12-29-05-509Z.log` line 1:
  `[ERROR] Failed to load resource: the server responded with a status of 404 (Not Found) @ http://127.0.0.1:43193/favicon.ico:1`
- Chrome-devtools session (check 8 page): 1 message —
  `msgid=1 [error] Failed to load resource: the server responded with a status of 404 (Not Found) (0 args)`
  (same favicon load).
- No other console errors/warnings in either session. Favicon 404 is the
  known-acceptable exception (brief §9.1). Verdict PASS.

## 2. Contract/brief §9 subset observed in this dispatch

- A16/brief frontend states: unfiltered empty (check 1) ✓, distinct
  no-results ✓ (check 5), labelled controls ✓ (every control in snapshots
  carries an accessible name), ≤720px stacking ✓ observed at 375 (layout;
  numeric h-scroll NOT_TESTED, check 7 note).
- Counts consistency (brief §9.9) ✓ at every stage (rail "n of m" ==
  header counts == summary strip == column counts; filtered count separate).
- Validation (brief §9.7) ✓ at snapshot level (check 6 note on describedby).

## 3. NOT_TESTED (explicit — not silently skipped)

1. API acceptance A1–A15, A17 (PM_API_CONTRACT §9): not executed in this
   browser dispatch (director-owned script is the venue) — NOT_TESTED here.
   *(Superseded by §10: `tests/post_release_pm_test.py` director-executed
   92/92 PASS, exit 0.)*
2. Loading state (contract §7.2, brief §8): snapshots settle after fetch;
   no loading text/`aria-busy` capture was taken — NOT_TESTED.
3. Error-load + Retry (backend-down): attempted in §7 (server stopped before
   navigation — navigation refused, app state unreachable) and then in §8
   load-then-fail sequencing (page loaded live, server stopped, re-fetch
   triggered — app error+Retry **PASS** there). Remaining NOT_TESTED: the
   first-load error view rendering from a page that itself loaded while the
   backend was already down (impossible for this same-origin app — no HTML
   is served), which §7 records as unreachable rather than an app failure.
4. `aria-describedby` attribute linkage for validation errors (snapshot
   shows invalid+focus+alert only) — NOT_TESTED at attribute level.
5. Numeric horizontal-scroll measurement at 320/375/768/1280 — NOT_TESTED
   (no scrollWidth tool); 375 layout visually checked only; 320/768 widths
   not visited in this dispatch.
6. PM mobile drawer open/Escape cycle, 768px icon-rail/Project-select
   behaviour, brief §9.4 collapse matrix beyond the 375 topbar+select
   observed — NOT_TESTED here.
7. Brief §9.6 measured contrast for this PM fixture, §9.10 touch targets /
   reduced-motion / 200% zoom, §9.11 prohibitions audit — NOT_TESTED in
   this dispatch (no measurement/code-audit steps dispatched).
8. Playwright native-select operation (no select tool) — the check-4 status
   change was completed via chrome keyboard instead (disclosed in check 4).

## 4. Observed variance flagged for director (not a dispatch-check FAIL)

- Board has **three** status columns (To do / In progress / Done) following
  the API contract enum (`PM_API_CONTRACT.md` §2.2: `todo|in-progress|done`),
  whereas PM_BRIEF §2.5/§4 specifies four columns incl. **Blocked** and a
  Priority filter/assignee fields, none of which exist in the API contract
  or the observed UI (toolbar has Search + Status filter only). Dispatch
  steps were written against the implemented 3-status app and pass as
  specified; the brief-vs-contract variance is recorded here for the
  director's disposition, not counted against checks 1–9.

## 5. Blockers

- None blocking. Tooling deviations disclosed inline: Playwright has no
  select-option tool (check 4 completed via chrome keyboard, cross-verified
  in Playwright); chrome session initially needed `new_page` (prior page
  gone: first `navigate_page` returned `Error: No page found`, recovered via
  new_page — recorded in DELEGATION_LOG).

## 6. Verdict summary

Checks 1–9: **PASS** (check 4 PASS via disclosed chrome-keyboard completion;
check 7 PASS for layout with numeric h-scroll NOT_TESTED; check 6 PASS with
describedby attribute detail NOT_TESTED). Console: favicon 404 only.
Screenshots: pm-desktop-empty.png, pm-noresults.png, pm-mobile.png,
pm-tab-focus.png (all under `evidence/post-release/`).

## 7. Addendum — Error-state capture with backend DOWN (director follow-up)

Scenario: director stopped the PM server, then QA attempted navigation in
the same Playwright session (which previously held the loaded PM app).

- Navigation attempt (`playwright_browser_navigate` →
  `http://127.0.0.1:43193/`) verbatim outcome:
  `Error: browserBackend.callTool: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:43193/`
  (call log: `navigating to "http://127.0.0.1:43193/", waiting until "domcontentloaded"`).
  **The page itself fails to load entirely (connection refused)** — this is
  the honest backend-down-at-load outcome.
- Session state after the refused navigation (snapshot r14): browser error
  page `chrome-error://chromewebdata/` titled "127.0.0.1" — heading **"This
  site can't be reached"**, text `127.0.0.1 refused to connect.`,
  `ERR_CONNECTION_REFUSED`, with browser Reload/Details buttons. **No cached
  PM app page remained in the session** (the previously loaded app was
  replaced by the error page), and **no app Refresh button exists** to trigger
  a data reload (the only Reload button is the browser error page's).
  Step 2's conditional (cached page + Refresh) therefore did not apply.
- Screenshot: **not taken** — `evidence/post-release/pm-error.png` skipped
  per dispatch instruction for the navigation-refused case (recorded here
  explicitly rather than silently omitted).
- **Verdict — app-level error+Retry state (contract §7.2 initial-load error,
  `role="alert"` + Retry): NOT_TESTED (unreachable in this scenario).**
  Reason: with the server stopped *before* navigation, no app HTML loads, so
  the application's own error view cannot render; the observed failure is the
  browser's connection-refused page, not app UI. This is neither an app PASS
  (error state never rendered) nor an app FAIL (no app defect demonstrated —
  server-down-at-load for a single-page app served by that same server is
  expected to refuse at navigation). Capturing the app-level error+Retry
  state would require the page to load first and the backend to fail
  afterwards (e.g. stop server, then trigger a re-fetch from the loaded
  page) — a different scenario from backend-down-at-navigation.

## 8. Addendum 2 — Error-state capture attempt 2: load-then-fail (PASS)

Sequencing per director follow-up: server restarted (fresh store) → QA
loaded the app at 1280×800 and created project **"ErrState Probe"** via UI
(snapshot-confirmed in rail/header, "Project created: ErrState Probe") →
director stopped the server → QA triggered a data reload in the still-loaded
page. (The PM app has no Refresh button; reload was triggered by clicking the
ErrState Probe rail item, re-fetching project+tasks. Session was intact —
snapshot r17 still held the live app before the trigger.)

- Trigger result (snapshot r18): app shows its contract error view in the
  tasks region — `alert` [ref f3e81] with heading **"Couldn't load tasks"**,
  paragraph **"Couldn't load tasks. network failure — the server could not
  be reached"**, and a **Retry** button [ref f3e84]. The board/empty-state
  text ("No tasks yet…") is **replaced** by the alert; toolbar count status
  cleared. Rail, project header, and summary strip retain last-good values
  (ErrState Probe, 0 counts) — failure is visible, not silent/stale-hidden.
- Screenshot: `evidence/post-release/pm-error-state.png` (full page; QA
  image-read confirms the pink alert panel + Retry button in the board area).
- Retry: clicked Retry [f3e84] with server still down → snapshot **unchanged**
  (r18 diff: None) — identical alert + Retry persists, as expected.
- Console (verbatim, Playwright log):
  `Failed to load resource: net::ERR_CONNECTION_REFUSED @ http://127.0.0.1:43193/api/projects/1`
  and `…/api/projects/1/tasks` on the trigger, plus one further
  `…/api/projects/1/tasks` refusal on Retry (console count 2 → 3 errors).
- **Verdict — load-then-fail error state: PASS.** On a failed re-fetch from a
  loaded page the app surfaces `role="alert"` error + working Retry and
  replaces the tasks data region (contract §7.2 refresh-error pattern;
  header/rail/summary retention noted above). This closes the §3.3 item for
  the reachable sequencing; §7's backend-down-at-navigation outcome stands
  as recorded (browser-level refusal, no app page to render an error view).

## 9. Addendum 3 — Post-fix recapture (PM-M1…M7 visual verdicts)

Fresh store (server restarted). QA created **FixProbe** + task **"Fix task"**
via UI at 1280×800 (snapshot r23: singular counts everywhere — see M-4).
Screenshots overwritten as dispatched: `pm-desktop.png` (board),
`pm-mobile.png` (375), `pm-tab-focus.png` (chrome Tab 9). Each saved file was
image-read by QA. Per-item visual verdicts:

| Item | Verdict (visual) | Evidence |
|---|---|---|
| PM-M1 status label row | **PASS** | Desktop + tab-focus screenshots: "Status for" label sits on its own row fully visible above the select (not clipped/overlapped), incl. under keyboard focus (tab-focus screenshot, select outlined, label row intact). Accessible name remains "Status for Fix task" (snapshot). |
| PM-M2 ruled rows, no nested cards | **PASS** | Desktop screenshot: task sits as a square ruled row directly inside the To do column panel (title + label + controls on the column surface, rule under column heading); no nested bordered/shadowed card inside the column. |
| PM-M3 disabled distinct | **PASS (visual, as observed)** | Initial no-project capture (image-read at capture time, snapshot r19 `Edit project [disabled]` ref f4e24): disabled Edit shows dashed border + muted grey text on transparent ground, visibly distinct from the enabled solid-border dark-text Edit in the board screenshot. Note: that initial capture file was overwritten by the board screenshot per dispatch step 2, so the disabled-state image is not retained as a file; the observation + snapshot disabled attribute are the record. Snapshot exposes no class names — distinctness is by direct visual comparison, as dispatched. |
| PM-M4 pluralization | **PASS** | Singular "1 task" in all three surfaces, snapshot r23 + desktop screenshot: rail "0 of 1 task done (0%)", meta "1 task: 1 to do, 0 in progress, 0 done", toolbar "Showing 1 task". |
| PM-M5 placeholders | **PASS (observed)** | "Search projects..." / "Search tasks..." placeholders visible in desktop + mobile screenshots. (Not a separately dispatched check this round; recorded as observed.) |
| PM-M6 mobile select full-width | **PASS** | Mobile screenshot (375): Project select spans full content width (previously narrow ~half-width); Status filter select also full-width; topbar (wordmark + Menu) intact, stacked layout, nothing clipped in viewport. |
| PM-M7 progress track at 0% | **PASS** | Desktop screenshot rail item (FixProbe, 0%): thin progress track line is visible under "0 of 1 task done (0%)" despite empty fill. |

Tab walk for M-1-under-focus (chrome-devtools, desktop): Tab 1 Skip to
content → 2 New project → 3 Search projects → 4 FixProbe rail item → 5 Edit
project → 6 Search tasks → 7 Status filter → 8 New task → **9 Status for Fix
task select** (focused marker; screenshot `pm-tab-focus.png` shows focus
outline on the select with the "Status for" label row fully visible above
it). Status value was not changed in this recapture.

**Addendum verdict: PM-M1 PASS, PM-M2 PASS, PM-M3 PASS (visual as observed),
PM-M4 PASS, PM-M5 PASS (observed), PM-M6 PASS, PM-M7 PASS.**

## 10. Addendum 4 — API acceptance suite result (director-executed, 92/92 PASS)

Closing addendum (2026-12-16). Artifact: `tests/post_release_pm_test.py`
(QA-written Phase 11 H2 cure; stdlib only, boots the backend on a free port
with a self-cleaning temp `PM_STORE_PATH`). **Attribution: Factory Director
executed `python tests/post_release_pm_test.py` — exit 0, 92/92 checks passed**
(QA executed no shell command; post-H1 separation).

Coverage confirmed by that run: **A1** health, **A2** empty start,
**A3** create+shape+taskCounts, **A4** validation catalogue, **A5**
get/patch, **A6** canonical/non-canonical 404s, **A7** task CRUD defaults,
**A8** transitions+counts, **A9** q/status filters incl. bad-status 400,
**A10** delete semantics/id non-reuse, **A11** precedence (413 oversized,
400 invalid JSON, parse/existence/query ordering, one-key error bodies),
**A12** restart survival (identical lists, counters continue),
**A13** corruption (non-zero exit, store bytes byte-identical untouched),
**A14** rejected-no-write (store hash + mtime unchanged across the invalid
batch), **A15** static frontend + loopback bind, **A17** frontend calls only
contracted `/api/projects` paths.

**Supersession:** this supersedes the §3.1 "API acceptance A1–A15, A17 —
NOT_TESTED here" position (true at browser-dispatch time; the committed
suite has now been executed by the director at 92/92). **Browser-rendered
items are unchanged** by this addendum: §§1–9 verdicts stand as written,
including the remaining NOT_TESTED sub-items (loading capture,
first-load error view unreachable at navigation per §7, numeric h-scroll,
aria-describedby attribute detail, drawer cycle on PM) — none are upgraded
or downgraded by the API-suite result.

**Final QA verdict line: API acceptance A1–A15/A17 PASS (92/92, director-
executed, exit 0) and browser benchmark checks 1–9 PASS as reported above;
remaining NOT_TESTED items are the enumerated §3 details only.**
