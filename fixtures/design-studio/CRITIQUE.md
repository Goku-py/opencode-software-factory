# CRITIQUE — Phase 7 Design Studio Step 7 (Independent Visual Critique)

- Critic: creative-director (author of the briefs in `fixtures/design-studio/briefs/`;
  **not** the builder — builder was frontend-specialist). This is a distinct-session
  critique of the *built, rendered* result, per `docs/DESIGN_STUDIO.md` workflow step 7.
- Date: 2026-12-16 (date-only)
- Evidence read as images: `evidence/design-studio/marketing-{desktop,tablet,mobile}.png`,
  `evidence/design-studio/dashboard-{desktop,tablet,mobile}.png` (full-page captures;
  desktop 1280, tablet 768, mobile 375 per QA report).
- Briefs re-read: `BRIEF_MARKETING.md`, `BRIEF_DASHBOARD.md`. Rubric: `DESIGN_STUDIO.md`
  §§Design quality contract / Visual evaluation rubric.
- QA report read: `fixtures/phase4/qa/STUDIO_QA.md`. Interactions are **not** re-verified
  here (per dispatch): QA PASS is taken as given — marketing form invalid→error→success,
  FAQ open; dashboard 30d dataset swap, crash-reports on/off round-trip, Error→Retry→Normal,
  Empty state; console clean except accepted favicon 404; no overflow/clipping seen at
  any viewport. This critique judges **visual quality only**, plus evidence gaps.
- Rubric discipline: must-pass items are objective; subjective items are labelled
  SUBJECTIVE with reasoning. A subjective PASS never substitutes for a failed/unproven
  must-pass. Contrast ratios were **not** measured by me from screenshots (screenshots
  cannot prove ratios) — suspect pairs are flagged as gates, not declared failures.

## Evidence limitations (apply to both fixtures)

The six captures show only the **default/normal state** of each page:

- Marketing: FAQ shown closed only; email form shown in default state only; no
  focus-visible capture; no reduced-motion capture.
- Dashboard: Loading, Empty, and Error states, chart-bar focus, and the mobile
  nav drawer open are **not pictured**. QA exercised Empty/Error/Retry functionally
  (DOM snapshots), so their *behaviour* is PASS — but their *visual* quality is
  unassessed by this critique and unproven by the supplied screenshots.
- No measured-contrast output, touch-target measurements, or reduced-motion
  confirmation is included in `STUDIO_QA.md`. Those are rubric must-pass items
  (workflow step 9, director-executed) and remain **NOT YET EVIDENCED** at critique
  time. This gates both verdicts below: neither fixture can be ACCEPT until the
  measurement evidence exists, regardless of how good the screenshots look.

---

# 1. Marketing fixture (Northlight Notes marketing site)

## 1.1 Must-fix defects (objective; brief/rubric-tied)

| ID | Severity | Viewport(s) | Location | Defect |
|---|---|---|---|---|
| M-1 | Medium | All (worst desktop) | Hero, below note sheet | **Margin annotations lost their leader rules and read as captions.** Brief §2.4/§4 requires margin annotations *with leader rules* pointing at the note sheet — the build's signature anti-template device. Rendered: two saturated orange numbered chips ("Stored on this device", "No account, no cloud row") stacked as a caption list under the sheet, with no rule connecting marker to artefact. The distinctive decision is present in name only; at a glance it reads as bullet footnotes. Fix: restore a visible leader rule (hairline from sheet edge to annotation) or reposition annotations into the right margin at desktop; also bring the chip colour onto the brief's `--amber #9A6206` token (rendered chips look brighter/more orange than the token). |
| M-2 | Medium | Desktop, tablet | Privacy §"What we can't see" | **Two-column ledger is vertically unbalanced and the right column became a card.** The tinted "You control" panel is a solid rounded block whose bottom extends well past the left column's last item, leaving an empty tail inside the tint; column bottoms misalign noticeably. Brief §2.6 specified a ruled ledger; a solid tinted rectangle with a void at its foot reads as a generic card — the exact treatment the brief told the builder to avoid for ledgers. Fix: equalise column heights (align hairline rows across both columns) or drop the solid tint in favour of a top rule + label, matching the pricing ledger's treatment. |
| M-3 | Low–Medium | Desktop, tablet | Features §"An index, not a grid" | **Description column is detached by a conspicuous void.** Each index row places numeral + title at the far left and its one-line description near the centre of the container, leaving a large empty gap that severs title from explanation; rows read as fragments requiring a long eye-travel. Brief §5.3 specified a 64/240/1fr track, but as rendered the gap dominates the section at 1280/768. Fix: tighten the title track (or let description sit closer) so each row scans as one unit. |
| M-4 | Medium | Mobile (375) | Header | **Primary CTA is orphaned on its own row.** At 375px the header stacks wordmark → nav links → full-left CTA button as a third detached row before the hero eyebrow. The brief permitted nav wrap, but the result fragments the header into three left-aligned lines and pushes the hero down; the CTA no longer reads as part of the header at all. Fix: keep CTA inline with the wordmark/nav row (shrink nav spacing) or make the wrapped CTA span a deliberate full-width header band — not a dangling left-aligned button. |
| M-5 | **High (gate)** | All | Evidence, not pixels | **Must-pass measurement evidence is missing.** No measured contrast script output, no focus-visible capture, no reduced-motion confirmation, no ≥44px touch-target measurements were supplied with the QA report (which covers interactions and console only). Several small muted texts render pale at screenshot scale (trust strip, note-sheet meta line, pricing "forever/billed yearly", footer line) — I make **no** claim they fail; the point is that, per rubric, unmeasured = unproven, and unproven must-pass blocks ACCEPT. Also missing: visual captures of FAQ-open and form error/success states (function PASS per QA; visual quality unassessed). Fix is evidence production (step-9 contrast script + state/focus captures), not necessarily redesign. |

