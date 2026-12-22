# Changelog - OpenCode Software Factory

## Unreleased - owner decision: specialists may run all git commands

### Changed

- **Owner decision: every specialist with shell may run all git commands**, including
  `git push`, `git config` and `git -c ...`. Only git commands that delete or discard work
  or history are re-asserted as **ask** (`git rm`, `git clean`, `git reset --hard`,
  `git branch -D`, `git tag -d`, `git stash drop`, `git checkout -- <file>`, `git restore`,
  `git worktree remove`, and push `-f`/`--force`, `--delete`, `--mirror`, `--all`,
  `--prune`, `+` refspecs, `:branch`). Sensitive target writes such as `git push > .env`
  stay denied. The **Director is unchanged**: `git push` ask, every other shell command
  denied. **Reviewer agents whose shell is denied are unchanged.** This supersedes the
  narrower `platform-engineer` push ask recorded in the entry below
  ([permission choices](docs/architecture/permission-choices.md)).

### Residual risks (owner-accepted after review)

- A specialist can push **without an interactive approval**. The repository guidance
  "never push without authorization" now relies on the owner's standing decision rather
  than on a prompt.
- `git config` and `git -c alias.x='!cmd' x` can execute persistent code (aliases, hooks,
  pager and other configured commands).
- `git clone <url> <path>` and `git worktree add` write outside the detected ownership
  checks.

## Unreleased - platform-engineer interactive push request

### Changed

- **`platform-engineer` may request an interactive `git push`** (`ask`). It is still denied
  force (`-f`/`--force`), `--mirror`, `--delete`, `--all`, `--prune`, `+` refspecs,
  `:branch` deletions, the `git -c/--/-C ... push` forms and pushes that redirect output to
  a sensitive path. Every other specialist stays push-denied; `factory-director` keeps its
  existing ask exception ([permission choices](docs/architecture/permission-choices.md)).
  Auto-accept can approve an ask implicitly, so the intended approval is an interactive
  human decision.

## V22 (2026-12-22) - 33-role roster, policy single source of truth, version SSOT

Configuration release. Installer **1.1.0**; release artifact
**`opencode-software-factory-V22-1.1.0`**. The installer contract is retained.

### Changed

- **Roster consolidated 36 -> 33** (1 primary `factory-director` + 32 subagents). Six merges:
  `domain-analyst` -> `requirements-analyst`; `prompt-engineer` -> `ai-workflow-engineer`;
  `benchmark-engineer` + `model-evaluator` -> `evaluation-engineer`; `skill-maintainer` ->
  `factory-maintainer`; `run-analyst` -> `research-triager`; `design-researcher` ->
  `design-reviewer`. Three new roles: `client-delivery-reviewer`, `privacy-reviewer`,
  `mobile-desktop-engineer`. Each merge keeps the absorbed role's skills and acceptance gates
  ([V22 roster](docs/architecture/v22-roster.md)).
- **Policy is the sole rule source** under `config/policy/{global,agents,paths,shell}.json`,
  schema-validated by `config/schema/*.schema.json` and loaded at runtime only by
  `scripts/factory_policy.py`.
- **Config layout migrated** to `config/source/` (authored inputs), `config/generated/` (derived
  outputs), `config/policy/` (authored policy) and `config/schema/` (JSON Schemas).
  `dependencies.json` moved under `config/source/`. Scripts resolve paths through
  `scripts/config_paths.py`; no compatibility shim is kept.
- **Version single source of truth:** `config/source/versions.json` (schema 2); `VERSION` mirrors
  the installer version; the artifact name is composed and validated by
  `scripts/version_info.py`.
- **Profiles select skills only:** one 33-agent roster is always installed; CORE/FULL no longer
  change the roster.

### Added

- **Shell guard and static write denies:** `config/policy/shell.json` classifies commands
  `read_only` (allow), `mutating` (ask) and `destructive_or_network` (deny), with the Director's
  `git push` as the only ask exception. `scripts/factory_shell_check.py` and the
  `factory-shell-guard` plugin provide the runtime veto and post-execution audit; read-only
  agents get static denies for redirects and write verbs.
- **Policy scenario corpus** (`tests/policy-scenarios.json`, **130 rows**) shared by the
  generator and the probe; `tests/policy_corpus_check.py`.
- **Mutation gate** (`tests/gate_mutation.py`): each factory gate is shown able to fail on a
  mutated input.
- `config/validate_policy.py`: stdlib-only policy validation for environments without
  `jsonschema`.
- `docs/history/README.md` history index, and a finalized
  `docs/getting-started/migration-v21-v22.md`.

### Incident: the shell guard was shipped without its CLI

