# V22 agent catalog (33 agents)

Configuration **V22**: 1 primary (`factory-director`) + 32 subagents = **33**.

`config/source/agent-catalog.json` is the authored source of truth. `.opencode/agents/*.md`
is generated from it by `scripts/generate-agents.py`; `config/generated/agent-routing.json`
is derived from the generated files. `config/policy/agents.json` restates the roster for the
runtime policy and `config/validate_policy.py` fails if it drifts from the catalog. Never
hand-edit a generated agent file or the policy copy: change the catalog and regenerate.

```powershell
python scripts/generate-agents.py            # write the 33 agent files
python scripts/generate-agents.py --check    # fail if files drifted
python scripts/export-routing.py             # refresh routing
python scripts/export-manifest.py            # refresh the component manifest
```

## Roster

The Director is the only primary. The other 32 are subagents and every one has
`subagent * deny`, so no specialist can recursively orchestrate.

### Coordination and discovery (2)

| Agent | Responsibility | Writable area |
|---|---|---|
| `factory-director` | Classify, contract, assign, collect evidence, integrate, report. Never implements. | none |
| `research-triager` | Cluster reports by evidence and route one issue per owner; group recurring failures. | none |

### Requirements and design (4)

| Agent | Responsibility | Writable area |
|---|---|---|
| `requirements-analyst` | Must-haves, assumptions, domain terms, states and the smallest testable release. | none |
| `solution-architect` | Contracts, boundaries, dependency order and rollback risks. | none |
| `design-reviewer` | Hierarchy, spacing, typography, responsive and design accessibility findings; permitted references. | none |
| `accessibility-reviewer` | Semantics, keyboard, focus and contrast barriers. | none |

### Implementation (11)

| Agent | Responsibility | Writable area |
|---|---|---|
| `frontend-engineer` | UI, styling, accessibility and client behavior. | UI trees |
| `backend-engineer` | Services, validation, authorization, errors, concurrency. | service trees |
| `data-engineer` | Schemas, queries and migrations on disposable data. | data trees |
| `ai-workflow-engineer` | AI integration contracts, evals, failure handling, cost limits; prompt files. | AI/workflow and prompt trees |
| `platform-engineer` | Build, CI and local infrastructure. | infra trees, `evidence/v22/platform` |
| `performance-engineer` | Measure, profile, then change the demonstrated bottleneck. | `perf/` |
| `ui-state-engineer` | State files; stale responses cannot overwrite newer state. | state trees |
| `integration-engineer` | Reconcile agreed interfaces and run combined checks. | integration trees |
| `observability-engineer` | Privacy-conscious telemetry that is verified locally. | telemetry trees |
| `test-engineer` | Test files for demonstrated behavior and regressions. | test trees |
| `mobile-desktop-engineer` | Mobile and desktop application subtrees (iOS, Android, Electron). | mobile/desktop trees |

### Review and verification (9)

| Agent | Responsibility | Writable area |
|---|---|---|
| `qa-verifier` | Targeted behavioral and negative cases with honest statuses. | none |
| `bug-reproducer` | Minimal repeatable reproduction with expected/actual evidence. | none |
| `code-reviewer` | Independent correctness, edge-case and maintainability review. | none |
| `api-contract-reviewer` | Schema/consumer compatibility and missing error cases. | none |
| `migration-reviewer` | Data compatibility, locks, rollback and recovery gaps. | none |
| `dependency-reviewer` | Import directions and project boundary violations. | none |
| `reliability-reviewer` | Cancellation, retry, recovery and duplicate-effect risks. | none |
| `release-reviewer` | Release readiness; ready-for-human-approval or blocked. Never deploys. | none |
| `evaluation-engineer` | Fixed and held-out evaluation fixtures; model comparisons with quality, latency and cost. | `benchmarks/` |

### Security, privacy and policy (3)

| Agent | Responsibility | Writable area |
|---|---|---|
| `security-reviewer` | Access control, secrets, injection and unsafe defaults. | none |
| `policy-auditor` | Effective ordered rules, permission escapes and negative tests. | none |
| `privacy-reviewer` | Client and personal data handling, retention and redaction. | none |

### Factory maintenance (2)

| Agent | Responsibility | Writable area |
|---|---|---|
| `factory-maintainer` | Reviewed factory changes from failure evidence; skill maintenance. | config, scripts, `.opencode/agents`, `.opencode/plugins`, `.opencode/skills` (ask) |
| `routing-evaluator` | Expected versus actual delegation and routing fixtures. | none |

### Delivery and business (1)

| Agent | Responsibility | Writable area |
|---|---|---|
| `client-delivery-reviewer` | Client-facing delivery and acceptance before handoff. | none |

### Documentation (1)

| Agent | Responsibility | Writable area |
|---|---|---|
| `documentation-engineer` | Documentation that matches verified behavior. | `docs`, `README.md`, `CHANGELOG.md` |

## Ownership

Writable areas are assigned to exactly one owner and checked for overlap after
normalization (case-insensitive on Windows, forward slashes, `.`/`..` resolved). The
authored ownership is in the catalog and `config/policy/paths.json`; the runtime check is
`scripts/factory_policy.py`.

```
frontend-engineer      frontend, app, components, lib, public, styles, src/pages,
                       src/components, src/ui, src/styles
backend-engineer       backend, server, api, services, src/api, src/server, src/services
data-engineer          db, migrations, schema, src/db, data
ai-workflow-engineer   ai, src/ai, src/workflows, prompts, src/prompts
platform-engineer      .github, infra, deploy, docker, evidence/v22/platform
performance-engineer   perf
ui-state-engineer      state, stores, src/state, src/stores, src/hooks
integration-engineer   integration, src/integration
observability-engineer telemetry, monitoring, src/telemetry
test-engineer          tests, test, src/__tests__
evaluation-engineer    benchmarks
mobile-desktop-engineer mobile, desktop, ios, android, electron, src/mobile, src/desktop
documentation-engineer docs, README.md, CHANGELOG.md
factory-maintainer     config, scripts, .opencode/agents, .opencode/plugins, .opencode/skills
```

Reviewers and verifiers hold no writable area. A reviewer that finds a defect reports it to
the Director, who routes it to the owner. Evidence is written under
`evidence/v22/<owner>/`; `qa-verifier` has no writable path.

## V21 to V22 mapping

Seven V21 IDs were retired into six merges, one merged ID was created and three new roles
were added. Full table with capability preservation: [V22 roster](v22-roster.md). The
catalog records each entry's `v20_source` and `v21_source` provenance.

## Boundaries and adjudicated overlaps

- `solution-architect` decides boundaries; `ai-workflow-engineer` owns model-facing
  contracts; `evaluation-engineer` measures candidates and never changes production
  settings.
- `design-reviewer` critiques rendered evidence and gathers references;
  `frontend-engineer` edits the UI; `accessibility-reviewer` audits barriers.
- `qa-verifier` runs acceptance cases; `bug-reproducer` minimizes a report;
  `test-engineer` owns regression test files.
- `security-reviewer` reports exploitable conditions; `privacy-reviewer` reviews data
  handling; `policy-auditor` checks the permission model; none edits code.
- `factory-maintainer` owns factory config/scripts/agents/plugins/skills;
  `routing-evaluator` only proposes.

Adding a role means adding one catalog entry, regenerating, refreshing routing and the
manifest, and running `python scripts/verify.py`. The validator fails if a write area
overlaps another owner or a generated file drifts from the catalog.
