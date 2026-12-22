# Release and packaging

## Versioning

Configuration **V22**, installer **1.1.0**, release artifact
**`opencode-software-factory-V22-1.1.0`**. Four independent versions: the OpenCode
application (detected at runtime), the custom configuration (V22), the installer (SemVer
1.1.0, mirrored by the `VERSION` file) and the release artifact (composed by the packager).
`config/source/versions.json` (schema 2) is the single source of truth. Installer fixes
never bump the configuration version and configuration changes never bump the installer
version.

## Build the distributable package

```powershell
python scripts/package_release.py        # -> dist/opencode-software-factory-V22-1.1.0.tar.gz
```

Deterministic (sorted entries, zeroed metadata): two rebuilds are bit-identical. The payload
contains `.opencode/`, `config/`, `scripts/`, `docs/`, `tests/`, `.github/` and the root
documents - never backups, screenshots, logs, or historical reports.

## Pre-release checklist

- [ ] `python scripts/verify.py` green (15 gates: validate, generate-agents, roster, permissions, dispatch, improvement, portable toolkit, fetch-skills, CLI path gate, plugin containment, project verifier, release artifact, manifest, routing, docs-claims)
- [ ] Sandbox install (CORE and FULL) + rollback re-run on the release tree
- [ ] `python scripts/doctor.py --target <sandbox>` exits 0
- [ ] Clean-environment agent discovery re-run (not verified when no clean machine is available)
- [ ] No credentials or generated artifacts in the payload (the packager refuses secret-shaped content)
- [ ] User authorization recorded for any publish/push step

Publishing (`git push`, tags, GitHub releases) requires explicit user authorization as a
working rule. The permission policy permits shell-capable specialists to run `git push`
under the owner's standing decision, so this authorization is a process rule, not an
enforced prompt ([permission choices](../architecture/permission-choices.md)).

## Accepted risks and unverified items

These are known and accepted for V22, not silently treated as fixed:

- **Plain single `>` redirect:** it is not statically denied for read-only agents and is
  wrapper-only. With the shell guard currently **inert in the live profile**, such a redirect is
  **human-supervised** there, not machine-blocked.
- **Live denied tool call in a model session:** BLOCKED / unverified. The merged effective policy
  is probed, but a live denial needs a model session.
- **60/40 verification-spend split:** UNMEASURABLE. Runtime events lack agent, token and cost
  fields, so the split cannot be computed; it is not assumed to be met.
- **Not tested:** the npm `opencode.cmd` shim, clean-machine agent discovery, and browser/MCP
  authentication.
- **Windows case-normalization residual:** permission matching is case-sensitive in the runtime
  while ownership normalization is case-insensitive on Windows; the Director passes canonical
  paths, and the residual risk is recorded rather than claimed fixed.
- **Doctor / `validate --agents-live` captures:** V22 captures are being added under `evidence/`.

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
a header value is ever exposed. Agent boundaries are permission-enforced by the policy under
`config/policy/` (machine-checked by `scripts/validate.py`), not prompt-only.
