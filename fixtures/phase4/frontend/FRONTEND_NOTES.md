# Phase 4 Frontend Notes — Flows F1 (Architect ADR) + F2 (Creative DESIGN.md)

Date: 2026-12-16 (date-only; no shell clock taken this session — shell is deny-by-default for this role, and the dispatch permits a date-only timestamp in that case).
Owner trees: `fixtures/fullstack-todo/frontend/`, `fixtures/phase4/frontend/`. No delegation made.
Prerequisites read: `fixtures/phase4/architecture/ARCHITECTURE.md`, `fixtures/phase4/design/DESIGN.md`, and the pre-change `fixtures/fullstack-todo/frontend/index.html`.

## Changes made (CSS only, existing `<style>` in `frontend/index.html`)

1. **`:root` token block (DESIGN §2.1/§2.2/§2.6)** — `color-scheme: light dark` retained; spacing scale `--space-1` (0.25rem) … `--space-8` (2rem) on a 4px base; type tokens `--font-sans`, `--text-title: 2rem`, `--text-base: 1rem`, `--text-muted-size: 1rem`; shape/sizing `--border-width: 1px`, `--radius: 0.375rem`, `--control-min-height: 2.75rem`, `--target-min: 2.75rem`, `--container-max: 36rem`.
2. **Colour tokens, light + dark (§2.3)** — light values from the DESIGN §2.6 reference block (`--color-bg`/`--color-surface` #ffffff, `--color-text` #1a1a1a, `--color-text-muted` #595959, `--color-border` #767676, `--color-primary` #1a56db, `--color-on-primary` #ffffff, `--color-danger` #b00020, `--color-focus` #1a56db) plus hover tokens `--color-surface-hover` / `--color-primary-hover`. Dark scheme overrides the same tokens under `@media (prefers-color-scheme: dark)`: bg #121212, surface #1f1f1f, text #f5f5f5, muted #b3b3b3, border #9e9e9e, danger lightened to #ff8a80, focus lightened to #8ab4f8 (the light danger/focus hexes are not reused unchanged on dark, per §2.3).
3. **Tokens applied to existing rules** — body margin/max-width/padding/font/colour/background, `h1` (`--text-title`, line-height 1.25, `margin: 0 0 var(--space-4)`), form gap/margins, input padding/border/radius/background, list-item gap/padding, status/error/empty margins, `.error` → `var(--color-danger)`. Off-scale literals `0.35rem`/`0.4rem` were replaced with scale tokens (`--space-1`, `--space-2`/`--space-3`).
4. **Focus (§2.4)** — `:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }`. An explicit focus token replaces `currentColor` so the dark-scheme outline does not depend on underlying control text colours; the 3px/2px treatment and never-`outline: none` rule are preserved.
5. **State/control treatment (§2.5)** — `.title-done` keeps `line-through` and adds `color: var(--color-text-muted)` at `--text-muted-size` (same size, never smaller); `#add-button` is primary (primary fill, on-primary text), "Toggle done" buttons are secondary (surface + border + text colour); `::placeholder` uses the muted colour with `opacity: 1`; simple hover fills for both button kinds. No transitions/animations added.
6. **Responsive (§3)** — mobile-first base (compact < 40rem): stacked add form (label row, full-width input with `min-width: 0`, full-width submit), compact page top margin. `@media (min-width: 40rem)` restores the previous desktop behaviour: `margin: var(--space-8) auto`, single-row form (input `flex: 1 1 12rem`), form `margin-bottom: var(--space-6)`.
7. **44px targets (§2.6/§4.7)** — text input and every button get `min-height: var(--control-min-height)`; the checkbox hit area is enlarged via its wrapping `<label>` (`min-height: var(--target-min)` + scale padding). The native checkbox appearance/semantics were not restyled. `box-sizing: border-box` was added so padded full-width rows stay inside the column.
8. **Long titles (§3)** — title span gets `min-width: 0; overflow-wrap: anywhere`; the wrapping label gets `min-width: 0`; list items allow `flex-wrap: wrap`.

Untouched by construction: all markup, IDs/classes, copy, `role`/`aria-live` regions, landmarks, visible label, JS logic, fetch URLs, and focus-restoration behaviour. The edit replaced only the former `<style>` lines (old lines 8–17).

## Verification performed

- grep `/api/` → exactly 3 contracted references (GET `/api/todos` line 186, POST toggle line 216, POST `/api/todos` line 253; shifted only by CSS growth).
- grep `for="todo-title"` → 1 match (line 85); grep `No todos yet` → 1 match (line 96).
- grep for dark media query / `40rem` breakpoint / `overflow-wrap: anywhere` / 2.75rem targets / `color-scheme` → 5 matches (lines 9, 15, 22, 54, 70).
- Re-read `frontend/index.html` lines 1–110 after the edit: token block, dark overrides, tokenised rules, stacked base + desktop media query, and unchanged markup all present as intended.
- Details and exact results are recorded in the Phase 4 section of `fixtures/fullstack-todo/frontend/DELEGATION_LOG.md`.

## Spec items deliberately NOT applied (with reasons)

- **Measured contrast ratios (DESIGN §2.3(c)/AC-09) — NOT measured.** No browser or contrast tooling was used in this session; the dispatch verification scope was grep + re-read. Light hexes are DESIGN's own reference starting points and dark danger/focus were lightened to meet the stated intent, but no ratio is claimed as measured. QA/director should measure and record per-token-pair ratios in both schemes; a failing pair is then a token-value fix, not a redesign.
- **Rendered/computed acceptance checks (AC-01…AC-08, AC-15…AC-17) and keyboard/screen-reader passes (AC-11…AC-14) — NOT_TESTED.** Screenshots at 375×667/1280×800, computed styles, tab order, focus landing, and live-region behaviour were not exercised by this specialist (dispatch scope; director verifies integration). Semantics were preserved by not touching DOM/JS, but rendered behaviour remains unproven until QA runs it.
- **Forced-colors (§4.10) — not tested.** Native checkbox rendering was deliberately retained (per §2.6) so checked state survives forced-colors mode; whether the explicit `--color-focus` outline stays visible under forced colors is untested and left to QA. The `currentColor` alternative from §2.4 was not used because a token was needed for dark-scheme focus contrast.
- **Duplicate checkbox + "Toggle done" button pair (§1.1/§6) — kept as-is.** Removing either control would change behaviour/tab stops and needs director approval; DESIGN explicitly keeps both.
- **Disabled states, spinners/skeletons, transitions (§2.5/§6) — not added.** The JS never disables controls and there is no existing animation; adding any of these would be new behaviour. Hover is a static fill change only, so no `prefers-reduced-motion` handling was needed.
- **Card/list-item decoration (§2.6) — not added.** List items stay square/unboxed as before; `--radius` applies only to input/buttons.
- **Deliberate non-token literals retained:** `3px` outline / `2px` offset (the exact §2.4 treatment), `0` margin/padding resets, `1.25` h1 line-height, the `12rem` desktop input flex basis and `40rem` breakpoint (both specified numerically in §3, not spacing values). Everything else in the component's spacing/colour/size rules now resolves through tokens.
