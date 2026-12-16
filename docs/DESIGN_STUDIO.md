# Design Studio — Canonical Design Direction, Visual Standards & Workflow (Phase 7)

## Upstream audit (2026-12-16, GitHub API; nothing installed or copied)

| Source | Commit pinned | License | Disposition |
|---|---|---|---|
| Anthropic `anthropics/skills` (frontend-design) | `c82f95bc` | **no LICENSE file found** | REFERENCE ONLY (no copying without license) |
| Vercel Labs `agent-skills` (web-design-guidelines, react-best-practices) | `18e8440f` (Phase 5 audit) | **no LICENSE file** | REFERENCE ONLY (Phase 5 decision stands) |
| shadcn/ui `shadcn-ui/ui` | `e6e247e8` | MIT | REFERENCE (component philosophy: composable/accessible defaults; no code copied — fixtures are dependency-free) |
| Motion Primitives `ibelick/motion-primitives` | `120f64f6` | MIT | REFERENCE (purposeful micro-interactions; no library adopted — CSS-only motion in fixtures) |
| HumanLayer `humanlayer/skills` → `plugins/show-me/skills/show-me` | `4d69d20f` | MIT | CONCEPT ADAPTED (`feature-map-statechart` + interactive HTML prototypes; upstream is transcript/diagram-oriented, Cursor-plugin packaged) |
| Existing V18/global design skills | local | user-owned install | CANONICAL where proven: `design-system-audit`, `visual-parity`, `accessibility-audit`, `modern-web-guidance`, `browser-verification` |

Dedupe: one canonical direction capability (`creative-director` + `design-system-audit`/`visual-parity` skills),
one implementation path (`frontend-specialist` + tokens/CSS-first), one verification path (Playwright screenshots +
measurable contrast + QA in-browser checks + principal-reviewer visual audit). No UI library installed globally.

## Workflow (design-first, for substantial interface work)
1. **Understand**: audience, business goal, functional requirements (from the dispatch brief; missing goals = BLOCKED question, not invented positioning).
2. **Research references**: 2–3 named professional references with what to borrow/avoid (creative-director artifact).
3. **Directions**: 2–3 candidate visual directions with trade-offs; director/user selects (subjective/consequential → human approval gate).
4. **Systems**: typography scale, palette (with contrast intent), layout grid, spacing scale, imagery, motion rules — written as tokens before code.
5. **Prototype**: interactive HTML in the fixture tree (real DOM, rendered — never a generated mockup image as evidence).
6. **Render evidence**: Playwright screenshots desktop/tablet/mobile + interaction/error-state captures.
7. **Critique**: Creative Director independently critiques screenshots vs brief/rubric (distinct session from builder).
8. **Correct**: Frontend Specialist fixes accepted critique items (one bounded round unless director extends).
9. **Verify**: QA lead (rendered interactions, states, responsive) + measurable contrast script (director-executed).
10. **Accept**: only when rubric must-pass items (§Rubric) are met; subjective verdicts labeled subjective, with the critic named.

## Design quality contract (assessed per fixture)
Layout/composition · typography/hierarchy · color harmony + measured contrast · spacing consistency ·
component/interaction states (hover/focus/active/disabled/loading/empty/error) · motion purpose+performance ·
responsive behavior (320px→desktop, no h-scroll) · accessibility (labels, focus visible, keyboard, reduced-motion) ·
brand suitability (per brief) · distinctiveness (anti-generic-template check: at least one brief-specific compositional decision a template wouldn't make).
Default prohibitions (unless brief explicitly requires): gradients as decoration, glassmorphism, card-grid-everything,
animated backgrounds, stock-feeling hero+3-cards SaaS template, unearned animation libraries.

## Motion & interaction standards
Purposeful only (feedback, wayfinding, state change comprehension). `prefers-reduced-motion` respected (media query
disables non-essential animation). Touch targets ≥44px; all interactions keyboard-operable with visible focus.
Performance measured, not assumed: animations limited to transform/opacity; screenshot + interaction timing recorded
where claimed. No animation library adopted in fixtures (CSS transitions only).

## Visual evaluation rubric (QA + reviewer use)
Must-pass (objective): renders without console errors (except known favicon), no horizontal scroll at 320/375/768/1280,
all interactive elements reachable/operable, contrast pairs ≥4.5 text / ≥3.0 UI (measured script), focus visible,
reduced-motion respected, empty/error states present where brief requires.
Subjective (labeled, named critic): distinctiveness, brand fit, hierarchy quality, delight. Subjective PASS never substitutes for a failed must-pass.

## Anti-slop engineering (Dex amendment, Phase 7 pilot)
Upstream audited: `SprocketLab/slop-code-bench` (MIT, `de70a479` — sequential-change erosion benchmark),
`dmmulroy/anti-slop` (MIT, `63dbb09f` — Oxlint rules; TS/JS only, **pilot-not-enforced**: our JS is fixture-small, rules evaluated conceptually vs architecture_check), `Factory-AI/eslint-plugin` (Apache-2.0, `e713ca4f` — custom linters; not installed, evaluated as reference).
V19 position: deterministic gates already in repo (architecture_check A1–A7, property checks, exact-set validator)
are the anti-slop enforcement; benchmark = sequential-change exercise on a disposable copy measuring regression
suite + LOC/complexity deltas + gate violations per checkpoint (evidence in `evidence/anti-slop-benchmark.md`).
New rules enter as report-only pilots first; proven recurring defects graduate to gates (recall skill conversion path).
Token/time costs recorded per checkpoint where measurable; no improvement claimed without before/after numbers.

## Trust-ladder / planning scaling (Dex amendment)
Planning depth scales with reversal cost: trivial changes → direct small PR-style change; expensive-to-reverse
(architecture/data) → ADR + alternatives + MEASURED assumptions (system-design skill). Feature flags only where a
real staged rollout exists (fixtures: not applicable, noted). Disposable prototypes live in `fixtures/` only.
