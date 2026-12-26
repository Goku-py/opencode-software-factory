# OpenCode Software Factory setup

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
