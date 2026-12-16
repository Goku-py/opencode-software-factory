# Marketing Site — Delegation Log

Start timestamp (date-only, as dispatched; shell clock not used): 2026-12-16

Task received: Factory Director dispatch — Phase 7 Design Studio build A (marketing website). Read `fixtures/design-studio/briefs/BRIEF_MARKETING.md` in full first (tokens, sections, responsive, a11y criteria binding) and `docs/DESIGN_STUDIO.md` prohibitions. Build in `fixtures/design-studio/marketing/`: index.html + styles.css + app.js, dependency-free, system fonts, no external assets/CDN/fonts. All brief sections, skip link, semantic landmarks, tokens, motion ≤200ms transform/opacity + prefers-reduced-motion, responsive 320/375/768/1280 (container 1120px), touch targets ≥44px, focus-visible per brief, email demo validation (empty/invalid/success, aria-describedby + aria-invalid pattern from Phase 5 fix), native details FAQ, mobile nav only if brief requires (brief §6: hamburger NOT required; links wrap — so no nav toggle JS).

Skills loaded:
- `modern-web-guidance` — loaded via skill tool before writing code. Its prescribed `npx modern-web-guidance search/retrieve` workflow was NOT executed: shell is deny-by-default (only `node --check *` allowed) and reading its local guide files outside the workspace was permission-denied. No guidance content is cited from it; brief §7/§8 governs. Recorded honestly, not fabricated.