## 1.2 Subjective assessments (labelled; critic: creative-director)

- **SUBJECTIVE — Distinctiveness: PASS with reservations.** The ruled feature index,
  pricing ledger, text-only trust strip and a DOM note sheet with specific copy
  ("Notes on the tidal marsh… the herons were further out than yesterday") genuinely
  separate this from the stock hero+3-cards template, and specificity of copy earns
  real credit. But M-1 weakens the one device that was meant to be unmistakably
  Northlight, and the overall spacing rhythm (very generous vertical padding, widely
  separated sections) drifts toward generic calm-SaaS. A template with a serif font
  swap could produce much of what is rendered except the note sheet itself.
- **SUBJECTIVE — Hierarchy: PASS.** Serif `h1` ("A notebook that stays yours.")
  dominates correctly; section `h2`s are consistent and scannable; the privacy
  promise is findable in the hero and again in §"What we can't see" before pricing —
  brief §1's findability goal is visibly met at 375px. One reservation: the
  testimonial renders as modest body-size text under a short rule rather than the
  brief's large pull-quote (§5.2 `--text-quote` up to 1.75rem); it reads as a
  paragraph with attribution, not a moment of emphasis, and floats in a large
  whitespace field between pricing and FAQ.
- **SUBJECTIVE — Brand fit: PASS.** Warm paper ground, petrol accent, hairline rules
  and bookish copy coherently signal "calm notebook, privacy-first" across all three
  viewports; no gradients, glass, or stock imagery intrude. The too-orange annotation
  chips (M-1) are the only off-palette note.
- **SUBJECTIVE — Delight: WEAK PASS.** The tidal-marsh note is charming and earns a
  moment of delight; beyond that the page is deliberately plain to a fault — the
  testimonial and final-CTA sections are the emptiest stretches and could carry one
  more moment of notebook character (e.g. the margin-note motif) without breaking calm.

## 1.3 What works (specific, brief-tied — praise where earned)

- Hero really is two-column at desktop (headline left, note sheet right) and stacks
  cleanly at tablet/mobile with annotations becoming captions, per brief §6.
- Note sheet is a real DOM artefact: serif title, meta line, ruled text rows,
  checked item rendered with strikethrough + "(done)" (brief §8's not-colour-alone
  rule honoured), and credible specific copy instead of lorem ipsum.
- Feature index and pricing ledger honour the anti-card-grid direction: hairline
  rows, no floating cards, no shadows beyond the note sheet.
- Pricing: Plus tier tint + "RECOMMENDED" text label (not colour alone), price +
  billing period + "Not included" lines all visible; no monthly/yearly toggle
  dark pattern.
- Email form at desktop sits inline (input + button) with its hint text; FAQ panel
  rows are evenly ruled with right-aligned chevrons.

## 1.4 Verdict — Marketing: **ACCEPT-WITH-FIXES** (M-1, M-2, M-3, M-4, M-5)

