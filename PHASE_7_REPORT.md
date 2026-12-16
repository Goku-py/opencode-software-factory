# OpenCode Software Factory V19 — Phase 7 Report (Advanced Design Studio + Dex amendments)

Date: 2026-12-16 · Scope: reference-driven design workflow, two benchmark fixtures, visual verification,
system-design/reliability/database canonical skills, deterministic anti-slop pilot, trust-ladder integration.
Constraints honored: V18 untouched (close-out hashes §8), no global install, no push, no new packages/libraries
installed (upstream evaluated by API/web reads only; zero upstream code copied), user model preserved.

## Acceptance summary

| Gate item | Status | Evidence (short) |
|---|---|---|
| Canonical design capability (deduped) | **PASS** | docs/DESIGN_STUDIO.md audit: Anthropic/Vercel reference-only (no LICENSE), shadcn/Motion Primitives reference (MIT, nothing copied/installed), HumanLayer show-me concept-adapted; one direction owner (creative-director) + one build path (frontend tokens/CSS) + one verification path (Playwright+contrast+QA+reviewer) |
| Design-first workflow executed | **PASS** | Briefs (audience/goals/references/directions rejected+taken/tokens) → builds → screenshots → creative critique → fixes → QA verify → reviewer (below) |
| Benchmark A marketing site | **PASS** | fixtures/design-studio/marketing/ rendered + interactions PASS (QA); critique ACCEPT-WITH-FIXES → all 5 must-fix cured (M-5 evidence via contrast+captures) |
| Benchmark B dashboard | **PASS** | fixtures/design-studio/dashboard/ rendered + range/switch/states interactions PASS (QA); critique D-1..D-4 cured, D-5 evidence closed (studio contrast 50/50 incl. dashboard 26 + state captures) |
| Visual verification (real renders) | **PASS** | 16 evidence screenshots on disk (1280/768/375/320 ×2 fixtures + FAQ-open/form-error/loading/empty/error/drawer/chart-focus×2); console clean except favicon 404 (marketing) |
| Accessibility/motion | **PASS (measured+inspected)** | Studio contrast 50/50 + AC-09 14/14 todo pairs PASS (token-computed); reduced-motion CSS present all fixtures; focus ring visible in full-page recaptures (Tab-keyboard walk NOT_TESTED) |
| System-design standards (Dex/Eric Tech amendments) | **PASS** | ADR-0001 rejects premature microservices/sharding/cache/Kafka with quantified triggers; SCENARIOS S1–S7 discriminating (queue ADOPTED only where async workload real); DB_SELECTION + RELIABILITY artifacts |
| Anti-slop benchmark | **PASS (pilot)** | evidence/anti-slop-benchmark.md: 3 sequential checkpoints, gates green each (+7 LOC), 1 gate false-positive found+fixed (xmlns) — no improvement claimed beyond recorded metrics |
| Independent review | **PASS after cures** | Initial NO-SHIP (H1 stale chart-focus evidence, H2 contrast scope) → cures executed → focused confirmation **SHIP**, remaining Highs none (see §7) |
| Regression | **PASS** | verify.py 5/5 gates (§8); validate 130 PASS/0 FAIL; integration 23/23 |

## 1. Baseline
Clean @ `b758100` (Phase 5) → Phase 6 commit `4d4ea41` included; validate 130 PASS pre-change, integration 23/23.
Existing design assets reused: DESIGN_STUDIO standards doc new this phase; creative-director/frontend/qa allocations
from Phase 4 manifest; todo-fixture DESIGN.md tokens (Phase 4) as precedent.

## 2. Upstream audit (detail in docs/DESIGN_STUDIO.md; anti-slop in evidence/anti-slop-benchmark.md)
Anthropic frontend-design (`anthropics/skills` c82f95bc, **no LICENSE**) → reference only. Vercel web-interface
guidelines (`18e8440f`, no LICENSE) → reference only. shadcn/ui (MIT `e6e247e8`) + Motion Primitives (MIT `120f64f6`)
→ reference; **no UI/animation library installed** (fixtures dependency-free CSS). HumanLayer show-me (MIT `4d69d20f`)
→ concept adapted into `feature-map-statechart` + prototype-first workflow. Anti-slop: SprocketLab slop-code-bench
(MIT `de70a479`, concept adopted as miniature benchmark), dmmulroy/anti-slop (MIT `63dbb09f`, Oxlint — pilot-not-enforced,
TS-targeted), Factory-AI/eslint-plugin (Apache-2.0 `e713ca4f` — reference only, no ESLint toolchain here).
Dex Horthy principles integrated as: trust ladder (Phase 5 AUTONOMY_LEVELS), verify.py deterministic interface,
recall conversion path, dedupe-before-parallel, buffered gardening (report-only gates, owner-routed fixes), outer-loop disabled.

## 3. Workflow evidence (per fixture)
Marketing: brief (annotated-notebook direction; dark calm-tech rejected) → build (source-verified, node --check 0) →
QA screenshots/interactions PASS → creative critique ACCEPT-WITH-FIXES (M-1..M-5) → frontend CSS fix round →
post-fix recaptures PASS (leader rules restored, ledger rebalanced, feature void tightened, mobile CTA band).
Dashboard: brief (ops ledger) → build (node --check denied in-child, director-verified exit 0) → QA PASS incl.
7d→30d data swap (795→3,467), crash-switch round-trip, Error→Retry recovery, Empty state → critique
ACCEPT-WITH-FIXES (D-1..D-5) → CSS fixes (topbar, caption/labels, fixture panel, chart label) → post-fix
captures PASS (drawer-open, loading/empty/error states, chart click-focus). QA-disclosed: Tab-keyboard chart walk
NOT_TESTED (toolset lacks keyboard press; click-focus substituted and labeled).

