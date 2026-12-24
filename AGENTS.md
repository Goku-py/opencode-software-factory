# V23 repository instructions

Use the project-local V23 roster described in [AGENT-ROSTER.md](AGENT-ROSTER.md). The orchestrator owns assignments and integration. Subagents report their work and cannot delegate.

Keep task scopes disjoint and use the task ledger for substantial work. Preserve credentials and the selected model and provider. Do not change the global OpenCode profile. Ask before deleting user files or performing external writes, merges, pushes, releases or deployments.

Use `find-skills` for substantial tasks when assessing additional guidance. Coordinate temporary skill downloads through the orchestrator, disclose selected sources before use and clean task copies after use.

Run `python scripts/verify.py` after changes and report the results. When OpenCode is installed, use `python scripts/verify.py --check-opencode` for isolated discovery checks.
