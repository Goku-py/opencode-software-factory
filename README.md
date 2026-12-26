# OpenCode Software Factory

![A cinematic miniature software factory with connected luminous modules](docs/assets/factory-v25-poster.png)

A task-driven software factory for OpenCode. Plan with a lead, activate specialists when needed, and verify the result with independent QA.

**V25 development preview** · Python 3.11+ · OpenCode

## Quick start

Clone the repository and enter its directory.

```sh
git clone https://github.com/Goku-py/opencode-software-factory.git
cd opencode-software-factory
```

Preview the global installation, then apply it only after reviewing the changes.

```sh
python scripts/factory.py install
python scripts/factory.py install --apply
python scripts/factory.py doctor
```

Use `python3` if your system names Python that way. The installer preserves existing OpenCode settings and refuses conflicting files. After installation, OpenCode provides `/install` and `/doctor` commands. Doctor checks managed files and configuration locally. Live MCP connectivity requires separate verification.

The installer prints the active user's OpenCode `.env` path. Put
`FIRECRAWL_API_KEY`, `CONTEXT7_API_KEY` and `GITHUB_TOKEN` there privately as
needed. The default is `~/.config/opencode/.env`. Use the installed
`factory-v25/launch.py` wrapper to load that file into a fresh OpenCode process.
See the [setup guide](v25/README.md) for custom profiles and launch commands.

For an isolated trial, pass `--target /path/to/disposable/config` to both commands. Start OpenCode with that directory selected through `OPENCODE_CONFIG_DIR`.

## Copy a setup prompt

Copy [prompt.md](prompt.md) into your coding agent, or copy this setup prompt.

```text
Help me install the factory from https://github.com/Goku-py/opencode-software-factory.
Use the Build agent with shell access. Preserve my settings, provider, credentials
and existing files. Do not push, deploy, delete files or change global environment
variables.

1. Check that Git, Python 3.11+ and OpenCode are available. If shell access is
   unavailable or denied, explain the blocker and give me the commands to run
   locally. Never claim commands ran when they did not.
2. Check whether `$HOME/opencode-software-factory` already exists. If it does,
   inspect its Git origin, branch and working-tree status. Confirm the origin is
   the repository above without exposing embedded credentials. Only update a
   clean checkout on main with `git pull --ff-only origin main`. If the origin,
   branch or status is unexpected, or the update fails, stop and ask me how to
   proceed. Do not reset, stash or overwrite changes. If the directory is absent,
   clone the repository there. Never clone over an existing directory.
3. Enter the checkout. Read README and VERSION, record the commit, and run
   `python scripts/factory.py --help` to confirm the current entry point. Use
   `python3` instead if required. Stop on command failures or missing files.
4. Run `python scripts/factory.py install` for the preview. Show the target,
   planned changes, conflicts and backup information. Ask for my approval before
   running `python scripts/factory.py install --apply`. Stop on conflicts and
   preserve the reported backup path. Do not override user settings or legacy
   profile overrides without my approval.
5. After installation, run
   `python scripts/factory.py doctor --check-live --check-opencode --check-mcp-runtime`.
   Report each result accurately. Distinguish optional missing keys (such as
   Context7) from failures. Local discovery and the disposable MCP test do not
   prove remote connectivity or model permission enforcement. Mark live remote
   MCP checks and execution permission probes as untested unless I separately
   approve them (`--check-profile-mcp` and `--probe-permissions` respectively).
6. Tell me the resolved user OpenCode config directory and its `.env` path
   (normally `~/.config/opencode/.env`). List the variable names
   `FIRECRAWL_API_KEY`, `CONTEXT7_API_KEY` and `GITHUB_TOKEN` for private entry
   as needed. Never ask me to paste keys into chat, print their values, copy them
   into the repository or overwrite an existing .env. Explain any legacy
   override and safe recovery steps if discovery fails.

Check exit codes throughout. Report **Success**, **Partial** or **Blocked** with
the commit, install target, backup path if any, verified checks, warnings and
untested items. If blocked, give a concrete recovery step.
```

## How the team works

| Area | Ownership |
| --- | --- |
| Coordination | Orchestrator routes the task to relevant specialists. |
| Design | Creative Director gathers requirements and obtains host approval. Frontend, motion and 3D specialists implement approved direction. |
| Backend | Backend Lead coordinates server, API and database specialists. Backend QA verifies integrated behavior. |
| Verification | Test, visual, accessibility, security and performance roles verify their areas. |
| Improvement | Agent Quality Steward reviews evidence and proposes improvements. |

Skills are scoped to roles. External skills and MCP services can be configured as needed. The [MCP example](v25/mcp.example.json) contains environment-variable references for credentials. Review it before merging settings into your own OpenCode configuration.

## Verify

```sh
python -m unittest discover -s v25 -p "test_*.py" -v
```

The tests use disposable directories. OpenCode discovery is checked when the CLI is available. A passing local test does not establish live model dispatch or remote service connectivity.

## Guides

- [V25 setup and diagnostics](v25/README.md)
- [Implementation ledger](v25/implementation-ledger.md)
- [Change history](CHANGELOG.md)
- [Workflow guide](v25/workflow-guide.md)
