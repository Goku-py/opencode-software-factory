# PM_CRITIQUE — Phase 11 Step 5 Independent Critique (Northlight Projects)

- Critic: creative-director (author of `fixtures/design-studio/PM_BRIEF.md`, distinct
  from the builder). Date: 2026-12-16 (date-only).
- Evidence read as images: `evidence/post-release/pm-desktop-empty.png` (desktop 1280,
  empty store), `pm-noresults.png` (desktop, gibberish-search no-results),
  `pm-tab-focus.png` (desktop, Tab 9 on task status select), `pm-mobile.png` (375,
  QA project with 1 task, filters cleared).
- Sources re-read: `PM_BRIEF.md` (§§2–9), `PM_API_CONTRACT.md` §7 frontend states +
  §2.2 status enum (contract wins on statuses per dispatch), and
  `fixtures/phase4/qa/PM_QA_REPORT.md`. QA interactions are **taken as given** (PASS:
  create project/task, status move via keyboard with focus retained, gibberish-search
  no-results + clear, validation alert + focus retention, Tab walk reaching the status
  select at Tab 9, console clean except accepted favicon 404). This critique judges
  rendered visual quality only.
- Rubric: `docs/DESIGN_STUDIO.md` quality contract, assessed per aspect below.
  SUBJECTIVE items are labelled with reasoning; bracketed critic = creative-director.
  Items that screenshots cannot measure are marked **UNMEASURABLE-from-screenshots**
  (not silently passed or failed).

---

## 1. Contract-vs-brief variance: Blocked column dropped — ACCEPTABLE

The brief specified four statuses (To do / In progress / **Blocked** / Done) plus
Priority filter, assignee and due-date fields, project status text/chip and due dates
in the rail. The API contract (§2.2) defines `status` as exactly
`todo | in-progress | done`, and the project shape carries no status or due-date
field. The build follows the contract: three board columns, three summary segments,
Search + Status filter only, no priority/assignee/due-date UI.

**Judgement: acceptable in the rendered result.** The variance is *clean*: no
contradictory remnants are visible (no empty “Blocked” column, no dead priority
control, no broken filter), and the three-status counts are internally consistent
everywhere they appear (header meta “1 to do, 0 in progress, 0 done” = summary strip
1/0/0 = column counts (1)/(0)/(0) in `pm-tab-focus.png`). Contract §7.2 state copies
are also honoured distinctly (see §5 below). The real cost is product scope, not
build quality: JTBD3’s “what’s stuck” is no longer directly answerable — a decision
owned by the architecture/ADR step, not by this frontend build.

Action for the director (documentation, not a build defect): amend `PM_BRIEF.md`
§§2/4/8/9 to record Blocked, Priority, assignee, project-status-chip and due-date
items as **superseded by PM_API_CONTRACT §2.2**, so future QA does not fail a
contract-conformant build against dead criteria. Items below judge the build against
the *surviving* brief requirements plus the contract.

---

## 2. Must-fix defects (objective, screenshot-observed)

