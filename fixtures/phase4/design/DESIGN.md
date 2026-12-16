# Todo Fixture UI — Design Specification (Phase 4, Flow F2 Step 1)

Status: implementable spec for `frontend-specialist`; verification criteria for `qa-lead`.
Source UI: `fixtures/fullstack-todo/frontend/index.html` (read in full, 223 lines, before writing this spec).
Scope: design only. This spec changes **no** product behaviour, copy, endpoints, element IDs, or JS hooks. Where the current UI and the target below differ, the difference is a styling/layout implementation task for the frontend specialist — not new functionality. Date: 2026-12-16.

---

## 1. Current-state assessment (from the file)

### 1.1 What exists and should be preserved

| Area | Current implementation (verified in source) | Verdict |
|---|---|---|
| Document | `lang="en"`, charset utf-8, viewport meta `width=device-width, initial-scale=1`, `<title>Todos</title>` | Keep. Correct mobile-reflow foundation. |
| Page layout | `body { margin: 2rem auto; max-width: 36rem; padding: 0 1rem; line-height: 1.5 }`; `color-scheme: light dark`; `font-family: system-ui, sans-serif` | Keep values; formalise as tokens (§2). Light/dark scheme is declared but no colours are defined for either scheme (see §1.2). |
| Landmarks/structure | `<header>` with `<h1>Todos</h1>`, `<main>`, `<section aria-label="Todo list">`, `<ul id="todo-list">` | Keep. Semantic structure is sound; do not restructure. |
| Add form | `form.add-todo` (id `add-form`, `novalidate`), `display:flex; flex-wrap:wrap; gap:0.5rem`, visible `<label for="todo-title">New todo</label>`, text input (id `todo-title`, `placeholder="What needs to be done?"`, `required`, `autocomplete="off"`), submit button `#add-button` "Add todo" | Keep structure, IDs, copy, and `novalidate` (JS validates and shows the error state, then refocuses the input). Input is `flex: 1 1 12rem; padding: 0.4rem`. |
| List items | `<li>` flex row, `gap:0.5rem`, `padding:0.35rem 0`; each item = `<label>` wrapping a checkbox + title span, plus a separate "Toggle done" `<button>` | Keep. Both controls carry `aria-label="Toggle done: <title>"` and `data-id`/`data-action` hooks (`toggle-checkbox` / `toggle-button`) that the JS relies on for focus restoration after reload. Note: two tab stops per item is redundant but is existing behaviour — this spec does not remove either control (removal would be a behaviour change requiring director approval). |
| Done state | `.title-done { text-decoration: line-through }` on the title span; checkbox `checked` state mirrors `todo.done` | Keep as the visual signal, strengthened in §2.5: line-through **plus** muted text colour, never colour/line-through alone without the programmatic checked state (which already exists). |
| Focus treatment | `:focus-visible { outline: 3px solid currentColor; outline-offset: 2px }` globally | Keep — this is the strongest existing accessibility feature. Formalised in §2.4. |
| Status / error / empty | `#status` `role="status" aria-live="polite"` ("Loading todos…" / "Updating todo…" / "Adding todo…", hidden when empty); `#error` `.error` `role="alert"`, `hidden` toggled; `#empty` "No todos yet", `hidden` unless zero todos | Keep copy, roles, and hidden-state logic exactly. These are already correct live-region patterns. |
| Error colour | `.error { color: #b00020 }` (only explicit colour in the file) | Keep hue as the danger token candidate (§2.3), but error must never be communicated by colour alone — it already satisfies this via `role="alert"` + text. |
| JS focus behaviour | After add: focus returns to `#todo-title`. After toggle reload: focus restored to the same `[data-id]…[data-action]` control. After empty-title submit error: focus moves to the input | Keep. §4 makes this an acceptance criterion so restyling cannot silently break it. |
| Dependencies | Zero: one inline `<style>`, one inline `<script>`, no external assets, fonts, or CDN | Keep. Tokens below are plain CSS custom properties in the existing inline style block. |

### 1.2 Gaps the frontend specialist must close (styling only)

