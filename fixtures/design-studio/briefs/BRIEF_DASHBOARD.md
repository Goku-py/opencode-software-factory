# BRIEF — Northlight Notes Analytics Dashboard (Functional Fixture)

Phase 7 Design Studio, steps 1–4. Canonical standard: `docs/DESIGN_STUDIO.md`.
Sibling brief: `BRIEF_MARKETING.md` (shared palette family, denser register).
This brief is the build contract for `frontend-specialist`; QA criteria §9.
Ambiguity that blocks implementation → escalate BLOCKED, do not invent
product behaviour.

Product (fictional, disposable fixture): the **internal operations
dashboard for the Northlight Notes service** — the same calm, privacy-first
notes product as the marketing fixture. The dashboard itself honours the
product's privacy stance: it shows **metadata only** (counts, event types,
device classes). It never displays note content, email addresses, or raw
user identifiers.

---

## 1. Audience, jobs-to-be-done, business goal

### Audience
**Team ops** (the small Northlight team: founder/support + one engineer,
rotating an on-call-ish "check the numbers this morning" duty). Expert,
daily, desktop-first users who scan rather than read; keyboard-heavy;
will tolerate density that the marketing page must not have. Secondary:
the founder weekly review (same view, weekly cadence, range = 30 days).

### Jobs-to-be-done
1. *"Is the service healthy this week, at a glance?"* → KPI strip + range.
2. *"Did anything unusual happen?"* → recent-activity table (event type,
   pseudonymous ID, device class, timestamp) — no content, ever.
3. *"Are people actually writing?"* → bar chart of notes-created per day.
4. *"Tune my own alerts/digest without creating a privacy problem"* →
   settings toggles (notifications, weekly digest, crash-report opt-in —
   default **off**, consistent with the privacy brand).

### Business/functional goal (fixture)
One screen answers J1–J3 without interaction; J4 is operable and honest
(toggles change state + persist to demo state only). Success = an ops user
reaches the anomaly, the chart value, and every setting by keyboard alone,
at 320px as well as desktop (sidebar rules §6).

---

## 2. Functional requirements (regions, in order)

Desktop-first single view (`header` topbar + `nav` sidebar + `main`):

| # | Region | Required content | Behaviour |
|---|---|---|---|
| 1 | Sidebar nav | Wordmark (compact), nav items: Overview (active), Activity, Notes volume, Settings; workspace label "Northlight Ops"; at bottom: fixture-state selector is **not** here (see §8) | Active item marked `aria-current="page"`; items are links (fixture: anchors to sections on the same page or `#` with sections present — no dead fake routing that navigates nowhere silently; prefer same-page anchors to `#overview/#activity/#chart/#settings`) |
| 2 | Topbar | Page title `h1` "Overview"; date-range segmented control `7d / 30d / 90d` (real buttons, `aria-pressed`); "Last updated" timestamp (mono); Refresh button | Segmented change updates KPI values + chart (demo JS swaps fixture datasets; values must visibly change or the control is fake — see §8). |
| 3 | KPI strip | 4 KPIs as **joined ruled panels** (one bordered strip divided by hairlines — not 4 floating cards): Weekly active writers `1,248` `+4.2% vs prior 7d`; New notebooks `86` `+9`; Notes synced `12,904` `+2.1%`; Crash-free sessions `99.8%` `−0.1pt` (delta chip styling per sign + label text, never colour alone) | Each KPI: label (small caps), value (tabular numbers), delta with direction word/arrow `aria-hidden` + sr text. |
| 4 | Bar chart | "Notes created per day" — 7 bars (Mon–Sun) for 7d dataset; y-axis ticks 0/50/100/150; bar value labels on max bar always, others on hover/focus; chart title + one-line summary (`<p>` adjacent, also the accessible description) | Bars focusable (`tabindex="0"`, `role="img"`/`aria-label` per bar: "Tue: 118 notes"); keyboard focus shows same value label as hover. A visually-hidden data table (or `<details>` "Data table") provides exact values. |
| 5 | Recent activity table | Columns: Time (mono, `HH:MM`), Event (`note.created`, `sync.completed`, `note.exported`, `app.crash_reported`), Pseudonymous ID (`u_8f3c…`), Device (`macOS`, `Windows`, `Android`, `iOS`) | 8 rows fixture data. Caption describes the data + the privacy rule ("Metadata only — note content is never shown"). Sorting is **not** required (do not fake sort controls; if sort buttons exist they must work). |
| 6 | Settings panel | 3 toggles (`role="switch"`): Email notifications (on), Weekly digest email (on), Share crash reports (off — privacy default). Each with label + one-line description. | Toggles flip `aria-checked`, persist to a demo state object; a status line (`role="status"`) announces e.g. "Crash reports off — nothing is sent." Toggling must never be colour-only. |
| 7 | Fixture state demo | A clearly-labelled test affordance, visually distinct (dashed border, "Fixture states — not product UI" caption): buttons/select for Normal / Loading / Empty / Error that switch the main region's data state | Product UI must not ship this in a real build; in the fixture it exists so QA can reach every state (§8). Labelled for screen readers as a test control. |

