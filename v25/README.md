# V25 development preview

For reusable local factory blueprints, isolated workspaces, resumable runs and
evidence gates, see [the workflow guide](workflow-guide.md).

V25 provides a role and skill
catalog, generated OpenCode agent definitions, a preview-first global installer,
and a read-only Doctor. The role contracts describe approval and handoff behavior.
The dispatch entry point enforces bounded evidence gates; model behavior still depends on the selected provider.
Writer edits require approval by default. For approved local tasks, use
`scope.py` to generate a task-local permission overlay for exact files.
Run a standalone OpenCode process with `OPENCODE_CONFIG` set to the overlay.
Shell access is denied in the overlay. The overlay does not grant access to
other files or change the global profile.
The `run_scoped.py` entry point generates a temporary overlay and runs the
Orchestrator in a standalone process using the approved role-to-file assignments.

## Install and inspect

```sh
python v25/factory.py install
python v25/factory.py install --apply
python v25/factory.py doctor --check-opencode
```

Doctor `--check-opencode` checks the rules actually loaded by OpenCode in a
disposable profile, including Build/Plan and scoped allow/deny rules. Rule
inspection cannot establish interactive approval behavior. To attempt real
tool calls in a temporary directory, explicitly run
`python v25/factory.py doctor --probe-permissions`. This invokes the selected
model and may incur provider usage. Unattempted or inconclusive probes fail.
Use `--strict` to make missing enabled MCP keys and missing configuration
fail Doctor. Connectivity is checked only with the explicit MCP flags.
Exit status 0 means the requested checks passed, 1 indicates a check or
operation failed, and 2 indicates invalid CLI arguments. File access checks
are preliminary and cannot guarantee a later write will succeed.

Use `python v25/factory.py doctor --check-live` to check the effective
standard profile from an unrelated directory. It verifies the configured
default and OpenCode's loaded agents and permission rules. Use
`--probe-permissions` for model-driven tool checks.

Installations create a backup only when files change. Preview retention with
`python v25/factory.py backups --keep 3`. Add `--apply` to remove the
validated older backups. At least two are retained. Older unmarked backups
are excluded unless `--include-legacy` is explicitly supplied. Preview that
option before applying. Unknown, linked and incomplete backups are left alone.
The separate skill-link and migration backups are never cleaned by this command.

To migrate verified legacy external skills, preview
`python v25/migrate_skills.py --source <legacy-profile>` and add `--apply`
after review. Conflicting skill groups are skipped in full. Existing user files
and the legacy profile remain untouched. Doctor reports unmanaged skills.
Use `doctor --check-profile-mcp` to connect enabled remote servers from the
selected profile in an isolated process. This sends credentials to their
configured endpoints.

Review the preview before applying. The default target is
`~/.config/opencode`, or `XDG_CONFIG_HOME/opencode` when XDG is set.
Use `--target DIRECTORY` for an explicit or disposable profile. A legacy
`OPENCODE_CONFIG_DIR` pointing to `opencode-v24` is redirected to the standard
directory by the V25 launcher. Remove that user environment override and
restart OpenCode and terminals so ordinary launches use the standard profile.
Other custom overrides remain supported by the launcher and are reported.
The installer leaves existing configuration files and credentials untouched unless skill linking is explicitly requested. Conflicting
managed files stop the installation. Updates back up changed managed files
inside the selected profile and attempt recovery if a write fails.

The installed `/install` and `/doctor` OpenCode commands describe the
corresponding runtime workflow. Run the commands from a trusted checkout or
the installed `factory-v25/factory.py` when a shell command is requested.

## Diagnostics

Doctor compares the installed files and manifest against this version. It parses
the selected profile's JSON or JSONC configuration and reports configured or
missing MCPs. The optional OpenCode check probes agent discovery in a disposable
profile. It does not check the effective permissions of a customized live profile,
execute a model, or contact remote MCP servers.

The [MCP example](mcp.example.json) is a reference for manual, reviewed merging.
Firecrawl uses an environment variable and disables OAuth for API-key auth.
Other integrations are disabled in the example until explicitly configured.
Do not paste keys into the repository. Verify live connections in OpenCode after
configuring the relevant services.

The installer creates an empty `.env` if absent and preserves existing keys.
The installer and Doctor print its exact path. The default is
`~/.config/opencode/.env`, or `XDG_CONFIG_HOME/opencode/.env` if XDG is set.
Explicit custom targets use their own directory. The installed
`factory-v25/mcp.env.example` lists the variable names. Never overwrite an
existing file. Enter keys privately.

Process environment values take precedence over the profile file. Project
`.env` files are ignored and left untouched. Review any legacy project keys
privately before migrating them. The loader accepts simple KEY=value lines
and never executes shell expressions.

Launch OpenCode using the installed `factory-v25/launch.py` in the active
configuration directory, with `--root <project-directory> --` followed by
OpenCode arguments. From a checkout, `python v25/launch.py --root . --`
also works. The wrapper supplies the profile variables to the new OpenCode
process and uses standalone mode for `run`. A normal OpenCode launch does not
load this file itself. An existing service retains its own environment.
The MCP example uses OpenCode's `{env:VARIABLE_NAME}` substitutions.
The wrapper uses standalone mode for `run`. An already-running service retains
its original environment. Launch a fresh
process through the wrapper when keys change. Doctor reports key presence without
printing values. Presence alone does not establish authentication or connectivity.

Run `python v25/factory.py doctor --check-mcp-runtime` to test local OpenCode
MCP discovery with a disposable stdio server and fake credential. The check
polls the runtime API during asynchronous connection startup. Use
`--probe-mcp` for opt-in direct HTTPS initialization of enabled remote
servers. This sends configured credentials to their configured endpoints and
reports status without printing values. Direct probes do not establish OpenCode
tool availability. Project configuration can replace an entire global server
entry, so inspect both scopes.

For an opt-in check of enabled remote servers in the current project's
`opencode.json`, use `doctor --check-configured-mcp` or run
`python v25/mcp_runtime_check.py --configured`. This launches an isolated
OpenCode server with the available MCP keys from the local environment.
The runtime API reports connection state asynchronously. The check waits for
connection states rather than relying on an immediate CLI list. The optional
`--legacy --connect` flags test legacy protocol and explicit reconnection.

## Verification and remaining work

```sh
python -m unittest discover -s v25 -p "test_*.py" -v
python scripts/verify.py
python scripts/verify.py --check-opencode
```

V25's tests exercise disposable installation, idempotence, conflicts, recovery
and OpenCode discovery when available. Run the opt-in permission and MCP checks
for the target environment. Install pinned external skills with `python v25/sync_external.py --apply`
after reviewing the preview. Internal skills are always available and external
skills are loaded by the relevant agents on demand.