| ID | Severity | Viewport | Location | Defect |
|---|---|---|---|---|
| PM-M1 | **Medium–High** | Desktop 1280 (`pm-tab-focus.png`) | To do column, task card for “QA task one” | **Visible status label is overlapped/clipped by its select.** The label reads “Status for” and is cut off where the focused “To do” `<select>` box sits over the rest of the label text (“Status for QA task one” is the accessible name per QA, but the *visible* label is truncated behind the control). Brief §2.5/§7 requires a visibly labelled status control; a label the sighted user cannot read fails that, even though the accessible name is correct. The row (label + select + Edit) is too wide for the column, so the builder let them collide. Fix: stack label above select (or shrink select / wrap Edit below) so the full visible label renders; focus outline must not cover text. |
| PM-M2 | Medium | Desktop 1280 (`pm-tab-focus.png`) | Board columns everywhere | **Task cards are nested bordered panels instead of briefed ruled rows.** Brief §§4–5.3 and §11 specify square (radius 0), shadowless ruled rows inside ruled columns — the anti-template signature. Rendered: each task is a second rounded-corner bordered box floating inside the column panel (panel-in-panel), with a large empty lower-right interior. This is precisely the generic “cards on a board” treatment the brief rejected, and it weakens the ledger distinctiveness (§5). Fix: remove the inner card border/radius; separate tasks with hairline rules inside the column. (No shadow is present, so this is drift, not a prohibition breach.) |
| PM-M3 | Medium | Desktop empty (`pm-desktop-empty.png`) vs enabled shots | Main header, “Edit project” button | **Disabled state is visually indistinguishable from enabled.** In the empty state the button must be disabled (QA r1 confirms it is), yet it renders identically to the enabled “Edit project” in `pm-noresults.png`/`pm-mobile.png` (white ground, same border, same slate text). Brief §8 requires disabled secondary buttons to be *visibly distinct by ground/border, not opacity alone*. A sighted user cannot tell the control is inert. Fix: apply the briefed disabled ground/border/text treatment (or hide the button in the no-project state). |
| PM-M4 | Low | All screenshots | Header meta line, rail item, toolbar counts | **Pluralization defect: “1 tasks” everywhere.** Rendered copy includes “1 tasks: 1 to do…”, “0 of 1 tasks done (0%)”, “Showing 1 tasks”, “Showing 0 of 1 tasks” (the last is grammatically fine). “1 tasks” appears in `pm-mobile.png`, `pm-noresults.png`, `pm-tab-focus.png`. Low severity, but it is objective copy error in the primary meta line of every view. Fix: singular/plural helper (“1 task”). |
| PM-M5 | Low | Desktop 1280 (all desktop shots) | Rail, “Search projects” input | **Placeholder is clipped mid-word:** “Search by name or descrip” — the input is too narrow for its placeholder and truncates without ellipsis. Visible in every desktop capture. Fix: shorter placeholder (“Search projects…”) matching the label, or wider input. |
| PM-M6 | Low–Medium | Mobile 375 (`pm-mobile.png`) | Main header, “Project” select | **Project select is not full-width** as brief §6 requires for <768px; it renders as a narrow box (~40% of viewport) left-aligned under its label, looking like an un-stretched desktop control dropped into the mobile stack. Every other mobile control (search, status filter, New task) correctly goes full-width, which makes this one read as an oversight. Fix: `width:100%` at <768px. |
| PM-M7 | Low–Medium | Desktop (`pm-noresults.png`, `pm-tab-focus.png`) | Rail, selected project item | **Progress rule is not visible.** Brief §2.1 requires a flat progress rule + “n of m tasks done (p%)” text; rendered item shows only the mono text (“0 of 1 tasks done (0%)”) with no track/rule discernible at 0%. At 0% a fill is legitimately invisible, but the *track* should still render as the affordance that later fills. Fix: render the track line (visible empty rail) under the text for all percentages. (Flagged Low–Medium because the text alone remains honest; if the track exists but is sub-pixel at screenshot scale, a re-shoot at 100% crop will clear it.) |

No other objective must-fix defects are visible in the supplied frames: no
horizontal clipping/overflow is *visible* at 375px, no gradients/glass/shadows
appear, and the pictured states (§5) render distinctly.

---

## 3. Aspect assessments (rubric order)

### 3.1 Layout / composition — ACCEPT-WITH-FIXES (PM-M1, PM-M2, PM-M6)

Desktop shell (dark rail + paper main) is coherent and matches the Phase 7 family;
the board’s three ruled columns sit under a joined summary strip exactly as briefed
(minus Blocked, §1). Two layout faults keep this from ACCEPT: the task-card control
row collides with its own label (PM-M1), and cards-as-nested-panels (PM-M2) break
the ruled-row composition the brief made its signature. At mobile, toolbar stacking
is correct and full-width, but the Project select (PM-M6) and the fact that the
mobile capture ends inside the toolbar panel (board/summary below the fold, not
pictured) limit what can be credited — see §6.

