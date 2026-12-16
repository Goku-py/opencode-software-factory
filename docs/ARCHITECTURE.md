# V19 Architecture (Phase 0–2 scope)

## Principle

Natural-language instructions are a preference, not a guarantee. Every critical behavior in Phase 2 has a
**runtime (permission-config) backstop** plus a **verifiable evidence artifact**:

| Behavior | Prompt rule | Runtime backstop | Evidence |
|---|---|---|---|
| Director delegates only to real specialists | factory-director workflow §2 | `subagent` deny `*`, allow only `frontend-specialist`/`backend-specialist` | `opencode debug agents` shows loaded rules; child session IDs in report |
| Director doesn't implement specialist fixture work | workflow §2/§7 | `edit` deny on both specialist trees (relative + `*/`-prefixed); shell deny on commands referencing those trees and on `opencode run *` | validate.py semantic checks; **live negative test**: director cross-tree edit → `Permission denied: edit`, no file created |
| Specialists stay in their tree | specialist rules | `edit` allow own / deny other; `subagent` deny `*`; **shell deny-by-default** (only `node --check`; backend: own server); `.env` read deny after read allow | DELEGATION_LOG.md per tree + integration test + live negative test (specialist cross-tree edit denied) |
| Independent work runs concurrently | "launch ready frontier in one step" | subagents always run in background child sessions (platform behavior) | session IDs issued in same step + overlapping ISO timestamps in both logs |
| No model hijack | — | no `model` field in project config or agents | validate.py asserts absence |
| No config clobbering | — | installer never overwrites existing `opencode.json`; backs up before any overwrite | sandbox install/rollback test with hash verification |

## Layout

```
AGENTS.md                  repo instructions (director + safety rules)
.opencode/
  opencode.jsonc           project config: default_agent=factory-director, deny git push, no model, no mcp duplication
  agents/                  factory-director (primary), frontend-specialist, backend-specialist (subagents)
  skills/factory-delegation/SKILL.md   lazy skill (autoinvoke off): the delegation protocol
fixtures/fullstack-todo/   disposable acceptance fixture: CONTRACT.md (director) + frontend/ + backend/ (specialists)
tests/integration_test.py  director-run contract + integration checks (stdlib Python, starts backend subprocess)
scripts/                   validate.py, install.py/.ps1/.sh, rollback.py/.ps1/.sh, backup-config.py
workflows/delegation-workflow.md   human-readable DAG/workflow definition
docs/                      BASELINE.md, ARCHITECTURE.md, RECOVERY.md
.github/workflows/ci.yml   validate + integration on ubuntu/windows
PHASE_0_2_REPORT.md        acceptance results (PASS/FAIL/BLOCKED/NOT_TESTED) with evidence
```

## Delegation DAG for the acceptance fixture

```
CONTRACT.md (director) ─┬─> frontend/index.html (frontend-specialist) ─┐
                        └─> backend/server.mjs  (backend-specialist) ─┴─> integration_test.py (director)
```

Contract is the only shared dependency; after it, both specialists are ready-frontier and launched together.

## Explicit non-goals (Phase 3+)

Remaining V18-style specialists, design skills, external integrations, global installation. The live global
config stays V18 until a reviewed Phase 3 install decision. See PHASE_0_2_REPORT.md recommendations.
