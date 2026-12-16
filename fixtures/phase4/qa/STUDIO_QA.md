# QA Lead — Phase 7 Studio Visual Verification (STUDIO_QA)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Skill: `browser-verification` loaded and applied
- Server: `http://127.0.0.1:43195/` (studio fixture server, dispatched as RUNNING; verified live by successful navigations)
- Tooling: Playwright browser tools (`playwright_browser_resize/navigate/take_screenshot/snapshot/click/type`). No shell commands run by QA. No product code edited.
- Build precondition check (read/glob before browsing): `fixtures/design-studio/marketing/index.html` present; `fixtures/design-studio/dashboard/index.html` present (dashboard build complete — not pending, so dashboard was tested, not deferred).

## 1. Screenshots (full-page, per viewport)

All six files verified present on disk under `evidence/design-studio/` (directory read after capture) and visually inspected by QA via image read.

| Page | Viewport | Evidence file | Verdict | Visual note (QA image inspection) |
|---|---|---|---|---|
| Marketing | 1280x800 (desktop) | `evidence/design-studio/marketing-desktop.png` | PASS | Two-column hero, pricing table, FAQ accordions, email form all render; no overflow/clipping seen |
| Marketing | 768x1024 (tablet) | `evidence/design-studio/marketing-tablet.png` | PASS | Single-column flow, pricing table intact, form usable; no horizontal overflow seen |
| Marketing | 375x667 (mobile) | `evidence/design-studio/marketing-mobile.png` | PASS | Stacked layout, nav wraps, form full-width; no overflow seen |
| Dashboard | 1280x800 (desktop) | `evidence/design-studio/dashboard-desktop.png` | PASS | Sidebar + 4 KPI cards in a row, chart, activity table, settings switches, fixture panel all render; no overflow seen |
| Dashboard | 768x1024 (tablet) | `evidence/design-studio/dashboard-tablet.png` | PASS | KPIs 2x2, chart/table intact; no overflow seen |
| Dashboard | 375x667 (mobile) | `evidence/design-studio/dashboard-mobile.png` | PASS | Stacked KPIs, chart labels legible, activity cards stacked, switches reachable; no overflow seen |

Process note (honest disclosure): the first `marketing-mobile.png` capture was taken before the viewport resize to 375x667 (i.e. still at tablet width); it was immediately overwritten by a correctly-sized 375x667 capture, and the final file above is the one visually inspected. No other capture was repeated.

## 2. Marketing interactions (desktop, 1280x800)

Snapshot refs are Playwright snapshot revisions (`r2`…`r16`) with files under `.playwright-mcp/page-*.yml`.

| # | Interaction | Expected | Observed (snapshot evidence) | Verdict |
|---|---|---|---|---|
| M1 | Submit email form empty (`Send download link` click, `f1e161`) | `role=alert` + aria invalid state | Diff r2→r3 (`page-2026-12-16T06-33-24-856Z.yml`): textbox gains `[invalid]`, new `alert [ref=f1e178]: Enter a valid email address.` Explicit re-snapshot of the form region confirmed `alert` with that text | PASS |
| M2 | Type valid email `qa@example.com` + submit | Success `role=status` | Diff r3→r4 (`page-2026-12-16T06-33-29-686Z.yml`): alert removed, `status [ref=f1e179]: Check your inbox — your download link is on its way.`; textbox no longer `[invalid]`, shows `qa@example.com` | PASS |
| M3 | Open one FAQ `<details>` (`Do I need an account?`, `f1e143`) | Disclosure expands with answer text | Diff r4→r5 (`page-2026-12-16T06-33-31-605Z.yml`): new paragraph `No. You can start writing straight away, with no account and no sign-up form…` appears under the summary | PASS |

## 3. Dashboard interactions (desktop, 1280x800)

Baseline (r8, `page-2026-12-16T06-33-44-524Z.yml`): 7d pressed, `Showing last 7 days: 795 notes created.`, crash-reports switch `Off` (unchecked), fixture Normal pressed.

