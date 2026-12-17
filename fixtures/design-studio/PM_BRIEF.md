# BRIEF — Northlight Projects (Project-Management Dashboard Fixture)

Post-release benchmark, DEEP mode step 1 (design direction, concurrent with
architecture). Canonical standard: `docs/DESIGN_STUDIO.md`.
Style baseline: `briefs/BRIEF_DASHBOARD.md` + `briefs/BRIEF_MARKETING.md`
(same Northlight family, denser working register). This brief is the build
contract for `frontend-specialist`; QA acceptance criteria are §9.
Ambiguity that blocks implementation → escalate BLOCKED, do not invent
product behaviour.

Status gate: §4 direction is a **subjective decision** (labelled there) and
needs Factory Director / user approval before the frontend build step.
Architecture (data shape, persistence, any API) is being decided concurrently
and is **not** fixed by this brief (§10) — the visual/interaction states
below are specified so they hold regardless of that decision.

Product (fictional, disposable fixture, but a *real working app* in-fixture —
no dead controls): **Northlight Projects** — project list / create / edit,
a task board per project, task + project status updates, and search/filter
over tasks. All data is fictional fixture data held in demo state unless the
concurrent architecture decision specifies otherwise.

---

## 1. Audience, jobs-to-be-done, business goal

### Audience

**Small project team members (2–10 people) coordinating their own work** —
the same calm Northlight world as the Phase 7 fixtures, now as a working
tool rather than a read-only dashboard. Expert, daily, keyboard-heavy users
who scan boards rather than read them; secondary use on a phone between
meetings (status check / one status change, not full project setup).
Density is acceptable; motion, decoration, and colour-coding theatre are not.

### Jobs-to-be-done

1. *"What projects do I have, and which need attention?"* → project rail
   with status text + progress per project, scannable at a glance.
2. *"Add a project and start tracking it, without a wizard."* → one-button
   create with a short form (name required, rest optional).
3. *"What's on, what's stuck, what's done in this project?"* → task board
   grouped by status (To do / In progress / Blocked / Done) with counts.
4. *"Update a task's status fast, by keyboard, from anywhere on the board."*
   → a real status control on every task card (not drag-only).
5. *"Find the task about X / assigned to Y / due soon."* → search + status/
   priority filters with a visible result count and a working clear.
6. *"Fix a project's name/status/dates without losing my place."* → edit
   form in-flow; cancel returns focus to where the user was.

### Business/functional goal (fixture)

One screen (plus forms) completes JTBD1–6 with demo data: a user can
create a project, add/edit tasks in it, move tasks between statuses,
change a project status, and search/filter the board — entirely by
keyboard, at 320px as well as 1280px, with every state (loading / empty /
error) reachable and honest. Success is measured by §9, not by claim.

Out of scope (do not invent): accounts/auth, multi-user presence/comments,
file attachments, time tracking, drag-and-drop as the *only* move method,
notifications, calendar/Gantt views, real persistence beyond what the
architecture step decides, any backend endpoint (no contract assumed here).

---

## 2. Functional requirements (regions, in order)

Desktop-first app shell (`nav` rail + `main`), single-page fixture with
in-page view switching (no fake routing — nav items switch the visible
region or anchor to it, and must do that visibly).

