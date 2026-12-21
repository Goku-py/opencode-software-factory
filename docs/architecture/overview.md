# Factory Architecture

## Principle

Natural-language instructions are a preference, not a guarantee. Every critical behavior in Phase 2 has a
**runtime (permission-config) backstop** plus a **verifiable evidence artifact**:

| Behavior | Prompt rule | Runtime backstop | Evidence |
|---|---|---|---|
| Director delegates only to real specialists | factory-director dispatch contract | `subagent` deny `*`, then allow only the 35 V21 catalog specialists | `opencode debug agents` merged-policy probes (`validate.py --agents-live`); child session IDs in `evidence/SESSION_LOG.md` |
| Director doesn't implement specialist fixture work | workflow §2/§7 | `edit` deny on the specialist-owned fixture trees (relative + `*/`-prefixed); shell deny on commands referencing those trees and on `opencode run *` | validate.py semantic checks; **live negative test**: director cross-tree edit → `Permission denied: edit`, no file created |
| Specialists stay in their tree | specialist rules | `edit` allow own / deny other; `subagent` deny `*`; **shell deny-by-default** (only `node --check *`; running own server via shell removed in Phase 3 review H4); `.env` read deny after read allow | DELEGATION_LOG.md per tree + integration test + live negative test (specialist cross-tree edit denied) |
| Independent work runs concurrently | "launch ready frontier in one step" | subagents always run in background child sessions (platform behavior) | CLI log "waiting for 2 background jobs" + sequential child session IDs + overlapping specialist-log timestamps (second/minute resolution, approximate; check files removed after recording — see `evidence/SESSION_LOG.md`) |
| No model hijack | — | no `model` field in project config or agents | validate.py asserts absence |
| No config clobbering | — | installer never overwrites existing `opencode.json`; backs up before any overwrite | sandbox install/rollback test with hash verification |

## Layout

```
AGENTS.md                  repo instructions (director + safety rules)
.opencode/
  opencode.jsonc           project config: default_agent=factory-director, deny git push, no model, no mcp duplication
  agents/                  factory-director (primary, non-writing) + 35 specialist subagents (generated)
  skills/                  10 bundled lazy skills (factory-delegation is the delegation protocol)
  plugins/factory-runtime/ metadata-only runtime event log
config/                    portable configuration: template, routing, skill inventory, versions, component manifest
tests/                     installer and configuration regression tests
scripts/                   bootstrap.ps1, install.py, rollback.py, backup-config.py, doctor.py, validate.py, verify.py, ...
docs/                      living documentation (architecture, engineering, design, integrations, reference)
.github/workflows/ci.yml   installer/config gates on ubuntu/windows
evidence/                  operational evidence records (session log, delegation exceptions)
```

## Status

The 36-agent V21 roster is active and documented in [agent catalog](agent-catalog.md); orchestration is
consolidated under the non-writing `factory-director` ([orchestration](orchestration.md),
[dispatch and ownership](dispatch-and-ownership.md)). This repository is the installer
only: historical reports, example applications and demo fixtures are kept outside it. The live global profile
is managed only through the installer/update/rollback commands - see [recovery](../getting-started/recovery.md).
