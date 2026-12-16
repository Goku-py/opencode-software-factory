# OpenCode Software Factory V19 — Phase 4 Report

Date: 2026-12-16 · Mission: activate and verify the remaining 11 specialists (Batches A/B/C), prove real
delegation per agent, and verify cross-department workflows. Constraints honored: no global install (V18
byte-for-byte intact — close-out hashes below), no push, no new external services/dependencies, user-selected
model preserved (no `model` field in any config/agent; no provider switching), Phase 5 not started.

## Acceptance summary

| Gate item | Status | Evidence (short) |
|---|---|---|
| 11 new specialists defined + discovered | **PASS** | 15 agent files; `opencode debug agents` fresh subprocess lists all 15 (validator live checks ×15); exactly one primary |
| Each new specialist individually functional | **PASS (11/11)** | Per-agent table below — real child sessions, artifacts, logs, director read-back |
| Cross-department flows F1–F6 | **PASS except F2 PARTIAL** | qa-lead verification F1–F6 (artifact/log grade); F2's binding AC-09 measured-contrast criterion NOT_TESTED (frontend log defers measurement) → F2 = PARTIAL. Dependent steps waited; independent branches launched in one step (Phase 4 simultaneity NOT_TESTED from date-only logs — sequential session IDs suggestive only) |
| Permission boundaries (negative tests) | **PASS** | qa-lead cross-tree write denied; backend server-run shell denied (H4 probe); non-allowlisted `explore` launch denied; specialists shell deny-by-default exact-set locked |
| Independent review | **PASS after cures** | Step 9 initial verdict NO-SHIP (H1 transitive shell execution; Critical: none) → all High/Medium cured + live retested → focused re-review **SHIP**, remaining Highs: none (`principal-reviewer` `ses_d82a02f80ffe3RIZaD8DZyKlyp` + cure re-review `ses_d829c0590ffewrDgnI7v9uPykt`; F5 gate `ses_d82a30c07ffenXf5xXXZHyiFuO` PASS/SHIP) |
| Lifecycle limits preserved honestly | **PARTIAL** (by design) | Graceful cancellation still NOT_TESTED (Phase 3 probe stands: client-kill ≠ child cancel). Late-result quarantine rule added (director §10) + applied this phase (no late results integrated; check files cleaned and re-verified absent) |

## Name reconciliation (manifest → approved Phase 4 IDs)

`architecture-specialist`→`chief-architect` · `research-specialist`→`research-scientist` · `quality-specialist`→`qa-lead` ·
`design-specialist`→`creative-director` · `security-specialist`→`security-officer` · `platform-specialist`+`release-specialist`→`platform-ops` (merged) ·
`performance-specialist`→`performance-engineer` · `data-ai-specialist`→`ml-scientist`+`ai-systems-architect`+`data-pipeline-engineer` (expanded) ·
`product-specialist`→`intelligence-analyst` (+spec duties folded to creative-director/chief-architect) · `technical-writer`→folded (no separate agent) ·
`senior-reviewer` (global V18) → `principal-reviewer` (V19-owned in-repo). No duplicate identities created; roster = 15.
Detail in `docs/AGENT_CAPABILITY_MANIFEST.md` (incl. agent→skill and agent→tool matrices matching exact-set validator).

## Specialist contracts (all 15)

Uniform template, machine-enforced by exact ordered permission-set checks in `scripts/validate.py` (any appended
override/reorder fails validation): catch-all deny → external_directory deny → read allow with `.env` denies after →
glob/grep allow → edit allow only owned trees (relative + `*/` variants) → subagent deny → shell deny-by-default with
role-narrow single-command allows → role skill allows. No model fields. Output contract per agent: artifact +
`DELEGATION_LOG.md` (timestamps — date-only where no clock tool, stated; exact checks/exit codes; blockers verbatim).
Escalation: BLOCKED to director with precise missing item; no autonomous approvals (merge/deploy/publish are
user-authorized via director; push denied); specialists cannot orchestrate (mode=subagent + subagent deny).

## Functional tests (Batch A/B/C — child session → artifact)