Out of scope: real auth, real data/endpoints, pagination, user search,
export-to-CSV (if a button exists it must either work in-fixture — e.g.
download a generated CSV blob — or be omitted; no dead buttons).

---

## 3. Named professional references (borrow / avoid)

1. **Linear app (linear.app) — dashboard/shell register**
   *Borrow:* restrained density done well — small type, hairline dividers,
   tabular figures, keyboard confidence, one accent used sparingly.
   Northlight keeps Linear's discipline but in a light paper register.
   *Avoid:* Linear's dark theme and shortcut-badge chrome; our sidebar is
   ink-on-paper family (§5), and no fake keyboard-shortcut hints are shown
   unless they work in the fixture.

2. **Plausible Analytics (plausible.io dashboard)**
   *Borrow:* privacy-aligned analytics as a product virtue — aggregate
   counts, no per-person surveillance UI, plain-language metric labels
   ("Weekly active writers", not engagement jargon). Directly supports
   JTBD2's metadata-only table.
   *Avoid:* Plausible's ultra-minimal single-column sprawl for a page that
   also needs nav + settings; we keep the sidebar shell.

3. **GitHub repository insights / home feed (github.com)**
   *Borrow:* scannable activity lists (verb-first rows: actor, event, time),
   mono timestamps, dense-but-legible table rhythm.
   *Avoid:* avatar/notification clutter and card-per-row feed treatment;
   rows here are ruled table rows, not cards.

Rejected pattern: generic purple-gradient "admin template" (gradient
sidebar, glow KPI cards, glass panels) — prohibited by `DESIGN_STUDIO.md`
defaults and off-brand for a calm paper product.

---

## 4. Chosen direction + rationale; rejected alternative

### Chosen: "The ops ledger" — same paper family, denser and more ruled
Light paper ground continues from the marketing brief, but density
increases: hairline-ruled panels joined into strips, 13–14px table type,
tabular numerals, an ink sidebar rail with a single petrol tick for the
active item. **Distinctive compositional decision (anti-template):** the
KPI "cards" are segments of one ruled ledger strip (shared borders, no
gaps, no shadows), the chart sits on notebook rule lines (horizontal
gridlines only, aligned to ticks), and the activity table's privacy rule
is printed as its caption. A stock admin template (floating shadow cards
on grey) would not produce any of these.

Rationale: rules + tabular numbers read as "ledger/ops" in a calm register
and make the sibling relationship with the marketing page unmistakable
(same ink, same petrol accent, same hairlines) while signalling "internal
tool, not marketing". Joined panels also survive narrow widths better
(stack into 2×2 then 1-col) than floating cards with fixed gaps.

### Rejected alternative: "Dark ops console" (near-black shell, neon accent, dense neon chart)
Considered for "serious tool" signalling; rejected because (a) it breaks
the shared palette family requirement with the marketing brief and the
calm/paper brand; (b) dark shells invite gradient/glow decoration
(prohibited defaults); (c) light paper with ink rules achieves the same
scannability with better print/screenshot legibility for QA evidence.
Trade-off accepted: less "developer-console" theatre — mitigated by mono
timestamps, tabular figures, and the ink sidebar rail.

---

## 5. Design tokens (concrete; shared family with marketing brief)

### 5.1 Colour (marketing tokens reused; dashboard-specific additions marked †)