### 3.2 Typography / hierarchy — ACCEPT-WITH-FIXES (PM-M4)

Hierarchy is clear at both widths: project `h1` dominates, description and mono
count meta step down correctly, toolbar labels are bold small caps-ish, column
headings carry counts (“To do (1)”), and the green `role="status"` announcements
(“Task created: QA task one”, “Filters cleared — showing all 1 tasks”) draw the eye
appropriately without shouting. Faults: “1 tasks” pluralization (PM-M4, objective);
the mono meta line renders with unusually wide inter-word spacing (“1 tasks: 1 to
do, 0 in progress, 0 done” — letterspaced mono), slightly techy against the calm
register. **SUBJECTIVE** [critic: creative-director]: the meta line’s spacing reads
as a terminal readout rather than a ledger line; reducing letter-spacing in the
header meta would restore the paper calm without losing the tabular quality.

### 3.3 Colour — ACCEPT (measurement pending, §6)

Palette is disciplined and on-token in appearance: ink rail, petrol primaries and
selected states, paper ground, hairline borders, green only for status/success
announcements, red only for Delete text. No gradients, glows, or column colour
washes; status is carried by words + counts, never tint alone (all three column
ticks render as identical small dashes, so colour encodes nothing — text does the
work, which satisfies the brief’s “never colour alone” rule even if the briefed
per-status tick colours were not differentiated). Contrast *ratios* are
**UNMEASURABLE-from-screenshots** and remain NOT_TESTED per QA §3.7 — this aspect
verdict is about harmony/blend, explicitly not a contrast PASS.

### 3.4 Spacing — ACCEPT-WITH-FIXES (PM-M1, PM-M2 byproducts)

Desktop rhythm is generally on-scale: rail padding, toolbar panel, summary strip
and column gaps are even, and the mobile toolbar stack has consistent full-width
rows. The exceptions are byproducts of PM-M1/PM-M2: the cramped card control row
and the empty lower-right void inside each nested task card. The empty-store main
panel also leaves ~70% of the desktop viewport blank below it — **SUBJECTIVE**
[critic: creative-director]: honest for an empty state and brief-compliant (panel +
copy + CTA both pictured), but vertically top-anchored emptiness reads unfinished;
a taller panel or centred placement would carry the state better. Not counted as
must-fix: the brief specified the panel content, not its vertical placement.

### 3.5 Components / states visible — ACCEPT-WITH-FIXES (PM-M3; states partially not pictured)

Strong pictured evidence: distinct **Empty (no projects)** panel with heading,
copy and CTA (`pm-desktop-empty.png`); distinct **No-results** panel with its own
heading/copy/Clear actions (`pm-noresults.png`, contract §7.2 satisfied visually);
per-column empty texts (“No in progress tasks.” / “No done tasks.”); selected rail
item (ground + tick + weight, not colour alone); visible focus outline on the
status select in `pm-tab-focus.png` — thick, unmistakable, exactly the briefed
3px treatment, and the single best a11y evidence frame in the set. Faults:
disabled Edit project indistinguishable (PM-M3); “Clear filters” correctly appears
only when a filter is active (toolbar in no-results shot) and is correctly absent
in the unfiltered tab-focus shot — credited. **Not pictured:** Loading and
Error-load/Retry states (contract §7.2 requires them; QA marks NOT_TESTED),
form-validation visuals, drawer-open — see §6. Exception typo check: mobile
toolbar “Showing 1 tasks” line sits below the New task button, fine.

### 3.6 Responsive — ACCEPT-WITH-FIXES (PM-M6; evidence incomplete)

