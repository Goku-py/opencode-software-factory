# OpenCode Software Factory V19

A reproducible, version-controlled, multi-agent development system for OpenCode: one Factory Director,
14 specialists, canonical lazy skills, deterministic verification gates, least-privilege MCP routing,
and a backup-first installer with verified rollback.

**Release status (2026-12-16, v0.9.0-rc.1):**
- **RELEASE CANDIDATE READY** — packaged locally (`scripts/package_release.py`, deterministic tarball; artifact SHA-256 + payload list in repo-root `RELEASE_MANIFEST.md`, a companion file not inside the tarball).
- **FRESH INSTALL VERIFIED** — clean isolated environments (no inherited V18) on Windows/OpenCode v2.5.1: discovery, director CLI smoke, parallel delegation, plugin init, rollback.
- **HOSTED CI: NOT_TESTED** — workflow defined (`.github/workflows/ci.yml`, least-privilege); execution requires an authorized push.
- **PUBLISHED: NO** — no remote created/pushed without explicit authorization.
- **GLOBAL INSTALL NOT PERFORMED** — your live V18 configuration is untouched; factory-director is sole primary only inside V19 project/clean installs.

Per-phase evidence: `PHASE_3_REPORT.md` … `PHASE_10_REPORT.md`.

## Entry points (all backed by real scripts)

| Command | Script | What it does |
|---|---|---|
| INSTALL | `python scripts/install.py --target <config-dir>` (`install.ps1`/`install.sh` wrappers) | Copies 15 agents + 8 repo skills + Factory Runtime plugin into a target OpenCode config dir. Backs up overwritten files first (SHA-256 manifest), never overwrites existing `opencode.json` (writes merge snippet), refuses repo-internal/ancestor/symlinked/hardlinked targets, warns on unsupported OpenCode major versions for global-looking targets. |
| VERIFY | `python scripts/verify.py` | 5 deterministic gates (validate exact permission sets + discovery, architecture policies, integration suite, property checks, contrast) — parallel by default (~0.8s), `--sequential` to force serial. |
| DOCTOR | `python scripts/doctor.py [--target <config-dir>]` | Read-only diagnosis of an installed target: version range, 15 agents + sole primary, legacy manager absent, skills, plugin syntax, config parse, no model/variant keys, no credential-shaped strings, `default_agent`. |
| UPGRADE | `python scripts/upgrade.py --target <config-dir>` | Install/refresh (backup-first) then DOCTOR; preserves your existing config/MCP/auth. |
| ROLLBACK | `python scripts/rollback.py --target <config-dir>` | Restores backed-up files (hash-verified *before* copy; corrupt backups refused), removes install-added files only if unmodified. |

Quick start (from a clone, Windows PowerShell shown; `python3` on Unix):

```powershell
python scripts/verify.py --sequential   # full local gate suite (or omit flag for parallel)
python scripts/validate.py --agents-live
python tests/integration_test.py
```

OpenCode in this directory uses `factory-director` as the project default agent (`.opencode/opencode.jsonc`);
your globally selected model/provider is untouched (no `model`/`variant` field anywhere in this repo).

## Layout

- `.opencode/agents/` — 15 agents (1 primary + 14 subagents, exact permission sets machine-validated)
- `.opencode/skills/` — 8 repo-local lazy skills (delegation, migration safety, worktree isolation, system design, reliability, database engineering, feature-map/statechart, recall)
- `.opencode/plugins/factory-runtime/` — event-logging runtime plugin (names/statuses only, never content)
- `scripts/` — install/rollback/doctor/upgrade/package/verify + architecture & property gates
- `docs/` — architecture, orchestration, autonomy ladder, execution modes, skill catalog, MCP/plugin manifests, design studio, recovery, release, MCP auth
- `fixtures/` + `evidence/` — disposable benchmarks and recorded evidence (bulk excluded from release tarball; only the minimal gate-input files are included so shipped gates run from an extracted tarball)
- `tests/` — integration suite, property/contrast/dedupe checks

## Documentation map

Install/upgrade/rollback/troubleshooting: `docs/RELEASE.md` · Auth per MCP: `docs/MCP_AUTH.md` ·
Recovery: `docs/RECOVERY.md` · Roster/matrix: `docs/AGENT_CAPABILITY_MANIFEST.md` ·
Skills: `docs/SKILL_CATALOG.md` · Design: `docs/DESIGN_STUDIO.md` · Limits: `PHASE_10_REPORT.md` §Unresolved.

Release payload excludes bulk fixtures/evidence/backups/machine state by construction (`scripts/package_release.py` allowlist + denylist + symlink refusal; minimal gate fixtures included);
rebuild is bit-identical (mtime-normalized). Global skill library (user-installed) is **not** bundled —
clean installs load the 8 repo skills plus whatever global skills the user has installed.
