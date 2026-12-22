# Backup, install, rollback (recovery procedure)

Configuration **V22** (installer **1.1.0**).

## Rule zero

Never develop against the live global config (`~/.config/opencode`). Installs during
development target a sandbox directory only. Installing into the real global config requires
explicit user authorization (`-Live`).

## Take a secret-safe snapshot of a config dir

```powershell
python scripts/backup-config.py --source ~/.config/opencode --dest <private-outside-repo-dir>
```

Writes a private `manifest.json` (SHA-256 of every file plus canonical config-block digests),
**no file-content copies**. The manifest contains filenames, source paths and hashes; keep it
outside the repo and do not share it. A true byte-for-byte recovery of a live config requires a
separate private backup outside source control.

## Install (sandbox-tested)

```powershell
# Windows                                 # Unix
.\install.cmd -Target <dir> -DryRun           scripts/install.sh <dir> --dry-run
.\install.cmd -Target <dir>                   scripts/install.sh <dir>
```

(or `python scripts/install.py --target <dir> [--dry-run]` directly)

- Copies `.opencode/agents/*.md` (33 agents), `.opencode/skills/**`, and `.opencode/plugins/**`
  (factory-runtime and factory-shell-guard) into `<target>/agents|skills|plugins`.
- Before overwriting any existing file, copies it to `<target>/.factory-backup/<UTC timestamp>/`
  and records `manifest.json` (backed-up hashes + added-file list).
- Never overwrites an existing `<target>/opencode.json`: writes `factory-opencode.snippet.jsonc`
  for manual merge. Copies `opencode.jsonc` only when no config exists at the target.

## Rollback

```powershell
python scripts/rollback.py --target <dir>    # or scripts/rollback.sh <dir>
```

Restores every backed-up file byte-for-byte (SHA-256 verified after restore), removes files the
install added, prints `rollback verified`. `--dry-run` previews without changes. Defaults to the
latest backup; `--backup <stamp>` selects a specific one. Unknown options are rejected rather
than ignored.

## Rollback after a partial (crashed) installation

The installer writes `.factory-backup/<ts>/manifest.json` *before* the first copy and rewrites it
after each file, so a crash mid-install leaves a usable manifest. This was tested deterministically
in an earlier phase: a seeded target with a blocking path crashed after agent files were copied,
and rollback then restored the seed file hash-equal and printed `rollback verified` (exit 0).

Procedure if an install crashes:

1. Do not delete `.factory-backup/<ts>/` - it is the recovery source.
2. Fix the cause of the crash (permissions, disk, blocking path).
3. `python scripts/rollback.py --target <dir>` (verify-before-restore: a corrupt backup is
   refused, never copied over good data).
4. Re-hash the target's pre-existing files against the backup manifest hashes before re-running
   install.

## Verify integrity of the live config after any work

Compare SHA-256 of `~/.config/opencode/opencode.json`, `AGENTS.md`, `cli.json` against your own
recorded baseline (e.g. the last `backup-config.py` manifest). Any drift means something outside
this repo changed the live config - investigate before proceeding.

## History

Earlier phases recorded a `scripts/cli_harness.py` that was quarantined and then deleted from the
workspace, with a SHA-256 tombstone in `evidence/SESSION_LOG.md`. It is not part of the
installable product; any recreation requires an explicit user decision plus guards and tests.
See the [history index](../history/README.md).