| Token | Value | Use | Contrast intent (QA measures, §9) |
|---|---|---|---|
| `--paper` † | `#F4F2EC` | App ground (slightly deeper than marketing `--paper #FBF9F4` so white panels separate) | — |
| `--surface` | `#FFFFFF` | Panels, table, chart ground | — |
| `--ink` | `#16202E` | Text, sidebar ground † | ≥12:1 on `--paper` (target) |
| `--ink-2` | `#3D4A5C` | Secondary text | ≥7:1 on `--paper`/`--surface` |
| `--muted` | `#52627A` | Axis labels, timestamps ≥12px only† | ≥4.5:1 on `--surface` |
| `--accent` | `#0E4D64` | Active nav tick, chart bars, primary buttons (white text), focus ring | White on `--accent` ≥7:1 |
| `--accent-strong` | `#0A3A4D` | Hover/active | ≥7:1 with white |
| `--accent-soft` | `#E3EEF0` | Hover row tint, selected segment ground | `--ink` on it ≥7:1 |
| `--line` | `#D9DED3` | Panel borders, row rules | Decorative; essential boundaries use `--line-strong` |
| `--line-strong` | `#8A9A8F` | Panel outer border, input borders | ≥3:1 vs `--paper` |
| `--sidebar-ink` † | `#16202E` (same as `--ink`) | Sidebar ground; sidebar text `#FFFFFF`, secondary `#C7D2DC` | White on it ≥7:1; `#C7D2DC` on it ≥4.5:1 (measure) |
| `--good` | `#256B3A` | Positive delta text | ≥4.5:1 on `--surface` |
| `--bad` | `#A4262C` | Negative delta / error text | ≥4.5:1 on `--surface` |
| `--amber` | `#9A6206` | Warning delta label text only | ≥4.5:1 on `--surface` |
| `--focus` | `#0E4D64` 3px outline + paper offset | Focus indicator | ≥3:1 vs adjacent |

No gradients (chart bars are flat `--accent`; max bar may use `--ink` fill —
flat, no gradient), no glass/translucency, no panel shadows except the
mobile nav drawer (`0 8px 24px rgba(22,32,46,.18)`), mirroring marketing.

### 5.2 Typography (sans-only register; serif reserved for marketing)

- Sans: `-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif`
- Mono/tabular: `ui-monospace,"Cascadia Mono",Consolas,monospace` for
  timestamps, IDs, axis numbers; KPI values `font-variant-numeric: tabular-nums`.

| Token | Value |
|---|---|
| `--text-h1` (page title) | `1.375rem/1.25`, weight 700 |
| `--text-panel` | `1rem/1.35`, weight 650 |
| `--text-body` | `0.875rem/1.5` (14px) — denser than marketing, never below 12px |
| `--text-small` | `0.8125rem/1.45` (13px) table-adjacent text |
| `--text-micro` | `0.75rem`, uppercase labels, `letter-spacing:.08em` |
| `--text-kpi` | `1.75rem/1.1`, weight 700, tabular |

### 5.3 Spacing / layout / shape

- Spacing scale (4pt base only): `4, 8, 12, 16, 20, 24, 32, 48` px.
- Shell grid ≥1024px: sidebar `232px` + main `1fr` (gap 0 — sidebar is a
  full-height rail); main padding `24px`; content max-width `1200px`.
- KPI strip: 4 columns joined, shared 1px borders, internal padding
  `16px 20px`; chart panel and table panel padding `20px 24px`.
- Radii: panels `8px`; buttons/inputs/segmented `6px`; toggle track pill
  `999px` (functional switch shape — the one sanctioned pill); no other pills.
- Controls: buttons/inputs min-height `36px` visually dense **but hit area
  ≥44px** via padding/`min-height:44px` on touch/pointer contexts — resolve
  by making the control 44px tall with 36px visual inner where needed; never
  ship a <44px target (rubric must-pass overrides density preference).
- Table rows: min-height `44px` (clickable rows if any; static rows may be
  40px visual only if non-interactive — state which in build notes).

### 5.4 Motion

CSS transitions on `transform`/`opacity` only, ≤200ms ease-out; no chart
bar-grow entrance animation (values must be screenshot-stable for QA);
toggle knob `transform: translateX(18px) .15s`; sidebar drawer (mobile)
`transform` slide ≤200ms. `@media (prefers-reduced-motion: reduce)`:
all transitions `none`. No animated counters, no live-ticking timestamps.

---

## 6. Responsive rules (sidebar collapse is the headline behaviour)

