> **Permission and delegation repair:** See [the repair notes](docs/architecture/delegation-permissions-fix.md) for behavior, verification and security tradeoffs.

# Portable OpenCode Development Environment

A reproducible, version-controlled OpenCode setup: one orchestrator agent, thirty-two specialists,
thirteen bundled skills (plus 29 pinned third-party skills in the FULL profile), the seven approved MCP
integrations, runtime plugins and a one-command Windows installer. Clone it on a fresh
machine, run `install.cmd -Live`, authenticate, and keep developing.

## Features

- **33 specialized agents** - one non-writing Factory Director plus 32 specialist subagents,
  generated from `config/source/agent-catalog.json`.
- **Automatic Windows installation** - host inspection, dependency detection/install, backup, health check.
- **CORE and FULL profiles** - 13 bundled engineering skills, or 42 with the 29 pinned third-party skills.
- **MCP integration** - 7 approved servers: Context7, GitHub, Firecrawl, Supermemory, MarkItDown, Playwright, CodeGraph.
- **Engineering skills and Design Studio** - delegation protocol, design-first workflow, execution modes.
- **Project orchestration** - dependency-aware plans, parallel child sessions, one owner per change surface.
- **Configuration preservation** - your model/provider, MCP servers and custom keys are never overwritten.
- **Backup and recovery** - timestamped backups, hash-verified restore, transactional rollback.
- **Continuous engineering improvement** - recurring errors become gates, lint rules or skill clauses.

## Versioning

Four independent versions are reported by the installer, the packager and `doctor.cmd`:

| System | Current | Source |
|---|---|---|
| OpenCode application | detected dynamically (`opencode --version`) | upstream |
| Custom OpenCode configuration | **V22** | `config/source/versions.json` |
| Portable installer | **1.1.0** (SemVer) | `config/source/versions.json` + `VERSION` |
| Release artifact | **opencode-software-factory-V22-1.1.0** | composed by `scripts/package_release.py` |

Installer fixes never bump the configuration version, and configuration changes never bump the
installer version. "V22" refers only to the custom configuration - not to OpenCode itself or to
the installer. See [the V22 decision record](docs/architecture/v22.md).

## Quick start

Prerequisites: Windows 10/11, PowerShell, and OpenCode **v2.x** (`npm install -g @opencode/cli`).
Git, Python 3.10+ and Node.js 18+ are detected and can be installed with `winget` when missing.

```powershell
git clone <your-repo-url> opencode-software-factory
cd opencode-software-factory
.\install.cmd -Live      # -Live acknowledges writing your real profile (backed up first)
```

Without `-Live`, the installer refuses to write your live profile and only accepts an explicit
`-Target <config-dir>` sandbox - a safety guard for tests and rehearsals. FULL (the 29 pinned
third-party skills) is the recommended default profile when git is available; pass `-Profile CORE`
to force the minimal set.

Then authenticate your model provider and any MCP servers you use:

```powershell
opencode auth login          # model providers (interactive)
Copy-Item env.example .env    # MCP keys: CONTEXT7_API_KEY, FIRECRAWL_API_KEY, GITHUB_TOKEN, ...
```

Full detail: [installation](docs/getting-started/installation.md) ·
[configuration](docs/getting-started/configuration.md) ·
[troubleshooting](docs/getting-started/troubleshooting.md).

## Configuration

- **OpenCode** v2.x is required (`npm install -g @opencode/cli`); Git, Python 3.10+ and Node 18+ are detected and installed with `winget` when missing.
- **CORE vs FULL**: AUTO (default) picks FULL when git is available, CORE otherwise; `-Profile CORE|FULL` forces one. FULL adds the 29 pinned, hash-verified third-party skills.
- **MCP credentials** are user-global and never stored here: put them in `env.example`-style environment variables or your global config; OAuth servers authenticate through `/mcps`.
- **Provider/model inheritance**: no model is hardcoded - your existing OpenCode selection is preserved.
- **Existing configuration**: merge mode keeps every existing key, MCP server and plugin; `-Replace` is opt-in and backs the whole directory up first.

## Everyday usage

1. Install once per machine (`install.cmd -Live`), then `opencode auth login` and configure MCP credentials.
2. Create or enter a project, optionally run `init-project.cmd` there, and launch `opencode`.
3. Talk to `factory-director`: describe the outcome you want. It classifies the task, does small work
   directly, delegates substantial specialist work to parallel child sessions and verifies the results.
   Switch agents with the agent picker; the director is the default.

## Available commands

