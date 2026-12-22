# Documentation

Living documentation for the OpenCode Software Factory installer, at configuration
**V22** (installer **1.1.0**). Current-state pages describe the 33-agent roster and the
`config/{source,generated,policy,schema}` layout. Superseded records stay in the
repository and are indexed in [history](history/README.md).

## Getting started

| Doc | Contents |
|---|---|
| [installation](getting-started/installation.md) | Prerequisites, one-command install, modes, profiles, options, project init |
| [configuration](getting-started/configuration.md) | Global vs project config, merge semantics, the V22 config layout, permissions, MCP, model preservation |
| [updating](getting-started/updating.md) | update/sync/customize, backups and retention |
| [troubleshooting](getting-started/troubleshooting.md) | Observed error signatures and recovery |
| [recovery](getting-started/recovery.md) | Backup, install, rollback, crash recovery |
| [release](getting-started/release.md) | Versioning, packaging, pre-release checklist |
| [migration V21 to V22](getting-started/migration-v21-v22.md) | Backup, isolated rehearsal, install, rollback, and what is verified |
| [migration V20 to V21](getting-started/migration-v20-v21.md) | **Historical** - the previous migration record, kept as written |

## Architecture

Current-state pages:

| Doc | Contents |
|---|---|
| [overview](architecture/overview.md) | What the factory is, runtime backstops, V22 layout |
| [agent catalog](architecture/agent-catalog.md) | The 33-agent V22 roster, ownership, mapping and boundaries |
| [orchestration](architecture/orchestration.md) | Why factory-director is the sole primary and never implements |
| [dispatch and ownership](architecture/dispatch-and-ownership.md) | Execution modes, task contracts, scheduling, evidence gate, retries |
| [self-improvement](architecture/self-improvement.md) | Evidence, registry, rejection rules and human-reviewed promotion |
| [routing](architecture/routing.md) | Agent to skill to MCP routing |
| [autonomy levels](architecture/autonomy-levels.md) | L0-L4 trust ladder |
| [permission choices](architecture/permission-choices.md) | What is allowed, asked or denied, and why |
| [decisions](architecture/decisions.md) | Architecture decision log |
| [delegation permissions fix](architecture/delegation-permissions-fix.md) | Delegation and shell-permission repair notes |
| [v22](architecture/v22.md) | V22 decision record: goals, mapping, acceptance criteria, risks, rollback |
| [v22 policy](architecture/v22-policy.md) | V22 policy model: authored rule files, single loader, shell classes, write enforcement |
| [v22 roster](architecture/v22-roster.md) | V22 33-agent roster, merges with capability preservation, new roles, V21 to V22 mapping |
| [v22 layout](architecture/v22-layout.md) | V22 config and repository layout, source vs generated, schema, layout migration |

Historical records (kept in place; see [history](history/README.md)):

| Doc | Contents |
|---|---|
| [v21](architecture/v21.md) | **Historical** - V21 decision record |
| [v20](architecture/v20.md) | **Historical** - V20 delegation contract |
| [agent capabilities](architecture/agent-capabilities.md) | **Historical** - V19 capability manifest retained as an audit record |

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

## History

[history/README.md](history/README.md) indexes the superseded records (V20, V21, the V20
to V21 migration and the retired V19 notes) and says where each one lives. Historical
files are kept in the repository deliberately; they are not current instructions.
