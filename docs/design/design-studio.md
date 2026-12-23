# Design Studio - design direction, visual standards and workflow

Configuration **V22**. The design roles are `design-reviewer` (direction and critique),
`frontend-engineer` (implementation), `accessibility-reviewer` (barriers), `qa-verifier`
(rendered verification) and `code-reviewer` (independent review). Browser/MCP authentication is
environment-dependent and is reported blocked when unavailable.

## Upstream audit (2026-12-16; nothing installed or copied)

| Source | Commit pinned | License | Disposition |
|---|---|---|---|
| Anthropic `anthropics/skills` (frontend-design) | `c82f95bc` | **no LICENSE file found** | REFERENCE ONLY (no copying without license) |
| Vercel Labs `agent-skills` (web-design-guidelines, react-best-practices) | `18e8440f` | **no LICENSE file** | REFERENCE ONLY |
| shadcn/ui `shadcn-ui/ui` | `e6e247e8` | MIT | REFERENCE (component philosophy; no code copied) |
| Motion Primitives `ibelick/motion-primitives` | `120f64f6` | MIT | REFERENCE (micro-interactions; CSS-only motion in fixtures) |
| HumanLayer `humanlayer/skills` | `4d69d20f` | MIT | CONCEPT ADAPTED (`feature-map-statechart`) |
| Existing V18/global design skills | local | user-owned install | CANONICAL where proven |

Dedupe: one direction capability (`design-reviewer` + `design-system-audit`), one implementation
path (`frontend-engineer` + tokens/CSS-first), one verification path (Playwright screenshots +
measured contrast + QA in-browser checks + `code-reviewer` visual audit). No UI library is
installed globally.

## Reference archetypes (studied 2026-12-23)

Six reference sources were studied on 2026-12-23 for direction vocabulary. Research used the
built-in web tools because Firecrawl was unavailable (explicit fallback, not a preference).
Nothing was installed or copied from them.

| Source | Studied for | What it contributed |
|---|---|---|
| componentry.dev | component craft | animated component showcase, playgrounds, microinteractions |
| motion.dev | motion craft | layout, gestures, scroll-linked values, springs, 3D, performance tooling |
| Awwwards SOTY | award ceiling | WebGL/3D, art direction, storytelling, custom type; winners include Lando Norris 2025, Igloo Inc 2024, Lusion v3 2023 |
| Awwwards SOTM | award tier | the tier below SOTY |
| Awwwards nominees | emerging tier | the emerging tier |
| siteofsites.co | curation taxonomy | Big Type, Experimental, Grid, Type-Based, Mode switching, 3D elements, Scrollitelling, Menu bar, Creative coding |

The taxonomy names are recorded as the curation site labels them; they are vocabulary for
reference discussion, not requirements to imitate.

## Workflow (design-first, for substantial interface work)

1. **Understand**: audience, business goal, functional requirements (missing goals = a BLOCKED
   question, not invented positioning).
2. **Research references**: 2-3 named professional references with what to borrow/avoid
   (`design-reviewer` artifact).
3. **Directions**: 2-3 candidate visual directions with trade-offs; the Director/user selects
   (subjective/consequential -> human approval gate).
4. **Systems**: typography scale, palette (with contrast intent), layout grid, spacing scale,
   imagery, motion rules - written as tokens before code.
5. **Prototype**: interactive HTML in the fixture tree (real DOM, rendered - never a generated
   mockup image as evidence).
6. **Render evidence**: Playwright screenshots desktop/tablet/mobile + interaction/error-state captures.
7. **Critique**: `design-reviewer` independently critiques screenshots vs brief/rubric (distinct
   session from the builder).
8. **Correct**: `frontend-engineer` fixes accepted critique items (one bounded round unless the
   Director extends).
9. **Verify**: `qa-verifier` (rendered interactions, states, responsive) + measured contrast check.
10. **Accept**: only when rubric must-pass items are met; subjective verdicts are labeled with the
    critic named.

## Creative direction gate and visual verification

**Gate before implementation**: a direction brief is required before any implementation. It covers
identity, typography, composition and motion language, as 2-3 options with trade-offs. Implementation
does not start until a direction is selected (the Director/user selects; subjective or consequential
choices are a human approval gate, consistent with the workflow above).

**Verification after implementation** - all of the following are required before acceptance:

- desktop and mobile renders;
- interaction captures (states and transitions exercised, not just static screens);
- a reduced-motion pass (`prefers-reduced-motion` verified in the render);
- a console check (no console errors beyond a known favicon).

