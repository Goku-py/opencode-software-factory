# Installation and recovery

Run these commands from the factory checkout. Use `python3` on systems where Python 3 is not named `python`. Replace the example project and archive paths with existing locations appropriate to your machine.

## Preview and apply

~~~powershell
python scripts/install.py --help
python scripts/preflight.py
python scripts/install.py
python scripts/install.py --version
python scripts/install.py --global
python scripts/install.py --global --apply
python scripts/install.py C:\Projects\example
python scripts/install.py C:\Projects\example --apply
~~~

~~~sh
python3 scripts/install.py --global
python3 scripts/install.py --global --apply
python3 scripts/install.py /home/me/projects/example
python3 scripts/install.py /home/me/projects/example --apply
~~~

With no project path, the installer previews the global target. Windows users
can use the root `install.cmd` shortcut. Additional wrappers for updates,
diagnostics, backup, restore, project setup and preflight live in
[`scripts/windows`](../scripts/windows/).

The global target is the active user's `~/.config/opencode`, or `$XDG_CONFIG_HOME/opencode` when set. `OPENCODE_CONFIG_DIR` takes precedence. The installer requires global overrides to remain inside the active home. It rejects links and Windows reparse points in destination paths. No administrator privileges are requested. The target is displayed before changes.

Global agents, skills and plugins are placed in the global config directory. Runtime code and catalog live in `factory-runtime/`. Project installs use `.opencode/` and `.opencode/factory-runtime/`. Task ledgers, evidence, worktrees and knowledge are always relative to the active project.

OpenCode merges applicable configuration, and project definitions can override global definitions. The V24 dispatcher yields to the local V24 plugin when present. The installer rejects divergent files and incompatible settings. Project and global versions should match. Other OpenCode plugins and managed policies can affect effective permissions, so run the isolated runtime checks after updating.

## Updates and V23 migration

V24 includes optional [harness operations](harness.md). Both installation
targets include the scripts. Issue scheduling, remote verification, external
review and CI remain disabled until configured and authorized. Existing run
records and worktrees are retained during updates.

Use the same preview/apply commands for updates. The installer authenticates its manifest with the per-user key and records hashes in its installation manifest and only replaces previously recorded files that still match. A changed file is a conflict. Preserve it and reconcile manually before retrying.

For a matching V23 installation, preview the explicit migration first.

~~~powershell
python scripts/install.py C:\Projects\example --migrate-v23
python scripts/install.py C:\Projects\example --migrate-v23 --apply
python scripts/install.py --global --migrate-v23
python scripts/install.py --global --migrate-v23 --apply
~~~

Migration requires the V23 permission list to match the source and only replaces matching source files. It disables the V23 dispatcher by plugin ID and leaves legacy files in place. Divergent JSONC settings require manual reconciliation to preserve comments. Unknown installations and modified files require manual review. Preserve existing ledgers and inspect their state before resuming tasks.

## Doctor, backup and rollback

~~~powershell
python scripts/install.py --global --doctor
python scripts/install.py C:\Projects\example --doctor
python scripts/install.py --global --backup C:\Private\factory-backup.zip
python scripts/install.py --global --backup C:\Private\factory-backup.zip --apply
python scripts/install.py --global --rollback C:\Private\factory-backup.zip
python scripts/install.py --global --rollback C:\Private\factory-backup.zip --apply
~~~

Use the project path instead of `--global` for project recovery. An explicit backup captures the planned changes without installing them. For the backup created by an installation, use the archive path printed during apply. Restore previews by default. Only files still matching the installed hash are restored or removed. User-modified files are reported as skipped.

Archives contain prior configuration bytes and may contain credentials. Keep them in a private directory. HMAC authenticates the archive using a per-user key, with Windows DPAPI protection for the key. HMAC does not encrypt the archive. Archive files receive a protected Windows DACL for the current user and SYSTEM, verified before writing. POSIX archives use owner-only mode. The containing directory still needs protection against replacement or deletion. Recovery requires the original user key and matching source checkout path. Key loss or a moved checkout can prevent recovery. Keep the archive and key secure.

Writes use same-directory replacement and best-effort rollback on failure. A process crash or concurrent filesystem changes can still require manual recovery. Inspect the archive preview and current files before restoring. The installer never clears a project or a global profile.

## Verification

~~~sh
python3 scripts/verify.py
python3 scripts/verify.py --check-opencode
~~~

The runtime check uses disposable homes and projects. It checks global discovery and direct OpenCode permission/tool behavior. It does not contact a model. See [runtime verification](runtime.md) for optional live checks.
