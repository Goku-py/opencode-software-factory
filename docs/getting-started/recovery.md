# Backup, Install, Rollback (recovery procedure)

## Rule zero

Never develop against the live global config (`~/.config/opencode`). Installs during development target a
sandbox directory only. The installer's contract below was exercised end-to-end in a sandbox for Phase 2;
installing into the real global config is a Phase 3 decision requiring explicit user authorization.

## Take a secret-safe snapshot of a config dir

```
python scripts/backup-config.py --source ~/.config/opencode --dest <private-outside-repo-dir>
```

Writes a private `manifest.json` (SHA-256 of every file plus canonical config-block digests), **no file-content
copies**. This replaces the older regex-redacted snapshot behavior (which could miss nested/unrecognized secret
values). The manifest contains filenames, source paths and hashes; keep it outside the repo and do not share it.
A true byte-for-byte recovery of a live config requires a separate private backup outside source control.

## Install (sandbox-tested)

```
# Windows                                 # Unix
.\install.cmd -Target <dir> -DryRun           scripts/install.sh <dir> --dry-run
.\install.cmd -Target <dir>                   scripts/install.sh <dir>
```

(or call `python scripts/install.py --target <dir> [--dry-run]` directly)

- Copies `.opencode/agents/*.md`, `.opencode/skills/**`, and `.opencode/plugins/**` (Phase 6: factory-runtime plugin included) into `<target>/agents|skills|plugins`.
- Before overwriting any existing file, copies it to `<target>/.factory-backup/<UTC timestamp>/` and records
  `manifest.json` (backed-up hashes + added-file list).
- Never overwrites an existing `<target>/opencode.json`: writes `factory-opencode.snippet.jsonc` for manual merge.
  Copies `opencode.jsonc` only when no config exists at the target.

## Rollback

```
python scripts/rollback.py --target <dir>    # or scripts/rollback.sh <dir>
```

Restores every backed-up file byte-for-byte (SHA-256 verified after restore), removes files the install added,
prints `rollback verified`. `--dry-run` previews without changes. Defaults to the latest backup;
`--backup <stamp>` selects a specific one. Unknown options are rejected rather than ignored.

## Rollback after a partial (crashed) installation — Phase 3 tested

The installer writes `.factory-backup/<ts>/manifest.json` *before* the first copy and rewrites it after each file,
so a crash mid-install leaves a usable manifest. Tested deterministically (2026-12-16): sandbox seeded with an
existing `opencode.json` + agent file, a blocking file placed at `<target>/skills` crashed the install after the
agent files were already copied (manifest present, target partially overwritten). Removing the blocker and running
rollback restored the seed file hash-equal, removed added files, printed `rollback verified` (exit 0).

Procedure if an install crashes:
1. Do not delete `.factory-backup/<ts>/` — it is the recovery source.
2. Fix the cause of the crash (permissions, disk, blocking path).
3. `python scripts/rollback.py --target <dir>` (verify-before-restore: a corrupt backup is refused, never copied over good data).
4. Re-hash the target's pre-existing files against the backup manifest hashes before re-running install.

Related Phase 3 note: `scripts/cli_harness.py` (a CLI test launcher) was first quarantined after independent
review flagged that launching `opencode run` by indirection circumvents the director's anti-recursion shell deny,
then **deleted from the workspace** (SHA-256 tombstone `4B457729…803BDD` recorded in `evidence/SESSION_LOG.md`).
It is **not** part of the installable product; any recreation requires explicit user decision + guards/tests.
The tombstone and surrounding evidence are recorded in `evidence/SESSION_LOG.md`.

## Verify integrity of the live config after any work

Compare SHA-256 of `~/.config/opencode/opencode.json`, `AGENTS.md`, `cli.json` against your own recorded baseline
(e.g. the last `backup-config.py` manifest). Any drift means something outside this repo changed the live config -
investigate before proceeding.
