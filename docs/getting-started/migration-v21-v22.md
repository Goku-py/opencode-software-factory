# Migrating V21 to V22

Configuration **V22**, installer **1.1.0**, artifact
`opencode-software-factory-V22-1.1.0`. This guide has been written for the shipped V22 tree.
Commands are the repository's own tooling; anything not actually exercised on your machine is
called out in [What is and is not verified](#what-is-and-is-not-verified).

See the [V22 decision record](../architecture/v22.md) for the decisions and the
[V21 to V22 roster mapping](../architecture/v22-roster.md) for the agent changes.

## What changes

- Roster: 36 V21 agents -> 33 V22 agents, with 6 merges and 3 new roles.
- Policy: authored `config/policy/*.json`, loaded only by `factory_policy.py`.
- Write enforcement: shell writes are ownership-checked, not only `edit`; static read-only
  write denies and the `factory-shell-guard` plugin.
- Layout: `config/{source,generated,policy,schema}`; the dependency manifest moved under
  `config/source`. No compatibility shim is kept in this tree - every script resolves the new
  paths through `scripts/config_paths.py`.
- Version: configuration `V22`, installer `1.1.0`, artifact
  `opencode-software-factory-V22-1.1.0`; `config/source/versions.json` (schema 2) is the single
  source of truth.
- Profiles: one 33-agent roster is always installed; CORE/FULL select skills only.

There is no database or file-format migration. OpenCode itself, your model/provider selection,
MCP servers and custom settings are preserved.

## Prerequisites

- A working V21 installation and its release artifact kept as a rollback reference.
- Python and PowerShell, as for V21.
- No credentials in any command output or file you capture.

## Backup

Back up the current profile first:

```powershell
.\backup.cmd
```

Record the running state without credentials:

```powershell
opencode --version
opencode debug agents > "$env:TEMP\v22-before-agents.json"
opencode debug config > "$env:TEMP\v22-before-config.json"
```

## Rehearse in an isolated target

Never start with the live profile. `install.cmd` without `-Live` refuses the real profile and
accepts only an explicit `-Target` sandbox.

```powershell
$target = Join-Path $env:TEMP "v22-rehearsal"
.\install.cmd -Target $target
.\doctor.cmd -Target $target
python scripts\validate.py --agents-live
```

Expected rehearsal result for V22: 33 agents, CORE/FULL selecting skills only, and `DOCTOR OK`.
Record the actual output and exit codes rather than assuming them.

## Install

Only after the rehearsal is clean, and only when you decide to:

```powershell
.\install.cmd -Live
```

Merge mode keeps existing keys, MCP servers and plugins. `-Replace` is opt-in and backs up the
whole directory first. No model is written.

Then confirm:

```powershell
opencode debug agents           # 33 V22 agents + OpenCode built-ins
python scripts\validate.py --agents-live
python scripts\verify.py --report json
```

## Rollback

Two independent paths:

```powershell
# 1. Roll back the last install transaction
python scripts\rollback.py --target "$env:USERPROFILE\.config\opencode"

# 2. Restore a timestamped backup (hash-verified; current config saved first)
.\restore.cmd
.\restore.cmd -Stamp <stamp>
```

Since this tree keeps no V21 compatibility shim, rollback means restoring the V21 profile from
backup or from the V21 release artifact - not running a mixed tree.

## What is and is not verified

**Verified by the repository's automated checks (when run on your tree):** catalog/roster
consistency, effective merged permission probes, ownership disjointness, dispatch bounds,
evidence gate, improvement rejection, policy schema/assertions (`config/validate_policy.py`),
and installer/merge/backup/rollback regressions in temporary targets. Run
`python scripts/verify.py` and record its exit code.

**Not verified in this environment (blocked, not passed):**

- A **live denied tool call** in a model session - the merged effective policy is probed, but a
  live denial needs a model session.
- **Clean agent discovery** on a bare machine without an existing OpenCode profile.
- **Browser/MCP authentication** and the npm `opencode.cmd` shim form.
- Spending against the 60/40 verification-first target - it is measured from runtime events,
  which do not exist until the factory runs.

These are reported as blocked or not tested, never as passed.

## History

The previous migration is [Migrating V20 to V21](migration-v20-v21.md), now historical.
