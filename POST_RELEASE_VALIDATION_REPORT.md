# Post-Release Validation Report — V19 Release Candidate in Real-World Use

Date: 2026-12-16 · Release under test: **v0.9.0-rc.1** (tag → `19e4fe8`, published main `236605e` at validation start).
Method: verify published artifacts, audit capability completeness honestly (bundled vs user-global), execute a
DEEP-mode full-stack benchmark with true specialist delegation, exercise quality gates, and assess global-install
readiness. **No global installation performed; V18 untouched.**

## Verdict summary

| Question | Answer |
|---|---|
| Published release integrity | **PASS** — tag→19e4fe8 verified via ls-remote; artifact SHA-256 `02861ca2…` (pre-tag build) reproduced in RELEASE_MANIFEST; hosted CI #2/#3/#4 SUCCESS (discovery step guarded) |
| Factory works for real development | **PASS (benchmark)** — PM dashboard built by specialists, API+persistence director-verified, browser interactions QA-PASS, critique fixes verified |
| Ready to replace V18 as primary config | READY WITH LIMITATIONS — controlled merge-into-existing-global path only (V18 skills/MCP/auth/model preserved; clean-slate NOT ready — see §7) |

## 1. Published release verification
- Tag `v0.9.0-rc.1` (annotated `e10ebf09`) → commit `19e4fe8`; main `236605e` (one docs commit ahead, expected).
- Artifact: 87 files (pre-tag build `02861ca2…`); final tagged-tree build 88 files `0e6e819f…` (adds GITHUB_PUBLICATION_REPORT) — both deterministic, manifest records final.
- CI: #1 FAIL (invalid workflow YAML) → fix `1b56d3a` → #2 SUCCESS 32s → #3 main@19e4fe8 SUCCESS 28s → #4 tag SUCCESS 26s. Clean-discovery steps on runners: guarded NOT_TESTED (opencode absent) — hosted success does not claim discovery.
- Payload vs manifest: payload list in RELEASE_MANIFEST.md matches tarball listing (verified Phase 10); no fixtures/evidence bulk, no secrets (Phase 10 audit).

## 2. Capability completeness matrix (installed vs discovered vs loaded vs functional)

Installed = present in release payload. Discovered = OpenCode registers it in a clean env. Loaded = skill tool actually invoked. Functional = loaded + task executed + verified. Global skills (52) are **user-environment assets not bundled** — in a clean install they are UNAVAILABLE until user installs/copies them; this is the single largest adoption gap (see §7 migration merges into existing global instead).

| Capability group | Implementation | Installed (tarball) | Discovered (clean env) | Loaded | Functional |
|---|---|---|---|---|---|
| Orchestration (director, modes, delegation) | repo agents + factory-delegation skill | ✓ | ✓ | ✓ (every phase) | ✓ |
| Architecture/system design | chief-architect + system-design/domain-modeling* skills | ✓ repo / *global | ✓ repo | ✓ chief loads | ✓ (ADR-0001, DOMAIN, FEATURE_MAP) |
| Frontend implementation | frontend-specialist + tdd/a11y/browser/modern-web* | ✓ repo / *global | ✓ | ✓ (loads recorded) | ✓ (todo + studio + PM app) |
| Backend/API/persistence | backend-specialist + migration/database skills (repo) | ✓ | ✓ | ✓ | ✓ (todo stats, PM JSON store + restart) |
| Design Studio | creative-director + design skills* | ✓ repo agent / *global skills | ✓ | ✓ | ✓ (2 benchmarks + PM brief/critique) |
| QA/verification | qa-lead + tdd/test-audit/browser/diagnosing* | ✓ / *global | ✓ | ✓ | ✓ (contrast, Tab walks, PM_QA) |
| Security review | security-officer + threat/security/privacy* | ✓ / *global | ✓ | ✓ (Phase 4+) | ✓ |
| Platform/release | platform-ops + release/blast/reliability (repo rel.) | ✓ | ✓ | ✓ | ✓ (CI plan, reliability plan) |
| Research | research-scientist + research/source-audit* + web | ✓ / *global | ✓ | ✓ (source-audit live) | ✓ |
| ML//data/analytics | ml/data/analyst + domain-modeling/tdd* | ✓ / *global | ✓ | ✓ (forced loads Phase 4/5) | ✓ (experiment/pipeline/analysis runs) |
| Performance | performance-engineer + benchmark/diagnosing* | ✓ / *global | ✓ | partial | ✓ (baselines measured) |
| Reviewer | principal-reviewer + code/security-review* | ✓ / *global | ✓ | role-based | ✓ (SHIP/NO-SHIP gates exercised) |
| MCP integrations | user-global config (not bundled) | ✗ by design | ✗ clean env | n/a | Director-session proven (Phase 6); agents routed least-privilege |
| Runtime plugin | repo factory-runtime | ✓ | ✓ (clean env logged) | ✓ auto | ✓ |