No rubric must-pass is *visibly* failed in the screenshots (rendering, no-overflow,
and operability are QA-PASS), so REJECT/redesign is not warranted — the direction is
right and the build is close. But M-5 (unproven contrast/focus/motion/state evidence)
is a hard gate, and M-1/M-2 strike at the brief's signature compositional decisions.
Subjective PASS on distinctiveness/brand-fit does not override M-5.

---

# 2. Dashboard fixture (Northlight Ops analytics)

## 2.1 Must-fix defects (objective; brief/rubric-tied)

| ID | Severity | Viewport(s) | Location | Defect |
|---|---|---|---|---|
| D-1 | Medium–High | Mobile (375) | Topbar | **Topbar wraps into three incoherent fragments.** Segmented control sits alone on row 1; "Last updated 16 Dec 2026, 09:00" alone on row 2; Refresh button orphaned right-aligned on row 3. Three related controls, three rows, no grouping — the eye cannot tell they belong to one toolbar, and Refresh reads as a stray page element. Brief §6 required the <768 topbar to stay compact and coherent. Fix: one deliberate arrangement, e.g. segmented + Refresh on one row (timestamp as a small line under the title), or timestamp + Refresh paired — but not a three-row cascade. |
| D-2 | Medium | Mobile (375) | Recent activity | **Transformed table's caption and label column are cramped/misaligned.** The caption ("Metadata only — note content is never shown…") is constrained to a narrow column roughly 40% of the panel width, leaving a conspicuous blank field to its right; inside each stacked row the "PSEUDONYMOUS ID" label wraps to two lines ("PSEUDONYMOUS / ID") while values sit single-line, so label/value pairs ragged-misalign down the list. The no-h-scroll transformation itself works (QA PASS); its typography does not. Fix: caption full panel width; widen/rebalance the label column or shorten the label (e.g. "Pseudonym") so pairs align. |
| D-3 | Medium | All (worst desktop); also mobile | Fixture-states panel (bottom) | **Test panel is oversized, mostly empty, and off-palette.** On desktop the dashed panel extends a large blank area beneath the four state buttons — it is the last and emptiest element on every capture, reading as unfinished. Its heading renders in alarm red, clashing with the calm petrol/ink palette and semantically mimicking an error directly above a control labelled "Error". At mobile the "Error" button orphans onto a second row. The brief required a *visually distinct, clearly labelled* test affordance — distinct is achieved; bloated and red ≈ not. Fix: shrink panel to content height, move heading to `--ink`/`--danger` only if token-justified (prefer ink with the dashed border doing the signalling), keep buttons on one row at mobile by allowing smaller padding. |
| D-4 | Low–Medium | Mobile (375) | Chart | **"Highest" label crowds the axis on mobile.** The always-visible max-bar label ("142 Highest") sits immediately against the 150 gridline zone at 375px; it remains legible but tight, and any data change (30d/90d bars) risks collision with the top tick label. Brief §2.4 required the max label always visible — it is — but the mobile chart headroom is too small for comfort. Fix: add chart top headroom at small widths or place the label inside/under the bar value at ≤480px. |
| D-5 | **High (gate)** | All | Evidence, not pixels | **Must-pass measurement/state evidence missing (same class as M-5).** No measured contrast for sidebar secondary text (`#C7D2DC` on ink), delta `--good`/`--bad` text, or `--muted` axis labels; no Loading/Empty/Error screenshots; no chart-bar focus capture; no mobile drawer-open capture; no touch-target or reduced-motion evidence in the supplied QA report (interactions PASS by DOM snapshot). Empty/Error *behaviour* is proven; their *visual* quality and all contrast pairs are NOT_TESTED visually. ACCEPT is blocked until step-9 evidence exists. |

## 2.2 Subjective assessments (labelled; critic: creative-director)