1. **No design tokens.** Every value is a one-off literal (`2rem`, `0.5rem`, `0.35rem`, `0.4rem`, `12rem`, `#b00020`). There is no single place to change spacing/colour consistently. → §2.
2. **No text/background/border colours defined.** Body, input, and button colours fall back to UA defaults; `color-scheme: light dark` is declared but nothing uses it, so dark-mode appearance is whatever the UA does to default controls. → §2.3 defines the minimum colour set for both schemes.
3. **Buttons have no explicit padding, border, or background** — tap target size and appearance are UA-dependent, and default checkboxes are typically ≈13–16px, well under a comfortable target. → §2.2/§2.6 set minimum control and target sizes.
4. **Done state is line-through only.** Acceptable but fragile for low-vision users at small sizes; add muted colour (§2.5) without removing line-through.
5. **No explicit responsive rules** beyond `flex-wrap` and the viewport meta. At 375px the form label, input, and button wrap by UA/flex accident — it works, but the result is unspecified and untested. Long todo titles have no `overflow-wrap` rule and the label has no `min-width: 0`, so a long unbroken title can force horizontal overflow. → §3.
6. **Status/empty/error have no spacing** — they sit flush against the form/list with no tokenised margins, so vertical rhythm depends on UA paragraph margins. → §2.1.
7. **No hover/disabled/pressed states** are defined. Loading is communicated only via the polite status text (acceptable — see §4), but buttons remain visually inert. This spec defines hover only; a disabled-state design is **out of scope** because the JS never disables controls (adding disabling behaviour would be a product change — see §6).

---

## 2. Design tokens and decisions

Implement as CSS custom properties on `:root` inside the existing inline `<style>` in `frontend/index.html`, replacing the equivalent literals. Class names, IDs, and markup structure stay as they are.

### 2.1 Decision 1 — Spacing scale (4px base)

| Token | Value | Replaces / used for |
|---|---|---|
| `--space-1` | `0.25rem` (4px) | Inner gaps where needed |
| `--space-2` | `0.5rem` (8px) | Form gap, list-item gap (current `0.5rem`) |
| `--space-3` | `0.75rem` (12px) | Button/input inline padding |
| `--space-4` | `1rem` (16px) | Page side padding (current `0 1rem`), status/error block margins |
| `--space-6` | `1.5rem` (24px) | Margin below form (raises current `1rem`; see §3 desktop rule) |
| `--space-8` | `2rem` (32px) | Page top margin (current `2rem auto`) |

Rules: all margins/padding/gaps in this component must come from this scale (plus the 1px border width in §2.6). No new arbitrary spacing values. Body: `margin: var(--space-8) auto; padding: 0 var(--space-4)`.

### 2.2 Decision 2 — Typography scale

| Token | Value | Used for |
|---|---|---|
| `--font-sans` | `system-ui, sans-serif` (current stack, unchanged) | Everything; **no webfonts** (zero-dependency constraint) |
| `--text-title` | `2rem / 1.25` (32px) | `<h1>` only |
| `--text-base` | `1rem / 1.5` (16px) | Body text, input, buttons, list items, status/error/empty (1rem is also the iOS no-auto-zoom floor for inputs — do not go below at mobile widths) |
| `--text-muted-size` | same as `--text-base` — muted treatment is colour/line-through only, **never** a smaller size for done items (§2.5) | Done titles |

Rules: `button, input { font: inherit }` (already present) stays. Heading has no extra top margin beyond UA reset consistency — `h1` margin is set explicitly to `0 0 var(--space-4)` so header rhythm does not depend on UA defaults.

### 2.3 Decision 3 — Colour tokens with contrast intent

Contrast intent (WCAG 2.2 AA, verify by measurement per §5 — these are targets to hit, not claimed measurements): normal text ≥ 4.5:1; large text (≥24px regular / ≥18.66px bold, i.e. the `h1`) ≥ 3:1; non-text UI (borders vs adjacent colours, focus outline vs adjacent colours) ≥ 3:1. No state may be conveyed by colour alone.

