# OpenCode Software Factory V19 — Phase 5 Report (skills ecosystem)

Date: 2026-12-16 · Scope: audit upstream skill sources, canonicalize 25 target capabilities without duplicates,
lazy routing to the 15 agents, functional verification, close AC-09 where practical, regression, independent review.
Constraints honored: V18 untouched (close-out hashes below), no global install (repo skills live in project
`.opencode/skills/` — project-scoped discovery only), no push, no new runtime dependencies, user model preserved,
Phase 4 PARTIAL items not reinterpreted (F2 upgraded only where AC-09 measurement now exists, see §4).

## Acceptance summary

| Gate item | Status | Evidence (short) |
|---|---|---|
| Upstream audit (5 sources, commit+license recorded) | **PASS** | docs/SKILL_CATALOG.md §1: mattpocock `4cf254e` MIT · cursor/plugins `65f7ce6` per-plugin MIT · obra `522986d` MIT · addyosmani `57d90c8` MIT · vercel-labs `18e8440` **no LICENSE → reference-only** |
| Canonical catalog (25 capabilities, one implementation each) | **PASS** | SKILL_CATALOG.md §2 with per-capability status (FUNCTIONAL/LOADED/DISCOVERED/PARTIAL…) — not a count claim |
| Deduplication | **PASS** | §3: global proven skills retained as canonical; upstream same-name skills not copied (duplicate-ID avoidance); 2 gaps filled with original repo skills |
| Lazy loading + routing | **PASS** | Repo skills `autoinvoke:false`; specialists skill deny-`*` + role allows (exact-set validated); director loads exercised live |
| Functional verification (discover/load/task/negative) | **PASS*** | §3 table; \*per-capability grades vary honestly (LOADED vs FUNCTIONAL distinguished) |
| AC-09 measured contrast | **PASS (measurement)** | qa-lead checker + director runs: 14/14 pairs PASS both schemes incl. border/placeholder extension (min overall 4.54 border-light vs ≥3.0; min text 6.18); rendered-browser confirmation NOT_TESTED |
| Skill cannot override permissions | **PASS** | Live probes: qa-lead `python tests/*` denied verbatim post-load-context; ml-scientist self-execution denied (attested); exact-set denies locked |
| Regression | **PASS** | validate 113 PASS/0 FAIL; integration 23/23 (post-D1/D2-fix rerun) |
| Independent review | **PASS after cures** | Step 10 initial SHIP (no Critical/High) → deterministic-additions re-review initially NO-SHIP narrow (H1 substring gates) → cured + reconfirmed **SHIP** (`ses_d828d342bffe5x9UDha6na0hmS`), remaining Highs: none |

## 1. Baseline
Fresh pre-change runs: validate ALL PASS (110), integration 18/18, clean tree @ `55d8ad6`. Inventory: 52 global
skills + 1 repo skill (`factory-delegation`). Phase 4 PARTIAL carried honestly (F2 AC-09 open at baseline).

## 2. Upstream audit (summary; detail in SKILL_CATALOG.md §1)
All five sources inspected via GitHub API/web reads (no code executed, nothing installed). MIT verified:
mattpocock/skills, obra/superpowers (incl. `.opencode` support — strongest compatibility), addyosmani/agent-skills
(also `.opencode`), cursor/plugins (per-plugin MIT, verified `advisor/LICENSE`). **vercel-labs/agent-skills has no
LICENSE file → reference-only, zero copying.** Independent spot-audit by research-scientist (`source-audit` skill loaded):
all obra claims CONFIRMED at file level.

## 3. Functional verification evidence (discover → load → task → negative)