Missing evidence is a NOT_TESTED item, not a pass.

## Design quality contract (assessed per fixture)

Layout/composition · typography/hierarchy · color harmony + measured contrast · spacing
consistency · component/interaction states (hover/focus/active/disabled/loading/empty/error) ·
motion purpose+performance · responsive behavior (320px to desktop, no horizontal scroll) ·
accessibility (labels, focus visible, keyboard, reduced-motion) · brand suitability · distinctiveness
(at least one brief-specific compositional decision a template would not make).

Default prohibitions unless the brief requires them: decorative gradients, glassmorphism,
card-grid-everything, animated backgrounds, stock hero+3-cards SaaS templates, unearned animation
libraries.

## Motion and interaction standards

Purposeful only (feedback, wayfinding, state-change comprehension). `prefers-reduced-motion` is
respected. Touch targets >=44px; all interactions keyboard-operable with visible focus.
Performance is measured, not assumed: animations limited to transform/opacity; timing recorded
where claimed. In fixtures, no animation library is adopted (CSS transitions only) - that is the
fixture rule. For real projects, the `interactive-media` skill governs library selection per
project (motion is the default UI layer); see [Animation library selection](#animation-library-selection).

## Motion language

Every site defines its motion language as part of the direction brief, before implementation:

- **Named motion character**: one name for how the site moves, chosen per site from the brief
  (for example precise, playful, cinematic) and recorded in the direction brief.
- **Duration/easing/spring tokens**: named tokens for durations (fast/base/scene), easings
  (standard/enter/exit) and springs (stiffness/damping) where a spring is used. Values are
  recorded where claimed - never asserted without measurement.
- **Entrance grammar and stagger**: how elements enter (order, delay, stagger step) and what enters
  together versus separately.
- **Scroll narrative**: what changes as the user scrolls, and which moments are scroll-linked
  values versus one-shot triggers.
- **Microinteraction tone**: the feel of hover/focus/press/state-change feedback, consistent with
  the named character.
- **Interruption rules**: what happens when a motion is interrupted (reversal, completion,
  cancellation); an interruption must never strand the UI in an inconsistent state.
- **Reduced-motion equivalent**: every motion has a `prefers-reduced-motion` equivalent (static or
  cross-fade) that preserves comprehension.
- **Performance budget**: a stated budget for what may animate (transform/opacity), measured before
  and after, with the evidence recorded.

Motion must serve the brand and the user journey. Decorative motion that competes with the task is
rejected in critique regardless of technical quality.

## Animation library selection

When a brief needs more than the CSS-only fixture default, select a library by layer, not by
familiarity:

1. **Inspect existing dependencies first** - reuse what the project already ships before adding
   anything.
2. **One engine per layer** - no two libraries doing the same job.
3. **Verify licenses before adoption** - an unlicensed source is reference-only.

| Layer | Preferred engine |
|---|---|
| React UI motion | motion |
| SVG timelines | anime |
| Played graphics (exported animation) | Lottie |
| Canvas scenes | Konva |
| 3D | Lume / Three |
| Offline motion graphics | motion-canvas |
| Offline 3D assets | Blender |

No redundant animation engines: if a layer already has an engine, extend it instead of adding a
second one.

## Visual evaluation rubric (QA + reviewer)

Must-pass (objective): renders without console errors (except a known favicon), no horizontal
scroll at 320/375/768/1280, all interactive elements reachable/operable, contrast pairs >=4.5 text
/ >=3.0 UI (measured), focus visible, reduced-motion respected, empty/error states present where
the brief requires.

Subjective (labeled, named critic): distinctiveness, brand fit, hierarchy quality, delight.
Subjective PASS never substitutes for a failed must-pass.

## Anti-slop engineering

Deterministic gates in the repo (catalog/policy validator, installer/config regression suites) are
the anti-slop enforcement. New rules enter as report-only pilots first; proven recurring defects
graduate to gates.

## Trust-ladder / planning scaling

Planning depth scales with reversal cost: trivial changes -> direct small change;
expensive-to-reverse (architecture/data) -> ADR + alternatives + measured assumptions. Disposable
prototypes live in scratch trees outside this installer repository.

## History

The V19 phase record (with `creative-director`, `frontend-specialist`, `qa-lead`,
`principal-reviewer`, and the V19 autonomy probes) is superseded. See the
[history index](../history/README.md).
