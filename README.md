# OpenCode Software Factory V19

A reproducible, version-controlled, multi-agent development system for OpenCode.
**Current milestone: Phase 0–2** — safety baseline, repo foundation, and a proven delegation prototype
(Factory Director + Frontend/Backend specialists running concurrently against an agreed API contract).

> Status: see `PHASE_0_2_REPORT.md` for per-item PASS/FAIL/BLOCKED/NOT_TESTED results and evidence.
> This repo does **not** replace the working V18 global install; nothing here is installed globally yet.

## Quick start (from this directory)

```powershell
python scripts/validate.py --agents-live     # structure, permission contracts, live agent discovery
python tests/integration_test.py             # starts fixture backend, checks contract end-to-end
```

```sh
python3 scripts/validate.py --agents-live
python3 tests/integration_test.py
```

OpenCode in this directory uses `factory-director` as the project default agent
(`.opencode/opencode.jsonc`); your globally selected model/provider is untouched (no `model` field anywhere).

## Layout

- `.opencode/agents/` — `factory-director` (primary), `frontend-specialist`, `backend-specialist` (subagents)
- `.opencode/skills/factory-delegation/` — lazy-loaded delegation protocol skill
- `fixtures/fullstack-todo/` — disposable full-stack fixture + API contract
- `scripts/` — validation, sandbox-safe install/rollback, secret-safe config backup (PowerShell + sh wrappers)
- `docs/` — `BASELINE.md` (Phase 0), `ARCHITECTURE.md`, `RECOVERY.md`
- `workflows/delegation-workflow.md`, `.github/workflows/ci.yml`

## Install / rollback

Installers target an explicit config directory, back up before overwriting, never overwrite an existing
`opencode.json`, and support hash-verified rollback. Test installs must use a sandbox target — see `docs/RECOVERY.md`.