| # | Interaction | Expected | Observed (snapshot evidence) | Verdict |
|---|---|---|---|---|
| D1 | Click `30d` date-range (`f4e41`) | Data swapped, pressed state moves | r9 + explicit main-region snapshot (`page-2026-12-16T06-33-49-426Z.yml`): `30d [pressed]`, status `Showing last 30 days: 3,467 notes created.`, KPIs swapped (writers 4,912; notebooks 342; synced 51,730; crash-free 99.6%), chart re-labelled Day 1…30 / highest Day 23 (146) | PASS |
| D1b | Click `90d` | Data swapped | Not exercised — 30d was the dispatched alternative chosen | NOT_TESTED |
| D2 | Toggle crash-reports switch ON (`f4e185`, initially Off) | ON + checked + status text | Diff r9→r10 (`page-2026-12-16T06-33-52-632Z.yml`): `switch "Share crash reports On" [checked]`, visible `On`, status `Crash reports on — only device and app version metadata will be sent.` | PASS |
| D3 | Toggle crash-reports switch back OFF | OFF + unchecked + status text | Diff r10→r11 (`page-2026-12-16T06-33-54-391Z.yml`): `switch "Share crash reports Off"` (no `[checked]`), visible `Off`, status `Crash reports off — nothing is sent.` | PASS |
| D4 | Activate fixture Error state (`f4e197`) | `role=alert` error panel | r12 snapshot (`page-2026-12-16T06-33-56-492Z.yml`): `alert [ref=f4e315]` heading `Couldn't load dashboard data.`, paragraph `Your notes are safe — this only affects these statistics.`, `Retry` button present; Error fixture button `[pressed]`; data region replaced by the alert | PASS |
| D5 | Click `Retry` (`f4e318`) | Recovered (or loading) state | r13 snapshot (`page-2026-12-16T06-33-59-893Z.yml`): alert gone, 30d data restored (3,467 notes; KPIs back), fixture button back to `Normal [pressed]`. Recovery confirmed. Any transient loading phase between click and this snapshot was not captured | PASS (recovered); intermediate loading frame NOT_TESTED |
| D6 | Activate fixture Empty state (`f4e196`) | Empty blocks shown | r14 explicit main-region snapshot (`page-2026-12-16T06-34-04-153Z.yml`): KPIs `0 / 0 / 0 / —` with `no data`, chart paragraph `No notes created in this range yet.`, activity paragraph `No activity in this range.`, Empty fixture button `[pressed]` | PASS |

## 4. Console errors (per page)

Source: Playwright console reporting on navigate (`Console: N errors, 0 warnings`) plus the on-disk console log `.playwright-mcp/console-2026-12-16T06-33-19-929Z.log`.

| Page | Count | Detail | Verdict |
|---|---|---|---|
| Marketing (`/marketing/`) | 1 error, 0 warnings on first load; no new console entries on later navigations/interactions | Sole entry verbatim: `[ERROR] Failed to load resource: the server responded with a status of 404 (File not found) @ http://127.0.0.1:43195/favicon.ico:1` — the known/accepted favicon 404 | PASS (accepted favicon only) |
| Dashboard (`/dashboard/`) | 0 errors, 0 warnings on every load/interaction | No `Console:` error line on any dashboard navigation and no new console-log file created for dashboard loads | PASS |

## 5. Summary

- Screenshots: 6/6 captured and visually inspected (3 marketing + 3 dashboard) — all PASS, no layout overflow observed at any viewport.
- Marketing interactions: M1–M3 PASS.
- Dashboard interactions: D1 PASS (30d), D2/D3 PASS (switch ON→OFF round-trip), D4 PASS (Error alert), D5 PASS (Retry recovered), D6 PASS (Empty). D1b (90d) NOT_TESTED; Retry intermediate loading frame NOT_TESTED (recovery itself PASS).
- Console: marketing = 1 accepted favicon-404 error only; dashboard = 0 errors.
- Blockers: none. Dashboard was built (`dashboard/index.html` present), so nothing is pending.

## 6. Exact browser commands executed (tool calls, in order)