- The **first live install** shipped the `factory-shell-guard` plugin without the
  `scripts/factory_shell_check.py` CLI it calls, so **every shell call in that profile was
  vetoed**.
- The owner **disabled the plugin** to unblock the profile.
- The repository fix makes a **missing CLI inert and logged**, while genuine runtime errors
  stay **fail-closed**, and scopes enforcement to factory projects.
- The fixed plugin was reinstalled with **merge semantics**; `doctor` and
  `validate --agents-live` passed on the reinstalled profile.
- **Live state:** the guard is **enforcing in this repository** and **inert in the live
  profile**. No stronger claim is made here.
- Backup taken before the repair: `C:\Users\Pratik\opencode-backups\20261222-135745`.

### Verification

- `python scripts/validate.py` - **ALL CHECKS PASSED** (33-agent catalog, one primary,
  effective-policy probes, ownership disjointness, 10 CORE skills, required docs present).
- `python scripts/verify.py` - **15/15 gates passed, captured twice** in
  `evidence/v22/platform/verify-v22.json` and `verify-v22-check.json`: every gate has
  `exit_code: 0` and `status: passed`, and the portable toolkit gate measured **117.4 s** and
  **116.9 s**. The 15 gates are validate, generate-agents, roster, permissions, dispatch,
  improvement, portable toolkit, fetch-skills, CLI path gate, plugin containment, project
  verifier, release artifact, manifest, routing and docs-claims.
- An earlier standalone measurement of the portable toolkit gate was **918.2 s** under heavier
  load. That figure is load-dependent and is not the captured result above. The comment at
  `scripts/verify.py:37` still repeats it; correcting that comment is `factory-maintainer`'s item.

### Accepted risks and unverified items

- **Plain single `>` redirect** is not statically denied for read-only agents and is
  wrapper-only. With the shell guard currently **inert in the live profile**, it is
  **human-supervised** there.
- A **live denied tool call in a model session** is **BLOCKED / unverified**.
- The **60/40 verification-spend split is UNMEASURABLE**: runtime events lack agent, token and
  cost fields.
- The **npm shim**, **clean-machine discovery** and **browser/MCP auth** are not tested.
- **Windows case-normalization residual:** the runtime permission match is case-sensitive while
  ownership normalization is case-insensitive on Windows; the Director passes canonical paths.
- V22 **doctor / `validate --agents-live` captures** are being added under `evidence/`.

## V21 (2026-12-21) - 36-agent catalog, enforced ownership, honest verification

Configuration release. The installer contract is retained; the roster is expanded from
15 to 36 agents from the migration plan, and the following defects were found in the
V20 baseline and fixed.

### Defects fixed

- **Ownership denies were ineffective.** OpenCode resolves permissions with
  last-match-wins (`packages/core/src/permission/policy.ts`; broad rules must precede
  exceptions). Every agent's broad `edit * allow` came *after* its ownership denies, so
  the director could edit worker trees and workers could edit each other's. All agent
  permission lists are reordered, and `scripts/validate.py` now resolves the parsed
  rules with the same model and probes the effective outcome.
- **Incomplete cross-tree denies in single-src layouts.** `frontend-specialist` could
  edit `src/api|server|services|db`; `backend-specialist` could edit
  `src/pages|components|data|styles`, `app/`, `components/`, `lib/`. Both are now denied
  after the broad allow.
- **Reviewer could write.** `principal-reviewer` had `edit * allow` while its contract
  says "Review only"; it is now `edit * deny`.
- **Contradictory precedence documentation.** `configuration.md` claimed first-match;
  the upstream semantics are last-match. The doc is corrected.
- **VERSION disagreed with the installer version** (`0.9.0-rc.2` vs `1.0.0`).
  `VERSION` now mirrors `config/versions.json` and is validated; the artifact name
  composes configuration + installer versions.
- **Dead validator code.** `exact_check` was defined but never called; removed.
- **Independent-review findings (all fixed).** Dot segments (`src/pages/../../backend`)
  could cross ownership under raw permission matching: every agent now ends edit rules
  with a `*..*` deny. Nested file patterns let a root-doc owner write `tests/README.md`:
  file ownership is now exact. The dispatcher accepted an ancestor of an owned area:
  it now requires containment. The evidence gate was ready with no checks or checks
  lacking the integrated revision: it now requires at least one required check whose
  revision matches. Improvement attestations were truthy rather than boolean, had no
  reviewer identity and could change their own judge: each is now rejected. Recursion
  tests probed one target: they now assert no subagent allow exists for any specialist.
  YAML quoting of backslashes and the `git -c ... push` deny pattern were corrected.

### Added