| Token | Light intent | Dark intent (`color-scheme: dark`) | Used for |
|---|---|---|---|
| `--color-bg` | White / near-white page background | Near-black page background | `body` background |
| `--color-text` | Near-black; ≥ 7:1 on `--color-bg` target | Near-white; ≥ 7:1 on `--color-bg` target | Body text, titles, labels |
| `--color-text-muted` | Grey ≥ 4.5:1 on `--color-bg` | Grey ≥ 4.5:1 on `--color-bg` | Done titles only (§2.5) |
| `--color-border` | Grey ≥ 3:1 against `--color-bg` and `--color-surface` | Grey ≥ 3:1 against both | Input/button borders |
| `--color-surface` | White/very light grey fill | Dark grey fill distinct from `--color-bg` | Input and button backgrounds |
| `--color-primary` | Solid fill for the submit/"Add todo" button; `--color-on-primary` text on it ≥ 4.5:1 | Same rule on dark fill | Primary button only (submit). "Toggle done" buttons use `--color-surface` + `--color-border` (secondary) |
| `--color-danger` | Keep current `#b00020` **only if** measured ≥ 4.5:1 on `--color-bg`; otherwise darken until it passes | Lighten (e.g. a lighter red) until ≥ 4.5:1 on dark `--color-bg` — current `#b00020` on black will not pass and must not be reused unchanged in dark scheme | `.error` text |
| `--color-focus` | See §2.4 | See §2.4 | `:focus-visible` outline |

Rules: (a) both schemes must be defined via `@media (prefers-color-scheme: dark)` overrides of the same tokens — one token set, two value sets; (b) placeholder text ("What needs to be done?") uses `--color-text-muted` and must still measure ≥ 4.5:1, and remains placeholder-only (never a substitute for the visible label); (c) frontend specialist records the measured ratios in their `DELEGATION_LOG.md` (tool used + value per token pair) — a token pair that fails its ratio above is a failed implementation, not a design variance.

### 2.4 Decision 4 — Focus-visible treatment (preserve and lock)

```css
:focus-visible {
  outline: 3px solid var(--color-focus);
  outline-offset: 2px;
}
```

