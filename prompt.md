# OpenCode Software Factory setup

Clone https://github.com/Goku-py/opencode-software-factory into a new local
directory. Inspect the checkout's README, VERSION and installer help. Confirm
the repository origin and commit. Preserve my provider, credentials, settings
and existing files.

From the checkout, preview with `python scripts/factory.py install`. Show me
the target, changes and conflicts. Ask for my approval before running
`python scripts/factory.py install --apply`. Stop on conflicts and preserve
the backup path. Do not change environment overrides without my approval.

After approval and installation, run
`python scripts/factory.py doctor --check-live --check-opencode --check-mcp-runtime`.
Report the standard user OpenCode `.env` path and the documented variable names
for private key entry. Never print or copy key values. Report legacy overrides
and recovery steps. Verify installed skill files and report runtime loading as
untested unless authorized. Ask separately before contacting remote MCPs or
running model probes.

Report **Success**, **Partial** or **Blocked** with the commit, checks, backup
path and untested items. Do not push, deploy or delete files.
