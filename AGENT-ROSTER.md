# V23 agent roster

V23 has **21 agents in total**. The orchestrator coordinates 20 specialists across research, planning, design, implementation, diagnosis and review.

## Coordination

| Agent | Responsibility |
| --- | --- |
| `orchestrator` | Understand the request, assign bounded work, route checks, resolve findings and integrate results. |

## Research and planning

| Agent | Responsibility |
| --- | --- |
| `researcher` | Investigate the local codebase and report evidence from files. |
| `web-researcher` | Check current external documentation and report sources. |
| `architect` | Plan module boundaries, interfaces and implementation tradeoffs. |
| `designer` | Define visual direction, layout, interaction and motion. |
| `debugger` | Reproduce failures and identify likely root causes. |

## Implementation and editing

| Agent | Responsibility |
| --- | --- |
| `coder` | Implement general application and backend changes. |
| `frontend-coder` | Implement responsive interfaces and interactions. |
| `editor` | Edit documentation and product content for accuracy and clarity. |
| `test-engineer` | Write meaningful tests for requested behavior and regressions. |

## Verification

| Agent | Responsibility |
| --- | --- |
| `reviewer` | Check general correctness, maintainability and test quality. |
| `integration-reviewer` | Trace behavior across modules and services. |
| `regression-reviewer` | Check existing behavior and compatibility. |
| `security-reviewer` | Check trust boundaries, access control and sensitive inputs. |
| `data-reviewer` | Check data integrity, transactions and migrations. |
| `performance-checker` | Measure runtime and resource use against a baseline. |
| `accessibility-reviewer` | Check keyboard access, semantics and contrast. |
| `visual-reviewer` | Compare rendered views with the design brief. |
| `api-reviewer` | Check API contracts and consumers. |
| `reliability-reviewer` | Check failure handling, retries and recovery. |
| `dependency-reviewer` | Check dependency provenance and version risks. |

## How the team works

The orchestrator sends questions to the relevant researchers and plans the work with the architect when needed. The designer supplies a brief for UI changes. The appropriate writer implements the task. Independent reviewers inspect the actual change in parallel and report evidence.

The orchestrator routes confirmed failures to the debugger or writer, then requests rechecks. Disputed or high impact findings can be checked by a second reviewer. The [task ledger](scripts/tasks.py) records owners, required checks and peer verification. It cannot intercept direct edits or prove who performed a check.

Only the orchestrator delegates. The team catalog in [config/team.json](config/team.json) defines role scopes. Run `python scripts/sync_team.py --write` after reviewing catalog changes.

For substantial work, agents load `find-skills` to identify useful task guidance. The orchestrator coordinates searches, discloses selected sources before use and removes staged copies when the task ends. Agents read temporary skill files from the task cache. The [skill instructions](.opencode/skills/find-skills/SKILL.md) describe the process.