1. `playwright_browser_resize 1280x800` → navigate `http://127.0.0.1:43195/marketing/`
2. `playwright_browser_take_screenshot fullPage → evidence/design-studio/marketing-desktop.png`
3. `playwright_browser_snapshot` (full page)
4. `playwright_browser_click` Send download link (empty) → snapshot (targeted region `f1e152`)
5. `playwright_browser_type` Email address = `qa@example.com` → `playwright_browser_click` Send download link
6. `playwright_browser_click` FAQ `Do I need an account?`
7. `playwright_browser_resize 768x1024` → navigate `/marketing/` → screenshot `marketing-tablet.png`
8. (erroneous pre-resize mobile capture, overwritten — see §1 note) `playwright_browser_resize 375x667` → navigate `/marketing/` → screenshot `marketing-mobile.png`
9. `playwright_browser_resize 1280x800` → navigate `/dashboard/` → snapshot → screenshot `dashboard-desktop.png`
10. `playwright_browser_click` `30d` → snapshot (targeted `f4e34`)
11. `playwright_browser_click` crash-reports switch (Off→On) → `playwright_browser_click` switch (On→Off)
12. `playwright_browser_click` fixture `Error` → snapshot → `playwright_browser_click` `Retry` → snapshot
13. `playwright_browser_click` fixture `Empty` → snapshot (targeted `f4e34`)
14. `playwright_browser_resize 768x1024` → navigate `/dashboard/` → screenshot `dashboard-tablet.png`
15. `playwright_browser_resize 375x667` → navigate `/dashboard/` → screenshot `dashboard-mobile.png`
16. Post-checks: read `evidence/design-studio/` (all 6 files present), read `.playwright-mcp/console-2026-12-16T06-33-19-929Z.log` (favicon 404), image-read all 6 screenshots for visual inspection.

No shell commands were run by QA for this task.

---

## 7. Phase 7 post-fix addendum (critique fixes M-1..M-4 / D-1..D-4)

- Date: 2026-12-16. Same server `http://127.0.0.1:43195/`, fixtures with
  critique fixes applied (fix descriptions taken from the specialists'
  `fixtures/design-studio/marketing/DELEGATION_LOG.md` "Critique fix round
  (M-1..M-4)" and `fixtures/design-studio/dashboard/DELEGATION_LOG.md`
  "Critique fix round (D-1..D-4)"; QA re-read both logs + the `:root` token
  blocks before capturing — tokens unchanged this round, fixes are CSS-only).
- Snapshot refs this round: r17–r27 (`.playwright-mcp/page-*.yml`).
  Console: **0 errors / 0 warnings reported on every navigation and
  interaction this round** (no `Console:` error line on any tool output;
  even the earlier favicon-404 did not recur in the reported counts).

### 7a. Post-fix captures

| # | Capture | Viewport / mode | Evidence file | Verdict | Evidence / visual note |
|---|---|---|---|---|---|
| P1 | Marketing post-fix | 1280×800 full-page | `evidence/design-studio/marketing-desktop.png` (overwritten) | PASS | Image-read: M-1/M-2/M-3 all visible (see 7b); no overflow |
| P2 | Marketing post-fix | 375×667 full-page | `evidence/design-studio/marketing-mobile.png` (overwritten) | PASS | Image-read: M-4 full-width CTA band visible (see 7b); no overflow |
| P3 | Marketing FAQ open (first `<details>`) | 1280×800 full-page after click | `evidence/design-studio/marketing-faq-open.png` | PASS | Diff r17→r18 (`page-2026-12-16T06-38-30-457Z.yml`): answer paragraph `No. You can start writing straight away…` under summary; also visible in P4 image |
| P4 | Marketing form error (empty submit) | 1280×800 full-page after click | `evidence/design-studio/marketing-form-error.png` | PASS | Diff r18→r19: textbox `[invalid]`, `alert: Enter a valid email address.` Image-read confirms red-bordered input + alert text directly under it |
| P5 | Dashboard post-fix | 1280×800 full-page | `evidence/design-studio/dashboard-desktop.png` (overwritten) | PASS | Captured fresh (r21); D-3 compact fixture panel also visible in P6 shot; no overflow |
| P6 | Dashboard Loading state | 1280×800 full-page, screenshot immediately after Loading click | `evidence/design-studio/dashboard-loading.png` | PASS | **Did not settle too fast — captured successfully.** Fixture Loading is a static state (skeletons + `Loading dashboard data…` status); a later snapshot still showed `Loading [pressed]` + status, i.e. it persists until another state is chosen. Image-read: three skeleton blocks render cleanly |
| P7 | Dashboard Empty state | 1280×800 full-page | `evidence/design-studio/dashboard-empty.png` | PASS | Diff r23→r24: KPIs `0/0/0/—` + `no data`, `No notes created in this range yet.`, `No activity in this range.` |
| P8 | Dashboard Error state | 1280×800 full-page | `evidence/design-studio/dashboard-error.png` | PASS | Diff r24→r25: `alert` heading `Couldn't load dashboard data.` + Retry button |
| P9 | Dashboard post-fix | 375×667 full-page | `evidence/design-studio/dashboard-mobile.png` (overwritten) | PASS | Image-read: D-1/D-2/D-3/D-4 all visible (see 7b); no overflow |
| P10 | Mobile drawer open | 375×667 **viewport** screenshot (full-page stitching would misplace the fixed drawer) | `evidence/design-studio/dashboard-drawer-open.png` | PASS | Menu click → diff r26→r27: button `[expanded]`, nav appears, focus moved to first link `Overview [active]`. Image-read: drawer overlay left with brand/nav/footer note, scrim over content right |
| P11 | Chart bar focus | 1280×800 element screenshot (chart region) after clicking Monday bar | `evidence/design-studio/dashboard-chart-focus.png` | PASS for click-focus reveal; **Tab-keyboard NOT_TESTED** (see 7c) | Click Monday bar → diff r21→r22: bar `[active]`; image-read shows value label `96` revealed above Monday bar (others remain hidden except max `142 Highest`) |