| Viewport | Sidebar | Main layout |
|---|---|---|
| ≥1024px | Full rail `232px`, labels visible | KPI strip 4-across; chart + table stacked full-width (table is wide) |
| 768–1023px | **Icon rail `64px`**: labels visually hidden (`sr-only` text still present for AT; icons `aria-hidden`, link has `aria-label`), tooltips **not** required (do not fake hover-only labels — `title` attribute is not an accessible name strategy; use `aria-label` + visible-on-focus label) | KPI strip 2×2; chart full width |
| <768px | **Top bar**: wordmark + "Menu" button (`aria-expanded`, `aria-controls`) toggling a nav drawer (the 232px rail as overlay panel, focus moves into it, `Esc` closes and returns focus to button) | KPI strip 1 column at ≤480, 2 columns 481–767; chart full width, bars min-width touchable; table **transforms to stacked rows** (each row: event as heading-like first line, labeled `data-label` fields beneath) — horizontal scrolling table is prohibited |
| 320px | Top bar compact; logo text may shrink but Menu target stays ≥44px | All panels padding `16px`; no fixed-width element exceeds viewport |

Must-pass viewports: 320 / 375 / 768 / 1280 — no horizontal scroll anywhere
(including the transformed table and the chart SVG, which uses
`viewBox` + `width:100%`).

---

## 7. Accessibility criteria

- Landmarks: sidebar `nav aria-label="Ops"`, `main`, topbar `header` inside
  main flow; skip link "Skip to activity table" optional but a
  "Skip to content" link required.
- Sidebar at icon-rail sizes: every link has an accessible name (visible
  text or `aria-label`); active item = `aria-current="page"` + tick +
  label, never colour alone.
- Segmented range: group with `role="group" aria-label="Date range"`,
  buttons `aria-pressed`; changing range announces new values via a polite
  `role="status"` summary ("Showing last 30 days: 30,104 notes created").
- Chart: `role="img"` + `aria-label` summary on the figure; each bar
  focusable with its own `aria-label` ("Wed 12 June: 124 notes created");
  exact values also in a visually-hidden (or `<details>`) data table.
  Colour never sole encoding: max bar also labelled "Highest" in text.
- Table: proper `<th scope="col/row">`, `<caption>` stating content +
  privacy rule; transformed mobile rows keep header text via CSS
  `attr(data-label)` **and** real text availability for AT (do not rely on
  `content` pseudo-element alone if it hides semantics — acceptable:
  pseudo-element labels are decorative duplication since headers remain in
  DOM; QA to verify AT order by DOM inspection).
- Toggles: native `<button role="switch" aria-checked>` or checkbox +
  switch styling with `aria-checked` synced — keyboard Space/Enter flips;
  visible state text ("On"/"Off") adjacent, not colour-only.
- Focus: `:focus-visible` 3px `--accent` outline + 2px offset everywhere,
  including bars, segmented buttons, row-sized targets, drawer items.
- Loading skeleton: `aria-busy="true"` on region + `role="status"`
  "Loading dashboard data"; skeleton blocks are `aria-hidden`.
- Error state: `role="alert"` message + working "Retry" button returning
  to Normal state (demo wiring, §8).
- Reduced motion per §5.4; 200% zoom survives (relative units).

---

## 8. Component & state inventory

### Components

| Component | Variants / states |
|---|---|
| Sidebar nav item | default / hover (`--accent-soft` tint on light, or `rgba(255,255,255,.08)`→ use solid `#22344A` on ink rail) / focus-visible / active (`aria-current`, 3px `--accent` left tick, `#22344A` ground) / icon-rail (≥768 rule) |
| Segmented range | per-button: unpressed / pressed (`aria-pressed="true"`, `--accent-soft` ground + `--ink` text + 600 weight) / hover / focus-visible |
| KPI panel segment | normal / delta-up (`--good` text + "▲ up" wording) / delta-down (`--bad`) / delta-flat (`--muted` + "no change") — arrow glyph `aria-hidden`, direction word in sr/plain text |
| Bar (chart) | default (`--accent`) / max (`--ink` fill + "Highest" label) / hover (value label appears) / focus (value label + focus ring around bar) / disabled n/a |
| Activity table row | default / hover tint (`--accent-soft` at 40%→ solid `#F0F4F3` to keep contrast maths simple; specify solid) / focus n/a if static — if rows become links in build, all link states + ≥44px apply |
| Toggle switch | off / on (knob translate, track `--accent`) / hover / focus-visible / disabled (if a setting is locked in fixture data: `aria-disabled` + lock note text) |
| Buttons (Refresh, Retry) | default / hover (`--accent-strong`) / focus-visible / active / loading (Refresh shows `aria-busy` + "Refreshing…" text, disabled during) |
| Fixture-state demo panel | Normal / Loading / Empty / Error buttons with `aria-pressed`; dashed `--line-strong` border + "Fixture states — not product UI" caption (visible text) |