- `--color-focus` resolves to a colour measuring ≥ 3:1 against **both** `--color-bg` and `--color-surface` in each scheme (current `currentColor` satisfies this only where the control's text colour passes against its background — the frontend specialist may keep `currentColor` **if** they record the measured ratios for input/button/list controls in both schemes; otherwise use an explicit `--color-focus` value that passes).
- `outline: none` (or `0`) is forbidden anywhere. Every interactive element (label-wrapped checkbox, both buttons, text input) must show the outline on keyboard focus.
- The outline must not be clipped by overflow on ancestors — list items and form controls use no clipping overflow.
- Mouse/touch focus behaviour is unchanged (UA `:focus-visible` heuristics); do not add `:focus` styling that mimics focus-visible for pointer users.

### 2.5 Decision 5 — State and control treatment

| State/element | Rule |
|---|---|
| Done title | `text-decoration: line-through` (kept) **+** `color: var(--color-text-muted)`. Never smaller text. The checkbox's checked state remains the programmatic equivalent — visual treatment is a supplement, not the sole marker. |
| Error (`#error`) | `color: var(--color-danger)` + existing `role="alert"` text. Colour is redundant encoding only; the text + live region carry the meaning. |
| Primary button (`#add-button`) | `background: var(--color-primary)`, text `--color-on-primary`, `--radius` (§2.6), padding `var(--space-2) var(--space-3)`, min-height §2.6. Hover: one-step darkening/lightening of `--color-primary` that still meets ≥ 4.5:1 for its text. |
| Secondary buttons ("Toggle done") | `background: var(--color-surface)`, `border: var(--border-width) solid var(--color-border)`, `color: var(--color-text)`. Hover: `--color-bg`↔`--color-surface` swap or equivalent visible change; hover must never be the only way to identify the control (text label is always visible). |
| Inputs | `background: var(--color-surface)`, `border: var(--border-width) solid var(--color-border)`, `color: var(--color-text)`, `border-radius: var(--radius)`, padding `var(--space-2) var(--space-3)`. |
| Loading | Text only via `#status` (existing copy). No spinner/animation is introduced by this spec (none exists today; adding one is out of scope, §6). |
| Empty (`#empty`) | `--color-text` at `--text-base`, margin-top `--space-4`. Not muted-to-invisible: empty state is instructional copy ("No todos yet"), keep ≥ 4.5:1. |

### 2.6 Decision 6 — Control sizing and shape tokens

| Token | Value | Rule |
|---|---|---|
| `--border-width` | `1px` | All control borders |
| `--radius` | `0.375rem` (6px) | Input + button corners; list items stay square (current design) — do not add card styling |
| `--control-min-height` | `2.75rem` (44px) | Min height for the text input and every button at all widths |
| `--target-min` | `2.75rem` (44px) | Min hit area for the checkbox: achieve via padding on its wrapping `<label>` (e.g. `padding: var(--space-2)` on the label, making the whole label the target) — the native checkbox itself is not restyled with custom appearance (keeps OS rendering and checked semantics) |
| `--container-max` | `36rem` (current `max-width`) | Page column width at desktop (§3) |

Reference token block for the frontend specialist (values for light scheme shown; dark values per §2.3 intent):

```css
:root {
  color-scheme: light dark;
  font-family: system-ui, sans-serif;
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem;
  --space-4: 1rem;    --space-6: 1.5rem; --space-8: 2rem;
  --text-title: 2rem; --text-base: 1rem;
  --border-width: 1px; --radius: 0.375rem;
  --control-min-height: 2.75rem; --target-min: 2.75rem;
  --container-max: 36rem;
  --color-bg: #ffffff; --color-surface: #ffffff; --color-text: #1a1a1a;
  --color-text-muted: #595959; --color-border: #767676;
  --color-primary: #1a56db; --color-on-primary: #ffffff;
  --color-danger: #b00020; --color-focus: #1a56db;
}
@media (prefers-color-scheme: dark) { /* same tokens, dark values meeting §2.3 ratios */ }
```

(The hex values above are starting points that plausibly meet the §2.3 ratios; the binding requirement is the measured ratio, recorded per §5/AC-09 — adjust values until measurements pass.)

---

## 3. Responsive rules — 375px vs desktop

Breakpoints: one layout breakpoint at **40rem (640px)**. Below it = compact (mobile-first base); at/above it = desktop column. Content max width `--container-max: 36rem` (576px) in both.

| Rule | Compact (< 40rem) — incl. 375px viewport | Desktop (≥ 40rem) |
|---|---|---|
| Page | `margin: var(--space-4) auto var(--space-8); padding: 0 var(--space-4)` → at 375px viewport, content column = 375 − 32 = **343px** | `margin: var(--space-8) auto; padding: 0 var(--space-4)`, column capped at 576px and centred |
| Add form | **Stacked by design:** label on its own row (`flex: 0 0 100%`), input full width on row 2 (`flex: 1 1 auto; min-width: 0`), button full width on row 3 (`flex: 1 1 100%`, min-height 44px). Rationale: at 343px content width, input + button on one row leaves the input < 200px and the button target cramped; full-width rows give ≥ 44px targets and the 16px input text stays unzoomed | Single row (current behaviour): label auto-width, input `flex: 1 1 12rem; min-width: 0`, button auto-width, all `align-items: center`, gap `--space-2`; form `margin-bottom: var(--space-6)` |
| List item | Checkbox label (≥ 44px target, §2.6) + title flexes; "Toggle done" button stays on the same row if it fits beside the title, otherwise wraps below the label row (`flex-wrap: wrap` on `li`) — button keeps ≥ 44px height either way. Title span: `min-width: 0; overflow-wrap: anywhere` so long unbroken titles wrap inside the column | Current single row, no wrap needed at 576px column; same `min-width: 0`/`overflow-wrap` rules apply |
| Status/error/empty | Full column width, `margin: var(--space-2) 0`, no fixed heights | Same |
| Horizontal scroll | **None at any width ≥ 320px** (incl. 375px). No element may exceed the content column | None |

Zoom/reflow: at 200% browser zoom (effective ≈ 640px CSS width at desktop settings, ≈ 187px at a 375px device — i.e. the 320px reflow case), the compact stacked layout must remain fully usable with no horizontal scrolling and no clipped controls (WCAG 1.4.10 target). The stacked form (§3) is what makes this pass; the desktop single-row form must therefore be inside the `≥ 40rem` media query, not the base styles.

Reference points for QA screenshots: **375 × 667** (compact bucket) and **1280 × 800** (desktop bucket). Both with: empty list, ≥ 1 incomplete todo, ≥ 1 done todo, error state visible, and keyboard focus on the input.

---

## 4. Accessibility acceptance criteria

These are pass/fail requirements on the implemented UI (existing semantics mostly already satisfy them — restyling must not regress them):

1. **Labels.** Text input has a visible `<label for="todo-title">` (never placeholder-only). Every generated checkbox and "Toggle done" button has an accessible name containing the todo title (`"Toggle done: <title>"`, as today). No control loses its name after restyling; buttons keep visible text.
2. **States are programmatic, not visual-only.** Done = checkbox `checked` + line-through + muted colour. Loading/adding/updating = `#status` `role="status"` polite text. Error = `#error` `role="alert"` unhidden with message text. Empty = `#empty` visible iff zero todos. Colour is never the sole differentiator for any state.
3. **Keyboard operability and order.** All controls reachable and operable by keyboard alone, in DOM order: input → Add button → per-item checkbox → per-item Toggle button. Enter in the input submits the form; Space toggles a focused checkbox; Enter/Space activates buttons. No keyboard trap. Tab stops: exactly those controls (the pre-existing checkbox+button pair per item — see §1.1 — is accepted as-is by this spec).
4. **Focus visibility and management.** `:focus-visible` outline per §2.4 on every interactive element, ≥ 3:1 against adjacent colours, never clipped. Focus is never lost to `<body>` after an action: after successful add → focus `#todo-title`; after toggle reload → focus restored to the same item's control that was activated (existing `[data-id]`/`[data-action]` logic); after empty-title error → focus `#todo-title`; after toggle failure → focus handling as today (error announced via `role="alert"`, checkbox re-synced) with no focus loss.
5. **Name/role/value.** Landmarks unchanged (`header`, `main`, `section aria-label="Todo list"`). Checkbox exposes checked state natively. `aria-live` regions keep current politeness (`polite` status, assertive `alert` error); status text is cleared/hidden when idle exactly as today.
6. **Contrast.** All pairs in §2.3 meet their ratios in **both** colour schemes, including placeholder text and done/muted text. Focus outline ≥ 3:1 (§2.4).
7. **Target size.** Input/buttons ≥ 44px tall; checkbox hit area ≥ 44 × 44px via its label (§2.6). (WCAG 2.2 AA 2.5.8 floor is 24px; 44px is this spec's design target.)
8. **Reflow & zoom.** No horizontal scrolling and no clipped/lost controls at 320 CSS px width and at 200% zoom (§3). Text does not overlap; long titles wrap (§3).
9. **Motion.** This UI has no animation; this spec introduces none. If the frontend adds any transition (e.g. hover), it must respect `prefers-reduced-motion`. (No requirement to add transitions.)
10. **Forced colours / Windows High Contrast.** UA-native checkbox rendering is retained (§2.6) precisely so checked state survives forced-colors mode; the `:focus-visible` outline must remain visible under forced colours (a `currentColor`-based outline degrades gracefully — an explicit `--color-focus` must be tested or `CanvasText`-safe). Record result in frontend log.

---

## 5. Measurable acceptance criteria (frontend-specialist + qa-lead)

Viewport/method key: **V375** = 375 × 667, **V1280** = 1280 × 800. "Computed" = DevTools/rendered measurement, not source reading.

| ID | Criterion | Method | Pass threshold |
|---|---|---|---|
| AC-01 | Desktop column width and centring | V1280, computed `body` width/margins | Content column ≤ 576px (36rem), horizontally centred; side padding 16px |
| AC-02 | Compact stacked form at 375px | V375, visual + computed flex-basis of label/input/button in `form.add-todo` | Label, input, button each on their own row, full content width (343px); button height ≥ 44px |
| AC-03 | Desktop single-row form | V1280, computed layout | Label, input (flex-grows), button on one row; input height ≥ 44px |
| AC-04 | No horizontal overflow | V375 and 320px width, `document.documentElement.scrollWidth ≤ clientWidth`; also long unbroken title (≥ 40 chars, no spaces) in a todo | No horizontal scrollbar; long title wraps inside column |
| AC-05 | Token compliance | Computed styles: page margin/padding, form gap/margin, list-item gap/padding, status/error margins | All values equal §2.1 tokens at the sampled elements; no off-scale literals in the component's rules |
| AC-06 | Typography | Computed: `h1` font-size/line-height; body/input/button font-size | h1 = 32px/1.25; all other text 16px; input text ≥ 16px at V375 (no iOS auto-zoom) |
| AC-07 | Focus-visible treatment | Keyboard-tab to input, Add button, a checkbox, a Toggle button at V375 and V1280 | 3px outline + 2px offset visible on every stop; outline not clipped; measured vs adjacent colour ≥ 3:1 in light and dark scheme |
| AC-08 | Explicit control colours/borders | Computed `background-color`, `border`, `color` for input, `#add-button`, secondary buttons, in light and dark | Matches §2.3/§2.5 token assignment (primary vs secondary distinction present); `--radius` 6px applied to input/buttons |
| AC-09 | Contrast ratios recorded | Contrast tool/measurement for token pairs in §2.3, both schemes; results written into frontend `DELEGATION_LOG.md` | Text pairs ≥ 4.5:1; h1 ≥ 3:1; borders/focus ≥ 3:1; placeholder ≥ 4.5:1; muted/done text ≥ 4.5:1; danger ≥ 4.5:1 in **both** schemes (dark danger ≠ `#b00020` unchanged unless measured passing) |
| AC-10 | Done state redundancy | Item with `done: true`: computed title style + checkbox state | Line-through **and** muted colour **and** checkbox checked — all three present |
| AC-11 | Labels & accessible names | Accessibility tree / screen-reader check or DOM inspection | Input labelled "New todo" (visible label element); each checkbox & Toggle button accessible name = "Toggle done: \<title\>" |
| AC-12 | Live regions & states | Drive loading, empty (0 todos), error (failed add / empty title), success flows | `#status` polite announcements as today; `#error` `role="alert"` visible with text on error and colour not sole carrier; `#empty` "No todos yet" only at zero todos; hidden states truly `hidden` |
| AC-13 | Keyboard order & operation | Full keyboard-only pass at V375: add a todo (Enter), toggle via checkbox (Space) and via button (Enter) | Tab order = DOM order (§4.3); all operations succeed without pointer; no trap |
| AC-14 | Focus management | After AC-13 actions, observe `document.activeElement` | Add → `#todo-title`; toggle → same item/control re-focused; empty-title error → `#todo-title`; focus never falls to `body` after an action |
| AC-15 | Target sizes | Computed heights; checkbox label hit-box | Input & buttons ≥ 44px tall at V375 and V1280; checkbox label ≥ 44 × 44px |
| AC-16 | Dark scheme | OS/emulated `prefers-color-scheme: dark` at V375 + V1280, screenshot + computed tokens | Dark token set active; AC-07/AC-09/AC-10 still pass; no light-only fixed colours remain |
| AC-17 | Zoom/reflow | 200% zoom at V1280 settings; 320px viewport | No horizontal scroll, no clipped controls, stacked form legible (§3, §4.8) |
| AC-18 | No behaviour/hook regression | QA functional pass against CONTRACT.md frontend section | Same endpoints (`GET/POST /api/todos`, `POST /api/todos/:id/toggle`), same copy ("Todos", "New todo", "What needs to be done?", "Add todo", "Toggle done", "No todos yet", status/error strings), same IDs/classes/`data-action` hooks; zero external assets |

Visual-parity note for qa-lead: pixel-diffing against the current UI is **not** a pass criterion — §3 intentionally changes the 375px form from wrap-by-accident to stacked-by-design, and §2 adds explicit control fills/borders where UA defaults were used. Parity is judged against the reference screenshots described in §3 (V375/V1280 reference points and states) plus AC-01…AC-18.

---

## 6. Out of scope / escalation

- **Not in this spec** (would be new product behaviour — escalate to the director, do not invent): removing the duplicate checkbox/button toggle pair, disabling controls during loads, adding spinners/skeletons, drag-reorder, editing/deleting todos, filters, persistence, webfonts, frameworks, or any endpoint/copy change.
- The dark-scheme hex values and the primary-button hue are frontend-implementation choices **bounded** by §2.3's measured-ratio requirements; if no value can meet a ratio in a scheme, that is a blocker to escalate with measurements, not to work around by dropping a token.
- Cost of ambiguity already resolved above, so none is left open for implementation: breakpoint (40rem), 375px form stacking, all token values/targets, focus measurements, and pass thresholds are stated numerically in §2–§5.