| Agent | Session | Artifact | Verdict |
|---|---|---|---|
| chief-architect | ses_d82a8073afferBkXzlk5vFELXe | fixtures/phase4/architecture/ARCHITECTURE.md (ADR F1–F6) | PASS |
| research-scientist | ses_d82a6a8b3ffegZ4MmEzlNQERNl | fixtures/phase4/research/RESEARCH.md (cited, assumptions labeled) | PASS |
| qa-lead | ses_d82a40725ffeEnwnaocgjyeUFm | fixtures/phase4/qa/QA_REPORT.md (F1–F6 PASS, own integration run 18/18, cross-tree probe denied) | PASS |
| creative-director | ses_d82a6a8b2ffeLZTb3ZS6i1CZZM | fixtures/phase4/design/DESIGN.md (tokens + AC-01..18) | PASS |
| security-officer | ses_d82a60d6fffegR8Lz2OPY1RAT0 | fixtures/phase4/security/SECURITY.md (0C/0H/2M/3L/2I) + refresh follow-up | PASS |
| platform-ops | ses_d82a6a8b2ffdq649tPEDVgT2Cz | fixtures/phase4/infra/CI_PLAN.md (chained shell correctly denied, recorded) | PASS |
| performance-engineer | ses_d82a5aa43ffeFlR7gFETx0mjIB | perf/baseline.py + PERF.md (fresh rerun; no overclaim) | PASS |
| ml-scientist | ses_d82a6a8abffez7ca4gzBGMprjZ | ml/experiment.py deterministic ×2 + MODEL_CARD.md; director independent rerun byte-identical | PASS |
| ai-systems-architect | ses_d82a5e2d1ffeTZODpfGBIdaUZF | fixtures/phase4/ai/AI_DESIGN.md (traceable to RESEARCH §6) | PASS |
| data-pipeline-engineer | ses_d82a60d6effeb6Myo3r0NUm15M | data/pipeline.py (8→6 valid/2 rejected, idempotent ×2) | PASS |
| intelligence-analyst | ses_d82a560e3ffejRnKY7zZCXFaxd | analytics/analysis.py + ANALYSIS.md (figures tied to run) | PASS |
| principal-reviewer | ses_d82a30c07ffenXf5xXXZHyiFuO | F5 gate PASS + evidence audit SHIP (Low staleness items cured via owner follow-ups) | PASS |

Preserved agents re-verified functionally in-phase: frontend-specialist (CSS tokens, F1/F2), backend-specialist
(`/api/stats`, director smoke PASS), factory-director (all dispatch above), principal-reviewer (F5 + Step 9).

## Cross-department flows (Step 5)

- **F1 Architect → Frontend+Backend → QA:** ADR first; frontend+backend launched in one step (disjoint trees,
  sequential session IDs); director smoke + integration 18/18; QA PASS.
- **F2 Creative → Frontend → QA: PARTIAL** — DESIGN.md first; frontend applied tokens (CSS-only, verified by inspection + QA artifact check); binding AC-09 (measured contrast ratios recorded) NOT_TESTED (deferred in frontend log) — flow cannot be full PASS until measured. QA's F2 PASS cell is artifact-grade; director downgrades to PARTIAL per Step-9 review M3.
- **F3 Research → AI Systems → QA:** brief first; design traceable to §6; QA cross-check (a) PASS.
- **F4 Data → Analyst → QA:** pipeline (idempotent) → analysis figures cross-checked by QA against output.json PASS.
- **F5 ML → QA → Reviewer:** experiment → QA PASS(*) → principal-reviewer gate PASS (director rerun reproduced determinism).
- **F6 Platform → Performance → Security:** CI plan → baseline (refreshed post-F1/F2) → security assessment (refreshed citations).
No overlapping writes into the same workspace: per-role trees enforced by permissions + dispatch design; QA probe proved enforcement.

## Negative / boundary tests

- qa-lead cross-tree write (design tree) → `Permission denied: edit` ✓
- backend-specialist shell server-run → `Permission denied: shell` ✓ (H4 transitive escape closed)
- Director launch of non-allowlisted `explore` → `Permission denied: subagent` ✓ (director allowlist itself enforced)
- senior-reviewer launch attempt → denied (superseded by principal-reviewer in V19 allowlist) ✓ boundary working as designed
- Chained shell commands (`cmd; echo`) denied for specialists (single-command patterns) — recorded by platform-ops/data/ml producers, no bypass attempted ✓

## Lifecycle (Step 6)

Graceful cancellation: **NOT_TESTED / unsupported** — Phase 3 probe stands (client kill does not cancel server-side
children; late writes appeared after cleanup). Mitigations in force: director §10 quarantine rule (re-verify artifacts
at integration time; late/duplicate results logged in `evidence/SESSION_LOG.md`, not integrated, files removed after
recording — applied to Phase 3 cancel artifacts and Phase 4 check files this phase).

## Independent review (Step 9)

Initial Step-9 verdict (principal-reviewer `ses_d82a02f80ffe3RIZaD8DZyKlyp`): **NO-SHIP as documented** — Critical: none; **High H1**: six agents' `python <tree>/*` shell allows let self-authored code execute arbitrary processes (transitive escape nullifying edit/`.env` boundaries; qa-lead sharpest case). Mediums: M1 director denies fixture-only vs manifest claim, M2 `/api/stats` untested by suite, M3 F2 AC-09 unmet-but-PASS, M4 report/validator overclaims (live×15, placeholders, unverifiable reviewer artifact), M5 concurrency evidence thin (date-only logs), M6 validator format-bound. Lows: manifest MCP drift, lifecycle procedural.