375px capture shows the briefed transformation: dark top bar with wordmark + Menu
button, labelled Project select, stacked header/toolbar with full-width controls,
nothing visibly clipped at the right edge. That earns layout PASS at 375 for the
regions pictured. But: (a) the board and summary strip at mobile are **below the
fold and not captured**, so the 1-column board stacking (brief §6) is
**UNMEASURABLE-from-screenshots** here; (b) 320px and 768px widths were not visited
(QA §3), so icon-rail + 2×2 board behaviour is likewise unevidenced; (c) numeric
no-h-scroll measurement is NOT_TESTED (QA §3.5) — “nothing clipped in frame” is
not a scrollWidth measurement. PM-M6 (select width) is the only *visible* mobile
defect.

### 3.7 Distinctiveness — **SUBJECTIVE: ACCEPT-WITH-FIXES** [critic: creative-director]

The joined ruled summary strip, contents-style dark rail with per-project counts,
text-first status words, and the paper/petrol family make this recognizably the
working sibling of the Phase 7 dashboard — a stock kanban/admin template would not
produce the summary strip or the announcement-led status model. Reservations:
the nested rounded task cards (PM-M2) and separate floating column panels pull it
back toward generic board software, and the rail shell is reused so directly from
the Phase 7 dashboard that family resemblance verges on template inheritance. The
ledger idea survives; its execution is diluted at card level. Fixing PM-M2 would
restore the brief’s §11 tells (1) and (3) as rendered facts rather than intentions.

---

## 4. What works (specific, brief-tied)

- **Counts never contradict across the pictured frames**: rail “0 of 1 tasks done
  (0%)” = header “1 tasks: 1 to do, 0 in progress, 0 done” = summary strip 1/0/0 =
  column headings (1)/(0)/(0); filtered “Showing 0 of 1 tasks” leaves summary totals
  untouched in `pm-noresults.png`. Brief §9.9 / contract §7.2 satisfied *visually*,
  not just by QA snapshot.
- **State copies are genuinely distinct in pixels**: “No project selected / Create
  your first project…” (empty) vs “No tasks match your filters…” (no-results) vs
  “No in progress tasks.” (per-column) — three different sentences for three
  different conditions, as contract §7.2 demands.
- **Focus visibility is exemplary in `pm-tab-focus.png`**: the status select’s
  outline is thick, petrol, and unmissable at screenshot scale.
- **Announcements are visible UI, not just ARIA**: green status lines appear in
  both desktop and mobile frames with plain-language consequences.
- **Selected project is never colour-alone**: rail item carries ground + left tick
  + bold name + count text; status words appear in headings, counts, and selects.
- **Mobile toolbar stack is disciplined**: full-width search/select/button rows in
  brief order, Menu target visibly ≥44px in the top bar.

---

## 5. Brief §9 measurable criteria — screenshot-evidence mapping

| Brief §9 item | Screenshot evidence | Status |
|---|---|---|
| 1. Console errors | Not screenshot-measurable; QA PASS (favicon only) taken as given | PASS (QA) |
| 2. No h-scroll 320/375/768/1280 | 375 frame shows no visible clipping; numeric scrollWidth NOT_TESTED; 320/768 not captured | **PARTIAL / UNMEASURABLE** |
| 3. Real-app, no dead controls | Resulting states consistent (created task, announcements, counts) pictured; behaviour itself QA PASS | PASS (QA + pictured results) |
| 4. Rail collapse matrix | ≥1024 full rail pictured ✓ (status-text/progress-rule items superseded/absent — §1, PM-M7); <768 topbar + Menu + Project select pictured ✓; 768 icon rail + drawer-open **not captured** | PARTIAL |
| 5. Keyboard + visible focus, no focus-to-body | `pm-tab-focus.png` shows focus outline at Tab 9; full walk QA PASS | PASS (QA + pictured) |
| 6. Measured contrast (all named pairs) | **UNMEASURABLE-from-screenshots**; QA §3.7 NOT_TESTED | **NOT_TESTED — gate** |
| 7. Validation (inline error, `aria-invalid`, describedby, focus) | Not pictured; QA PASS at snapshot level, describedby attribute NOT_TESTED | PASS (QA, partial) |
| 8. All data states screenshot-able | Empty-no-projects ✓ pictured; No-results ✓ pictured; per-column empty ✓; **Loading, Error-load, Error-save not pictured** (QA NOT_TESTED) | PARTIAL |
| 9. Count consistency | Pictured consistent in all desktop frames (§4) | PASS (visual) |
| 10. Touch ≥44px, reduced-motion, 200% zoom | **UNMEASURABLE-from-screenshots** (buttons *look* ≥44px; nothing more can be claimed) | **NOT_TESTED — gate** |
| 11. Prohibitions audit | No gradients/glass/shadows visible ✓; ruled-board intent partially violated by nested cards (PM-M2); external fonts/libs code-level, not screenshot-measurable | PARTIAL |

