# Backup, Install, Rollback (recovery procedure)

## Rule zero

Never develop against the live global config (`~/.config/opencode`). Installs during development target a
sandbox directory only. The installer's contract below was exercised end-to-end in a sandbox for Phase 2;
installing into the real global config is a Phase 3 decision requiring explicit user authorization.

## Take a secret-safe snapshot of a config dir

```
python scripts/backup-config.py --source ~/.config/opencode --dest backups/baseline-<timestamp>
```

Writes `manifest.json` (SHA-256 of every file) + redacted copies of top-level `.json/.jsonc/.md`
(credential header values → `REDACTED`). Secret values are never copied into this repo; `backups/` is gitignored.
A true byte-for-byte recovery of a live config must use a backup made **outside** source control by the user.

## Install (sandbox-tested)

```
# Windows                                 # Unix
.\scripts\install.ps1 -Target <dir> -DryRun   scripts/install.sh <dir> --dry-run
.\scripts\install.ps1 -Target <dir>           scripts/install.sh <dir>
```

- Copies `.opencode/agents/*.md` and `.opencode/skills/**` into `<target>/agents|skills`.
- Before overwriting any existing file, copies it to `<target>/.factory-backup/<UTC timestamp>/` and records
  `manifest.json` (backed-up hashes + added-file list).
- Never overwrites an existing `<target>/opencode.json`: writes `factory-opencode.snippet.jsonc` for manual merge.
  Copies `opencode.jsonc` only when no config exists at the target.

## Rollback

```
.\scripts\rollback.ps1 -Target <dir>            # or scripts/rollback.sh <dir>
```

Restores every backed-up file byte-for-byte (SHA-256 verified after restore), removes files the install added,
prints `rollback verified`. `--dry-run`/`-DryRun` previews without changes. Defaults to the latest backup;
`-Backup <stamp>` selects a specific one.

## Verify integrity of the live V18 config after any work

Compare SHA-256 of `~/.config/opencode/opencode.json`, `AGENTS.md`, `cli.json` against `docs/BASELINE.md`.
Any drift means something outside this repo changed the live config — investigate before proceeding.
