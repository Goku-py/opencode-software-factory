# Interview-selected workflow

Start with the [repository map and recovery guide](docs/harness.md). Run
`python scripts/verify.py` for local checks and
`python scripts/verify.py --check-opencode` for isolated OpenCode discovery.
Optional integrations require explicit configuration and authorization.

Follow [workflow policy](docs/workflow-policy.md) for adaptive routing, independent review, progress-based repairs, local learning and approval boundaries. Report each completed task. Preserve existing user files and credentials.

# V24 development instructions

The V23 roster and permission boundaries remain the basis of the V24 installer. Read [the V24 runtime guide](docs/runtime.md) and [installation guide](docs/installation.md). Preserve user changes and use the task ledger.

# V23 repository instructions

Use the project-local roster described in [the agent roster](docs/agent-roster.md). The orchestrator owns assignments and integration. Subagents report their work and cannot delegate.

Keep task scopes disjoint and use the task ledger for substantial work. Preserve credentials and the selected model and provider. Do not change the global OpenCode profile. Ask before deleting user files or performing external writes, merges, pushes, releases or deployments.

Use `find-skills` for substantial tasks when assessing additional guidance. Coordinate temporary skill downloads through the orchestrator, disclose selected sources before use and clean task copies after use.

Run `python scripts/verify.py` after changes and report the results. When OpenCode is installed, use `python scripts/verify.py --check-opencode` for isolated discovery checks.
