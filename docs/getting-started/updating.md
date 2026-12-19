# Updating and Customizing

## Refresh an installed environment

```powershell
.\update.cmd -Live
```

Refreshes repository-owned components in the installed profile and then runs `doctor`.
Re-running is idempotent; existing user files are backed up before any overwrite.
`-Live` confirms writing your real profile; a `-Target <dir>` sandbox needs no confirmation.

## Capture local improvements into the repo

```powershell
.\sync.cmd            # dry run: show what would change
.\sync.cmd --apply    # write changes
```

`sync.cmd` only considers files already owned by the repo's `.opencode/` tree and never copies
secrets. Review the result with `git diff -- .opencode` before committing.

## Customize

Edit `.opencode/agents`, `.opencode/skills` or `.opencode/plugins`, then reinstall with
`.\install.cmd -Live` (or update with `.\update.cmd -Live`).

For JSONC-only config merging:

```powershell
python scripts/merge-template.py --target <dir> --template config/opencode.template.json --jsonc
```

Line comments are not preserved by that merge.

## Backups and retention

- `backup.cmd` writes a timestamped private copy plus a hash manifest (default
  `%USERPROFILE%\opencode-backups`).
- The newest 10 ordinary copies are kept by default (`backup.cmd -Retention <n>`);
  `pre-restore-*` recovery points are never pruned.
- `backup.cmd -BackupRoot <dir>` changes the backup location; `restore.cmd -BackupRoot <dir>`
  must then point at the same place.
- `restore.cmd -Stamp <name>` verifies every manifest hash, saves the current config first, then
  restores.

Backups may contain credentials - keep them outside source control.

## Verify after updating

```powershell
.\doctor.cmd
python scripts/validate.py --agents-live
```

See [troubleshooting](troubleshooting.md) if a component is reported missing.
