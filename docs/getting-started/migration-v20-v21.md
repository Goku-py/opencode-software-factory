# Migrating V20 to V21

> **HISTORICAL:** the V20 to V21 migration record, kept as written. Current: [Migrating V21 to V22](migration-v21-v22.md); index: [history](../history/README.md).

V21 is a configuration release. Your OpenCode application, model/provider
selection, MCP servers and custom settings are preserved; there is no database or
file-format migration.

## What changes

- The 15-agent V20 roster becomes the 36-agent V21 catalog. Superseded files are
  archived in `archive/v20-agents/`; the mapping is in
  [agent catalog](../architecture/agent-catalog.md).
- The Director becomes non-writing: edit, shell and Code Mode execute are denied.
  Every change is delegated to a specialist.
- Specialists receive least-privilege permissions: assigned writable areas only,
  no skill or MCP wildcard, shell asks per command, and push stays denied.
- Two bundled skills are added: `product-specification`, `project-verification`
  (10 CORE skills total).
- `scripts/dispatch_plan.py` (dependency-aware routing, ownership, retries,
  evidence) and `scripts/improvement_registry.py` (reviewed self-improvement)
  are available.
- `VERSION` mirrors the installer version (`1.0.0`).

## Before upgrading

1. Back up the current profile:

   ```powershell
   .\backup.cmd
   ```

2. Record the running state (no credentials in the output):

   ```powershell
   opencode --version
   opencode debug agents > "$env:TEMP\v21-before-agents.json"
   opencode debug config > "$env:TEMP\v21-before-config.json"
   ```

## Rehearse in a temporary target

Never start with the live profile:

```powershell
$target = Join-Path $env:TEMP "v21-rehearsal"
.\install.cmd -Target $target
.\doctor.cmd -Target $target
python scripts\validate.py --agents-live
```

`install.cmd` without `-Live` refuses the real profile and accepts only an
explicit `-Target` sandbox. The rehearsal must show all 36 agents, the 10 CORE
skills and `DOCTOR OK`.

## Install manually

Only after the rehearsal is clean, and only when you decide to:

```powershell
.\install.cmd -Live
```

Merge mode keeps your existing keys, MCP servers and plugins. `-Replace` is
opt-in and backs up the whole directory first. No model is written.

Then authenticate on a new machine (`opencode auth login`) and confirm:

```powershell
opencode debug agents           # 36 V21 agents + OpenCode built-ins
python scripts\validate.py --agents-live
python scripts\verify.py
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

The archived V20 agent files are in `archive/v20-agents/` if you need to
reconstruct a prior profile manually.

## What is and is not verified

Automated in this repository: catalog/roster consistency, effective merged
permission probes, ownership disjointness, dispatch bounds, evidence gate,
improvement rejection, installer/merge/backup/rollback regressions in temporary
targets.

Not verified here: a live denied tool call, real subagent delegation with a paid
model, browser/MCP authentication, and the npm `opencode.cmd` shim form. They are
reported as blocked or not tested, never as passed.
