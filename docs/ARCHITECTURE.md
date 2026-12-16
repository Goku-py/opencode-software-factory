# V19 Architecture (Phase 0–2 scope)

## Principle

Natural-language instructions are a preference, not a guarantee. Every critical behavior in Phase 2 has a
**runtime (permission-config) backstop** plus a **verifiable evidence artifact**:

| Behavior | Prompt rule | Runtime backstop | Evidence |
|---|---|---|---|
| Director delegates only to real specialists | factory-director workflow §2 | `subagent` deny `*`, allow only `frontend-specialist`/`backend-specialist`/`senior-reviewer` | `opencode debug agents` shows loaded rules; live denial of non-allowlisted `explore` launch (`Permission denied: subagent`); child session IDs in `evidence/SESSION_LOG.md` |
| Director doesn't implement specialist fixture work | workflow §2/§7 | `edit` deny on both specialist trees (relative + `*/`-prefixed); shell deny on commands referencing those trees and on `opencode run *` | validate.py semantic checks; **live negative test**: director cross-tree edit → `Permission denied: edit`, no file created |
| Specialists stay in their tree | specialist rules | `edit` allow own / deny other; `subagent` deny `*`; **shell deny-by-default** (only `node --check *`; running own server via shell removed in Phase 3 review H4); `.env` read deny after read allow | DELEGATION_LOG.md per tree + integration test + live negative test (specialist cross-tree edit denied) |
| Independent work runs concurrently | "launch ready frontier in one step" | subagents always run in background child sessions (platform behavior) | CLI log "waiting for 2 background jobs" + sequential child session IDs + overlapping specialist-log timestamps (second/minute resolution, approximate; check files removed after recording — see `evidence/SESSION_LOG.md`) |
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
docs/                      BASELINE.md, ARCHITECTURE.md, RECOVERY.md, ORCHESTRATION.md, AGENT_CAPABILITY_MANIFEST.md
.github/workflows/ci.yml   validate + integration on ubuntu/windows
PHASE_0_2_REPORT.md        acceptance results (PASS/FAIL/BLOCKED/NOT_TESTED) with evidence
```

## Delegation DAG for the acceptance fixture

```
CONTRACT.md (director) ─┬─> frontend/index.html (frontend-specialist) ─┐
                        └─> backend/server.mjs  (backend-specialist) ─┴─> integration_test.py (director)
```

Contract is the only shared dependency; after it, both specialists are ready-frontier and launched together.

## Phase 3 status

Orchestration consolidated under `factory-director` (`docs/ORCHESTRATION.md`); exact-config concurrency,
failure/recovery, shell-bypass, partial-install rollback, and browser verification tested (evidence in
`evidence/SESSION_LOG.md`, results in `PHASE_3_REPORT.md`). 11 further specialists are specified but
**not activated** (`docs/AGENT_CAPABILITY_MANIFEST.md`).

## Explicit non-goals (Phase 4+)

Activating the remaining specialists, design skills, external integrations, global installation. The live global
config stays V18 until a separately authorized install decision.