## 3. Real-world benchmark (DEEP mode, specialist-built)
App: `fixtures/post-release-app/` — project-management dashboard (projects CRUD, tasks, status select, search/filter, JSON-file persistence).
Delegation (all real child sessions, director read-back each):
- chief-architect `ses_d82249c62…`: ADR (JSON-file selected; SQLite/sharding triggers recorded) + API contract E1–E9, A1–A17 acceptance map.
- creative-director `ses_d82249c60…`: PM_BRIEF (project-ledger direction; Blocked column later superseded by contract enum — brief amended, variance accepted in critique).
- backend-specialist retry `ses_d812f337a…`: server.mjs per contract (node --check exit 0 in-child).
- frontend-specialist retry `ses_d812f3379…`: index/styles/app (3-col board, states, atomic error dismissal; node --check exit 0).
- Director API checks (isolated store): create/list/validation/bad-filter **PASS**; restart persistence **PASS** (project survived restart with counts).
- QA-lead: browser interactions PASS (create project/task, status→Done via keyboard, gibberish-search no-results, validation alert, mobile layout, console favicon-only); error-state load-then-fail PASS (alert+Retry, Retry persists while down).
- Creative critique: ACCEPT-WITH-FIXES (7 items) → frontend fix round → QA recapture: **all 7 visually confirmed fixed** (label row, ruled rows not cards, disabled distinct, pluralization, placeholders, mobile select, 0% track). (PM app has no chart; chart-focus evidence belongs to the Phase 7 studio fixture.)
Contamination note: first frontend/backend build sessions died on free-quota (recorded); retries completed — retry count 1 per builder, no director-implemented specialist work.

## 4. Software quality (§4)
- Syntax/type: `node --check` exit 0 both app.js + server.mjs (specialist + director). TS type-check: NOT_TESTED (no TS in fixture; JS-only by design).
- Lint/architecture: `architecture_check.py` A1–A7 PASS on todo fixture; PM app follows same patterns (grep-verified by builders; dedicated PM arch run NOT_TESTED).
- API tests: director live checks PASS (above). Browser tests: QA PASS incl. Tab-9 to status select, Shift+Tab back, Enter delivered (bar non-activatable, honest), Escape drawer close+focus restore (Phase 9 chrome), computed styles match tokens.
- Contrast: todo 14/14 + studio 50/50 measured PASS; PM app pairs NOT_TESTED (tokens reuse studio family; script not extended — disclosed gap).
- Performance: local API medians health 0.61ms / projects 0.79ms / POST 1.85ms / HTML 0.98ms (n=15, Temp server) — fixture-scale only, no load claim.
- Security: loopback bind, body cap, canonical IDs, no auth (fixture scope stated in contract); no external refs.

## 5. Design Studio evaluation (§5)
Creative critique verdicts in `fixtures/design-studio/PM_CRITIQUE.md`: distinctiveness PASS-with-reservations (subjective, named critic), hierarchy/brand PASS, 7 must-fix found → all fixed → QA recapture PASS per item. Subjective assessments labeled subjective throughout; no numeric aesthetic score invented. Screenshots: `evidence/post-release/pm-*.png`.

## 6. Efficiency & orchestration (§6)
Specialist sessions this phase: architect, creative (×3 rounds incl. critique+amendment), frontend (×3 incl. retry+fix), backend (×2 incl. retry), qa (×4), reviewer (below) — all recorded in SESSION_LOG. Concurrency used at waves (architect+creative, frontend+backend, fix+critique prep). Tool-call counts: runtime-events plugin log (repo evidence/runtime-events.jsonl) — counted at close-out (see §8). Retries: 2 quota-failure relaunches + 1 audit-explicit retry (backend probe Phase 6). Human interventions: 1 (publication approval) + prior-phase approvals. Token usage: **NOT_TESTED** (no meter exposed; not estimated).