- **36-agent catalog** (`config/agent-catalog.json`) and generated agent files:
  the Director plus 35 specialists covering research, domain/requirements,
  architecture, implementation, review, verification, release and maintenance.
  Every V20 specialist ID is mapped before retirement; the old files are archived
  in `archive/v20-agents/`.
- **Non-writing Director:** effective edit, shell and Code Mode execute denials;
  subagent allowlist limited to the 35 catalog specialists.
- **Least-privilege specialist profiles:** assigned writable areas only, no
  `skill *` or MCP wildcard allow, shell asks per command, push denied, and every
  child denies recursive delegation.
- **Dependency-aware dispatch** (`scripts/dispatch_plan.py`):
  task-contract validation, owner scoping, cycle detection, overlapping-writer
  serialization, QUICK/STANDARD/EXTENDED concurrency caps (1/2/4), bounded retries
  and the integrated-revision evidence gate.
- **Reviewed self-improvement** (`scripts/improvement_registry.py`): candidates
  need evidence, a baseline, a held-out result, rollback and human approval;
  permission expansion and test weakening are rejected.
- **Shared policy model** (`scripts/factory_policy.py`) used by the generator,
  validator, dispatcher and tests so path normalization and last-match-wins
  semantics cannot diverge.
- Director execution modes (QUICK/STANDARD/EXTENDED), task contracts and dispatch.
- Skills `product-specification` and `project-verification` (10 bundled total).
- Role contracts for all 36 agents, enforced by `validate.py`.
- Regression suites: `roster_regression.py`, `permission_regression.py`,
  `dispatch_regression.py`, `improvement_regression.py`.
- Plugin hook-layer tests: malformed events, bounded metadata, event cap (19 checks).
- `scripts/verify_project.py`: reusable application verifier with structured statuses,
  bounded timeouts, redaction and `passed|failed|skipped|blocked|not_applicable`.
- `benchmarks/run_benchmark.py` + `benchmarks/tasks.json`: reproducible deterministic
  tasks against any snapshot; agent tasks are explicitly NOT_RUN without credentials.
- V21 doctor content markers; V20/V19 inventories are reported stale.
- Owner-selected push policy: the Director may request `git push` (interactive
  ask) while every other Director shell command stays denied; workers keep push
  denied. No agent can push silently.
- Documentation: `docs/architecture/agent-catalog.md`,
  `dispatch-and-ownership.md`, `self-improvement.md`, and updated migration and
  recovery instructions.

### Changed

- **Environment template exception.** `*.env.example`, `*.env.sample` and
  `*.env.template` are now readable (`read` allow) by all 36 agents, and editable
  profiles may `edit` them only after an interactive ask. Real secret-bearing files
  (`.env`, `.env.local`, `.env.production` and other `*.env.*`) keep `read` ask /
  `edit` deny. The template rules follow the `*.env.*` rules (last-match-wins) and
  live in the agent rules and `config/opencode.template.json`; the human-managed
  `.opencode/opencode.jsonc` is unchanged.

### Verification (actual)

- `python scripts/verify.py` - 14/14 gates pass: validate with live merged-policy
  discovery, catalog generation, roster, effective permissions, dispatch, improvement,
  portable toolkit 31/31, fetch-skills 6/6, CLI path gate on the direct executable form,
  plugin containment 19 checks, project verifier 13/13, release artifact
  extract+validate, exported manifest and routing drift.
- `python scripts/validate.py --agents-live` - ALL CHECKS PASSED; all 36 agents are
  discovered and the loaded policy shows Director edit/shell/execute denied, child
  subagent limits and `.env` edit denies.
- Planner fixtures: QUICK 1 round (1 worker), STANDARD 3 rounds vs 4 serial (2 workers),
  EXTENDED 5 rounds vs 7 serial (4 workers).
- Deterministic benchmark: 6 tasks passed; the 3 agent-execution tasks are NOT_RUN
  (they need paid model execution and credentials).
- Portable toolkit 31/31 includes install, doctor on the complete 36-agent target,
  V19-inventory rejection, merge idempotence, backup/restore and rollback.
- Release artifact `dist/opencode-software-factory-V21-1.0.0.tar.gz` built
  deterministically, extracted and validated by the shipped validator. Separately, the
  installer/rollback regression ran against the repository payload in an isolated
  `-Target`; the live profile was untouched. The final sha256 is reported by the release
  run, not stored inside the artifact.
- Not run in this environment: a live denied tool call in a model session, real
  delegation across the 36-agent roster (the running session's subagent catalog was
  loaded before regeneration), browser/MCP authentication and the npm `opencode.cmd`
  shim. They are reported as blocked or not tested, never as passed.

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