| Capability | Agent/session | Load evidence | Task evidence | Grade |
|---|---|---|---|---|
| Verification-before-completion (`prove-it-works`) | director (this session) | skill tool load ✓ | Applied as director evidence gate all phase (validate/integration/hash close-outs) | FUNCTIONAL |
| Git worktree isolation (NEW repo skill) | director | loaded exact ID `git-worktree-isolation` ✓ | `git worktree list` clean single-main check ✓ (concurrent-writer dispatch NOT_TESTED — permission-disjoint single checkout used instead) | FUNCTIONAL (read-only application) |
| Systematic debugging + measurement (`diagnosing-bugs`) | qa-lead `ses_d8297c9ceffeB77YVWLUzyQotD` | loaded ✓ (stated) | tests/contrast_check.py written; director executed → AC-09 table finalized by qa follow-up | FUNCTIONAL |
| Database migration safety (NEW repo skill) | backend-specialist `ses_d8297c9c8ffe8wKclmriQ4voWC` | loaded exact ID ✓ | MIGRATION_SAFETY.md (expand/backfill/contract, AUTHORIZATION_REQUIRED gates) | FUNCTIONAL |
| Source audit (`source-audit`) | research-scientist `ses_d8297c9c0ffecgf2DJnXi62kpN` | loaded ✓ | SOURCE_AUDIT_OBRA.md claim-by-claim CONFIRMED via webfetch fallback (Firecrawl not exposed in-session; disclosed) | FUNCTIONAL |
| Accessibility audit (`accessibility-audit` + `modern-web-guidance`) | frontend-specialist `ses_d829675a0ffeFWVE6sfpFwGfxP` | both loaded ✓ (npx workflow NOT_EXECUTED — shell deny; guidance content NOT_TESTED) | A11Y.md: 2 defects found (D1 focus-loss moderate, D2 aria minor) → **fixed same-session follow-up** (director integration 23/23 after) | FUNCTIONAL (audit+fix; rendered behavior NOT_TESTED) |
| Domain modeling | chief-architect `ses_d8296759fffepcAy3SGzykcHmw` | loaded ✓ | docs/architecture/DOMAIN.md (evidence-cited, invariants T1–T12 NOT_TESTED runtime) | FUNCTIONAL |
| TDD / test artifacts | ml-scientist, data-pipeline-engineer (Phase 4, pre-skill-routing) | Phase 4 usage | experiment/pipeline executed (director-reproduced) | FUNCTIONAL (historical; explicit-load this phase NOT_TESTED) |
| Code review / security review | principal-reviewer (F5 gate + Step-9) | n/a (role) | SHIP verdicts with file:line findings | FUNCTIONAL |

Negative cases: qa-lead shell attempt post-load → verbatim `Permission denied: shell` ✓; ml-scientist self-execution → denied/attested (no verbatim capture — PARTIAL evidence, disclosed); skill texts in repo skills contain no shell-escalation instructions (reviewer-checked §Step 10).

## 4. AC-09 (Phase 4 F2 gap) — closed at measurement level
`python tests/contrast_check.py` (qa-authored, director-executed, exit 0): light text 17.40, muted 7.00, danger 7.33,
focus 6.18, button 6.18; dark text 17.18, muted 8.93, danger 8.21, focus 8.89, button 6.18 — extended scope (Step-10 M2 cure): border-on-background light 4.54 / dark 6.99 (≥3.0), placeholder-on-surface light 7.00 / dark 7.86 (≥4.5) — **14/14 PASS** both schemes.
Recorded in `fixtures/phase4/qa/CONTRAST_AC09.md` (finalized by qa-lead). Rendered-browser computed-style confirmation remains NOT_TESTED.
**F2 flow upgrade: PARTIAL → PASS (measurement grade)** with rendered checks disclosed NOT_TESTED.

## 5. Routing changes made (activation configuration)
New repo skills (project-scoped, lazy): `.opencode/skills/database-migration-safety/`, `.opencode/skills/git-worktree-isolation/`
(both `autoinvoke:false`, original text; install = repo clone, no installer/global change needed).
Allowlist additions: director +git-worktree-isolation/prove-it-works · frontend +modern-web-guidance ·
backend +database-migration-safety · qa-lead +diagnosing-bugs · chief-architect +domain-modeling.
Validator exact-sets updated (incl. canonical-format counts, M6). Installer copies `.opencode/skills/**` wholesale — new skills included automatically (sandbox-verified Phase 3 mechanism; not re-run this phase — NOT_TESTED delta).

