# Release and packaging

## Versioning

Four independent versions: the OpenCode application (detected at runtime), the custom
configuration (**V21**, `config/versions.json`), the installer (SemVer, `config/versions.json`,
mirrored by the `VERSION` file) and the release artifact
(`opencode-software-factory-V21-1.0.0`, composed by the packager). Installer fixes never bump
the configuration version and configuration changes never bump the installer version.

## Build the distributable package

```powershell
python scripts/package_release.py        # -> dist/opencode-software-factory-<config>-<installer>.tar.gz
```

Deterministic (sorted entries, zeroed metadata): two rebuilds are bit-identical. The payload
contains `.opencode/`, `config/`, `scripts/`, `docs/`, `tests/`, `.github/` and the root
documents - never backups, screenshots, logs, or historical reports.

## Pre-release checklist

- [ ] `python scripts/verify.py` green (validate + installer/config regressions)
- [ ] Sandbox install (CORE and FULL) + rollback re-run on the release tree
- [ ] `python scripts/doctor.py --target <sandbox>` exits 0
- [ ] Clean-environment agent discovery re-run
- [ ] No credentials or generated artifacts in the payload (the packager refuses secret-shaped content)
- [ ] User authorization recorded for any publish/push step

Publishing (`git push`, tags, GitHub releases) always requires explicit user authorization.

## Upgrade, backup and rollback

```powershell
.\update.cmd                    # refresh repository-owned components, then doctor
.\backup.cmd                    # timestamped private backup of the current configuration
.\restore.cmd                   # list backups
.\restore.cmd -Stamp <name>      # hash-verified restore (current config saved first)
python scripts/rollback.py --target <config-dir> [--backup <stamp>]
```

`rollback.py` restores backed-up files hash-verified, removes install-added files only if they
are unmodified since install, and refuses corrupt backups or path escapes. It does not revert a
hand-merged `opencode.json` - restore that from your private snapshot. Crash recovery:
[recovery](recovery.md).

## Authentication

Model providers: `opencode auth login`. MCP credentials are user-global, never stored in this
repository - see [MCP auth](../integrations/mcp-auth.md) and `env.example`. Missing optional
credentials degrade only that integration; core installation and agents keep working.

## Security policy

Report issues to the repository owner directly. Never commit credentials; rotate immediately if
a header value is ever exposed. Agent boundaries are permission-enforced (exact sets in the agent
files, machine-checked by `scripts/validate.py`), not prompt-only.
