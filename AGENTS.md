# OpenCode Software Factory V19 — repo instructions

- Primary orchestrator in this repo: `factory-director` (`.opencode/agents/`).
- Specialists: `frontend-specialist`, `backend-specialist`. One owner per change surface.
- Director classifies by complexity/risk, delegates substantial specialist-owned work, integrates and verifies outcomes. Trivial tasks may be done directly.
- Never overwrite the live global config (`~/.config/opencode`) during development. Installers must back up first and support rollback; test installs go to a sandbox target.
- Preserve the user's selected model/provider: project config sets no `model` field.
- Secrets never enter source control, logs, or reports. Redact credential-bearing config keys.
- No push/publish/deploy/merge without explicit user authorization.
- Evidence over claims: run named checks, record exact output, mark unproven items NOT_TESTED.