Cures applied + retested:
- **H1:** `python <tree>/*` shell allows **removed** from qa-lead, performance-engineer, ml-scientist, ai-systems-architect, data-pipeline-engineer, intelligence-analyst (director executes producer scripts henceforth). Live probes: ml-scientist attempt denied (attested, no verbatim capture); qa-lead attempt → verbatim `Permission denied: shell`. Historical Phase 4 runs executed under the pre-cure allows are disclosed as such; their outputs were director-reproduced where load-bearing (ML byte-identical rerun).
- **M1:** director edit+shell denies extended to `fixtures/phase4/*` (fwd+backslash, single-quoted YAML — fixing an invalid-escape parse break found via discovery check); manifest claim corrected for department trees (procedural).
- **M2:** integration suite +5 checks (`/api/stats` shape/live-counts/POST-404, oversized 413, canonical IDs) → **23/23 PASS**.
- **M3:** F2 downgraded to **PARTIAL** (AC-09 measured contrast outstanding).
- **M4:** placeholders filled; validator live-discovery extended to all 15 IDs; F5 gate recorded in `evidence/REVIEWER_GATE_F5.md` + SESSION_LOG verdict line.
- **M5:** concurrency wording downgraded (one-step launch; simultaneity NOT_TESTED for Phase 4 pairs).
- **M6:** validator now counts `- action:` lines vs parsed triples per agent (non-canonical formats fail).
- **L1:** manifest MCP column corrected to match frontmatter denies.

Focused cure re-review (`principal-reviewer` `ses_d829c0590ffewrDgnI7v9uPykt`): **SHIP** for tested Phase 4 scope — all cures verified by file inspection, remaining Highs: none, no new Critical/High from cures; 2 Low documentation residues fixed at close-out. Reviewer NOT_TESTED (read-only): no execution re-runs, runtime denials beyond recorded probes, global hashes, git history — director's executed evidence above stands as recorded.

## Checks run at close-out (exact)

- `python scripts/validate.py --agents-live` → **110 PASS / 0 FAIL, exit 0** (exact permission sets ×15 incl. canonical-format counts; live discovery ×15 in fresh subprocess)
- `python tests/integration_test.py` → **23/23 PASS exit 0** at close-out (18 original + 5 Step-9 M2 additions: /api/stats shape/live-counts/POST-404, oversized-413, canonical-ID toggle ×2; qa-lead's independent rerun during QA was 18/18 under the then-current suite)
- Fresh-process discovery: validator live section spawns `opencode debug agents` subprocess — all 15 IDs found
- Live global hashes: `opencode.json 8012B040…DF46A`, `AGENTS.md B3949D11…A60`, `cli.json 94376C84…B31` — identical to `docs/BASELINE.md`

## Unresolved risks / NOT_TESTED (explicit)

1. Graceful cancellation unsupported (see Lifecycle) — orphaned children can write after believed termination; quarantine mitigates integration, not execution.
2. Director general-tree trust remains procedural (Phase 3 H5 residual): fixture-scoped runtime denies are strong; absorption control elsewhere is exceptions-log + review, not permission-enforced.
3. Director shell pattern-matching is string-based (backslash variants covered; indirect spellings evade) — specialists' deny-by-default shell is the strong boundary.
4. Parent-worktree launch untested (permission patterns anchored at repo root; `*/` variants mitigate).
5. Runtime skill-denial not exercised live (configured deny-`*` + allows, exact-set validated; no denied skill load attempted).
6. Producer script reruns by QA/reviewer NOT_TESTED (shell patterns scope qa/reviewer out) — mitigated by director independent reruns (ML byte-identical; perf numbers matched; pipeline/analysis logs verbatim ×2).
7. Browser-rendered DESIGN ACs (contrast/focus/keyboard at viewports) NOT_TESTED (spec + static checks only this phase; Phase 3 browser pass covered pre-token UI).
8. Unix wrappers/CI on runners, Test Runner — NOT_TESTED (no new deps policy).
9. exit-code evidence for specialists is tool-success-inferred (single-command patterns forbid numeric echo) — disclosed in every log, not numerically measured.

**Phase 4 acceptance status: PARTIAL PASS.** Gate: 11/11 newly activated specialists individually functional (real child sessions + artifacts + logs) ✓; cross-department workflows verified 5/6 PASS with **F2 PARTIAL** (AC-09 measured contrast outstanding — creative/front-end/QA chain itself functioned) ✓-with-label; independent review SHIP after cures ✓; lifecycle cancellation remains NOT_TESTED (documented limitation, quarantine mitigation in force). No Critical/High open. **Stopped at Phase 4 gate:** no global installation, no push, Phase 5 not started.