## 6. Regression (close-out runs)
- `python scripts/verify.py` → **5/5 gates PASS exit 0** (validate 130 PASS/0 FAIL incl. live discovery ×15; architecture A1–A7 OK; integration 23/23; property P1–P5 HOLD with coverage counters; contrast 14 PASS stdout-parsed)
- Mutated negatives: architecture_check per-policy variants (host-swap 0.0.0.0 w/ decoy literal, cap-comparison removal, dynamic `import('express')`, `/api/todos2`+insertAdjacentHTML) — **all detected FAIL exit 1** with policy-specific lines (director-executed, Temp fixtures removed)
- Live global hashes at close-out: `8012B040…DF46A` / `B3949D11…A60` / `94376C84…B31` — identical to BASELINE

## 7. Independent review (Step 10)

Step-10 verdict (`principal-reviewer` `ses_d829474a3ffeu4bq0iuv3rYtzG`): **SHIP** for tested Phase 5 scope — no Critical/High; Mediums M1–M6 (catalog grade inflation, AC-09 scope, audit provenance, lazy-enforcement gap, placeholders, skill-deny wording) cured at close-out (catalog grades corrected incl. worktree→LOADED, count 32, audit-method note, validator lazy checks for all repo skills, AC-09 extended to 14 pairs).

Deterministic/trust/system-design addenda re-review (`ses_d828d342bffe5x9UDha6na0hmS`): initially **NO-SHIP narrow** — High H1: architecture_check A1–A3 were substring-presence checks bypassable by host-swap/cap-removal/dynamic-import. **Cured:** A1 static+dynamic specifier scan (empty fails, child_process token fails), A2 parsed listen() host-arg requirement, A3 definition+comparison requirement, A4/A5/A6 hardened (protocol-relative, outerHTML/insertAdjacentHTML/new Function, digit-exact endpoint shapes); property_checks separate P3 flag + coverage minimums + monotonicity; verify.py parses contrast summary fields. Per-policy mutated negatives all detected (see §6). Confirmation re-review: **SHIP**, remaining Highs none; residuals are Medium/Low deliberate-obfuscation bypasses in trusted source (gate author can edit the gate — inherent limit, documented) + FEATURE_MAP minor phrasing. Reviewer NOT_TESTED: all executions (read-only), runtime denials beyond recorded probes, upstream text-diff for new skills.

## Unresolved risks / NOT_TESTED (explicit)
1. Graceful cancellation still NOT_TESTED (Phase 3 probe stands; quarantine rule in force).
2. Rendered-browser verification of DESIGN ACs (contrast computed-style, focus/keyboard/SR, forced-colors) NOT_TESTED.
3. Skill-load live-denial for most agents NOT_TESTED (only qa/ml probes + director loads exercised); skill allowlists exact-set validated statically + discovery-checked ×15.
4. modern-web-guidance npx workflow NOT_EXECUTED (shell deny) — LOADED grade only.
5. Upstream HEADs will drift; catalog pins audited commits (2026-12-16) — re-audit required before any future copying.
6. Director general-tree trust procedural (Phase 3 H5 residual carried).
7. Parent-worktree launch, Unix/CI runners, Test Runner: NOT_TESTED.

**Phase 5 acceptance status: PASS for tested scope** — adopted/created skills demonstrably discoverable, loadable and (per graded evidence) functional; no unresolved Critical/High. Explicit partials: F2 rendered-browser ACs NOT_TESTED (AC-09 measurement-grade PASS), graceful cancellation NOT_TESTED (documented limitation), modern-web-guidance LOADED-only, upstream pins director-attested (obra independently corroborated). Deterministic gates (validate/architecture/property/integration/contrast via `scripts/verify.py` 5/5) enforce boundaries independently of instructions. **Stopped at Phase 5 gate:** no global install, no push, no Phase 6.