Contract §7.2 (A16) mapping: Loading — NOT_TESTED; Empty “No projects yet” ✓
pictured; distinct no-results ✓ pictured; Error + Retry — NOT_TESTED; labelled
controls ✓ (QA snapshots + visible labels, PM-M1 notwithstanding); ≤720px stacking
at 375 ✓ pictured for header/toolbar, board below fold unevidenced.

---

## 6. Verdicts

| Aspect | Verdict |
|---|---|
| Layout / composition | ACCEPT-WITH-FIXES (PM-M1, PM-M2, PM-M6) |
| Typography / hierarchy | ACCEPT-WITH-FIXES (PM-M4) |
| Colour (harmony only; contrast unmeasured) | ACCEPT* (*pending §9.6 measurement) |
| Spacing | ACCEPT-WITH-FIXES (PM-M1/PM-M2 byproducts) |
| Components / states visible | ACCEPT-WITH-FIXES (PM-M3; Loading/Error not evidenced) |
| Responsive | ACCEPT-WITH-FIXES (PM-M6; 320/768/board-at-mobile unevidenced) |
| Distinctiveness (SUBJECTIVE, creative-director) | ACCEPT-WITH-FIXES (PM-M2 dilutes ledger tells) |
| **Overall** | **ACCEPT-WITH-FIXES** |

**Overall ACCEPT-WITH-FIXES**, must-fix: **PM-M1** (task-card label overlapped by
select, desktop), **PM-M2** (nested bordered cards vs briefed ruled rows, desktop
board), **PM-M3** (disabled Edit project indistinguishable, empty desktop),
**PM-M4** (“1 tasks” pluralization, all views), **PM-M5** (rail search placeholder
clipped, desktop), **PM-M6** (mobile Project select not full-width, 375px),
**PM-M7** (rail progress track not visible at 0%, desktop).

REJECT is not warranted: the contract-conformant build delivers the app, QA
interactions PASS, pictured states are distinct and count-consistent, and the
Blocked-drop variance is clean and contract-backed (§1). ACCEPT outright is also
not warranted while PM-M1–M3 stand in captured evidence and §9.6/§9.10
measurements plus Loading/Error/768/320 captures remain NOT_TESTED gates —
unmeasured must-pass items cannot be waived by screenshot appeal, per rubric.

Recommended bounded correction: PM-M1 (wrap card controls), PM-M2 (ruled rows,
square), PM-M3 (disabled treatment), PM-M4–M7 (copy/width/track one-liners) —
all local CSS/copy fixes, no behaviour change; then re-shoot desktop board +
empty states at 100%, mobile full-page (board in frame), 768 and 320 frames,
Loading/Error states, and run the §9.6 contrast script. No interaction
re-verification needed unless fixes touch behaviour. Also amend PM_BRIEF per §1
so the superseded Blocked/priority/assignee/status-chip criteria stop shadowing
§9.