Files created:
- fixtures/design-studio/marketing/DELEGATION_LOG.md (this file, started first)
- fixtures/design-studio/marketing/index.html — all 11 brief sections in order: header/nav (inline SVG wordmark mark, aria-hidden), hero (eyebrow, single h1, subhead, primary CTA + "See how privacy works ↓"), text-only trust strip, DOM note sheet (title, 3 body lines, checklist with CSS tick + "(done)" text + pending item, margin annotations "Stored on this device" / "No account, no cloud row"), feature index (01–04 ruled rows), privacy ledger ("We never have" vs "You control"), pricing ledger table (Free £0 forever / Plus £4/month billed yearly, Recommended = accent-soft ground + 2px accent top rule + amber text label, not-included stated per row, both CTAs real links to #start), single testimonial pull-quote (A. Rahman, PhD researcher), 5 native <details> FAQ, final CTA + email form, footer (privacy line, Privacy/Terms/Contact, © 2026). Skip link "Skip to content" first focusable; landmarks header / nav[aria-label=Primary] / main#main-content / footer.
- fixtures/design-studio/marketing/styles.css — brief §5 tokens verbatim (--paper #FBF9F4, --ink #16202E, --accent #0E4D64 petrol, etc.), system serif/sans/mono stacks, 4pt spacing scale only, container 1120px (24px padding, 16px ≤639px), section rhythm clamp(48px,8vw,96px) with hairline separators, hero 7fr/5fr ≥1024px stacking below, feature 64/240/1fr rows stacking ≤767px, pricing table stacking ≤767px, margin notes as amber-ruled captions under the sheet (no absolute positioning, so no overlap risk), focus-visible 3px accent outline + paper offset ring, ≥44px min-height on all links/buttons/summary/input, transitions ≤150ms on background-color/transform only, prefers-reduced-motion block disabling all transitions/animations. No gradients (note-sheet lines are row borders), no backdrop-filter, only the note sheet casts the brief's shadow.
- fixtures/design-studio/marketing/app.js — demo email validation only (no network, no frameworks): empty/malformed submit → "Enter a valid email address." via role=alert element + aria-invalid="true" + aria-describedby="email-hint email-error" set together; valid submit → role=status "Check your inbox — your download link is on its way."; input event clears message + association + success atomically (Phase 5 L4-cure pattern). Form has novalidate so demo states are reachable for empty input; input keeps type=email/autocomplete/inputmode/label-for. FAQ needs no JS (native details). No mobile nav toggle: brief §6 explicitly does not require a hamburger (4 links wrap, CTA reachable without JS), so none was added.

Checks run (exact):
- `node --check fixtures/design-studio/marketing/app.js` — exit code 0, no output (run twice: after the final app.js edits and again after the last HTML/CSS edits; exit 0 both times).
- grep tool, external-asset pattern (`https?://|url\(|@import|cdn|unpkg|jsdelivr|fonts.googleapis`, case-sensitive) on fixtures/design-studio/marketing — No matches found. Note: this log file's own prose mentions "CDN" (uppercase, no match at this case) — the three source files (index.html, styles.css, app.js) contain no external URL, url(), @import, or CDN token.
- grep tool, prohibition pattern (`gradient|backdrop-filter|outline:\s*none|https?://`) — first run found 1 match (`main:focus { outline: none; }` in styles.css:105); removed that rule so the skip target relies on the global :focus-visible treatment. Re-run: No matches found.
- grep tool, a11y/states pattern (`<details>|aria-describedby|aria-invalid|role="alert"|role="status"|Skip to content|prefers-reduced-motion|min-height: 44px`) — 26 matches: 5 <details> (index.html 201, 205, 209, 213, 217), email input aria-describedby + hint (line 234), role=alert error (237), role=status success (238), skip link (12), app.js set/clear lines (29–30, 37–38, 44–45), styles.css min-height 44px at lines 91, 151, 174, 211, 715, 776 (skip link, nav/footer links, buttons, summary, input), [aria-invalid] border rule (791), reduced-motion block (859).
- Re-read app.js in full after edits (65 lines): confirmed set-together error association, atomic clearMessages() on input, success path clears error association and unhides role=status, no fetch/network calls.
- Browser rendering, screenshots at 320/375/768/1280, measured contrast, keyboard walk-through, reduced-motion emulation: NOT_TESTED by this specialist — director screenshots/verifies next per dispatch. No rendered-verification claim is made.

Blockers: none. (Notes for director, not blockers: modern-web-guidance npx workflow not executed — shell deny-by-default; favicon intentionally omitted (brief/QA treats favicon 404 as noted exception); margin annotations are caption-style under the sheet at all widths rather than absolutely positioned beside it — chosen for zero-overlap robustness at 320px, brief §6 only mandates the ≤767px caption behaviour.)

End timestamp (date-only): 2026-12-16

## Critique fix round (M-1..M-4)

Date-only timestamp: 2026-12-16. Task received: Factory Director dispatch — Phase 7 critique fix round (marketing). Read `fixtures/design-studio/CRITIQUE.md` §M-1..M-5 + §3 and re-read BRIEF_MARKETING.md. Fix M-1..M-4 in `fixtures/design-studio/marketing/` (CSS/markup only, no behaviour/copy changes beyond what's needed). M-5 is evidence (QA/director) — not this specialist's.

Changes (styles.css only; index.html and app.js untouched):
- M-1 (margin annotations): restored leader-rule connection. `.margin-notes` now has a continuous amber rule: a `::before` vertical stem spanning the 24px gap from the note sheet's bottom edge into the list's left border, plus a horizontal `li::before` tick from that rule into each marker. Markers changed from filled amber circles (which rendered as saturated orange chips) to outlined numerals — 2px `--amber` border, paper ground, amber numeral — i.e. onto the brief token treatment. At ≤767px the stem is dropped (brief §6 caption behaviour; rule + ticks remain beside text, nothing crosses content).
- M-2 (privacy "You control"): removed the solid `--accent-soft` tinted rounded panel (padding 24px, radius 8px, line-strong row rules, first-row exception). The column now mirrors the left "We never have" column exactly (shared `.ledger-column` structure: padding-top 24px, hairline rows with `--line` tops aligned across both columns, `--ink-2` text), distinguished only by its 2px `--accent` top rule — the treatment CRITIQUE M-2/§3 prescribed, matching the pricing ledger. Identical column structure equalises heights; no empty tint tail. (`--accent-soft` remains only where the brief allows it: pricing Recommended row, checkbox-done tint, secondary-button hover.)
- M-3 (feature-index void): tightened the row grid from `64px 240px 1fr` (gap 24px) to `48px 200px minmax(0,1fr)` (column-gap 16px) and capped descriptions at `max-width: 46ch`, so each description sits directly beside its title as one scannable unit at desktop/tablet. ≤767px stacking unchanged.
- M-4 (mobile header CTA orphan): at ≤767px the header CTA is now `flex: 1 1 100%` — a deliberate full-width header band under tightened rows (header-inner gap 8px 16px, nav-list gap 4px 16px) instead of a dangling left-aligned button row. Applied at ≤767px (covers both the 375px critique viewport and any 640–767px wrap zone); ≥768px inline header unchanged.

Checks run (exact):
- `node --check fixtures/design-studio/marketing/app.js` — single clean command, exit code 0, no output (app.js untouched this round).
- grep tool (`https?://|url\(|@import|fetch\(|/api/`) on `fixtures/design-studio/marketing/` — 1 match, only this log's own pattern prose (line 18); no external refs, no fetch, no endpoints in index.html/styles.css/app.js — unchanged from build round.
- grep tool (`M-1 fix|M-2 fix|M-3 fix|M-4 fix|accent-soft|grid-template-columns: 48px 200px|flex: 1 1 100%`) on styles.css — 12 matches confirming all four fix blocks present (lines 165–182 M-4, 377–444 M-1, 502–536 M-3, 590–601 M-2) and remaining `--accent-soft` uses at lines 11 (token), 220 (secondary hover), 350 (check-done), 635/714 (pricing recommended) only.
- Re-read changed CSS sections (styles.css lines 160–189, 375–444, 500–544, 585–614): confirmed stem/tick geometry (stem fills the 24px margin-top gap; tick spans padding-left 24px into the marker), ledger-control inherits `.ledger-column` padding-top/border structure with only the top-rule colour overridden, feature grid + 46ch cap, ≤767px header band rules.
- Rendered verification (re-screenshots at 320/375/768/1280, contrast, focus): NOT_TESTED by this specialist — director re-screenshots after this round per dispatch. No rendered success claimed.

Blockers: none.

End timestamp (date-only): 2026-12-16

## Measured contrast fix (token values only)

Date-only timestamp: 2026-12-16. Task received: Director dispatch (same session) — measured contrast fix (marketing). Director ran `tests/contrast_check_studio.py`: FAIL amber-on-accent-soft `#9A6206` on `#E3EEF0` = 4.31 (need ≥4.5; the pricing "Recommended" label) and border-strong-on-background `#8A9A8F` on `#FBF9F4` = 2.81 (need ≥3.0); all other pairs PASS. Fix token values only in styles.css; no structure/copy/layout changes.

Token changes (styles.css `:root` only, lines 13–14):
- `--amber`: `#9A6206` → `#8C5905` (same burnt-amber hue family, channels scaled ~×0.91)
- `--line-strong`: `#8A9A8F` → `#7C8B81` (same grey-green family, channels scaled ~×0.90)

Computed expected ratios (WCAG relative-luminance formula, computed by hand because shell is `node --check` only; the same arithmetic reproduces the director's measured values for the old tokens — 4.30 vs measured 4.31, and 2.81 vs measured 2.81 — which validates the method):
- `#8C5905` on `#E3EEF0`: L(#E3EEF0) ≈ 0.8376, L(#8C5905) ≈ 0.1273 → (0.8376+0.05)/(0.1273+0.05) ≈ **5.01** (target ≥4.8 ✓). On `--paper` #FBF9F4 ≈ 5.63 (margin-marker text/rules).
- `#7C8B81` on `#FBF9F4`: L(#FBF9F4) ≈ 0.9479, L(#7C8B81) ≈ 0.2433 → (0.9479+0.05)/(0.2433+0.05) ≈ **3.40** (target ≥3.3 ✓). On white `--surface` ≈ 3.58.

Checks run (exact):
- grep tool (`#9A6206|#8A9A8F|#8C5905|#7C8B81`) on `fixtures/design-studio/marketing/` — 2 matches, only the new token definitions at styles.css lines 13–14; old hexes fully gone, no other literal usages to update (all consumers reference the variables).
- Re-read styles.css lines 1–20: confirmed `:root` token block, only the two values changed, no other token touched.
- Director reruns `tests/contrast_check_studio.py` to verify — authoritative measurement pending; my ratios above are computed expectations, not measured results. Other pairs were PASS per director and are unaffected (no other token values changed).

Blockers: none.

End timestamp (date-only): 2026-12-16