### Data states (reachable via §2.7 demo panel; each must be screenshot-able)

| State | Rendering |
|---|---|
| **Normal** | All regions with fixture data (KPIs, 7 bars, 8 activity rows, settings default on/on/off). |
| **Loading** | Skeleton blocks (panel-shaped, `--line` fill, no shimmer animation — static blocks; shimmer would violate reduced-motion discipline) in KPI strip, chart, table; `aria-busy="true"`; status text "Loading dashboard data". Sidebar/topbar remain real. |
| **Empty** | Chart region: "No notes created in this range yet." + subline "New notebooks will appear here once writers start syncing." Table region: "No activity in this range." Empty states are text + ruled panel, no illustration, no emoji. KPI values show `0` / `—` with delta "no data" (not a fake % change). |
| **Error** | Regions replaced by error panel: "Couldn't load dashboard data." + "Your notes are safe — this only affects these statistics." + Retry button (→ Normal). `role="alert"` on first display. |

Range switching (7/30/90d) in Normal state must swap datasets (different
KPI numbers, different bar heights/labels, different status summary) —
three labelled datasets in fixture JS. If the builder cannot wire datasets,
escalate BLOCKED rather than shipping a decorative control.

---

## 9. Acceptance criteria for QA

### Must-pass (objective)
1. Zero console errors (favicon excepted, noted).
2. No horizontal scroll at 320 / 375 / 768 / 1280, **including** mobile
   transformed table and chart SVG (screenshots per viewport).
3. Sidebar behaviour verified: ≥1024 full labels; 768–1023 icon rail with
   accessible names (inspect DOM `aria-label`s); <768 Menu button toggles
   drawer with `aria-expanded`, `Esc` closes + focus returns, focus enters
   drawer on open.
4. All interactive elements keyboard-operable; focus-visible captures for:
   nav item, segmented button, chart bar, toggle, Refresh. No outline-less
   focus anywhere.
5. **Measured contrast** (script on rendered styles): white/`#C7D2DC` on
   `--sidebar-ink`; `--ink`, `--ink-2`, `--muted` on `--paper`/`--surface`;
   white on `--accent`; `--good`/`--bad`/`--amber` delta text on `--surface`
   (≥4.5:1 text, ≥3:1 UI) — report measured values.
6. Range control: 7/30/90 actually change KPI + chart datasets and update
   the `role="status"` summary; `aria-pressed` correct at each step.
7. Chart bars: each reachable by keyboard; focus label == hover label ==
   data-table value (spot-check 3 bars against the `<details>`/sr table).
8. Toggles: Space/Enter flip `aria-checked`; crash-reports toggle default
   **off**; status line text updates; state survives a region re-render in
   demo (or its reset is explicitly documented in build notes).
9. All four data states (Normal/Loading/Empty/Error) reachable via the
   labelled fixture-state panel; Loading has `aria-busy`, Error has
   `role="alert"` + working Retry → Normal; Empty has no fake numbers.
10. Privacy invariant (DOM/content check): no note content, email
    addresses, or full user IDs anywhere in the fixture source or render;
    IDs are pseudonymous truncated form only.
11. Prohibitions audit: no gradients, no glass panels, no floating-card
    KPI layout (joined strip verified in screenshot/DOM), no external
    fonts/libs, no entrance animations (screenshot-stability: two captures
    1s apart identical outside the clock timestamp, if any).
12. Touch targets ≥44px (measured), `prefers-reduced-motion` disables
    transitions (emulated check recorded).

### Subjective (critic: creative-director, separate session from builder)
- Ledger distinctiveness: joined KPI strip + ruled chart + ink rail read
  as Northlight ops, not a downloaded admin template (screenshot critique).
- Density/calibration: scans in <10s for J1 (critic-observed task check,
  reported as observation, not a usability metric claim).
- Family resemblance to marketing brief: same ink/petrol/hairline system,
  clearly the denser sibling.

### Evidence required
Screenshots: 1280 / 768 / 375 / 320 (normal), plus Loading, Empty, Error,
chart-bar-focus, drawer-open (375) captures; contrast measurement output;
console log; keyboard walkthrough notes. Fixture in `fixtures/` only;
all data fictional.
