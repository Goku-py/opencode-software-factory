# MISSION — Install or update OpenCode Software Factory V24

You are operating in OpenCode on Windows PowerShell. Install or update the
factory in the current user's global OpenCode profile. This prompt authorizes
the V24 global installation after a successful preview. Install into a project
only if the user explicitly supplies and authorizes an existing project path.
Preserve the user's model, credentials, unrelated settings and files.

Source: https://github.com/Goku-py/opencode-software-factory
Branch: `main`

## 1. Ground rules

- The verified checkout, its command help and current documentation determine
  supported flags and versions. Read `VERSION` and
  `python scripts/install.py --version`. OpenCode, factory and installer
  versions are separate.
- Never print credentials, token values, cookies, full environment variables
  or complete profile contents. Report setting names, paths and hashes only.
- Do not install system packages, change permissions, enable MCP servers,
  authenticate, call a model, spend money, push, publish or deploy without
  separate user authorization.
- Do not delete user files, Git refs, worktrees or backups. Keep temporary
  artifacts until the user authorizes cleanup. Do not require Docker, WSL or
  Hyper-V.
- Report PASS only for checks you ran successfully. Mark unexecuted checks
  NOT_TESTED and explain why.

## 2. Inspect prerequisites

Run these read-only checks. If a command is unavailable, record the blocker
and ask the user to install the missing prerequisite from its official source.

```powershell
$PSVersionTable.PSVersion
Get-Command git, python, node, opencode -ErrorAction SilentlyContinue |
    Select-Object Name, Source
git --version
python --version
node --version
opencode --version
```

V24 requires Python 3.11+, Git and Node.js for the relevant runtime checks.
The isolated OpenCode probe currently targets OpenCode 2.6.7. A different
version may require a separate compatibility check.

Identify the active user and available disk space. The installer determines
the global target from the active home, `XDG_CONFIG_HOME` and
`OPENCODE_CONFIG_DIR`. Use its displayed target as the source of truth.
Overrides outside the active home and paths containing links or reparse
points may be rejected. Stop and explain any rejection.

## 3. Obtain and inspect the source

Use a new, uniquely named directory under the user's temporary directory.
Check the path and its ancestors for unexpected links before creating it.
Never reuse a project or profile directory.

```powershell
$ws = Join-Path $env:TEMP ("factory-install-" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $ws -ErrorAction Stop | Out-Null
$repo = Join-Path $ws "repo"
git clone --branch main --single-branch https://github.com/Goku-py/opencode-software-factory.git "$repo"
if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
git -C "$repo" remote get-url origin
git -C "$repo" rev-parse --abbrev-ref HEAD
git -C "$repo" rev-parse HEAD
Set-Location "$repo"
```

Confirm the URL, branch and commit. Stop if the source differs. Inspect
`README.md`, `docs/installation.md`, `docs/runtime.md`,
`docs/workflow-policy.md`, `config/team.json` and installer help:

```powershell
Get-Content VERSION
python scripts/install.py --version
python scripts/install.py --help
python scripts/preflight.py
```

## 4. Inspect and preview

```powershell
python scripts/install.py --global --doctor
python scripts/install.py --global
```

The doctor can return a nonzero exit code for a missing or conflicting
installation. Examine its result and the preview. An already-current
installation needs no changes. Stop on divergent user files or ambiguous
configuration. Do not force or hand-edit files to bypass a conflict.

For a matching V23 installation, preview the explicit migration:

```powershell
python scripts/install.py --global --migrate-v23
```

Migration requires matching V23 files and permissions. It disables the old
dispatcher and retains legacy files. Resolve conflicts with the user first.

For an explicitly authorized existing project, replace `--global` with its
quoted absolute path in every command. Add `--migrate-v23` only when needed.

## 5. Apply and preserve recovery information

After a successful preview, apply the matching command.

```powershell
python scripts/install.py --global --apply
# For a verified V23 migration, use this instead:
# python scripts/install.py --global --migrate-v23 --apply
```

The installer creates an authenticated backup before writing. Record the
displayed archive path and target. Keep the archive and original source
checkout and per-user recovery key. Archives may contain credentials and are
not encrypted. Store them in a private location outside the repository.

An optional explicit backup can be previewed and created before applying:

```powershell
python scripts/install.py --global --backup "C:\Private\factory-backup.zip"
# Add --apply to create the backup after reviewing the path.
```

Use a new path in an existing private directory. An explicit backup covers
planned changes and may not be created when there are no changes.

## 6. Verify

```powershell
python scripts/install.py --global --doctor
python scripts/verify.py
python scripts/verify.py --check-opencode
```

Use the same project path instead of `--global` for a project installation.
The doctor checks installed files against the selected checkout. The verify
commands test the source and disposable environments. The OpenCode probe checks
isolated discovery and permissions for the 25-role roster. It does not prove
live model dispatch or MCP connectivity.

Record the installed target, default orchestrator, preserved model/provider
setting names, and any conflicts. Inspect MCP configuration names only.
The optional `python scripts/harness.py mcp` reports configured servers in
the checkout. A live probe can contact servers and requires explicit
authorization. Never call a configured server connected without evidence.

Do not run `scripts/live_probe.py` without explicit approval for provider
usage and a model selection. It can incur charges. If approved, follow
`python scripts/live_probe.py --help` and use its disposable project.

## 7. Recovery

If installation fails, preserve the checkout and backup. Inspect the error
and current target before retrying. For a recorded archive, preview rollback:

```powershell
python scripts/install.py --global --rollback "C:\Private\recorded-archive.zip"
```

Only after the user authorizes recovery, add `--apply`. Rollback authenticates
the archive and skips files changed since installation. It requires the
original user key and matching source checkout path. Never delete or overwrite
conflicting user edits to force recovery.

## 8. Report

Return SUCCESS, PARTIAL or FAILED with the source commit, versions, selected
target, preview and apply results, backup path, doctor and verification
results, and any skipped checks. Report model dispatch and MCP connectivity as
NOT_TESTED unless separately authorized and actually tested. Include the
exact blocker and next action if incomplete. Keep the checkout for recovery.
