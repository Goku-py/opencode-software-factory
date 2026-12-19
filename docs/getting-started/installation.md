# Installation

## Prerequisites

- Windows 10/11 with PowerShell (the one-command installer path).
- OpenCode **v2.x** (`npm install -g @opencode/cli`).
- Git, Python 3.10+ and Node.js 18+ - detected by the bootstrap and installable with `winget`
  when missing (`-SkipDependencies` disables that behavior).

## One-command install

```powershell
git clone <your-repo-url> opencode-software-factory
cd opencode-software-factory
.\install.cmd -Live
```

`-Live` acknowledges writing your real profile (it is backed up first). Without it the
installer refuses the live profile and only accepts an explicit `-Target <config-dir>` sandbox.

`install.cmd` runs `scripts/bootstrap.ps1`, which:

1. Checks dependencies and installs the OpenCode CLI if missing.
2. Backs up your existing configuration before writing anything.
3. Archives a V18 `performance-engineer.md` collision instead of overwriting it.
4. Installs agents, skills and plugins.
5. Merges the configuration template.
6. Runs `doctor` and prints a summary.

Re-running is safe: files are identical and nothing is duplicated.

## Installation modes

- **Merge (default)** - preserves every existing config key, MCP server, plugin and model
  setting; only adds missing V19 entries, sets `default_agent`, and unions safe permission rules.
- **Replace** - `.\install.cmd -Replace` backs up the whole config directory to
  `.factory-backup\pre-replace-<stamp>` and resets `opencode.json`/`opencode.jsonc` to this
  repository's template before installing. Use only when you deliberately want the repo's config.

## Options

| Option | Effect |
|---|---|
| `-DryRun` | Print the plan; never modify user files |
| `-SkipDependencies` | Do not check/install Git, Python, Node, OpenCode |
| `-NoConfigMerge` | Install files only; leave the target config untouched |
| `-Target <config-dir>` | Install into a sandbox or alternate profile |
| `-Profile AUTO\|CORE\|FULL` | Skill set. AUTO (default) picks FULL - the recommended profile - when git is available for the pinned fetch, else CORE (8 bundled skills). An AUTO-selected FULL fetch failure falls back to CORE; an explicit `-Profile FULL` failure is fatal. |
| `-StrictDoctor` | Turn a doctor failure into a full transactional rollback |

`-Profile FULL` fetches the 17 pinned Emil Kowalski motion skills
(`scripts/fetch-skills.py`, commit-pinned and hash-verified, MIT notice preserved). The 53
inherited personal skills are not redistributed. FULL is the recommended default (AUTO) when its
dependency is available; use `-Profile CORE` to force the minimal set.

Writing the real user profile additionally requires `-Live`; automated tests use temporary
targets (any write to `%USERPROFILE%\.config\opencode` without `-Live` is refused).

## Project initialization

```powershell
cd my-new-project
..\opencode-software-factory\init-project.cmd
```

Creates `.opencode/opencode.jsonc` with `default_agent: factory-director` and the safe permission
defaults. Use `-Force` to overwrite an existing project config.

## Sandbox install (for testing)

```powershell
python scripts/install.py --target C:\path\to\sandbox --dry-run
python scripts/install.py --target C:\path\to\sandbox
python scripts/rollback.py --target C:\path\to\sandbox
```

The installer refuses targets inside this repository or above it, never overwrites an existing
`opencode.json`, and writes a merge snippet instead. See [recovery](recovery.md) for the
crash-recovery procedure.

## After installing

Authenticate:

```powershell
opencode auth login          # model providers (interactive)
Copy-Item env.example .env    # MCP keys: CONTEXT7_API_KEY, FIRECRAWL_API_KEY, GITHUB_TOKEN, ...
```

`.env` is gitignored. OAuth-based MCP servers (e.g. Supermemory) authenticate through
OpenCode's `/mcps` flow. See [configuration](configuration.md) and
[MCP auth](../integrations/mcp-auth.md).
