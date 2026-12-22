# V19 Agent Capability & Dependency Manifest (Phase 4 - historical roster)

> **V22 amendment (2026-12-22, owner decision):** shell-capable specialists may run every git
> command, including `git push`, `git config` and `git -c ...`; deleting or discarding git
> commands ask, and sensitive target writes stay denied. The Director is unchanged (`git push`
> ask, every other shell command denied), and reviewer agents whose shell is denied are
> unchanged. See [permission choices](permission-choices.md). The roster tables below are
> retained as V19 history.

> **V21 supersession (2026-12-21):** the active roster is the 36-agent catalog in
> [agent-catalog](agent-catalog.md). This V19 manifest is retained as history. Current contracts:
> the Director is non-writing, specialists edit only assigned areas, reviewers and verifiers hold no
> writable area, and no agent has a skill or MCP wildcard allow. See [v21](v21.md).
>
> **V20 amendment (2026-12-20):** delegation contract hardened; the director is edit-denied on
> project `frontend/`, `backend/`, `src/` and `styles/` trees, which `frontend-specialist`/
> `backend-specialist` now own by subtree, and the director shell is deny-by-default with exact
> read-only allows. See [v20](v20.md). The rest of this document describes the retained roster.

> **2026-12-19 amendments:** motion/design skill grants were synchronized from the approved
> global profile (frontend 8, creative 8, qa 4, principal-reviewer 1, performance 2), and the MCP
> set is now seven (context7, github, supermemory, markitdown, playwright, firecrawl, codegraph):
> Chrome DevTools MCP tool grants were removed from qa-lead and performance-engineer, and Stitch
> is outside the desired configuration. Machine-readable routing in that era: the flat-config routing manifest.

Status date: 2026-12-16. **All fifteen V19 agents had definitions in `.opencode/agents/` and were active in V19**
(functional verification records: `evidence/SESSION_LOG.md`). Global installation has **not** occurred; V18 global config untouched.
`scripts/validate.py` exact-set checks are the machine-enforced source of truth for permissions below; this document
must match them (review M3 lesson). Write scopes below are relative permission patterns applied inside whatever
project the factory works in - this installer repository itself ships no fixture trees.

## Name reconciliation (Phase 3 planned → Phase 4 approved IDs)

| Phase 3 manifest name | Phase 4 ID | Disposition |
|---|---|---|
| `architecture-specialist` | `chief-architect` | Renamed |
| `research-specialist` | `research-scientist` | Renamed |
| `quality-specialist` | `qa-lead` | Renamed |
| `design-specialist` | `creative-director` | Renamed (design + experience-spec authority) |
| `security-specialist` | `security-officer` | Renamed |
| `platform-specialist` (+ `release-specialist`) | `platform-ops` | Merged: infra/CI + release config/rollback |
| `performance-specialist` | `performance-engineer` | Renamed |
| `data-ai-specialist` | `ml-scientist` + `ai-systems-architect` + `data-pipeline-engineer` | Expanded into three Batch C roles |
| `product-specialist` | `intelligence-analyst` (analytics) + specs folded to `creative-director`/`chief-architect` | Split; accepted consolidation |
| `technical-writer` | folded into `chief-architect` (architecture docs) + every specialist's DELEGATION_LOG duty | No separate agent (avoid unnecessary agents) |
| `senior-reviewer` (global V18) | `principal-reviewer` (V19-owned, in-repo) | Superseded inside V19; global file untouched |

## Shared rules (all agents)

- Specialists: `mode: subagent`, `subagent` deny `*`, catch-all `*` deny first, `external_directory *` deny,
  `.env` read denies after read allow, shell deny-by-default with role-narrow allows, **no `model` field**
  (user-selected model/provider preserved; no automatic provider switching), lazy skills only (allowlisted per agent below).
- Every task: `DELEGATION_LOG.md` in owned tree (ISO timestamps — date-only acceptable when no clock tool, must say so;
  files; exact checks + exit codes; blockers verbatim). No autonomous approvals (merge/deploy/publish always user-authorized via director).
  No unauthorized remote changes: under the V22 owner decision, shell-capable specialists may run every git command,
  including `git push`, while deleting or discarding git commands ask; the Director's push stays an interactive ask,
  reviewer agents with shell deny are unchanged, and sensitive target writes stay denied.
- Activation gate (applied to all 11 in Phase 4): definition + director allowlist + exact-set validator + representative
  functional task with child-session evidence + cross-department flow + independent review.

## Agent-to-skill routing matrix (allowlisted; everything else skill-denied)

| Agent | Skills |
|---|---|
| factory-director | factory-delegation, engineering-workflow, git-worktree-isolation, prove-it-works, recall |
| frontend-specialist | tdd, accessibility-audit, browser-verification, modern-web-guidance, visual-parity, prototype, animate, gestures, choreograph, interrupt-ui, fix-layout-shift, break-ui |
| backend-specialist | tdd, domain-modeling, blast-radius, database-migration-safety, database-engineering |
| principal-reviewer | code-review, security-review, review-animations |
| chief-architect | architecture-improvement, codebase-design, domain-modeling, system-design, feature-map-statechart |
| research-scientist | research, source-audit (+ webfetch/websearch tools) |
| qa-lead | tdd, test-audit, browser-verification, diagnosing-bugs, feature-map-statechart, prove-it-works, checklist-design, break-ui, interrupt-ui |
| creative-director | design-system-audit, visual-parity, accessibility-audit, design-md, extract-design-md, checklist-design, review-animations, improve-animations, emil-design-eng, learn-taste |
| security-officer | threat-model, security-review, privacy-review |
| platform-ops | release-checklist, blast-radius, reliability-engineering |
| performance-engineer | benchmark-checklist, diagnosing-bugs, prove-it-works, animation-performance |
| ml-scientist | domain-modeling, tdd |
| ai-systems-architect | codebase-design, architecture-improvement |
| data-pipeline-engineer | domain-modeling, tdd, database-engineering |
| intelligence-analyst | domain-modeling |