## 4. AC-09 / F2 closure (Phase 4 carry-over)
Expanded contrast measurement: todo fixture 14/14 pairs PASS (border 4.54/6.99, placeholder 7.00/7.86, min text 6.18);
studio fixtures 24/24 PASS (min text 5.54). **F2 upgraded PARTIAL → PASS (measurement grade)**; rendered-browser
computed-style confirmation remains NOT_TESTED (disclosed, not claimed).

## 5. Accessibility & motion verification
Measured: contrast scripts (above). Inspected (frontend a11y audit + QA snapshots): landmarks/labels/focus-visible
tokens, 44px targets, aria-live behavior in snapshots (form error/success, dashboard alert/status), reduced-motion
media queries present in all three UIs, keyboard operability by DOM inspection. D1/D2 defects found Phase 5 and
fixed (focus restoration, aria association, atomic dismissal). NOT_TESTED: Tab-order walk, screen-reader
announcements, forced-colors, zoom/reflow assistive checks.

## 6. Benchmarks & anti-slop pilot
Sequential-change benchmark (disposable Temp copy of dashboard): baseline 614 LOC/12 fns → C1 export 618/13 →
C2 refactor 620/14 → C3 footer 621/14; node --check exit 0 every checkpoint; external refs false every checkpoint
(after fixing one bench-script false positive on SVG xmlns — recorded). architecture_check remains the enforcing
gate (A1–A7, parsed constructs); upstream lint rules NOT adopted as blockers (pilot/reference dispositions in DESIGN_STUDIO.md).
No numerical design improvement claimed anywhere without comparative evidence (none asserted).

## 7. Independent review

Initial verdict (`principal-reviewer` `ses_d82691cb9ffeOL3jg1lFVxczNx`): **NO-SHIP** — Critical: none; **High H1**: chart-focus screenshot predated the ring fix (element-clip hid it; only evidence failed the brief's focus must-pass) and **High H2**: studio contrast 24/24 covered only 6 pairs, brief-mandated pairs (amber, ink-2, sidebar, line-strong) unmeasured. Mediums: 320px missing, benchmark phrasing overreach, report placeholders/counts, FEATURE_MAP staleness (cured same-pass by chief).

Cures executed + retested: H1 — full-page recaptures (desktop+375px) show discernible 3px offset ring (QA-verified, reviewer-confirmed); Tab-keyboard walk remains NOT_TESTED (no press-key tooling; click-focus substituted and labeled). H2 — checker extended to brief-exact pairs; director runs: initial FAILs found (amber 4.31, line-strong 2.81/2.64) → owner token fixes → **50/50 PASS** (min text 5.01, min border 3.40); QA finalized STUDIO_CONTRAST.md §6c + STUDIO_QA.md §7f supersession. 320px captures added (no overflow observed). Benchmark wording gate-scoped.

Focused confirmation (`ses_d828d342bffe5x9UDha6na0hmS`): **SHIP** — H1/H2 substantively cured (image-read full-page captures; script pairs verified by read), remaining Highs: none; Medium documentation residuals (STUDIO_CONTRAST/QA stale sections at snapshot time) since finalized by qa-lead close-outs above. Reviewer NOT_TESTED: own executions, rendered computed-style, Tab walk, upstream text-diffs.

## 8. Regression (close-out)

`python scripts/verify.py` → **5/5 gates PASS exit 0** post-commit-candidate (validate **130 PASS/0 FAIL** incl. ×15 discovery; architecture A1–A7 passage on real tree with mutated negatives detected in Temp; integration 23/23; property P1–P5 HOLD; contrast 14 PASS todo-stdout-parsed). Studio contrast (separate script): **50/50 PASS** director-run. Global hashes `8012B040…/B3949D11…/94376C84…` identical to BASELINE.

## Unresolved / NOT_TESTED (explicit)
1. Rendered-browser computed-style contrast + keyboard/SR/forced-colors walks NOT_TESTED (measurement + inspection grades only).
2. Graceful cancellation NOT_TESTED (Phase 3 limitation carried; quarantine rule in force).
3. 90d dashboard range carried NOT_TESTED from Phase 4 QA (30d swap proven instead).
4. Load/chaos measurements behind ADR triggers (M1–M6) NOT_TESTED (design-stage assumptions labeled).
5. Upstream HEAD drift (pins are 2026-12-16 director-attested API reads; obra-style independent corroboration only where noted).
6. Director general-tree trust procedural (Phase 3 H5 residual); parent-worktree launch NOT_TESTED.

**Phase 7 acceptance status: PASS for tested scope** — Design Studio demonstrably produces functioning, rendered, independently reviewed interfaces (2 benchmarks, critique-fix-QA-reviewer loop closed); AC-09 measurement gap closed (14/14 todo + 50/50 studio); system-design/reliability/database/feature-map capabilities functional with discriminating negative cases; anti-slop benchmark pilot PASS gate-scoped. Carried limitations: rendered-browser computed-style + Tab-keyboard walks NOT_TESTED, graceful cancellation NOT_TESTED, ADR load assumptions unmeasured (labeled). **Stopped at Phase 7 gate:** no global install, no push, no Phase 8.