- **SUBJECTIVE — Distinctiveness: PASS, narrower than marketing.** The joined KPI
  ledger strip (shared borders, no gaps, no shadows — exactly brief §4's signature),
  ink sidebar rail, notebook-rule gridlines, and the privacy rule printed as the
  table caption together deliver "ops ledger". Reservation: chart, activity, and
  settings are conventional separate white panels, so beyond the KPI strip the page
  is a competent, familiar Linear-esque shell; a generic admin template recoloured
  petrol/paper would approximate much of it. The tablet 2×2 KPI treatment (still one
  joined bordered ledger) is a genuinely good responsive translation of the idea.
- **SUBJECTIVE — Hierarchy: PASS on desktop/tablet, WEAK at mobile.** Desktop scan
  order is exemplary: KPI values dominate, chart summary sentence answers JTBD3 in
  words, activity rows scan by petrol event names. At 375px, D-1/D-2 fragment the
  toolbar and table intro, and the page becomes a very long single column (inherent
  to the content, accepted) — hierarchy survives but momentum is lost. Settings
  switches dropping below their descriptions at mobile (rather than right-aligned)
  also breaks the desktop scan axis; tolerable, listed here rather than as must-fix.
- **SUBJECTIVE — Brand fit: PASS with one exception.** Same ink/petrol/paper family
  as marketing, denser register as briefed; crash-reports default Off with the
  visible status line "Crash reports off — nothing is sent." is the privacy brand
  enacted, not just claimed. Exception: the red fixture-panel heading (D-3) is the
  single most alarming colour moment on the page — in a product whose pitch is calm,
  the test scaffolding should not out-shout the product.
- **SUBJECTIVE — Density/calibration: PASS.** Desktop answers JTBD1 at a glance
  (critic-observed scan, not a timed-usability claim). Sidebar's large empty lower
  third on desktop is dead space the brief didn't forbid; it slightly dilutes the
  rail's authority but is not a defect worth a must-fix.
- **SUBJECTIVE — Delight: NEUTRAL/not applicable.** An ops tool neither needs nor
  gets delight points here; the "142 Highest" ink bar is a small, correct flourish.

## 2.3 What works (specific, brief-tied — praise where earned)

- KPI strip is precisely the briefed object: one joined ruled ledger, tabular
  numerals, delta arrows **with** words ("vs prior 7d") so direction is never
  colour-alone; tablet 2×2 keeps it joined rather than exploding into cards.
- Chart: flat petrol bars (no gradient), max bar in ink with textual "Highest"
  label, adjacent one-line summary naming the peak day/value, "Data table" path
  present for exact values.
- Activity table: mono timestamps, truncated pseudonymous IDs (`u_8f3c…`), device
  classes only — the metadata-only privacy invariant (brief §9.10) is visibly
  honoured in every viewport, including the stacked mobile transformation.
- Settings: On/Off words beside every switch (not colour-alone), crash-reports Off
  by default with plain-language consequence ("Sends only app version and device
  class — never note content").
- Segmented range pressed state (7d) is unambiguous at all widths; sidebar active
  item (Overview) is marked by ground + tick, and the tablet icon rail preserves
  the shell without label clutter.
- No gradients, glass, or glow anywhere — the rejected "dark ops console" stayed
  rejected in the build.

## 2.4 Verdict — Dashboard: **ACCEPT-WITH-FIXES** (D-1, D-2, D-3, D-4, D-5)

The core composition (joined KPI ledger, ink rail, ruled chart, metadata table)
is delivered and QA interactions PASS, so redesign/REJECT is unwarranted. The
mobile topbar/table typography (D-1, D-2) and the fixture panel (D-3) are visible
quality defects in captured evidence, and D-5's missing measurement/state captures
gate ACCEPT under the rubric. Fix those, re-shoot mobile + states, and this fixture
is ready to accept.

---

# 3. Summary for the director (step 8 input)

| Fixture | Verdict | Must-fix items | Subjective headline |
|---|---|---|---|
| Marketing | ACCEPT-WITH-FIXES | M-1 leader rules/annotations, M-2 privacy panel balance, M-3 feature-index void, M-4 mobile header CTA orphan, M-5 evidence gate (contrast/focus/motion/state captures) — **5** | Distinctiveness PASS w/ reservations; hierarchy & brand PASS |
| Dashboard | ACCEPT-WITH-FIXES | D-1 mobile topbar cascade, D-2 mobile caption/label column, D-3 fixture panel size/colour/wrap, D-4 chart label headroom, D-5 evidence gate (contrast/state/focus/drawer captures) — **5** | Distinctiveness PASS (narrower); hierarchy PASS desktop, WEAK mobile; brand PASS |

Recommended bounded correction round: M-1–M-4 and D-1–D-4 are small, local CSS/
layout fixes; M-5/D-5 are evidence tasks (director's contrast script + captures of
FAQ-open, form error/success, dashboard Loading/Empty/Error, chart focus, drawer
open). No direction change, no new components. Re-critique of re-shot mobile/deskop
frames only; interactions need no re-verification unless the fixes touch behaviour.
