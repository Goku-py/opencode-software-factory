# Changelog — OpenCode Software Factory V19

## 0.9.0-rc.2 (2026-12-17) — release candidate (prepared; UNPUBLISHED)

Phase 11 validation + Phase 12 migration-readiness changes. Not yet pushed or published — publication and global
installation require explicit user authorization; hosted CI for this tree is PENDING. Verified locally on
Windows / OpenCode v2.5.1; Unix/macOS NOT_TESTED.

### Added
- Post-release validation benchmark `fixtures/post-release-app/` (project-management dashboard: projects/tasks, status updates, search/filter, JSON-file persistence) with API contract, ADR, design brief/critique, QA report, and visual evidence (fixture/evidence trees are NOT shipped in the release tarball).
- `tests/post_release_pm_test.py` — reproducible API acceptance test for the benchmark contract (A1–A15, A17; 92 checks incl. restart persistence, corrupt-store fail-fast, rejected-no-write, precedence) — now a CI gate step. Shipped in the payload with minimal fixture inputs.
- `scripts/doctor.py --profile merge --phase pre-retirement|post-retirement [--baseline <manifest>]` — expected-health checks for a merged V18+V19 global config.
- `scripts/merge-config.py` — atomic, baseline-guarded merge of `factory-opencode.snippet.jsonc` into an existing `opencode.json` (dry-run by default; union permissions with conflict STOP; preserves `mcp`/`plugins`/`permission`/`$schema`; no `model`/`variant`).
- `scripts/backup-config.py` hardening (security F4): hash-only private manifest, **no redacted file-content copies** (regex cannot safely guarantee redaction of arbitrary nested secrets); baseline config-block `meta` digests for the doctor merge profile. Legacy `--self-test` is retained, but is not a substitute for hash-only snapshots.
- Migration contract defines A-M1..A-M25, but its delegated executable harness is **BLOCKED** by specialist usage limits; no harness is shipped or claimed as a passing gate.
- Migration contract `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` (25 assertions A-M1..A-M25), migration guide `docs/MIGRATION.md`, mechanism research brief, and security assessment.

### Changed
- Agent write scopes are per-owner for the post-release benchmark tree: frontend→`fixtures/post-release-app/frontend/*`, backend→`fixtures/post-release-app/backend/*`, cross-tree edit denies, director denies both subtrees (edit+shell); `scripts/validate.py` exact sets mirror them.
- `docs/RELEASE.md` reflects the published `v0.9.0-rc.1` prerelease and this prepared rc.2; `docs/SKILL_CATALOG.md` grades global-skill FUNCTIONAL rows with an explicit merged-environment caveat (bundled payload carries only the 8 repo skills).
- CI (`gates` job) runs `tests/post_release_pm_test.py`.

### Notes
- Tag `v0.9.0-rc.1` is immutable and untouched; `0.9.0-rc.2` is a new candidate on the same prerelease line.
- No installer/CLI behavior change in this candidate; installer remains `scripts/install.py` (never overwrites `opencode.json`, writes `factory-opencode.snippet.jsonc`).
- Migration path: controlled merge into the existing global config (preserves MCP/auth/model/skills/plugins); see `docs/MIGRATION.md`. Global installation NOT performed.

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
