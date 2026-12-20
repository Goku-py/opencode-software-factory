# Changelog - OpenCode Software Factory V20

## V20 delegation contract (2026-12-20)

Root cause of the V19 absorption failure (measured from the local Timex dashboard session: the
director made 169 file writes vs 58 by its frontend children, and its exceptions log admitted
direct fixes because specialists could not write the project tree):

- `factory-director`: added the V20 dispatch rules - ownership plan before implementation,
  structural definition of "substantial", no self-approved exceptions, delegation proof via child
  session IDs, one accountable dispatch path per run, a negative permission test, disjoint
  writers, and a failed-worker protocol. Added edit denies for project `frontend/` and `backend/`
  trees so the director cannot absorb worker-owned implementation.
- `frontend-specialist` / `backend-specialist`: own project `frontend/` / `backend/` trees in
  addition to fixtures, so real project work can be delegated.
- `factory-delegation` skill: V20 ownership-plan and delegation-record formats.
- Docs: `docs/architecture/v20.md` (root cause, mapping, ten-card decision table, run evidence,
  install/rollback, residual risks); contracts in `docs/contracts/`.
- `scripts/validate.py`: exact permission sets updated for the new scopes, plus two release gates:
  single-`src/` ownership (director denies + each worker's required subtrees) and the write-route
  contract (shell deny-by-default, exact read-only allows only, no wildcard allow).

### Follow-up: single-src ownership and write-route closure (2026-12-20)

- Director edit-denied on `src/*`, `*/src/*`, `styles/*`, `*/styles/*` in addition to
  `frontend/`, `backend/`.
- `frontend-specialist` owns `src/pages/`, `src/components/`, `src/data/`, `src/styles*`;
  `backend-specialist` owns `src/api/`, `src/server/`, `src/services/`, `src/db/`; cross-tree denies.
- Director shell is deny-by-default with eight exact read-only allows (`git status|diff|log|show|
  branch`, `git worktree list`, `opencode debug agents`, `python scripts/validate.py`); no wildcard
  allow remains. Runtime write attempts through edit, shell (direct/chained/redirect/python/node),
  and Code Mode `execute` were refused; the plugin route was inspected as log-only.
- Timex-shaped single-`src/` fixture built by the frontend owner and verified by QA (12 rows,
  3 KPI cards, `$9,640`, 6 active); 375px measurement and console NOT_TESTED.
- Ten pictured roles mapped to the 15 retained agents (no renames claimed).

### Follow-up 3: live-install archive collision + doctor version gate (2026-12-20)

- Root cause: `bootstrap.ps1` assumed any `agents/performance-engineer.md` differing from the repo version was V18. The live file was a prior V19 revision (`60f8240c…a61d`) while `retired/performance-engineer.v18.md` already held the true V18 (`17360e2f…8bd3`), so the fixed-name archive check threw.
- Fix: the existing V18 archive is never overwritten; differing live content is preserved as `retired/performance-engineer.pre-v20.<sha256>.md` with provenance in `retired/ARCHIVE_PROVENANCE.md`, and the live file is left for `install.py`'s verified rollback backup. Idempotent; a hash-named collision with different content is a hard error.
- Doctor now detects the installed configuration version from agent content markers and fails a V19 inventory even when all 15 names are present, reporting missing V20 requirements.
- Regression suite extended (2 tests, 7 checks). Authorized worker `ses_d6d4d5deeffeca8aB2ZAjY3tQ4`: `verify.py` 5/5 gates, portable toolkit 31/31, validate ALL CHECKS PASSED.
- Live profile untouched; resume with `.\install.cmd -Live`.

### Follow-up 2: Next.js layout, validator route, post-lockdown suite (2026-12-20)

- Director edit-denied on `app/*`, `components/*`, `lib/*`; `frontend-specialist` owns them.
- The director could edit `scripts/validate.py` and run the formerly allowed
  `python scripts/validate.py`, writing an implementation file transitorily. Demonstrated with a
  temporary probe (written to `src/pages/TRANSITIVE_PROBE.txt`, then the probe was removed), and
  closed by removing that command from the director's shell allowlist. Workers/CI keep the gate
  (`platform-ops`: `python scripts/validate.py *`, `python scripts/verify.py *`).
- `python scripts/verify.py` is run on the final post-lockdown configuration by `platform-ops`;
  its result is recorded in `evidence/v20-dashboard/follow-up-2-evidence.md`.

## Installer repository finalization (2026-12-19)

The repository is now the portable installer only - nothing that belongs to a project or a
report dump:

- Kept: 15 V19 agents, 8 bundled skills (+17 pinned motion skills in the FULL profile), 7 MCP
  integrations, factory-runtime + supermemory plugins, Design Studio instructions, workflow
  docs, installer/dependency scripts, configuration manifests, installer regression tests,
  backup/rollback tools and concise documentation.
- Removed from the distributable repository (preserved in an external recoverable backup
  outside it): Expense Intelligence example application, demo/acceptance fixtures, historical
  phase and validation reports, benchmark artifacts, browser logs and generated screenshots.
- `install.cmd` now recommends FULL by default (AUTO) when git is available for the pinned
  skill fetch and falls back to CORE safely; `-Profile CORE|FULL` forces a choice.
- Installer hardening: Windows PowerShell module-path fix so core cmdlets work when
  `install.cmd` is started from a PowerShell 7 session; maintenance commands show their real
  output again and `sync.cmd -Source` is wired to `sync.py --source`.
- Release packaging ships the complete installer payload (`config/`, entrypoint `.cmd`
  files, `dependencies.json`, `env.example`) and is deterministic.
- Gates trimmed to installer/configuration verification: `python scripts/verify.py`
  (validate, portable toolkit, fetch-skills, CLI path, plugin containment).
- No agent, skill, MCP, plugin or permission definition changed.

## Repository restructure (2026-12-19)

One-time structural cleanup, no behavior change:

- Living documentation reorganized under `docs/` by purpose (`getting-started/`, `architecture/`,
  `engineering/`, `design/`, `integrations/`, `reference/`, `maintenance/`); start at `docs/README.md`.
- Historical phase/validation reports, setup snapshots and specialist demo fixtures moved to
  `archive/historical-reports/` (not shipped, not active).
- Expense Intelligence example consolidated under `examples/expense-intelligence/` (contract,
  architecture, design, data/ML modules, benchmarks, security review, tests, evidence).
- Repository root reduced to active entrypoints and metadata; generated artifacts (`__pycache__`,
  browser session logs, old release tarballs) removed.
- Validator now checks the active structure; release packaging ships active docs only.
- No agent, skill, MCP, plugin, permission, or installer behavior changed.

Details: `docs/maintenance/repository-cleanup.md`.

## Portable toolkit (2026-12-18) — installer v1.0.0, configuration V19

Independent versioning: the OpenCode application version is detected at runtime; the custom
configuration is **V19**; the portable installer is **SemVer v1.0.0** (first stable release
proposed, pending certification). Installer fixes never bump the configuration version, and
configuration changes never bump the installer version (`config/versions.json`).

### Added
- `install.cmd` + `scripts/bootstrap.ps1`: one-command Windows installer (Merge default,
  `-Replace` opt-in), dependency checks, official `@opencode/cli` installation, V18
  `performance-engineer` collision archiving, config-template merge, doctor summary.
- Root commands `update.cmd`, `backup.cmd`, `restore.cmd`, `sync.cmd`, `doctor.cmd`,
  `init-project.cmd`, backed by the small `scripts/maintenance.ps1` dispatcher.
- `scripts/merge-template.py`, `config/opencode.template.json`, `config/versions.json`,
  `dependencies.json`, `env.example`, `archive/` (superseded reports and Sandbox plans).

### Fixed
- Replace-mode backup recursively copying its own backup tree (`robocopy /XD` guard; `/XJ`
  refuses junctions in backup/restore).
- Template merge compared the merged object with itself, silently skipping writes.
- Bootstrap now refuses repo-internal/ancestor targets **before** any write; restore no longer
  copies the backup `manifest/` directory into the configuration target.
- `doctor.py` clean/merge profiles treated a legitimate user profile as broken (extra user
  agent/skill, or the user's own `model` key) and could roll a valid install back under
  `-StrictDoctor`. Missing V19 components still FAIL; user-owned extras and a user model are
  now INFO. V19 agent files are still strictly scanned for model/variant keys.
- `merge-template.py` now refuses a factory template that sets `model`/`variant` (nothing is
  written), closing the path by which a template regression could inject a model key.

### Notes
- Runtime model-backed validation (delegation, concurrency, permission enforcement) remains
  NOT_TESTED; MCP servers require manual authentication. No global installation or publication.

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
- Migration contract `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` (25 assertions A-M1..A-M25), migration guide `docs/getting-started/migration.md`, mechanism research brief, and security assessment.

### Changed
- Agent write scopes are per-owner for the post-release benchmark tree: frontend→`fixtures/post-release-app/frontend/*`, backend→`fixtures/post-release-app/backend/*`, cross-tree edit denies, director denies both subtrees (edit+shell); `scripts/validate.py` exact sets mirror them.
- `docs/getting-started/release.md` reflects the published `v0.9.0-rc.1` prerelease and this prepared rc.2; `docs/reference/skill-catalog.md` grades global-skill FUNCTIONAL rows with an explicit merged-environment caveat (bundled payload carries only the 8 repo skills).
- CI (`gates` job) runs `tests/post_release_pm_test.py`.

### Notes
- Tag `v0.9.0-rc.1` is immutable and untouched; `0.9.0-rc.2` is a new candidate on the same prerelease line.
- No installer/CLI behavior change in this candidate; installer remains `scripts/install.py` (never overwrites `opencode.json`, writes `factory-opencode.snippet.jsonc`).
- Migration path: controlled merge into the existing global config (preserves MCP/auth/model/skills/plugins); see `docs/getting-started/migration.md`. Global installation NOT performed.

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
- MCP routing per agent (least privilege) + `docs/integrations/mcp-auth.md` auth classes; CI workflow (least-privilege, no publish).

### Breaking configuration changes (from pre-V19/V18 setups)
- Default orchestrator changes `engineering-manager` → `factory-director` **only when the user merges the installer snippet into global config** (never automatic).
- Specialists lose shell self-execution (`python <tree>/*` removed Phase 5 H1) — director executes scripts.
- Director gains catch-all deny (Phase 6 H1) — previously ask-default MCP tools now require explicit allows.

### Deprecations / not included
- `senior-reviewer` (global V18) superseded inside V19 by in-repo `principal-reviewer`; global file untouched.
- GitNexus, database/cloud MCPs, OpenCode Browse, Playwright Test Runner: evaluated, NOT adopted (see PHASE_6/9 reports) — not advertised as functional.
- Graceful in-session cancellation: NOT_TESTED (destructive session-delete demonstrated for CLI sessions only).
