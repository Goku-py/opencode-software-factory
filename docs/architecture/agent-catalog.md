# V21 agent catalog (36 agents)

`config/agent-catalog.json` is the single source of truth. `.opencode/agents/*.md`
is generated from it by `scripts/generate-agents.py`; `config/agent-routing.json`
is derived from the generated files. Never hand-edit a generated agent file:
change the catalog and regenerate.

```
python scripts/generate-agents.py            # write the 36 agent files
python scripts/generate-agents.py --check    # fail if files drifted
python scripts/export-routing.py             # refresh routing
python scripts/export-manifest.py            # refresh the component manifest
```

## Roster

The Director is the only primary agent. The other 35 are subagents and every one
has `subagent * deny`, so no specialist can recursively orchestrate.

### Coordination and discovery

| Agent | Responsibility | Writable area |
|---|---|---|
| `factory-director` | Classify, contract, assign, collect evidence, integrate, report. Never implements. | none |
| `research-triager` | Cluster reports by evidence and route one issue per owner. | none |
| `domain-analyst` | Users, goals, domain terms, states and observable outcomes. | none |
| `solution-architect` | Contracts, boundaries, dependency order and rollback risks. | none |
| `requirements-analyst` | Must-haves, assumptions and the smallest testable release. | none |
| `bug-reproducer` | Minimal repeatable reproduction with expected/actual evidence. | none |

### Implementation owners

| Agent | Responsibility | Writable area |
|---|---|---|
| `frontend-engineer` | UI, styling, accessibility and client behavior. | UI trees |
| `backend-engineer` | Services, validation, authorization, errors, concurrency. | service trees |
| `data-engineer` | Schemas, queries and migrations on disposable data. | data trees |
| `ai-workflow-engineer` | AI integration contracts, evals, failure handling, cost limits. | AI/workflow trees |
| `platform-engineer` | Build, CI and local infrastructure. | infra trees |
| `performance-engineer` | Measure, profile, then change the demonstrated bottleneck. | `perf/` |
| `ui-state-engineer` | State files; stale responses cannot overwrite newer state. | state trees |
| `integration-engineer` | Reconcile agreed interfaces and run combined checks. | integration trees |
| `observability-engineer` | Privacy-conscious telemetry that is verified locally. | telemetry trees |
| `prompt-engineer` | Prompt files, tested against representative and adversarial inputs. | prompt trees |
| `test-engineer` | Test files for demonstrated behavior and regressions. | test trees |
| `benchmark-engineer` | Fixed and held-out evaluation fixtures with baselines. | `benchmarks/` |
| `documentation-engineer` | Documentation that matches verified behavior. | docs and root docs |

### Review, verification and maintenance

| Agent | Responsibility | Writable area |
|---|---|---|
| `design-reviewer` | Hierarchy, spacing, typography, responsive and design accessibility findings. | none |
| `qa-verifier` | Targeted behavioral and negative cases with honest statuses. | none |
| `security-reviewer` | Access control, secrets, injection and unsafe defaults. | none |
| `code-reviewer` | Independent correctness, edge-case and maintainability review. | none |
| `api-contract-reviewer` | Schema/consumer compatibility and missing error cases. | none |
| `accessibility-reviewer` | Semantics, keyboard, focus and contrast barriers. | none |
| `design-researcher` | Permitted references, provenance and reusable principles. | none |
| `migration-reviewer` | Data compatibility, locks, rollback and recovery gaps. | none |
| `dependency-reviewer` | Import directions and project boundary violations. | none |
| `model-evaluator` | Frozen held-out model comparisons with quality, latency and cost. | none |
| `reliability-reviewer` | Cancellation, retry, recovery and duplicate-effect risks. | none |
| `release-reviewer` | Release readiness; ready-for-human-approval or blocked. Never deploys. | none |
| `factory-maintainer` | Reviewed factory changes from failure evidence. | factory files (ask) |
| `skill-maintainer` | Reviewed skill changes from failure evidence. | skills (ask) |
| `routing-evaluator` | Expected versus actual delegation and routing fixtures. | none |
| `policy-auditor` | Effective ordered rules, permission escapes and negative tests. | none |
| `run-analyst` | Redacted run summaries and failure clusters. | none |

## Ownership

Writable areas are assigned to exactly one owner and checked for overlap after
normalization (case-insensitive, forward slashes, `.`/`..` resolved):

```
frontend-engineer   frontend, app, components, lib, public, styles, src/pages,
                    src/components, src/ui, src/styles
ui-state-engineer   state, stores, src/state, src/stores, src/hooks
backend-engineer    backend, server, api, services, src/api, src/server, src/services
data-engineer       db, migrations, schema, src/db, data
ai-workflow-engineer ai, src/ai, src/workflows
platform-engineer   .github, infra, deploy, docker
performance-engineer perf
integration-engineer integration, src/integration
observability-engineer telemetry, monitoring, src/telemetry
prompt-engineer     prompts, src/prompts
test-engineer       tests, test, src/__tests__
benchmark-engineer  benchmarks
documentation-engineer docs, README.md, CHANGELOG.md
factory-maintainer  config, scripts, .opencode/agents, .opencode/plugins
skill-maintainer    .opencode/skills
```

Reviewers and verifiers hold no writable area. A reviewer that finds a defect
reports it to the Director, who routes it to the owner.

## V20 to V21 mapping

The V20 specialists were mapped before retirement; the old files are archived
under `archive/v20-agents/`, not deleted. `v20_source` in the catalog records
each mapping.

| V20 | V21 |
|---|---|
| factory-director | factory-director |
| chief-architect | solution-architect, domain-analyst, requirements-analyst, dependency-reviewer |
| ai-systems-architect | ai-workflow-engineer, model-evaluator, prompt-engineer |
| backend-specialist | backend-engineer, api-contract-reviewer |
| frontend-specialist | frontend-engineer, ui-state-engineer, accessibility-reviewer |
| data-pipeline-engineer | data-engineer, migration-reviewer |
| creative-director | design-reviewer, design-researcher |
| intelligence-analyst | run-analyst |
| ml-scientist | model-evaluator |
| platform-ops | platform-engineer, observability-engineer, reliability-reviewer |
| principal-reviewer | code-reviewer, release-reviewer, integration-engineer |
| qa-lead | qa-verifier, test-engineer, bug-reproducer |
| research-scientist | research-triager |
| security-officer | security-reviewer, policy-auditor |
| performance-engineer | performance-engineer |

## Boundaries and adjudicated overlaps

- `solution-architect` decides boundaries; `ai-workflow-engineer` owns model-facing
  contracts; `model-evaluator` measures candidates and never changes production settings.
- `design-researcher` gathers references; `design-reviewer` critiques rendered evidence;
  `frontend-engineer` edits the UI.
- `qa-verifier` runs acceptance cases; `bug-reproducer` minimizes a report;
  `test-engineer` owns regression test files.
- `security-reviewer` reports exploitable conditions; `policy-auditor` checks the
  permission model; neither edits code.
- `factory-maintainer` owns factory config/scripts/agents/plugins;
  `skill-maintainer` owns skills; `routing-evaluator` only proposes.

Adding a role means adding one catalog entry, regenerating, refreshing routing and
the manifest, and running `python scripts/verify.py`. The validator fails if a
write area overlaps another owner or a generated file drifts from the catalog.