## 7. Installation readiness & Windows 11 migration (§7)
**Assessment: merge-into-existing-global is the supported path; clean-slate install loses capabilities.**
What a clean install lacks vs current V18 global (verified Phase 9/10): 52 global skills (only 8 repo skills bundled), 9 MCP registrations + their auth, Supermemory plugin, user model selection, global AGENTS.md preferences, cli.json customizations. What it gains: 15 agents + 8 skills + plugin + gates.
Recommended controlled migration (documented, NOT executed):
1. Snapshot: `python scripts/backup-config.py --source %USERPROFILE%\.config\opencode --dest <outside-repo>` + private byte-copy.
2. Dry-run install into the real global target: `python scripts/install.py --target "$env:USERPROFILE\.config\opencode" --dry-run` (review plan).
3. Install: `python scripts/install.py --target "$env:USERPROFILE\.config\opencode"` (backs up overwritten agent files if any name collisions — none expected; writes `factory-opencode.snippet.jsonc`, preserves your `opencode.json` incl. MCP/auth/model).
4. Hand-merge snippet: set `"default_agent": "factory-director"` in global opencode.json (preserve everything else).
5. Verify: `python scripts/doctor.py --target "$env:USERPROFILE\.config\opencode"` + fresh `opencode debug agents` (factory-director default; engineering-manager still present but non-default — archive it out of `agents/` only by your explicit decision).
6. Smoke: one DEEP-mode trivial delegation in a scratch project.
7. Rollback if needed: `python scripts/rollback.py --target "$env:USERPROFILE\.config\opencode"` then restore snapshot hash-check vs docs/BASELINE.md.
Backup/rollback mechanisms verified Phases 2–10 (sandbox + clean-env + junction/hardlink refusals).

## 8. Regression & independent review (§§4, 9)

Phase 11 post-cure regression (director-run, Windows / OpenCode v2.5.1): `python scripts/validate.py --agents-live` → **135 PASS / 0 FAIL**; `python scripts/verify.py` → **exit 0, 5/5 gates passed** (validator; architecture enforcement; integration 23/23; property checks P1–P5 incl. P4b oversized→413; contrast 14 PASS / 0 FAIL). The only "FAIL" substring in verify output is the literal `0 FAIL` in the contrast summary — no check failed.

Independent acceptance review (principal-reviewer, read-only) session `ses_d8123f01cffeULcO1lOrIK9eXm`: verdict **READY WITH LIMITATIONS** — merge-into-existing-global controlled installation justified; clean-slate replacement of V18 **not** ready. Tag `v0.9.0-rc.1`→`19e4fe8` cross-checked live via GitHub API; main `236605e` (one docs commit ahead). Highs raised: H1 report/SESSION_LOG completeness, H2 reproducible API acceptance (A1–A17), H3 per-owner permission scoping — all three cured same-session (§3/§4; SESSION_LOG Phase 11) and re-verified by the director (`validate` 135/0, `verify` 5/5, `tests/post_release_pm_test.py` 92/92). Mediums M1/M2 cured (published-status docs; SKILL_CATALOG grading caveat); M3–M6 and L2/L4/L5 carried as named limitations below. Confirmation re-review (narrow H1–H3 check) session `ses_d7cc9a61cffecfI4mARj0FoJzg` → **READY FOR CONTROLLED GLOBAL INSTALLATION (merge path)**; no remaining Highs — H1/H2/H3 verified cured read-only (H2 assertions confirmed real: exact status/body, A13 byte-identical, A14 SHA-256+mtime, A12 restart, A11 precedence; 92 static assertion sites matching 92/92). Residual Lows non-blocking: A17 scans served `index.html` only (not the `app.js` mirror); SESSION_LOG records one session ID per role rather than per round; post-release edit denies lack backslash variants, consistent with the pre-existing fullstack-todo/phase4 convention.

## Unresolved / limitations (explicit)
1. Global-skill dependence (above) — clean-slate adopters get 8 repo skills only.
2. Graceful in-session cancellation NOT_TESTED; destructive CLI session-delete demonstrated.
3. Rendered computed-style contrast + Tab/SR walks: measured/inspected only (no SR walk).
4. PM-app contrast pairs not measured (family tokens measured in studio scripts).
5. Hosted CI clean-discovery step guarded (opencode absent on runners) — hosted discovery NOT_TESTED.
6. Director general-tree trust procedural outside fixture trees (Phase 3 H5 residual).

**Final acceptance:** **READY WITH LIMITATIONS** — for a controlled, merge-into-existing-global installation (snapshot → dry-run → install → hand-merge snippet preserving MCP/auth/model → optional manager retirement). **Not** ready as a clean-slate replacement for V18 (global skills/MCP/auth/model are not bundled). No Critical findings; Highs H1–H3 cured and re-verified. Global installation itself was **not** performed and remains subject to explicit user authorization.
