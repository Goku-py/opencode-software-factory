# Phase 4 Cross-Department Fixture — Architecture Decision Record

Status: Proposed contract for Factory Director approval. Style follows `docs/ARCHITECTURE.md`
(principle → layout → DAG) and `fixtures/fullstack-todo/CONTRACT.md` (contract-first, one owner per tree).
This file is advisory until the director records a decision; specialists implement against it only after dispatch.

## Decision summary

| Option | Trade-off | Verdict |
|---|---|---|
| A. One shared fixture tree, all roles edit freely | Fast, but ownership, review, and failure isolation are unverifiable | Rejected |
| B. One owned tree per role under `fixtures/phase4/`, contract-first DAG, evidence per flow | Matches proven `fixtures/fullstack-todo/{frontend,backend}` pattern; enables concurrency + negative tests | **Chosen** |
| C. Director implements everything | No delegation evidence; violates `workflows/delegation-workflow.md` §2/§6 | Rejected |

Chosen contract: director (or chief-architect, when dispatched) writes the shared contract first;
each downstream role consumes only its prerequisite's artifact(s) + `DELEGATION_LOG.md`, writes only
in its own tree, and stops at its gate. No contract → no parallel delegation.

## 1. Components and flows

Tree slug = `fixtures/phase4/<slug>/` (director confirms slug ↔ activated agent in `.opencode/agents/*.md`
before dispatch; a role with no activated agent is BLOCKED, not improvised).

| Flow | Chain | Downstream consumes (prerequisite artifact) | Gate out |
|---|---|---|---|
| F1 | Architect → Frontend + Backend → QA | Frontend/Backend: this ADR + `fixtures/phase4/CONTRACT.md`; QA: FE+BE artifacts + their logs | QA verdict per contract clause |
| F2 | Creative → Frontend → QA | Frontend: creative brief/asset spec in `fixtures/phase4/creative/`; QA: FE artifact + log | QA verdict |
| F3 | Research → AI Systems → QA | AI Systems: research note/spec in `fixtures/phase4/research/`; QA: AI artifact + log | QA verdict |
| F4 | Data → Analyst → QA | Analyst: dataset/schema note in `fixtures/phase4/data/`; QA: analysis artifact + log | QA verdict |
| F5 | ML → QA → Reviewer | QA: ML model/artifact + log; Reviewer (`principal-reviewer`): ML + QA artifacts/logs | Reviewer disposition |
| F6 | Platform → Performance → Security | Performance: platform config in `fixtures/phase4/platform/`; Security: perf report + platform artifact | Security disposition |

Shared-node note: Frontend (F1∩F2) and QA (F1–F5) appear in multiple flows. Shared node ≠ shared
write: each flow's work lands in the node's single tree, sequenced per §2, keyed by flow ID in its log.

## 2. Dependency rules

1. **Wait on prerequisites.** A task is ready-frontier only when every upstream artifact listed in §1
   exists, its producer `DELEGATION_LOG.md` has an end timestamp and no unresolved BLOCKED, and any
   contract it depends on is in place. Upstream incomplete → downstream does not start (no stubs
   invented silently; missing input = BLOCKED to director, verbatim).
2. **Concurrent if independent.** Tasks with disjoint trees and all prerequisites met launch together
   in one step (background subagents). Canonical cases: Frontend ∥ Backend in F1 after Architect;
   F2–F6 first steps (Creative, Research, Data, ML, Platform) ∥ each other and ∥ F1 once their
   contracts exist.
3. **No cycles, no gate-skipping.** F5 QA waits for ML; Reviewer waits for QA. F6 Security waits for
   Performance. A gate role never edits the producer's artifact in place — findings go in its own tree.
4. **Contention serialises.** Same tree, same file, or same QA run cannot be two flows at once:
   director sequences (e.g. Frontend F1 before F2, or disjoint files agreed in the contract) and
   records the order; timestamps in the shared node's log show non-overlap for contended edits.
5. **Failure path** (`workflows/delegation-workflow.md` §7): record → one narrower retry/reassignment
   → BLOCKED/FAIL. Never fake success or absorb-and-claim-delegation.

## 3. Ownership / isolation rules (per tree)