| Command | Purpose |
|---|---|
| `install.cmd` | Install or reinstall the environment (Merge default, `-Replace` optional) |
| `update.cmd` | Refresh repository-owned components and run `doctor` |
| `backup.cmd` | Timestamped private backup of the current configuration |
| `restore.cmd` | List backups, or restore one with `-Stamp <name>` (hash-verified, current config saved first) |
| `sync.cmd` | Capture local agent/skill/plugin improvements into the repo (`--apply` to write; never secrets) |
| `doctor.cmd` | Diagnose the installed configuration and dependencies (read-only) |
| `init-project.cmd` | Add the project-level OpenCode config to a new project |

`-Target <config-dir>` selects the profile for `install.cmd`, `update.cmd`, `doctor.cmd`,
`backup.cmd` and `restore.cmd`; `sync.cmd` reads a profile with `-Source` and
`init-project.cmd` writes into a project with `-ProjectPath`. Commands that modify the live
profile additionally require `-Live`. Backups default to `%USERPROFILE%\opencode-backups`.

## Agent hierarchy and routing

`factory-director` is the single primary orchestrator. It classifies a task, records a contract
and delegates specialist work through OpenCode's native subagent mechanism - in parallel child
sessions when tasks are independent (1 active worker for QUICK, 2 for STANDARD, 4 for EXTENDED).
Its own edit, shell and Code Mode execute permissions are denied, so it cannot absorb the work.
Specialists are subagents and cannot spawn further agents, so there is no manager-to-manager chain.
Routing comes from `default_agent` (project `.opencode/opencode.jsonc` overrides global) plus each
agent's own permission set. See [the 33-agent catalog](docs/architecture/agent-catalog.md),
[dispatch and ownership](docs/architecture/dispatch-and-ownership.md) and
[routing](docs/architecture/routing.md).

## Repository layout

```
install.cmd update.cmd backup.cmd restore.cmd sync.cmd doctor.cmd init-project.cmd
.opencode/          agents, skills, plugins, project config (the factory runtime)
config/             portable configuration: source/, generated/, policy/, schema/
scripts/            installer, doctor, backup/rollback, validators, release packaging
docs/               living documentation (getting-started, architecture, engineering, design, integrations, reference)
tests/              installer and configuration regression tests
evidence/           operational evidence records (session log, exceptions)
.github/            CI workflow
```

`backups/` and `dist/` are generated and gitignored. Historical reports, example
applications and demo fixtures are deliberately kept OUT of this repository - it is the
installer, not a project workspace. Create projects outside it (`init-project.cmd`).

## Documentation

Start at [docs/README.md](docs/README.md). Key entries:

- [Architecture overview](docs/architecture/overview.md) · [Orchestration](docs/architecture/orchestration.md) · [V22 decision record](docs/architecture/v22.md)
- [33-agent catalog](docs/architecture/agent-catalog.md) · [Dispatch and ownership](docs/architecture/dispatch-and-ownership.md) · [Self-improvement](docs/architecture/self-improvement.md)
- [Migrating V21 to V22](docs/getting-started/migration-v21-v22.md)
- [Engineering workflow](docs/engineering/workflow.md) · [Execution modes](docs/engineering/execution-modes.md) · [Verification](docs/engineering/verification.md)
- [Design Studio](docs/design/design-studio.md)
- [MCP auth](docs/integrations/mcp-auth.md) · [MCP & plugin manifest](docs/integrations/mcp-plugin-manifest.md) · [Browser tooling](docs/integrations/browser.md)
- [Skill catalog](docs/reference/skill-catalog.md) · [Component sources](docs/reference/component-sources.md)
- [Release process](docs/getting-started/release.md) · [Recovery](docs/getting-started/recovery.md)

## Model configuration

No model is hardcoded anywhere in this repository. Your selected model/provider is preserved:
the installer never adds `model`/`variant` keys, and template merging never overrides existing
ones. See [configuration](docs/getting-started/configuration.md).

## Backup and restoration

```powershell
.\backup.cmd                  # private full copy + hash manifest in %USERPROFILE%\opencode-backups
.\restore.cmd                 # list available backups
.\restore.cmd -Stamp 20261218-150000
```

Restore verifies every manifest hash first, saves the current configuration, then copies the
backup back. Backups may contain credentials: keep them outside source control.

## Repository self-checks

```powershell
python scripts/verify.py      # validate + installer/config regression gates
python scripts/verify_project.py --root <project>   # verify an application you built
```

## Troubleshooting

- `opencode` not found: install Node.js, run `npm install -g @opencode/cli`, reopen the terminal.
- Installer refuses a target: it must not be inside this repository or a symlinked path.
- `doctor` failures: it names the missing agent/skill/plugin or invalid config key.
- MCP server not connecting: check [MCP auth](docs/integrations/mcp-auth.md); optional MCPs do not block local work.
- Undo an install: `python scripts/rollback.py --target "$env:USERPROFILE\.config\opencode"`.

The full signature table is in [troubleshooting](docs/getting-started/troubleshooting.md).