| # | Region | Required content | Behaviour |
|---|---|---|---|
| 1 | Project rail (left, `nav aria-label="Projects"`) | Wordmark; "New project" primary button; project list — each item: project name, status **text** (`Not started` / `Active` / `On hold` / `Completed`), progress rule + text ("4 of 10 tasks done", `40%`), due date if set (mono). Footer line: fixture note. | Selecting a project loads it in `main` (`aria-current="true"` on the item; selection announced via `role="status"` summary, §7). Rail list scrolls independently at desktop; it is never a dead list. "New project" opens the create form (§2.6). |
| 2 | Main header | `h1` = selected project name; project status chip (text + tint, §5.1); project meta line (due date, task counts by status in text); "Edit project" button. | `h1` updates on project change (focus is *not* stolen on rail selection — status summary announces instead). |
| 3 | Toolbar | Search input (labelled "Search tasks", filters by title + assignee within the selected project); Status filter (All / To do / In progress / Blocked / Done); Priority filter (All / Low / Medium / High); result count line (`role="status"`: "Showing 3 of 12 tasks"); "Clear filters" button (visible only/enabled only when a filter is active); "New task" primary button. | Every control works on fixture data and updates the board + count immediately. Search is case-insensitive substring; filters combine (AND). No fake sort control (if sort is added it must work — not required). |
| 4 | Summary strip | One joined ruled strip (Phase 7 dashboard pattern): To do / In progress / Blocked / Done counts for the selected project, each labelled in text with a count (tabular). | Counts reflect *unfiltered* project totals; toolbar count (§3) reflects the filtered view. The two must never contradict — QA spot-checks both. |
| 5 | Task board | Four ruled columns (§4): **To do**, **In progress**, **Blocked**, **Done** — heading (text + count), task list per column. Task card (§8): title, priority badge (text), assignee (text/initials + name in `aria-label`), due date if set (mono, "Overdue" text word if past — never colour alone), status control, Edit button. | Status control per card: a labelled `<select>` ("Status for \<title\>") **and/or** move buttons — one real control minimum, keyboard-operable; changing it moves the card to the matching column, updates counts, and announces "Task \<title\> moved to \<status\>" via `role="status"` without moving focus. Drag-and-drop, if the builder adds it, is an enhancement only and must not be the sole path. |
| 6 | Forms (create/edit project, create/edit task) | Project form: Name (required), Status (select), Description (optional, textarea), Due date (optional, date input). Task form: Title (required), Status (select), Priority (select), Assignee (text, optional), Due date (optional). Inline panel in `main`, above the board — **not** a modal (no focus trap to manage; panel heading receives focus on open). | Save validates: empty required field → inline error text linked by `aria-describedby`, `aria-invalid="true"`, focus to first invalid field, entered values retained. Valid save → `role="status"` confirmation ("Project created: \<name\>" / "Task updated: \<title\>"), panel closes, **focus returns to the invoking button** (New project / Edit project / New task / the card's Edit). Cancel does the same return, discarding edits. Editing a project keeps its tasks; renaming updates rail + `h1` together. |
| 7 | Fixture state demo | Clearly-labelled test panel, visually distinct (dashed border, "Fixture states — not product UI" caption), as in Phase 7 dashboard: Normal / Loading / Empty / Error for the board+summary region. | Exists so QA can reach every state (§8). Not product UI; labelled as a test control for AT. |

Fixture seed data (builder creates; fictional): ≥3 projects in different
statuses (one `Completed`, one `On hold`), selected project `Active` with
≥8 tasks spread across all four statuses, ≥1 `High` priority, ≥1 overdue,
≥1 with no assignee/due date (absence states must render cleanly).

---

## 3. Named professional references (borrow / avoid)

1. **Linear — linear.app (issues/board register)**
   *Borrow:* restrained density, hairline rules, small tabular type,
   keyboard confidence, one accent used sparingly, instant-feeling status
   changes with a confirmation, not a celebration.
   *Avoid:* Linear's dark shell and shortcut-badge chrome; no fake
   `⌘K`-style hints unless they work in-fixture. Northlight stays on the
   light paper family (§5).

2. **GitHub Projects — github.com/projects (board/table status model)**
   *Borrow:* explicit status vocabulary as data (a status is a field you
   set, shown as text on the item), draft-vs-status honesty, filters that
   visibly narrow the board with a count, board + list both showing the
   same underlying tasks.
   *Avoid:* repository chrome (avatars, repo nav, notification clutter)
   and hover-only card actions — every action here is a visible, labelled
   control reachable by Tab.

3. **Basecamp — basecamp.com (project home / to-dos register)**
   *Borrow:* plain-language calm ("what's on, what's stuck"), projects as
   a short named list rather than a card-mosaic dashboard, to-dos as
   checkable text rows instead of sticky-note theatre.
   *Avoid:* Basecamp's all-in-one sprawl (chat, camps, pings) — this
   fixture is projects + tasks only; no message/activity feed content is
   invented.

Rejected pattern: generic colourful kanban template (saturated column
washes, tilted sticky cards, drop shadows, drag-shadows as the interaction
model) and the purple-gradient admin shell — both prohibited defaults in
`DESIGN_STUDIO.md` and off-brand for the paper family.

---

## 4. Chosen direction + rationale; rejected alternative

### Chosen: "The project ledger" — ruled board on paper **(SUBJECTIVE — approval gate)**

> **Subjective decision, labelled as such:** the visual direction below is
> a creative-director judgement call, not a measured result. Per
> `DESIGN_STUDIO.md` workflow step 3, consequential/subjective direction
> choices are gated on **Factory Director / user approval** before the
> frontend build. If the director/user picks otherwise, §5 tokens may be
> re-pointed without changing §7/§9 structure.

Light paper ground continues from both Phase 7 briefs, at dashboard density.
The board is **four ruled ledger columns** — shared hairline borders, flat
surfaces, no per-card shadows or gaps-as-decoration — where each column is
headed by a 3px flat status tick + status word + count, and task cards are
ruled rows inside the column (title, badges, meta, controls), not floating
cards. The project rail is a ruled contents index (name, status text, thin
progress rule with "n of m tasks done" text) — a contents page, not a card
mosaic. Project/task status is everywhere *text first, tint second*.

Rationale: rules + tabular counts read as a kept ledger (Northlight's
established metaphor — marketing "index", dashboard "ops ledger", now the
working board), stay screenshot-stable for QA, survive 320px stacking
better than floating cards, and keep the one-accent discipline. Status
moves are comprehensible by keyboard + announcement, not drag physics.

### Rejected alternative: "Studio wall" playful kanban **(also subjective)**

Soft tinted columns, rounded lifted cards, avatars, drag-first movement.
Rejected because: (a) card shadows/tints invite the prohibited
glass/gradient drift and fight the flat paper family; (b) drag-first is an
accessibility and screenshot-stability liability for a fixture that must be
fully keyboard-operable and QA-capturable in fixed states; (c) saturated
column washes encode status by colour alone unless text is duplicated
anyway — at which point the tint is decoration without information.
Trade-off accepted: less "fun product" theatre — mitigated by the progress
rules, status ticks, and tabular counts carrying the visual interest.

---

## 5. Design tokens (concrete values; shared family with Phase 7)

Dependency-free: system stacks only, no webfonts, no UI/animation libraries
(`DESIGN_STUDIO.md` upstream audit). Same hues as `BRIEF_DASHBOARD.md §5`;
PM-specific additions marked †. Contrast values are **targets QA measures**
(§9) — not claimed as already measured.

### 5.1 Colour

| Token | Value | Use | Contrast intent (QA measures, §9) |
|---|---|---|---|
| `--paper` | `#F4F2EC` | App ground | — |
| `--surface` | `#FFFFFF` | Panels, columns, cards, inputs | — |
| `--ink` | `#16202E` | Primary text, headings, rail ground | ≥7:1 on `--paper`/`--surface` (target ≥12:1 ink-on-paper) |
| `--ink-2` | `#3D4A5C` | Secondary text, meta, captions | ≥4.5:1 on `--paper`/`--surface` (target ≥7:1) |
| `--muted` | `#52627A` | Timestamps, counts, meta ≥12px only | ≥4.5:1 on `--paper`/`--surface` |
| `--accent` | `#0E4D64` | Primary buttons (white text), links, in-progress tick, focus | White on `--accent` ≥4.5:1 (target ≥7:1); `--accent` on `--paper`/`--surface` ≥4.5:1 |
| `--accent-strong` | `#0A3A4D` | Primary hover/active | White on it ≥4.5:1 (target ≥7:1) |
| `--accent-soft` | `#E3EEF0` | Selected filter chip ground, in-progress chip ground, row hover alternative | `--ink` on it ≥4.5:1 (target ≥7:1) |
| `--line` | `#D9DED3` | Decorative hairlines (rules between rows/cards) | Decorative only — never sole carrier of meaning |
| `--line-strong` | `#738077` | Panel/column borders, input borders | ≥3:1 vs `--paper` and `--surface` |
| `--rail` † | `#16202E` (= `--ink`) | Project rail ground; rail text `#FFFFFF`, secondary `#C7D2DC` | White on `--rail` ≥4.5:1 (target ≥7:1); `#C7D2DC` on `--rail` ≥4.5:1 |
| `--rail-hover` † | `#22344A` | Rail item hover / selected ground | White on it ≥4.5:1; selected item also has tick + weight + `aria-current` (never colour alone) |
| `--todo-soft` † | `#EEF0EA` | To-do status chip ground | `--ink-2` on it ≥4.5:1 |
| `--good` | `#256B3A` | Done tick/chip text, success text | ≥4.5:1 on `--surface`; `--ink` on `--good-soft` ≥4.5:1 |
| `--good-soft` † | `#E6F0E8` | Done chip ground | `--good` on it ≥4.5:1 |
| `--bad` | `#A4262C` | Blocked tick/chip text, error text, High priority text | ≥4.5:1 on `--surface`; `--ink` on `--bad-soft` ≥4.5:1 |
| `--bad-soft` † | `#F7E8E8` | Blocked chip ground, error panel tint | `--bad` on it ≥4.5:1 |
| `--amber` | `#8B5805` | Medium priority text, warning/overdue word | ≥4.5:1 on `--surface` |
| `--disabled-bg` † | `#52627A` (= `--muted`) | Disabled primary button ground (solid, **not** opacity) | White on it ≥4.5:1 |
| `--focus` | `#0E4D64` 3px outline, 2px offset | `:focus-visible` everywhere; on rail/dark grounds use `#FFFFFF` outline | ≥3:1 vs every adjacent ground (`--paper`, `--surface`, `--rail`, `--rail-hover`, `--accent-soft`) |

No gradients anywhere (progress rules and ticks are flat fills), no
glass/translucency, no shadows except the mobile rail drawer
(`0 8px 24px rgba(22,32,46,.18)`, Phase 7 precedent). Status/priority is
never colour alone: every chip/tick/badge carries its word ("Blocked",
"High", "Overdue") as real text.

### 5.2 Typography (sans-only working register; serif stays marketing-only)

- Sans: `-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif`
- Mono/tabular: `ui-monospace,"Cascadia Mono",Consolas,monospace` for dates,
  counts, progress figures; KPI/count values `font-variant-numeric: tabular-nums`.

| Token | Value | Use |
|---|---|---|
| `--text-h1` | `1.375rem/1.25`, 700 | Selected project name |
| `--text-panel` | `1rem/1.35`, 650 | Column headings, panel titles, form headings |
| `--text-body` | `0.875rem/1.5` (14px) | Task titles, body — never below 12px anywhere |
| `--text-small` | `0.8125rem/1.45` (13px) | Meta, assignee, captions, chip text |
| `--text-micro` | `0.75rem`, uppercase, `letter-spacing:.08em`, 600 | Rail section labels, column eyebrow labels |
| `--text-count` | `1.375rem/1.1`, 700, tabular | Summary-strip counts |

Inputs/selects: text ≥16px at mobile widths (use `1rem` for inputs) to
prevent iOS auto-zoom; desktop may use 14px only if the 16px rule is kept
in the ≤767px media query (simpler: 16px everywhere — recommended).

### 5.3 Spacing, layout grid, shape

- Spacing scale (4pt base only): `4, 8, 12, 16, 20, 24, 32, 48` px. No
  off-scale margins/padding/gaps.
- **Layout grid ≥1024px:** rail `272px` + main `1fr`, gap 0 (rail is a
  full-height rail, independently scrollable: `overflow-y:auto` on the
  project list only). Main inner padding `24px`, content `max-width:1200px`.
- Board: `grid-template-columns: repeat(4, 1fr)`, `gap: 16px`; columns are
  ruled panels (`--surface`, 1px `--line-strong`, radius `8px`, internal
  padding `12px`), cards inside are ruled rows separated by 1px `--line`
  (no card shadows, no external margins per card — internal padding only).
- Summary strip: 4 joined segments, shared borders, segment padding
  `12px 16px` (Phase 7 pattern).
- Radii: panels/columns `8px`; buttons/inputs/selects/chips `6px`; task
  cards `0` (ruled rows, square — deliberate ledger signal); progress rule
  `2px` (functional bar shape); no pill buttons.
- Touch targets: every interactive element ≥44px tall (measured), including
  rail items, selects, status controls, card buttons. Density is achieved
  with type/rules, never sub-44px targets.

```css
/* Reference token block (starting point — binding requirement is §9 measured ratios) */
:root{
  --paper:#F4F2EC; --surface:#FFFFFF; --ink:#16202E; --ink-2:#3D4A5C; --muted:#52627A;
  --accent:#0E4D64; --accent-strong:#0A3A4D; --accent-soft:#E3EEF0;
  --line:#D9DED3; --line-strong:#738077;
  --rail:#16202E; --rail-secondary:#C7D2DC; --rail-hover:#22344A;
  --todo-soft:#EEF0EA; --good:#256B3A; --good-soft:#E6F0E8;
  --bad:#A4262C; --bad-soft:#F7E8E8; --amber:#8B5805;
  --disabled-bg:#52627A; --focus:#0E4D64;
  --radius-panel:8px; --radius-control:6px;
  color-scheme: light;
}
```

### 5.4 Motion

CSS transitions on `transform`/`opacity` (+ `background-color` for hover,
as Phase 7) only, **≤200ms ease-out**; no entrance animations, no
card-move FLIP animation, no animated counters/progress (values must be
screenshot-stable). Drawer slide on mobile ≤200ms. `@media
(prefers-reduced-motion: reduce)`: all transitions/animations `none`.
No animation library.

---

## 6. Responsive rules (320 / 768 / 1280 behaviours incl. nav collapse)

Must-pass viewports: **320 / 375 / 768 / 1280** — no horizontal scroll at
any of them (`DESIGN_STUDIO.md` rubric), including board and rail.

| Viewport | Rail / nav | Main + board |
|---|---|---|
| **≥1024px (incl. 1280)** | Full rail `272px`: wordmark, New project, labelled project list (name, status text, progress rule + "n of m" text, due date), footer note. Selected item: `aria-current` + tick + weight. | Header, toolbar (search + 2 filters + count + New task), summary strip joined 4-across, board 4 columns across. |
| **768–1023px (incl. 768)** | **Icon rail `64px`** (Phase 7 pattern): wordmark mark only, New project = icon button with `aria-label="New project"`, nav icons with `aria-label`s; project *names* are not crammed into 64px — project switching moves to a labelled **`Project` `<select>`** in the main header (real control, ≥44px, shows selected project + status text in the header meta line). Rail project list is visually hidden at this width only because the select replaces it; both must stay in sync. | Toolbar wraps (search full row, filters + New task second row). Summary strip 2×2 joined. Board **2×2 columns** (To do / In progress row 1, Blocked / Done row 2). |
| **<768px (incl. 320/375)** | **Top bar** (Phase 7 pattern): wordmark + "Menu" button (`aria-expanded`, `aria-controls`, ≥44px) toggling the rail as overlay drawer (focus into drawer on open, `Esc` closes + focus returns to Menu, scrim click closes). Project switching: the labelled `Project` `<select>` in header (same as 768 rule) — visible at all <1024 widths so switching never depends on opening the drawer. | `Project` select full-width; toolbar stacked (search, status filter, priority filter, count, Clear, New task full-width rows); summary strip 1 column at ≤480, 2×2 at 481–767; board **1 column stacked** (each status a full-width ruled section, heading + count sticky-less). Panel padding `16px`. |
| **320px** | Top bar compact; Menu target stays ≥44px; drawer `max-width:84vw`. | No fixed-width element exceeds viewport; select/input text 16px; task card controls wrap (status select full row, Edit beside/below) — never clipped. |

Headline rule preserved from Phase 7: icon-rail and drawer states are
verified with accessible names present in the DOM (`aria-label`s), never
hover-only/`title`-only labels.

---

## 7. Accessibility criteria

- Landmarks: rail `nav aria-label="Projects"`, `main`, forms as labelled
  `section`/`form`; skip link "Skip to content" first focusable.
- Project selection: rail items are real buttons/links with
  `aria-current="true"` on the selected project (plus tick + weight +
  progress text — never colour alone). Header `<select>` (≤1023px) is
  `<label for>`-labelled "Project" and syncs with rail selection.
- Board: each column is a labelled region (`aria-labelledby` on its
  heading, heading includes count text: "Blocked (2)"). Column empty state
  is real text ("No blocked tasks."), not a blank panel. No horizontal
  scroll is used to reach columns at any width (§6 stacking).
- Task cards: `<article>` (or labelled `li`) per task; status `<select>`
  has an accessible name containing the task title; Edit button likewise
  ("Edit task: \<title\>"). Assignee initials, if shown, include the full
  name in the accessible name/text — never initials alone for meaning.
  Overdue = word "Overdue" + date text (colour is redundant only).
- Search/filters: every control `<label>`-labelled (search is never
  placeholder-only); result count is `role="status"` (polite) and updates
  on change; "Clear filters" resets search + both filters, announces
  "Filters cleared — showing all N tasks", and returns focus sensibly
  (to search input only if focus was inside the toolbar — never steals
  focus from the board).
- Forms (§2.6): visible labels; required marked in text ("Name (required)"
  or `required` + error convention — pick one and keep consistent);
  errors via `aria-describedby` + `aria-invalid`, first invalid field
  focused; success via `role="status"`; focus returns to invoker on
  save/cancel. `<dialog>`-trap semantics are *not* used (inline panel).
- Status changes: announcement (§2.5), focus stays on the control the user
  used (if the card leaves the DOM/column, focus moves to the moved card's
  status control in its new column — implementer records the chosen
  behaviour; losing focus to `<body>` is a FAIL).
- Focus visible: 3px `--focus` outline + 2px offset on light grounds; on
  rail/drawer dark grounds the outline is `#FFFFFF` (≥3:1 vs `--rail`).
  `outline:none` forbidden without replacement. Focus is never clipped by
  rail/column overflow.
- Loading: region `aria-busy="true"` + `role="status"` "Loading project
  data"; skeleton blocks `aria-hidden`, static (no shimmer — Phase 7 rule).
- Error: `role="alert"` message + working Retry (→ Normal). Save errors
  keep entered values (§2.6).
- Colour never sole carrier: status, priority, overdue, selected project,
  progress (bar **plus** "n of m" text) all carry words/numbers.
- Reduced motion (§5.4); 200% zoom survives (relative units, §6 stacking —
  200% at desktop ≈ the <768 layout, which must remain fully usable);
  forced-colours: native selects/inputs keep semantics; ticks/progress
  bars are decorative duplicates of text already present.

---

## 8. Component & state inventory

### Components

| Component | States (all required where applicable) |
|---|---|
| Rail project item | default / hover (`--rail-hover`) / focus-visible (white outline) / **selected** (`aria-current`, 3px `--accent-soft` tick, weight 650, `--rail-hover` ground) / at icon-rail width replaced by header select (§6) |
| `Project` select (≤1023px) | default / hover / focus-visible / disabled (during Loading — `disabled`, see button rule) |
| Primary button (New project / New task / Save / Retry) | default (`--accent`, white text) / hover (`--accent-strong`) / active (`--accent-strong`, no press-shift) / focus-visible / **disabled** (solid `--disabled-bg`, white text, `disabled` attr — never opacity-only) |
| Secondary button (Edit project / Edit task / Cancel / Retry-secondary) | default (`--surface` + `--line-strong` border, `--ink` text) / hover (`--accent-soft` ground) / active / focus-visible / disabled (as above, `--muted` text on `--surface` — note: disabled text is WCAG-exempt but must still be visibly distinct by ground/border, not opacity alone) |
| Text input / search / date | default / hover (border `--line-strong`→`--ink-2`) / focus-visible (border `--accent` + outline) / invalid (`--bad` border + error text + `aria-invalid`) / disabled / readonly n/a |
| Select (status / priority / project / filters) | default / hover / focus-visible / open (native) / disabled (Loading; or "Clear filters" disabled when no filter active — disabled with reason text nearby, §2.3) |
| Filter chips-or-selects + Clear | unfiltered / active-filter (selected ground `--accent-soft` + `--ink` + 650 + `aria-pressed`/value state) / focus-visible / Clear disabled↔enabled per §2.3 |
| Status chip (project + task) | Not started / Active (`--accent` on `--accent-soft`) / On hold (`--amber` on `--todo-soft`† — measure, §9) / Completed (`--good` on `--good-soft`) / To do (`--ink-2` on `--todo-soft`) / In progress / Blocked (`--bad` on `--bad-soft`) / Done — **word always visible** |
| Priority badge | High (`--bad` text) / Medium (`--amber`) / Low (`--muted`) — word always visible; badge is text on transparent ground with `--line` border, not a filled pill zoo (one sanctioned exception: none — badges stay rectangular text) |
| Board column | normal / empty ("No \<status\> tasks." text) / loading (skeleton, §Data states) / filtered-empty differs from truly-empty (§Data states) |
| Task card | default / hover (row tint `--accent-soft`→ solid `#F0F4F3`† to keep contrast maths simple — specify solid at build) / focus-within (status control focus visible) / **moved** (announced, focus rule §7) / editing (form panel replaces/opens for that task — card itself does not become a fake form) |
| Progress rule (rail item) | flat `--accent` fill on `--line` track + text "n of m tasks done (p%)"; `role="img"`/`aria-label` optional duplicate — text beside it is the accessible source; `0` tasks → "No tasks yet", no bar |
| Summary segment | normal / zero count (shows `0` + "none" wording where the status is empty — no fake emphasis) |
| Fixture-state panel | Normal / Loading / Empty / Error buttons, `aria-pressed`, dashed border + visible "not product UI" caption |

† Build-time solid-value confirmations (hover tint, On-hold chip pairing):
builder picks the solid hex, QA measures it (§9) — the *intent* (≥4.5:1
text on the named ground) is binding, the exact tint is not.

### Data states (reachable via §2.7 fixture panel; each screenshot-able)

| State | Rendering |
|---|---|
| **Normal** | Rail with seeded projects, selected project loaded, summary counts, board with seeded tasks across 4 columns, toolbar live. |
| **Loading** | Skeleton blocks (rail items, summary strip, 4 board columns — panel-shaped, `--line` fill, **static, no shimmer**); header/title skeleton or retained previous title with `aria-busy`; `role="status"` "Loading project data…". Searching/filtering during Loading is disabled, not fake-live. |
| **Empty — no projects** | Rail shows "No projects yet." + New project button remains; `main` shows empty panel: "No project selected." + "Create your first project to start tracking tasks." + New project button. Board/toolbar absent-or-disabled honestly (not decorative-live). |
| **Empty — project, no tasks** | Summary all `0`; each column "No \<status\> tasks."; `main` subline: "Add your first task with New task." Toolbar search disabled-with-reason or returns the no-results state below — pick one, document in build notes. |
| **Empty — filters match nothing** | Distinct copy: "No tasks match your filters." + active-filter summary in text + working "Clear filters" button. Count line reads "Showing 0 of N tasks". |
| **Error — load** | Board/summary region replaced by error panel: "Couldn't load this project." + subline + Retry button (→ Normal). `role="alert"` on first display. Rail remains real. |
| **Error — save** | Form stays open, values retained, inline error summary (`role="alert"`) + field errors (§2.6); Retry = corrected Save (no data loss). |

---

## 9. Acceptance criteria for QA (measurable; must-pass vs subjective)

### Must-pass (objective — any failure = FAIL; subjective PASS cannot override)

1. Zero console errors (favicon 404 excepted and noted).
2. **No horizontal scroll at 320 / 375 / 768 / 1280**, including stacked
   board, toolbar, drawer, and rail (screenshots per viewport).
3. **Real-app behaviour, no dead controls:** create project → appears in
   rail + selected; edit project (rename/status) → rail + `h1` + chip
   update together; new task → appears in the correct column; task status
   change (keyboard) → card moves column, both count sets update,
   announcement fires; search and each filter narrow the board with the
   count line updating; Clear filters restores; edit task saves; cancel
   discards. Any control that does nothing in differing state is a FAIL.
4. Rail collapse verified: ≥1024 full labels + progress text; 768–1023
   icon rail with DOM `aria-label`s **and** working header `Project`
   select in sync with selection; <768 Menu drawer (`aria-expanded`,
   focus in / `Esc` out + focus returns) and header select present.
5. All interactive elements keyboard-operable end-to-end (create project →
   add task → change status → search/filter → edit → save/cancel) with
   visible focus at every stop; focus-management rules (§6/§7) hold —
   focus never falls to `<body>` after any action.
6. **Measured contrast** (script on rendered styles, values reported):
   `--ink`/`--ink-2`/`--muted` on `--paper` and `--surface`;
   white on `--accent`, `--accent-strong`, `--disabled-bg` (all ≥4.5:1);
   `--accent` on `--paper`/`--surface`; `--ink` on `--accent-soft`;
   `--ink-2` on `--todo-soft`; `--good` on `--surface` and `--good-soft`;
   `--bad` on `--surface` and `--bad-soft`; `--amber` on `--surface`;
   `--ink` on `--good-soft`/`--bad-soft` if used as text grounds;
   white + `--rail-secondary` (`#C7D2DC`) on `--rail`, white on
   `--rail-hover`; `--line-strong` ≥3:1 vs `--paper`/`--surface`;
   `--focus` ≥3:1 vs `--paper`, `--surface`, `--accent-soft`, `--rail`
   (white outline) — text pairs ≥4.5:1, UI/large ≥3:1, numbers recorded,
   not intentions.
7. Validation: empty project name / empty task title → inline error +
   `aria-invalid` + `aria-describedby` + focus to field, values retained;
   valid save → status confirmation; overdue shows the word "Overdue".
8. All data states (§8 table) reachable via the fixture panel and
   screenshot: Normal / Loading (`aria-busy`, static skeletons) / Empty×3
   (no-projects, no-tasks, no-filter-matches — copies distinct) / Error
   load (`role="alert"` + Retry→Normal) / Error save (values retained).
9. Counts consistent: unfiltered summary strip == board column counts ==
   rail "n of m" denominators; filtered count line == visible cards.
   Spot-check in Normal and after one status move + one filter.
10. Touch targets ≥44px measured (rail items, selects, status controls,
    card buttons, Menu, drawer items); `prefers-reduced-motion` disables
    all transitions (emulated check recorded); 200% zoom usable.
11. Prohibitions audit: no gradients, no glass, no card shadows (drawer
    excepted), no floating-card board (ruled columns verified in
    screenshot/DOM), no external fonts/libs, no entrance/MOVE animations
    (two captures 1s apart identical outside the clock, if any).

### Subjective (labelled; critic = creative-director, separate session from builder)

- Direction fit: ruled-ledger board + contents-page rail reads as
  Northlight Projects, not a downloaded kanban/admin template (§4
  anti-template test: joined ruled columns, square ruled cards, progress
  rules with text, paper family — a stock template produces none of these).
- Hierarchy quality: selected project, its status, and the Blocked column
  findable at a glance at 1280 and at 320 (critic-observed task check,
  reported as observation, not a usability metric).
- Family resemblance: clearly the working sibling of the Phase 7
  marketing/dashboard fixtures (same ink/petrol/hairlines), denser register.

### Evidence required

Screenshots: 1280 / 768 / 375 / 320 (Normal), plus Loading, each Empty
state, Error-load, form-validation, focus-visible (rail item, status
select, card button), drawer-open (375), header-select state (768);
contrast measurement output (all §9.6 pairs); console log; keyboard
walkthrough notes. Fixture in `fixtures/` only; all data fictional.

---

## 10. Open items for the concurrent architecture step (not design blockers)

- Data model field names, ID generation, and persistence (in-memory only
  vs `localStorage` vs API) — architecture decides; §2/§8 behaviour states
  above must hold under any of them. If persistence is API-backed, the
  Loading/Error states bind to real fetches; if in-memory, the fixture
  panel (§2.7) remains the state-reachability mechanism either way.
- Multi-project task listing/search scope: this brief fixes search/filter
  scope to *the selected project* (§2.3). Cross-project search would be
  new product behaviour → director decision, out of scope here.
- Drag-and-drop: optional enhancement only (§2.5); the keyboard status
  control is the contracted path regardless of the architecture outcome.
- Direction approval (§4 gate) is the one human gate before build.

## 11. Anti-template distinctiveness decision (summary)

The board is composed as **ruled ledger columns on paper with square,
shadowless ruled task rows, a contents-index project rail carrying flat
progress rules with "n of m" text, and a joined summary strip** — the
working surface of the Northlight paper family, not a kanban template.
Specific tells a template would not produce: (1) cards as ruled rows with
shared hairlines and zero radius/shadow; (2) project rail as a contents
page with per-project progress rules; (3) status carried by word + 3px
tick + count, never by column colour wash; (4) no drag-shadow interaction
model — status is a labelled field change with an announcement.

---

## Amendment — Superseded by contract (Phase 11, 2026-12-16)

> Appended 2026-12-16 per Factory Director follow-up to the Phase 11 step 5
> critique (`fixtures/design-studio/PM_CRITIQUE.md` §1). **The original brief
> text above is intentionally left intact** — this section records which of
> its requirements the concurrent API contract superseded, so future QA does
> not fail a contract-conformant build against dead criteria. Nothing below
> rewrites history; where this amendment and the sections above conflict on
> the listed items, this amendment (and the contract it cites) governs.

### Superseded items

The following brief requirements are **superseded by
`fixtures/phase4/architecture/PM_API_CONTRACT.md` §2.2**, whose task status
enum is exactly `todo | in-progress | done` (case-sensitive), with all
transitions allowed (any → any, including same → same; contract §4.3):

1. **Blocked status / fourth board column** — brief §§1 (JTBD3), 2.3 (status
   filter incl. Blocked), 2.5 (four columns), 4 (four ruled ledger columns),
   5.1 (`--bad` Blocked tick/chip), 6 (2×2 board incl. Blocked row), 8
   (Blocked chip state, "No blocked tasks."), 9 (four-status counts). There
   is no Blocked value in the contract enum; the board, summary strip and
   status filter carry **three** statuses: To do / In progress / Done.
   “What’s stuck” (JTBD3) is therefore no longer directly answerable — a
   product-scope consequence owned by the architecture decision, recorded
   here rather than silently dropped.
2. **Priority filter and priority badges** — brief §§2.3 (Priority filter),
   2.5/2.6/8 (priority badge states High/Medium/Low, `--amber`/`--bad`
   priority text). The contract task shape has no priority field; no
   priority control or badge is required or expected.
3. **Assignee** — brief §§2.5/2.6/8 (assignee text/initials, task-form
   Assignee field). The contract task shape has no assignee field; search
   scope is title + description only (contract §4.4), not assignee.
4. **Project status chip/text and project due dates** — brief §§2.1 (rail
   item status text + due date), 2.2 (header status chip), 2.6 (project
   Status select, Due date field), 8 (project status chip states
   Not started/Active/On hold/Completed). The contract project shape
   (`id`, `name`, `description`, timestamps, derived `taskCounts`) carries
   no status or due-date field; the rendered rail/header therefore show
   name, description/counts and progress text only. Related brief criteria
   in §9 that reference a project status chip or task priority/assignee/
   overdue fields are likewise superseded on those points.

The step 5 critique judged this variance **acceptable in the rendered
result**: the three-status board is internally consistent (header counts =
summary strip = column counts, filtered count separate), with no
contradictory remnants of the superseded items. Status remaining a real,
labelled, keyboard-operable field change with announcement (brief §§2.5/7)
is unaffected — only its value set changed.

### Explicitly NOT superseded — still brief requirements

- **768–1023px icon-rail behaviour** (brief §6: 64px icon rail with DOM
  `aria-label`s, header `Project` select in sync with rail selection,
  summary 2×2, board 2×2) and **320px behaviour** (brief §6: compact top
  bar, ≥44px Menu target, drawer `max-width:84vw`, 16px input text, no
  clipped controls) **remain requirements of this brief**. They were
  simply *unmeasured in the critique screenshots* (320/768 widths not
  visited; QA NOT_TESTED) — absence from the critique evidence is not a
  waiver. They bind the next build/QA round at those viewports.
- All other brief requirements stand, including tokens (§5, minus the
  colour pairings that existed only for Blocked/priority/on-hold chips),
  accessibility (§7), component/state inventory (§8, minus superseded
  rows above), responsive rules for 375/1280, and the surviving §9
  must-pass criteria in `PM_CRITIQUE.md` §5’s mapping (notably the still-
  open gates: §9.6 measured contrast, §9.10 touch targets/reduced-motion/
  zoom, numeric no-h-scroll at 320/375/768/1280, Loading/Error captures).
