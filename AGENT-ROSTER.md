# V24 roster

The 25 roles below remain unchanged. V24 installations use `v24_dispatch` with project-local ledgers. See [runtime guide](docs/runtime.md).

# V23 agent roster

V23 has **24 specialists and one orchestrator**. The [team catalog](config/team.json) defines responsibilities and task-relevant skill guidance.

## Coordination

| Agent | Responsibility |
| --- | --- |
| `orchestrator` | Own assignments, dispatch, independent checks and final integration. |

## Research and planning

| Agent | Responsibility |
| --- | --- |
| `researcher` | Investigate the local codebase, existing behavior and relevant dependencies. |
| `web-researcher` | Research current external documentation and technical options. |
| `architect` | Plan module boundaries, interfaces and implementation tradeoffs. |
| `designer` | Define visual direction, hierarchy, layout, interaction and motion. |
| `debugger` | Diagnose failures and isolate their root causes. |

## Implementation and editing

| Agent | Responsibility |
| --- | --- |
| `coder` | Implement assigned general changes as senior writer and mentor without editing another active owner's paths. |
| `frontend-coder` | Implement responsive frontend interfaces and interactions from the design brief. |
| `backend-engineer` | Own services, authorization, validation, errors, concurrency and relevant infrastructure. |
| `api-engineer` | Own routes, handlers, API contracts, exposed types, compatibility and relevant tests. |
| `data-engineer` | Own persistence, queries, schema and migrations. |
| `editor` | Edit documentation and written product content for accuracy and clarity. |
| `test-engineer` | Implement meaningful tests for requested behavior and regressions. |

## Verification

| Agent | Responsibility |
| --- | --- |
| `reviewer` | Review correctness, unintended behavior and maintainability. |
| `integration-reviewer` | Check interactions between modules and services. |
| `regression-reviewer` | Check existing behavior and backward compatibility. |
| `security-reviewer` | Check trust boundaries, authentication, authorization and sensitive inputs. |
| `data-reviewer` | Check data integrity, transactions, migrations and consistency. |
| `performance-checker` | Check runtime, resource and rendering performance. |
| `accessibility-reviewer` | Check keyboard access, semantics, contrast and assistive technology. |
| `visual-reviewer` | Check rendered visual composition and fidelity to the design brief. |
| `api-reviewer` | Check API contracts, schemas and consumer compatibility. |
| `reliability-reviewer` | Check failure handling, retries and recovery. |
| `dependency-reviewer` | Check dependency provenance and supply-chain risks. |

## Agent maintenance

| Agent | Responsibility |
| --- | --- |
| `agent-maintainer` | Evaluate recurring role weaknesses and propose reviewed guidance improvements. |

## Ownership and review

Only the orchestrator dispatches and integrates. Specialists report their work and cannot delegate. The coder mentors writers and never edits another active owner's paths. API, backend and data engineers coordinate overlapping responsibilities through the orchestrator. Test engineers write tests and a separate reviewer verifies the integrated change. Reviewers and agent-maintainer remain read-only.

Use `python scripts/tasks.py --help` for ledger commands. Record exact files, owner, dependencies, acceptance checks, risks and verification. Record role-fit validation with `start ID --role-fit "reason"` before dispatch. Use `add-read` for read-only assignments. Only the orchestrator invokes `v23_dispatch` with a task ID. Native subagent dispatch is denied. Ledger records are coordination evidence. The plugin creates per-child permission rules and checks canonical paths at permission evaluation.

## Guidance and maintenance

Read project skills first, then user-global skills. Project copies win conflicts. Use `find-skills` to assess demonstrated gaps. The orchestrator discloses source, license, pinned commit, purpose and limits before staging external guidance. Inspect bundled scripts before execution and clean only verified, unchanged task copies. Never send proprietary context to external research or memory.

The orchestrator triggers agent-maintainer when recurring evidence suggests a role weakness. Keep one-off product feedback within its project. Retain only sanitized stable preferences and aggregate patterns locally. The maintainer proposes wording, skill or evaluation-fixture changes for independent review after representative and adversarial before/after checks. Permission grants and safety gates require separate authorized changes.
