# BRIEF — Northlight Notes (Marketing Site Fixture)

Phase 7 Design Studio, steps 1–4 (understand / research / direction / systems).
Canonical standard: `docs/DESIGN_STUDIO.md`. This brief is the build contract for
`frontend-specialist`; QA acceptance criteria are §9. If anything here is
ambiguous in a way that blocks implementation, escalate BLOCKED to the director
— do not invent product behaviour.

Product (fictional, disposable fixture): **Northlight Notes** — a calm,
privacy-first notes app. Local-first: notes live on the user's device by
default; optional end-to-end-encrypted sync; no account required to start;
no ads, no trackers, no sale of data.

---

## 1. Audience and business goal

### Audience (primary)
- **Writers, researchers, and knowledge workers (25–45)** who currently keep
  notes in a default cloud notes app and are uneasy about it: they have
  heard about lock-in, scanning, or breaches, but they are not security
  specialists and will not read a threat model.
- Secondary: teams of 2–10 evaluating a shared, private notebook.

Reading context: arrived from search/social/referral, scanning on a phone,
deciding in under ~2 minutes whether this app is calmer and more private
than what they use now. They will not read dense copy. Every claim must be
visible in the first screenful or in a ruled list they can skim.

### Business goal (fixture goal, statedmeasurably)
Drive one primary action: **start a free local notebook** (CTA "Start writing
— it's free"). Secondary action: **see pricing**. Success for the fixture =
a visitor can, within one scroll session, (a) state the privacy promise in
one sentence, (b) find the price, and (c) reach the primary CTA without
hunting. No conversion analytics are claimed for the fixture itself; the
acceptance criteria in §9 test findability, not revenue.

### Tone
Calm, plainspoken, bookish. Short declarative sentences. No hype verbs
("revolutionary", "supercharge"), no fear marketing, no countdown timers,
no discount badges.

---

## 2. Functional requirements (sections, in order)

Single page, semantic HTML5 (`header/nav/main/section/footer`, one `h1`).

| # | Section | Required content | Interactive elements |
|---|---|---|---|
| 1 | Header | Wordmark + north-point mark (inline SVG, decorative `aria-hidden`); nav links: Features, Privacy, Pricing, FAQ; primary CTA button "Start writing — it's free" | Sticky header is **not** required; if used it must not obscure anchored sections (`scroll-margin-top`). All links operable by keyboard. |
| 2 | Hero | Eyebrow "Private by default"; `h1`; one-sentence subhead; primary CTA + secondary text link "See how privacy works ↓" (anchor to §Privacy); trust strip (see below) | CTAs are real links/buttons with visible focus. |
| 3 | Trust strip | One ruled horizontal strip, text only (no logos — fictional product has none): `Local-first · No account needed · Optional encrypted sync · No ads or trackers` | None. |
| 4 | Product surface | A real DOM note sheet (not an image): a sample note with title, 3–4 lines of body, one checklist item checked; margin annotations with leader rules: "Stored on this device", "No account, no cloud row" | The note sheet is static content (no fake interactive controls that do nothing). If any control inside it exists, it must work or be removed. |
| 5 | Features ("An index, not a grid") | 4 numbered features as a ruled index list: `01 Capture fast — open and write, offline first`, `02 Find it later — full-text search on your device`, `03 Link your thinking — [[links]] between notes`, `04 Sync only if you ask — optional end-to-end-encrypted sync` | None required per row. Plain rows separated by hairlines; **not** a card grid (see §4/§6). |
| 6 | Privacy ("What we can't see") | Two-column ledger: "We never have" (your words, your attachments, who you write to) vs "You control" (sync on/off, export anytime as Markdown, delete everywhere). One short paragraph above. | None required. This section is the differentiator; do not bury it below pricing. |
| 7 | Pricing | Two tiers as a ledger table: **Free** (unlimited local notes, all devices, export) / **Plus £4/month billed yearly** (encrypted sync, version history 90 days, priority support). "Recommended" indicated by a top rule + label, not a lifted card. Price, period, and what is *not* included stated in the row. | Tier CTA buttons (both real links). No monthly/yearly toggle required; yearly price only, labelled as such (avoid dark-pattern toggle). |
| 8 | Testimonial | One attributed quote only (one is enough; a carousel of three is a template tell): a named-role quote, e.g. "It's the first notes app that feels like a notebook instead of a dashboard." — *A. Rahman, PhD researcher* (fictional, fixture copy). Set as a large pull-quote in the margin style. | None. |
| 9 | FAQ | 5 questions: Do I need an account? / What if I lose my device? / Can I export everything? / Does it work offline? / What does Plus sync actually encrypt? | Native `<details>/<summary>` (keyboard-operable by default, no JS library). Summary must have visible focus and ≥44px hit height. |
| 10 | Final CTA + email capture | `h2` "Start with a notebook that stays yours." Email form: labelled email input + "Send download link" button. Demo behaviour: valid submit → success message (`role="status"`): "Check your inbox — your download link is on its way." Invalid → inline error (`aria-describedby` + `role="alert"` on submit attempt): "Enter a valid email address." | Form validation states are part of the build (see §8). No backend; JS toggles demo states only. |
| 11 | Footer | Wordmark, short privacy line ("Notes stay on your device unless you turn on sync."), links: Privacy, Terms, Contact (anchors/`#` acceptable in fixture), copyright line with year. | None beyond links. |

Out of scope: blog, changelog, account/sign-up flow, dark mode, i18n,
cookie banner (fixture makes no requests — state this is a fixture if asked,
do not add a fake banner).

---

## 3. Named professional references (borrow / avoid)

1. **Obsidian — obsidian.md**
   *Borrow:* the ownership message made concrete ("your notes are files on
   your device", here adapted as local-first + Markdown export); calm
   single-column reading rhythm; keyboard-first confidence in copy
   ("open and write").
   *Avoid:* its dark, purple-glow hero treatment and dense feature sprawl —
   this brief's palette is light paper (§5) and the feature list is capped
   at four.

2. **Day One — dayoneapp.com**
   *Borrow:* journal/paper metaphor carried through typography and spacing
   rather than photography; serif display headlines; generous whitespace;
   the product shown as an actual written entry, not a device render.
   *Avoid:* dependence on lifestyle photography and app-store badge clutter;
   Northlight's trust strip is text-only and the "product shot" is a DOM
   note sheet (§2.4) that stays legible at 320px.

3. **Mullvad VPN — mullvad.net (privacy pages)**
   *Borrow:* plainspoken privacy semantics — enumerating what is *not*
   collected, in short declarative lists, with no fear imagery. This maps
   directly onto §2.6 "What we can't see".
   *Avoid:* Mullvad's deliberate austerity/wireframe feel. Northlight keeps
   the clarity but adds warmth (paper background, serif display, ruled
   paper details) so it reads as a notebook brand, not a warning label.

Rejected pattern (explicitly *not* a reference): the stock dark-gradient
hero + logo cloud + 3-card feature grid + testimonial carousel SaaS
template. Prohibited by `DESIGN_STUDIO.md` default prohibitions and wrong
for a calm paper product.

---

## 4. Chosen direction + rationale; rejected alternative

### Chosen: "The annotated notebook" (editorial margin-note system)
The page is composed like a well-kept notebook page: warm paper ground,
serif display type, hairline rules, numbered index rows, and margin
annotations that point at the product surface like a teacher's notes in a
margin. Distinctive compositional decision (anti-template, required by
`DESIGN_STUDIO.md`): **the hero's right column is a working note sheet
annotated in the margin, and features/pricing are ruled index/ledger rows
— nothing on the page is a floating card.** A generic SaaS template would
not produce a margin-annotated DOM note, a ruled feature index, or a
two-column "never have / you control" ledger.

Rationale: the metaphor *is* the positioning. Privacy-first claims are made
credible by showing the artefact (a note that exists on the device) and by
the ledger's specificity, not by badges or gradients. It also renders
robustly: everything is text + rules + one inline SVG mark, so 320px
layout, contrast, and print-like legibility are all achievable without
images.

### Rejected alternative: "Dark calm-tech" (deep-slate hero, glassy product panel, gradient accent)
Considered and rejected: (a) glassmorphism/gradient glow is a default
prohibition in `DESIGN_STUDIO.md` and reads as alarm, not calm; (b) a dark
hero would force a light-on-dark body system that fights the paper-note
metaphor and makes the dashboard sibling (§BRIEF_DASHBOARD) harder to keep
in one palette family; (c) it would drift toward the generic dev-tool
template the anti-template check exists to catch. Trade-off accepted: the
light editorial direction risks reading "plainer" at first glance — mitigated
by typographic confidence (large serif `h1`, ruled lines, margin notes),
which is a design decision, not an oversight.

---

## 5. Design tokens (concrete values — build to these)

Fixtures are dependency-free: system font stacks only, no webfont downloads,
no UI/animation libraries (`DESIGN_STUDIO.md` upstream audit).

### 5.1 Colour

| Token | Value | Use | Contrast intent (QA must measure, §9) |
|---|---|---|---|
| `--paper` | `#FBF9F4` | Page ground | — |
| `--surface` | `#FFFFFF` | Note sheet, FAQ panel | — |
| `--ink` | `#16202E` | Headings, body | ≥12:1 on `--paper` (target) |
| `--ink-2` | `#3D4A5C` | Body secondary, captions ≥14px | ≥7:1 on `--paper` |
| `--muted` | `#52627A` | Metadata, eyebrow *supporting* text only — never body copy below 14px | ≥4.5:1 on `--paper` |
| `--accent` | `#0E4D64` (deep petrol) | Primary buttons (white text), links, feature numerals, rules that carry meaning | White on `--accent` ≥7:1; `--accent` on `--paper` ≥4.5:1 |
| `--accent-strong` | `#0A3A4D` | Button hover/active | White on it ≥7:1 |
| `--accent-soft` | `#E3EEF0` | Highlighted ledger column ground, checked-item tint | `--ink` on it ≥7:1 |
| `--line` | `#D9DED3` | Decorative hairlines (rules between rows) | Decorative only — never the sole carrier of meaning |
| `--line-strong` | `#8A9A8F` | Borders of interactive elements where boundary is essential | ≥3:1 vs `--paper` |
| `--amber` | `#9A6206` | Margin annotation markers, "Recommended" label text only | ≥4.5:1 on `--paper`; large/bold use only |
| `--success` | `#256B3A` | Form success text/icon | ≥4.5:1 on `--paper`/`--surface` |
| `--danger` | `#A4262C` | Form error text/icon | ≥4.5:1 on `--paper`/`--surface` |
| `--focus` | `#0E4D64` outline + `#16202E` offset ring | Focus indicator (see §7) | ≥3:1 vs adjacent `--paper` |

No gradients anywhere, including button and hero backgrounds. No blurred/
translucent panels. Shadows: note sheet only, `0 1px 2px rgba(22,32,46,.06),
0 8px 24px rgba(22,32,46,.08)`; nothing else casts a shadow.

### 5.2 Typography

- Display (serif): `"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif`
  — `h1`, `h2`, pull-quote, note-sheet title. Fallbacks are all local/system.
- Body (sans): `-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif`
- Meta/mono (timestamps, ledger numerals where tabular alignment matters):
  `ui-monospace,"Cascadia Mono",Consolas,monospace`

| Token | Value |
|---|---|
| `--text-hero` | `clamp(2.25rem, 5vw, 3.75rem)`, line-height `1.05`, weight 600 (serif), letter-spacing `-0.01em` |
| `--text-h2` | `clamp(1.75rem, 3vw, 2.5rem)`, line-height `1.15`, weight 600 |
| `--text-h3` | `1.25rem/1.35`, weight 650 (sans) |
| `--text-body` | `1.0625rem/1.65` (17px) |
| `--text-small` | `0.875rem/1.55` |
| `--text-eyebrow` | `0.75rem`, uppercase, `letter-spacing:.12em`, weight 700, `--accent` |
| `--text-quote` | `clamp(1.375rem,2.5vw,1.75rem)/1.4`, serif, italic *off* (calm, not emotive) |

Hierarchy rule: at most two weights per family; emphasis by size/colour/rule,
not by adding weights.

### 5.3 Spacing, layout, shape

- Spacing scale (4pt base, use only these): `4, 8, 12, 16, 24, 32, 48, 64, 96` px.
- Container: `max-width:1120px`, inline padding `24px` desktop / `16px` ≤640px.
- Section rhythm: `padding-block: clamp(48px, 8vw, 96px)`; sections separated
  by `--line` hairlines, not alternating background bands (one exception:
  pricing recommended column uses `--accent-soft` ground).
- Layout grid: hero = 12-col idea at ≥1024px (headline 7 cols, note sheet
  5 cols, gap 48px); below 1024px stack (headline, trust strip, note sheet).
  Feature index: numeral (mono, `--accent`) + title + one-line description
  in a 3-track row (64px / 240px / 1fr) collapsing to stacked at ≤768px.
- Radii: buttons/inputs `8px`; note sheet `4px` (paper-like, near-square);
  FAQ panel `8px`. No pill buttons except the header CTA may be `8px` too —
  keep one radius system, no mixed pills.
- Note sheet detail: ruled lines via `repeating-linear-gradient` is
  **prohibited** (gradient rule) — rule lines must be borders on row
  elements, or a single `border-bottom` per text row. Checklist: native
  checkbox semantics are *not* used inside the static demo sheet; use a
  CSS check (border tick) with `aria-hidden` and real text "done".

### 5.4 Motion

Purposeful only; CSS transitions on `transform`/`opacity` only; no animation
library; no animated backgrounds; no scroll-jacking/parallax.

| Element | Motion |
|---|---|
| Buttons/links | `background-color .15s ease-out` (colour is exempt from transform/opacity rule as it is not positional animation; keep duration ≤200ms) |
| FAQ `<details>` | No height animation library; native instant expand is acceptable. If a CSS grid-template-rows trick is used, duration ≤200ms and it must still work with JS disabled/removed. |
| Note sheet | No entrance animation. Static on load. |
| All | `@media (prefers-reduced-motion: reduce)`: all transitions/animations `none`/`0ms` |

---

## 6. Responsive rules (320px → desktop, no horizontal scroll)

- Breakpoints: `≤1023px` hero stacks; `≤767px` feature rows stack, pricing
  ledger becomes stacked rows (tier name, price, included list, CTA — no
  horizontal scroll table); `≤639px` container padding 16px, `h1` at
  clamp minimum.
- Nav at ≤767px: links wrap under wordmark or collapse to a simple list —
  a hamburger menu is *not* required for 4 links; ensure the CTA never
  overflows and every link remains reachable without JS.
- Margin annotations: at ≤767px they become caption text directly under
  the note sheet (no absolutely-positioned labels, no leader lines crossing
  content).
- Touch targets ≥44px height for all links/buttons/summaries at every width.
- Test viewports (must-pass): 320, 375, 768, 1280 — no horizontal scrollbar,
  no clipped CTA, no overlapping annotation text.

---

## 7. Accessibility criteria (build requirements, not aspirations)

- One `h1`; logical heading order; skip link "Skip to content" as first
  focusable element, visible on focus.
- Landmarks: `header`, `nav aria-label="Primary"`, `main`, `footer`.
- Focus visible: `:focus-visible { outline:3px solid var(--accent);
  outline-offset:2px; box-shadow:0 0 0 5px var(--paper) }` equivalent —
  never `outline:none` without replacement. Focus indicator contrast ≥3:1.
- All icon-only meaning conveyed in text (no icon-only buttons on this page;
  the logo mark is decorative, wordmark text carries the name).
- Links descriptive out of context where possible ("See how privacy works"
  not "click here"). Colour is never the only differentiator: recommended
  tier also has a text label; checked checklist item also has strikethrough
  + the word context.
- Form: `<label for>` on email input; hint/error via `aria-describedby`;
  errors announced with `role="alert"` on submit; success with
  `role="status"`. Input has `autocomplete="email"`, `inputmode="email"`,
  `type="email"`.
- `prefers-reduced-motion` respected per §5.4. Text spacing/zoom: layout
  must survive 200% zoom without loss (relative units, no fixed-height text
  containers).
- Decorative inline SVG: `aria-hidden="true" focusable="false"`.

---

## 8. Component/state inventory (marketing page)

| Component | States required | Notes |
|---|---|---|
| Primary button | default / hover (`--accent-strong`) / focus-visible / active (filter brightness none — use `--accent-strong` + `transform:none`; no press-shift) | ≥44px height, 16px+ text |
| Text/secondary link | default / hover (underline offset) / focus-visible | Never colour-only hover |
| Header nav link | default / hover / focus-visible / active-section (optional; if used, `aria-current="true"` + underline, not colour alone) | |
| FAQ `<details>` | closed / open / hover on summary / focus-visible on summary | Chevron must be CSS border/shape, rotates 0→90deg ≤200ms, disabled under reduced-motion; summary hit height ≥44px |
| Email input | default / focus (border `--accent` + focus ring) / invalid (border `--danger`, error text below, `aria-invalid="true"`) / valid-success (success text, input returns to default border) | Demo JS only; must not fake-submit anywhere |
| Pricing tier (recommended) | default; column ground `--accent-soft`, 2px top rule `--accent`, label "Recommended" in `--amber` bold + `--ink` context text | Not a card lift/shadow treatment |
| Note sheet checklist | done item: tick + muted strikethrough text; pending item: empty box outline | Static demo; no fake interactivity |

---

## 9. Acceptance criteria for QA (measurable; must-pass vs subjective)

### Must-pass (objective — any failure = FAIL, subjective PASS cannot override)
1. Renders with **zero console errors** (favicon 404 excepted and noted).
2. **No horizontal scroll** at 320 / 375 / 768 / 1280px (checked on the
   rendered page, screenshots attached).
3. Every interactive element (nav links, CTAs, FAQ summaries, form) is
   **keyboard-reachable and operable**; focus indicator visible in
   screenshots at each stop; no `outline:none` without replacement.
4. **Measured contrast** (director/QA script against rendered styles):
   `--ink` on `--paper`, `--ink-2` on `--paper`, white on `--accent`,
   `--accent` on `--paper`, `--muted` on `--paper` (≥4.5:1 for text use),
   `--success`/`--danger`/`--amber` text pairs (≥4.5:1), `--ink` on
   `--accent-soft` — all ≥4.5:1 for text, ≥3:1 for UI boundaries/indicators.
   Report the measured numbers, not the intended ones.
5. `prefers-reduced-motion: reduce` emulated: no transitions/animations run.
6. Form demo states reachable: invalid email → inline error + `aria-invalid`;
   valid email → `role="status"` success message. Both operable by keyboard.
7. FAQ: all 5 `<details>` expand/collapse by keyboard (Enter/Space on
   summary) with JS disabled as well as enabled.
8. Touch targets: all interactive elements ≥44px tall (measured bounding boxes).
9. Prohibitions audit: no CSS gradients, no `backdrop-filter`/glass panels,
   no card-grid feature layout, no animated background, no external
   fonts/libraries loaded (network check or source grep; record result).
10. Heading/landmark/skip-link structure per §7 (DOM inspection recorded).

### Subjective (labelled, named critic = creative-director, separate session)
- Distinctiveness: margin-annotated note + ruled index/ledger composition
  reads as Northlight, not a SaaS template (screenshot critique vs §3–§4).
- Brand fit: calm/paper/privacy tone consistent across hero, privacy
  ledger, and pricing.
- Hierarchy quality: privacy promise and price findable within one scroll
  at 375px (critic timed/task-check, reported as observed behaviour, not a
  conversion claim).

### Evidence required
Desktop (1280) / tablet (768) / mobile (375, 320) screenshots; focus-visible
capture; reduced-motion capture note; contrast measurement output; console
log. Fixture lives in `fixtures/` only; nothing here is production claims
copy — testimonial/figures are fictional fixture content.