### 7b. Fix-by-fix visual confirmation

| Fix | Claimed change (specialist logs) | QA visual evidence this round | Verdict |
|---|---|---|---|
| M-1 | Margin annotations: amber leader stem + ticks, outlined numerals (was filled orange chips); stem dropped ≤767px | P1: vertical amber rule with two outlined circled numerals connects note sheet to `Stored on this device` / `No account, no cloud row`. P2 (mobile): rule + ticks beside text, no stem crossing content | PASS (confirmed both viewports) |
| M-2 | Privacy "You control": tinted rounded panel removed; column mirrors "We never have" (2px accent top rule only) | P1/P2: both columns identical structure, hairline rows aligned, no tint panel, no empty tint tail | PASS |
| M-3 | Feature index grid tightened `64/240/1fr gap24` → `48/200/minmax(0,1fr)` gap16, descriptions capped 46ch | P1: number/title/description now sit as one tight unit per row (visibly narrower title column, description immediately right of title) | PASS |
| M-4 | Mobile header CTA: full-width `flex: 1 1 100%` band ≤767px (was dangling button) | P2: `Start writing — it's free` is a deliberate full-width band under the nav row, above hero | PASS |
| D-1 | Mobile topbar: segmented + Refresh one row (Refresh right), timestamp full-width line beneath | P9: `7d 30d 90d` left, `Refresh` right on one row; `Last updated 16 Dec 2026, 09:00` single full-width line beneath — three-row cascade gone | PASS |
| D-2 | Activity caption full-width; `::before` labels `10.75em` nowrap, values aligned | P9: caption spans full width; `PSEUDONYMOUS ID` on one line; all values start at same x per row | PASS |
| D-3 | Fixture panel compacted; caption `--bad`→`--ink-2`; ≤480px four equal buttons | P9: heading caption rendered ink/grey (not alarm red), panel compact, Normal/Loading/Empty/Error one equal row of 4. P6 (desktop): panel shrink-to-content, caption grey | PASS |
| D-4 | Chart ≤480px: taller plot (220px), label reserve 28→38px, labels nudged right | P9: `142 Highest` sits above the Tuesday bar with air, clear of the `150` tick label, fully legible at 375px; no collision with y-axis labels observed | PASS |

### 7c. Chart focus honesty note

- **Tab-keyboard focus: NOT_TESTED.** Reason verbatim: this session's
  Playwright toolset contains no keyboard-press tool
  (available: resize/navigate/screenshot/snapshot/click/type/wait/find —
  `browser_type` requires an editable target), so a genuine Tab walk to a
  bar could not be driven. Per dispatch this is reported NOT_TESTED rather
  than substituted.
