# Changelog — OpenCode Software Factory V19

## 0.9.0-rc.1 (2026-12-16) — release candidate (published prerelease)

First release candidate covering Phases 0–10 work. Verified locally on Windows / OpenCode v2.5.1 and by hosted CI
(runs #2/#3/#4 SUCCESS; clean-discovery step guarded NOT_TESTED on runners without opencode); Unix/macOS NOT_TESTED.
Published as GitHub **prerelease** (not stable): https://github.com/Goku-py/opencode-software-factory/releases/tag/v0.9.0-rc.1

### Added
- 15-agent factory: `factory-director` (sole primary) + 11 specialists + frontend/backend + `principal-reviewer`, exact-set permission contracts.
- 8 repo-local lazy skills + canonical routing over the user's global skill library (global skills are NOT bundled; clean installs load repo skills + user-installed globals).
- Factory Runtime plugin (event logging, no-content capture), deterministic gates (`verify.py` 5-gate entrypoint, `architecture_check.py`, `property_checks.py`).
- Design Studio (briefs→builds→screenshots→critique→fixes→QA→reviewer), trust ladder L0–L4, execution modes FAST/STANDARD/DEEP/CRITICAL.
- Installer (backup-first, containment-checked, atomic manifest), rollback (verify-before-restore), DOCTOR/UPGRADE entrypoints, clean-environment proof.
- MCP routing per agent (least privilege) + `docs/MCP_AUTH.md` auth classes; CI workflow (least-privilege, no publish).

### Breaking configuration changes (from pre-V19/V18 setups)
- Default orchestrator changes `engineering-manager` → `factory-director` **only when the user merges the installer snippet into global config** (never automatic).
- Specialists lose shell self-execution (`python <tree>/*` removed Phase 5 H1) — director executes scripts.
- Director gains catch-all deny (Phase 6 H1) — previously ask-default MCP tools now require explicit allows.

### Deprecations / not included
- `senior-reviewer` (global V18) superseded inside V19 by in-repo `principal-reviewer`; global file untouched.
- GitNexus, database/cloud MCPs, OpenCode Browse, Playwright Test Runner: evaluated, NOT adopted (see PHASE_6/9 reports) — not advertised as functional.
- Graceful in-session cancellation: NOT_TESTED (destructive session-delete demonstrated for CLI sessions only).
