# Documentation

Living documentation for the OpenCode Software Factory installer. Historical phase reports and
superseded snapshots are deliberately kept outside this repository.

## Getting started

| Doc | Contents |
|---|---|
| [installation](getting-started/installation.md) | Prerequisites, one-command install, modes, profiles, options, project init |
| [configuration](getting-started/configuration.md) | Global vs project config, merge semantics, permissions, MCP, model preservation |
| [updating](getting-started/updating.md) | update/sync/customize, backups and retention |
| [troubleshooting](getting-started/troubleshooting.md) | Observed error signatures and recovery |
| [recovery](getting-started/recovery.md) | Backup, install, rollback, crash recovery |
| [release](getting-started/release.md) | Versioning, packaging, pre-release checklist |
| [migration V20 to V21](getting-started/migration-v20-v21.md) | Safe upgrade, rehearsal, recovery, post-migration checks |

## Architecture

| Doc | Contents |
|---|---|
| [overview](architecture/overview.md) | What the factory is, runtime backstops, layout |
| [agent catalog](architecture/agent-catalog.md) | The 36-agent V21 roster, ownership, V20 mapping and boundaries |
| [agent capabilities](architecture/agent-capabilities.md) | Historical V19 capability manifest, retained with V21 amendments |
| [orchestration](architecture/orchestration.md) | Why factory-director is the sole primary |
| [dispatch and ownership](architecture/dispatch-and-ownership.md) | Execution modes, task contracts, scheduling, evidence gate, retries |
| [self-improvement](architecture/self-improvement.md) | Evidence, registry, rejection rules and human-reviewed promotion |
| [v21](architecture/v21.md) | V21 decision record: V20 mapping, permission model, verification, limitations |
| [v20](architecture/v20.md) | V20 delegation contract (historical): root cause, mapping, ten-card decisions, run evidence, install/rollback |
| [routing](architecture/routing.md) | Agent → skill → MCP routing |
| [autonomy levels](architecture/autonomy-levels.md) | L0-L4 trust ladder |
| [decisions](architecture/decisions.md) | Architecture decisions |

## Engineering

| Doc | Contents |
|---|---|
| [workflow](engineering/workflow.md) | Canonical workflow: modes, stage sequence, recurring-error rule |
| [execution modes](engineering/execution-modes.md) | FAST / STANDARD / DEEP / CRITICAL |
| [verification](engineering/verification.md) | Evidence grades and the gate inventory |

## Design

| Doc | Contents |
|---|---|
| [design studio](design/design-studio.md) | Design-first workflow, rubric, anti-slop standards |

## Integrations

| Doc | Contents |
|---|---|
| [MCP auth](integrations/mcp-auth.md) | Per-integration authentication classes |
| [MCP & plugin manifest](integrations/mcp-plugin-manifest.md) | Integrations, versions, status, routing matrix |
| [credential handling](integrations/credential-handling.md) | Credential handling rules |
| [browser](integrations/browser.md) | opencode-browse vs Playwright MCP |

## Reference

| Doc | Contents |
|---|---|
| [skill catalog](reference/skill-catalog.md) | Skills, provenance, deduplication |
| [component sources](reference/component-sources.md) | Upstream provenance of factory components |
| [dependencies](reference/dependencies.md) | Runtime dependency requirements |
| [component dependencies](reference/component-dependencies.md) | Impact-if-removed matrix |