## Agent-to-tool / filesystem permission matrix (summary; exact triples in validate.py)

| Agent | Edit-owned trees | Shell allows | MCP/web |
|---|---|---|---|
| factory-director (primary) | repo-wide except worker trees: project `frontend/`, `backend/`, `src/`, `styles/` (V20) and `fixtures/fullstack-todo/{frontend,backend}` + `fixtures/phase4/*` (edit deny + shell tree-ref deny, fwd+backslash); department trees (ml/, data/, …) procedural | default (deny: push, nested run; V20 exact read-only allowlist) | subagent allowlist: all fourteen V19 specialists |
| frontend-specialist | `frontend/`, `src/pages/`, `src/components/`, `src/data/`, `src/styles*` (project trees, V20; `backend/` denied), fixtures/fullstack-todo/frontend/, fixtures/phase4/frontend/ | `node --check *` | none allowlisted |
| backend-specialist | `backend/`, `src/api/`, `src/server/`, `src/services/`, `src/db/` (project trees, V20; `frontend/` denied), fixtures/fullstack-todo/backend/, fixtures/phase4/backend/ | `node --check *` | none allowlisted |
| principal-reviewer | — (read-only) | none | none |
| chief-architect | docs/architecture/, fixtures/phase4/architecture/ | none | none |
| research-scientist | research/, fixtures/phase4/research/ | none | webfetch, websearch |
| qa-lead | tests/, fixtures/phase4/qa/ | `node --check *` only (script execution removed H1; director runs suites) | none allowlisted |
| creative-director | design/, fixtures/phase4/design/ | `node --check *` | none allowlisted (design MCPs would require a permission change first) |
| security-officer | security/, fixtures/phase4/security/ | none | none |
| platform-ops | infra/, .github/workflows/, fixtures/phase4/infra/ | `python scripts/validate.py *`, `python scripts/verify.py *` | none allowlisted (cloud CLIs would require a permission change first) |
| performance-engineer | perf/, fixtures/phase4/perf/ | `node --check *` only (benchmark execution by director, H1) | none |
| ml-scientist | ml/, fixtures/phase4/ml/ | none (experiment execution by director, H1) | external data only per explicit task |
| ai-systems-architect | ai/, fixtures/phase4/ai/ | `node --check *` only (execution by director, H1) | AI services only per explicit authorized task |
| data-pipeline-engineer | data/, fixtures/phase4/data/ | none (pipeline execution by director, H1) | sources only per explicit task |
| intelligence-analyst | analytics/, fixtures/phase4/analytics/ | none (analysis execution by director, H1) | none ambient |

## Roster detail (responsibilities, boundaries, verification)

| Agent | Responsibilities | Escalation / boundaries | Verification |
|---|---|---|---|
| factory-director | Sole primary: classify (complexity/risk/domain), DAG, contract-first, concurrent delegation, session tracking, integration, exception log, independent-verification routing, honest reporting | Must not absorb substantial specialist work (exceptions logged; unactivated→BLOCKED n/a now all active); single integration owner for commits | validate.py + integration + session evidence; principal-reviewer gate |
| frontend-specialist | UI vs contract in owned trees | Subagent-deny; shell `node --check` only | Director integration test + browser evidence |
| backend-specialist | API/services vs contract in owned trees | Subagent-deny; no server-run shell (H4) | Director integration test |
| principal-reviewer | Independent read-only verification; SHIP/NO-SHIP verdicts | No fixes (routes via director); Critical/High gate acceptance | Its own findings discipline (file:line, NOT_TESTED explicit) |
| chief-architect | Boundary/contract/dependency decisions | Advisory only; no merge approval, no orchestration | Director read-back of ADR artifacts |
| research-scientist | Cited evidence briefs | No implementation; fabricating citations = failure | Director spot-checks citations vs sources read |
| qa-lead | Test design/execution, honest PASS/FAIL | Never weakens tests; product code read-only | Fresh-process runs, exact exit codes in log |
| creative-director | Design specs/tokens/acceptance visuals | No product-code ownership | Frontend implements; QA verifies vs spec |
| security-officer | Threat models, vuln/privacy findings | Advisory; user/director accept risk | Severity+exploit-path evidence per finding |
| platform-ops | Infra/CI/release config + rollback | No push/deploy without user authorization via director | Dry-run/validate evidence; rollback rehearsed sandbox |
| performance-engineer | Baselines/regression attribution | No improvement claims without before/after | Variance + exact commands reported |
| ml-scientist | Reproducible experiments + model cards | Unrun = NOT_TESTED | Metrics only from executed runs |
| ai-systems-architect | AI boundaries/contracts/evals/safety design | No provider switching; external AI only when authorized | Assumptions labeled; eval criteria checkable |
| data-pipeline-engineer | Pipelines + data contracts, proven by runs | PII minimization; sources only when named | Run outputs (counts/checksums) recorded |
| intelligence-analyst | Reproducible analysis of pipeline outputs | Never fabricates figures; aggregates sensitive data | Numbers tied to executed queries/scripts |

Dependencies between agents exist only through director DAGs/contracts — no specialist-to-specialist direct delegation.