- Substituted evidence (labelled as such, not claimed as keyboard proof):
  click-focus on the Monday bar (`tabindex="0"` per app.js) set `[active]`
  and revealed its `96` value label (P11 image) — the `:focus-visible`
  reveal rule fires on focus.
- Minor observation (not a capture failure): in `dashboard-chart-focus.png`
  **no discernible focus outline ring is visible around the focused Monday
  bar** (only the revealed `96` label distinguishes it). Reported verbatim
  for the director/critique; QA did not attempt a CSS fix (no product edits).

### 7d. Remaining visual defects

- **None outstanding for M-1..M-4 / D-1..D-4** — all eight fixes visually
  confirmed at the relevant viewport(s), no new overflow/clipping observed
  in any post-fix capture.
- Open items carried forward (not new defects): bar focus outline not
  discernible in P11 (see 7c); Tab-keyboard chart focus NOT_TESTED (no
  press-key tool); 90d range still NOT_TESTED from the earlier round
  (unchanged this round — not in this dispatch's capture list).

### 7e. Post-fix commands executed (in order; no shell)

1. Resize 1280×800 → navigate `/marketing/` → screenshot `marketing-desktop.png` (overwrite, r17)
2. Click FAQ `Do I need an account?` (`f7e143`) → diff r18 → screenshot `marketing-faq-open.png`
3. Click `Send download link` empty (`f7e161`) → diff r19 (`[invalid]` + alert) → screenshot `marketing-form-error.png`
4. Resize 375×667 → navigate `/marketing/` → screenshot `marketing-mobile.png` (overwrite, r20)
5. Resize 1280×800 → navigate `/dashboard/` → screenshot `dashboard-desktop.png` (overwrite, r21)
6. Click Monday bar (`f9e85`) → diff r22 `[active]` → element screenshot `dashboard-chart-focus.png` (chart region `f9e72`)
7. Click fixture `Loading` (`f9e195`) → **immediate** screenshot `dashboard-loading.png` (r23; later snapshot confirmed state persists)
8. Click fixture `Empty` (`f9e196`) → diff r24 → screenshot `dashboard-empty.png`
9. Click fixture `Error` (`f9e197`) → diff r25 (alert + Retry) → screenshot `dashboard-error.png`
10. Resize 375×667 → navigate `/dashboard/` → screenshot `dashboard-mobile.png` (overwrite, r26)
11. Click `Menu` (`f10e6`) → diff r27 (`[expanded]`, focus to Overview link) → viewport screenshot `dashboard-drawer-open.png`
12. Post-checks: directory read (13 files under `evidence/design-studio/`); image-read P1, P2, P4, P6, P9, P10, P11. No shell commands run by QA.

### 7f. Supersession note — chart-focus ring visible in FULL-PAGE recaptures (confirmation review M2)

- **Supersession:** the P11/§7c observation that "no discernible focus
  outline ring is visible around the focused Monday bar" in
  `dashboard-chart-focus.png` is **superseded for the recapture evidence**:
  full-page recaptures after clicking the Monday bar (bar `[active]`) show
  the ring — `evidence/design-studio/dashboard-chart-focus.png` (desktop
  1280×800, full-page, overwritten) and
  `evidence/design-studio/dashboard-chart-focus-mobile.png` (375×667,
  full-page). QA-verified by image-read: a 3px ring with offset **is
  discernible** in both full-page captures (dark-petrol outline rectangle
  enclosing the Monday column from above the revealed `96` label to the
  `Mon` axis; visible at 375px too). These remain **click-focus**
  recaptures; Tab-keyboard chart focus remains **NOT_TESTED** exactly as
  recorded in §7c (no press-key tool) — this note does not change that.
- **Mobile stitching artifact disclosed:** in the 375×667 full-page capture
  the fixed mobile topbar stitches mid-page (overlapping the KPI strip in
  the stitch). That is a full-page capture/stitching artifact, not a
  viewport layout defect (the topbar renders correctly at the top in
  viewport captures).
- **§7c is retained unchanged as the historical pre-fix record** (element
  screenshot, ring not discernible there, Tab NOT_TESTED reasoning). It is
  not rewritten; readers should treat §7c as superseded on ring visibility
  by this §7f and by the full-page recapture files named above, and treat
  the Tab-keyboard NOT_TESTED item as still standing.
