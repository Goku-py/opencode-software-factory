# OpenCode Software Factory V19 — repo instructions

- Primary orchestrator in this repo: `factory-director` (`.opencode/agents/`).
- Fourteen specialists are defined in `.opencode/agents/` (see `docs/architecture/agent-capabilities.md`). One owner per change surface.
- Director classifies by complexity/risk, delegates substantial specialist-owned work, integrates and verifies outcomes. Trivial tasks may be done directly.
- Never overwrite the live global config (`~/.config/opencode`) during development. Installers must back up first and support rollback; test installs go to a sandbox target.
- Preserve the user's selected model/provider: project config sets no `model` field.
- Secrets never enter source control, logs, or reports. Redact credential-bearing config keys.
- No push/publish/deploy/merge without explicit user authorization.
- Evidence over claims: run named checks, record exact output, mark unproven items NOT_TESTED.

## Repository hygiene

- Living documentation goes under `docs/` by purpose (`getting-started/`, `architecture/`, `engineering/`, `design/`, `integrations/`, `reference/`). Start at `docs/README.md`.
- Historical reports and superseded snapshots stay OUT of this repository (it is the installer, not a report dump); keep them in the external backup location, never the repository root.
- Project documentation, tests and evidence live with the project - projects are created OUTSIDE this installer repository (see `init-project.cmd`).
- Temporary verification output goes to gitignored paths. Do not commit generated artifacts (`__pycache__`, browser session logs, build output).
- Do not generate a factory-readiness report for routine project work; summarize in the agent response.
- Repository self-checks: `python scripts/verify.py`.