| Tree (proposed slug) | Owner role | May write | Must not |
|---|---|---|---|
| `fixtures/phase4/architecture/` (+ `docs/architecture/`) | chief-architect | ADRs, this file, own `DELEGATION_LOG.md` | Any impl tree; no delegation (`subagent` deny) |
| `fixtures/phase4/frontend/` | Frontend | UI artifacts for F1/F2 | `backend/`, other flows' specs |
| `fixtures/phase4/backend/` | Backend | Service/API artifacts for F1 | `frontend/` |
| `fixtures/phase4/creative/` | Creative | Brief/asset spec for F2 | Frontend impl |
| `fixtures/phase4/research/` | Research | Findings/spec for F3 | AI Systems impl |
| `fixtures/phase4/ai-systems/` | AI Systems | System artifact for F3 | Research tree |
| `fixtures/phase4/data/` | Data | Dataset/schema for F4 | Analyst tree |
| `fixtures/phase4/analyst/` | Analyst | Analysis for F4 | Data tree |
| `fixtures/phase4/ml/` | ML | Model/artifact for F5 | QA verdicts |
| `fixtures/phase4/qa/` | QA Lead | Test reports/verdicts (F1–F5) | Producer artifacts (report, don't patch) |
| `fixtures/phase4/reviewer/` | Reviewer | Review disposition for F5 | ML/QA artifacts |
| `fixtures/phase4/platform/` | Platform | Platform config for F6 | Perf/Security reports |
| `fixtures/phase4/performance/` | Performance | Perf report for F6 | Platform/Security trees |
| `fixtures/phase4/security/` | Security | Security disposition for F6 | Platform/Performance trees |

Cross-cutting: agents edit only their tree (runtime backstop: permission rules in `.opencode/agents/*.md`,
deny-by-default shell, `.env` read deny); cross-tree exchange is by reading contracts/artifacts only;
shared contracts live at `fixtures/phase4/CONTRACT.md` (director-owned) — no role edits another role's
contract section, escalate to director instead. Secrets never enter source, logs, or reports
(repo `AGENTS.md`). Every role writes `DELEGATION_LOG.md` in its own tree.

## 4. Acceptance evidence required per flow

A flow is PASS only when **all** rows for it exist and the director has read the actual outputs
(not just logs). Missing evidence = NOT_TESTED or BLOCKED, never PASS.

| Flow | Required evidence |
|---|---|
| F1 | `CONTRACT.md` clause list; `frontend/` + `backend/` artifacts; FE & BE logs (ISO timestamps, checks+exit codes, blockers verbatim); QA report in `qa/` mapping each clause → PASS/FAIL; director integration run (cf. `tests/integration_test.py` pattern) with exact output recorded |
| F2 | Creative brief in `creative/`; Frontend artifact + log referencing the brief; QA report in `qa/` against brief acceptance points |
| F3 | Research spec in `research/`; AI Systems artifact + log; QA report against spec (incl. negative/error cases the contract names) |
| F4 | Data artifact/schema in `data/`; Analyst artifact + log; QA report (data correctness checks named in contract) |
| F5 | ML artifact + log; QA report; Reviewer disposition in `reviewer/` explicitly accepting/rejecting QA+ML evidence — two gates, both recorded |
| F6 | Platform artifact in `platform/`; Performance report + log; Security disposition in `security/` — sequential gates, each reading the prior artifact |

Every `DELEGATION_LOG.md` (all flows): ISO-8601 start/end, files created, checks run with exit codes
(or NOT_TESTED + reason), blockers verbatim. Director integrates and reports per item
PASS/FAIL/BLOCKED/NOT_TESTED with session IDs and log paths (`workflows/delegation-workflow.md` §8).

## Risks / open items for director decision

- **Agent activation:** `docs/ARCHITECTURE.md` (Phase 3 status) notes further specialists were specified
  but not activated. Confirm which Phase 4 roles exist in `.opencode/agents/` (currently observed:
  `chief-architect`, `frontend-specialist`, `backend-specialist`, `qa-lead`, `research-scientist`,
  `principal-reviewer`, `factory-director`) before dispatching Creative/Data/ML/Platform/etc.; unactivated
  role ⇒ BLOCKED with precise missing input.
- **Tree slugs** in §3 are proposed; renaming is free before first dispatch, costly after logs exist.
- **Contract ownership:** recommend one director-owned `fixtures/phase4/CONTRACT.md` with per-flow
  sections (mirrors `fixtures/fullstack-todo/CONTRACT.md`), written before any F1–F6 delegation.
- **Shared-node scheduling** (Frontend, QA): director must sequence contended work per §2.4.
