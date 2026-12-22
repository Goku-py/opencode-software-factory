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
where claimed. No animation library is adopted in fixtures (CSS transitions only).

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
