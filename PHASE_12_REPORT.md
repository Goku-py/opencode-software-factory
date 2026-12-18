# Phase 12 Report — Publication Preparation (RC2) & V18→V19 Global Migration Readiness

Date: 2026-12-17 · Orchestrator: factory-director (sole primary, V19) · Mode: DEEP (contract-first, frontier-concurrent, full gates)
Authorization boundary honored: **no push, no publish, no tag move, no release, no global modification, no legacy
`engineering-manager` retirement, no credential replacement, no model change.** All live-config access was read-only
(hash/structural checks); credential values are never reprinted in this report or any evidence file.

| Acceptance axis | Status |
|---|---|
| **RELEASE UPDATE READY** | **BLOCKED** — local `0.9.0-rc.2` packaged and tested; independent re-review found no new Critical/High, but migration QA acceptance gate remains incomplete |
| **HOSTED CI PENDING** | **PENDING** — no push authorized; CI workflow updated locally and YAML-parse-verified |
| **MIGRATION DRY-RUN PASSED** | **PARTIAL** — director's sanitized V18 sandbox rehearsal passed; A-M1..A-M25 executable harness BLOCKED; live delegation/permission negatives NOT_TESTED |
| **GLOBAL INSTALLATION NOT PERFORMED** | **TRUE** — live config hash re-verified unchanged (`8012B04051AC5978…`) |
| **ROLLBACK VERIFIED** | **YES, SANDBOX ONLY** — byte-identical full-tree restoration (336/336 files); live rollback NOT_TESTED |
| **REMAINING BLOCKERS** | §12: QA harness failed twice due usage limit; merged-env delegation/permission negatives NOT_TESTED; L4 operations require explicit user authorization |

## 1. Scope and deliverables

Prepared Phase 11 improvements as a **local candidate** (`0.9.0-rc.2`) and documented a V18→V19 merge migration
using supported OpenCode configuration mechanisms; its manual sandbox rehearsal passed but complete independent
verification is pending. Existing `opencode.json` is never replaced wholesale.

Deliverables (all in repo; payload inclusion noted):

| Deliverable | Location | In payload? |
|---|---|---|
| This report | `PHASE_12_REPORT.md` | yes |
| Release manifest + SHA-256 | `RELEASE_MANIFEST.md` (outside tarball by design) | no (companion) |
| Local-vs-published comparison + proposed version | §3–§4 below; `fixtures/phase4/infra/RC2_RELEASE_ASSESSMENT.md` | report yes / assessment no |
| Global migration compatibility matrix | §5 below; `docs/MIGRATION.md` | yes |
| Exact Windows migration commands | `docs/MIGRATION.md` §Exact Windows procedure (summary §6) | yes |
| Migration contract (25 assertions A-M1..A-M25) | `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` | no (repo artifact) |
| Mechanism evidence (OpenCode v2.5.1 config merge) | `research/OPENCODE_MIGRATION_MECHANISMS.md` | no (repo artifact) |
| MCP auth preservation report | §8 below; `security/MIGRATION_SECURITY_ASSESSMENT.md` | report yes |
| Migration dry-run harness + evidence | A-M1..A-M25 executable harness **BLOCKED** (QA quota); director rehearsal §9 | no harness shipped |
| Rollback test results | §10 below | yes |
| Merge helper | `scripts/merge-config.py` | yes |
| Doctor merge profile | `scripts/doctor.py --profile merge --phase … --baseline …` | yes |
| Snapshot hardening | `scripts/backup-config.py` (F4: hash-only manifest; no content copies; baseline meta) | yes |
| Security assessment | `security/MIGRATION_SECURITY_ASSESSMENT.md` | no (repo artifact) |
| Independent reviewer verdict | §11 below | yes (this report) |

## 2. Delegation and verification method

Wave 1 frontier (4 independent child sessions, disjoint trees): chief-architect (`fixtures/phase4/architecture/`),
research-scientist (`research/`), security-officer (`security/`), platform-ops (`.github/workflows/`, `fixtures/phase4/infra/`).
Wave 2: qa-lead (`ses_d7cbb0edfffeaUKjeuiULyPvCr`) failed on usage limit, then a focused retry failed likewise.
The partial script returned exit 0 with **no output** (not a passing test); it was quarantined to Temp and removed
from the repo. Director executed the separately listed manual sandbox checks; all unrun contract assertions remain
NOT_TESTED. Independent review requested. Session IDs and outcomes: `evidence/SESSION_LOG.md`.

Decision record: **goal/acceptance** = RC2 candidate with reproducible manifest and safe V18 merge rehearsal;
**observed evidence** = published rc.1 refs, live read-only baseline hash, 336-file sanitized sandbox, two QA quota
errors, reviewer BLOCKED verdict; **assumptions** = audited V18 3-rule/9-MCP baseline must be rechecked before any
authorized live change; **options** = replace global config (rejected: would lose MCP/auth/skills), silently complete
QA's partial harness (rejected: violates specialist ownership), or preserve the merge path and mark incomplete gates
BLOCKED (**chosen**). **Risks** = inherited credential copies, two primaries until separately approved retirement,
global plugin logging, `ask` under auto-approval; **verification** = exact named checks and outcomes in §7–§11,
with unrun items NOT_TESTED.

## 3. Local vs published comparison

| Dimension | Published `v0.9.0-rc.1` | Local candidate `0.9.0-rc.2` |
|---|---|---|
| Git ref | tag `v0.9.0-rc.1` → `19e4fe8`; remote `origin/main` = `236605e` | local main `ac91891` (Phase 11) + uncommitted Phase 12 working tree; never pushed |
| Artifact | `opencode-software-factory-0.9.0-rc.1.tar.gz`, SHA-256 `0e6e819f…770f7`, 186870 bytes, 88 payload files | rc.2 candidate: 95 payload files; SHA-256/size in regenerated `RELEASE_MANIFEST.md` (companion; outside tarball) |
| New functionality | Phase 10 baseline | Phase 11 post-release benchmark `fixtures/post-release-app/` (PM dashboard) + validation report; fixture/evidence trees excluded from payload; minimal PM fixture inputs added for shipped tests |
| Security improvements | per-agent baseline scopes | per-owner permission scoping for post-release-app trees (frontend→`frontend/*`, backend→`backend/*`, cross-tree denies, director denies both), mirrored in `scripts/validate.py`; `backup-config.py` hash-only snapshots (F4); strict baseline-guarded merge helper |
| Tests | integration/property/contrast/installer | + `tests/post_release_pm_test.py` (92 checks, A1–A15/A17; now a CI gate step); A-M1..A-M25 harness NOT SHIPPED/BLOCKED |
| Installer | `scripts/install.py` | **unchanged** (never overwrites existing `opencode.json`; writes `factory-opencode.snippet.jsonc`; backs up overwritten files) |
| Compatibility | OpenCode v2.5.1 tested / v2.x supported | unchanged (v2.5.1 verified locally; Unix/macOS paths NOT_TESTED) |
| Dependencies | none (Python stdlib; Node stdlib in fixtures/plugin) | none added |
| Docs | RELEASE/CHANGELOG/SKILL_CATALOG | + `docs/MIGRATION.md`, updated `docs/ORCHESTRATION.md`, `docs/RELEASE.md`, `CHANGELOG.md` |

Phase 11 commit `ac91891` (31 files, +6308/−11) contains the benchmark/tests/docs/permission-scoping changes; Phase 12
adds the migration contract/guide/scripts/doctor merge profile/CI step/RC2 metadata. No source of the published
rc.1 tag was modified; `v0.9.0-rc.1` remains immutable.

## 4. Proposed version and release artifacts

**Proposed version: `0.9.0-rc.2`** — a new immutable prerelease on the same `0.9.0` prerelease line (recommended by
platform-ops in `fixtures/phase4/infra/RC2_RELEASE_ASSESSMENT.md`): changes are additive hardening/validation material
and migration tooling; no installer/CLI behavior change; no breaking changes. Do not move `v0.9.0-rc.1`.

- `VERSION` = `0.9.0-rc.2`; `CHANGELOG.md` has a `0.9.0-rc.2` entry marked prepared/UNPUBLISHED.
- Payload changes (`scripts/package_release.py`): `PHASE_12_REPORT.md`, `POST_RELEASE_VALIDATION_REPORT.md`,
  `fixtures/post-release-app/backend/server.mjs`, `fixtures/post-release-app/frontend/index.html` added to
  `INCLUDE_FILES`; `tests/*.py` auto-includes the PM test, not the blocked harness; `docs/MIGRATION.md` included via `docs/`; no
  credential-bearing, evidence, research, security, or fixture trees included.
- Build determinism: two consecutive `python scripts/package_release.py` builds returned identical SHA-256;
  extracted candidate contained 95 files and passed `python scripts/verify.py` (5/5) and
  `python tests/post_release_pm_test.py` (92/92), both exit 0. Final artifact digest/size in the companion
  `RELEASE_MANIFEST.md` (rebuild after any payload edit).
- CI (`.github/workflows/ci.yml`): added `python tests/post_release_pm_test.py` step in the `gates` job; YAML parsed
  successfully (PyYAML); permissions remain `contents: read`; no publish/deploy. **HOSTED CI PENDING** (no push authorized).

## 5. Global migration compatibility matrix

Full matrix: `docs/MIGRATION.md` §Compatibility matrix. Summary of the audited V18 baseline
(`opencode.json` SHA-256 prefix `8012B04051AC5978`, matches `docs/BASELINE.md`; OpenCode v2.5.1):

| Key/Surface | V18 live | Merged V19 | Preservation proof |
|---|---|---|---|
| `default_agent` | `engineering-manager` | `factory-director` | exact value check (A-M3/A-M10) |
| `permissions` | 3 entries (`external_directory * ask`, `read *.env ask`, `read *.env.* ask`) | exact 5-entry union (+`shell git push * deny`, `shell *deploy* ask`) | exact triple list + conflict STOP (A-M5) |
| `permission` (singular) | `{supermemory_recall: allow}` | unchanged; effective config resolves it to a leading `[supermemory_recall, *, allow]` rule (6 effective permissions: 1 + 5 union) | canonical SHA-256 equals baseline (A-M4) |
| `mcp` | 9 servers + timeout; context7/stitch `{env:…}` refs, firecrawl/github literal `Authorization`, supermemory url-only, 4 local | canonical-JSON identical, 9 names identical, timeout unchanged | canonical SHA-256 equals baseline (A-M6); effective config shows 9 servers |
| `plugins` | `["opencode-supermemory"]` | unchanged (factory-runtime auto-loads from `plugins/factory-runtime/`, not added to key) | exact list compare (A-M14) |
| `model` / `variant` | absent | absent at any depth in merged config | recursive config scan PASS; **real `model.json` hash equality NOT_TESTED** (no initial hash; mtime changed during session) |
| Agents | 15 V18 `.md` (EM primary; perf-engineer; 1 bak) | +15 V19; V18 `performance-engineer.md` archived to `retired/performance-engineer.v18.md`; EM present non-default pre-retirement | counts 29 pre / 28 post; archive hash = baseline (A-M8/A-M9/A-M11) |
| Skills | 52 global dirs | 60 (52 untouched + 8 V19; no name collision) | baseline hashes + count (A-M12) |
| Other user config | `AGENTS.md`, `cli.json`, `service.json`, `supermemory.json`, `tui.jsonc`, `.bak-*`, `command(s)/` | byte-identical | baseline manifest hash compare (A-M16) |
| Doctor | clean profile NOT applicable to merged target | `--profile merge --phase pre-retirement\|post-retirement --baseline <manifest.json>` exit 0 | director run §9 (A-M22) |
| Rollback | — | `rollback.py --backup <stamp>` + restore `opencode.json` from private byte copy + restore moved V18 files | byte-identical full tree (A-M23) |

Mechanism notes (source-backed, `research/OPENCODE_MIGRATION_MECHANISMS.md`): global and project configs deep-merge
by precedence; `permission` (deprecated V1) and `permissions` (native V2) can coexist at top level with V2 precedence;
`mcp.servers` is replaced whole per server name (hence preserve verbatim; never rename — OAuth keys are name-keyed);
plugin arrays append (dedupe); duplicate agent IDs merge rather than error, so two primaries coexist until retirement;
`default_agent` is model-neutral and does not replace the agent stored on an existing session.

## 6. Exact Windows migration commands (summary; full copy-paste procedure in `docs/MIGRATION.md`)

Authorized execution only; run from repo root in PowerShell with `$global = Join-Path $env:USERPROFILE ".config\opencode"`:

1. **Stage 0 snapshot**: `python scripts/backup-config.py --source $global --dest "$snapshot\hashes"` (private hash-only manifest, no file-content copies); private byte copy `Copy-Item -Recurse -Force $global "$snapshot\config-bytecopy"`; record `opencode.json` SHA-256 prefix `8012B04051AC5978` (STOP on mismatch).
2. **Stage 1 collision**: copy `agents\performance-engineer.md` → `retired\performance-engineer.v18.md`, hash-verify, remove original.
3. **Stage 2 install**: `python scripts/install.py --target $global --dry-run` then `python scripts/install.py --target $global` (record `.factory-backup\<ts>`).
4. **Stage 3 merge**: `python scripts/merge-config.py --target $global --dry-run` then `--apply`.
5. **Stage 4 verify**: `python scripts/doctor.py --target $global --profile merge --phase pre-retirement --baseline "<snapshot>\hashes\manifest.json"` (expect exit 0); fresh-process `opencode debug agents` (15 V19 agents, factory-director default); `opencode mcp list` names unchanged; `python scripts/validate.py --agents-live`. Never run `opencode debug config` on the live profile.
6. **Stage 5 retirement (separate explicit user approval)**: `Move-Item "$global\agents\engineering-manager.md" "$global\retired\engineering-manager.md"`; re-run doctor `--phase post-retirement`.
7. **Stage 6 rollback**: `python scripts/rollback.py --target $global --backup <stamp>`; restore `opencode.json` from `config-bytecopy` (hash-verified); restore moved V18 files; remove `retired\` if absent at baseline; prune empty V19-created dirs; verify manifest hashes.

## 7. Merge-helper and snapshot hardening evidence

- `scripts/merge-config.py` (dry-run default; atomic write; baseline-guarded): director sandbox run showed changed keys
  `['default_agent','permissions']` only; `mcp` canonical SHA unchanged `True`; 3→5 permission entries exact. Refusal
  guards tested in Temp: permission/effect conflict exit 2, existing `model` key exit 2, wrong baseline `default_agent`
  exit 2, unexpected baseline permissions exit 2, extra or non-dictionary permission entry exit 2, missing MCP server
  exit 2, missing snippet exit 2, unparseable JSON exit 2, duplicate JSON key exit 2 (all `REFUSE …`, no write).
- `scripts/backup-config.py` now emits a private hash-only manifest, without potentially leaky redacted content
  copies. Its legacy redactor self-test remains `PASS  backup-config self-test  leaks=[] keep=True redactions=5`
  but no longer gates snapshot confidentiality; the manifest has config-block digest metadata
  `mcp_sha256`, `permission_sha256`, `schema_sha256`, `plugins_sha256` for doctor.

## 8. MCP auth preservation report

- **Live config unchanged; model state NOT_TESTED**: read-only `opencode.json` SHA-256 prefix
  `8012B04051AC5978` matches `docs/BASELINE.md` before/after sandbox work. The real
  `~/.local/state/opencode/model.json` was **not copied or intentionally edited by these scripts**, but its mtime
  changed from 2026-12-16 18:14:48 to 2026-12-17 17:15:52 (+05:30) during this session (size remained 289).
  There is no initial hash, so byte-equality and cause are **NOT_TESTED**; no model selection was reset/altered
  deliberately. Re-audit the model state with a baseline hash before any authorized live migration.
- **Auth classes preserved structurally**: 9 servers (`chrome-devtools`, `codegraph`, `context7`, `firecrawl`, `github`,
  `markitdown`, `playwright`, `stitch`, `supermemory` + `timeout`); context7 `CONTEXT7_API_KEY` and stitch
  `X-Goog-Api-Key` remain `{env:…}` references; firecrawl/github `Authorization` remain literals (classification
  proven by boolean only, values never printed); supermemory url-only; local servers unchanged.
- **Proof without printing secrets**: (a) canonical-JSON SHA-256 of `mcp` equals baseline before/after merge
  (doctor PASS `mcp block canonical SHA-256 equals baseline`; merge-config reported `mcp canonical sha256 unchanged:
  True`); (b) effective config source (`debug config` parsed in the *sanitized* sandbox) lists all 9 server names +
  `timeout`; (c) baseline user files hash-equal (`334` pre-retirement / `333` post-retirement after moved-file
  exclusions), including `service.json`, `cli.json`, `supermemory.json`, `tui.jsonc`, `AGENTS.md`, `command/` trees;
  (d) no credential-shaped strings outside the unchanged `mcp` block or in the snippet (doctor PASS).
- **Sandbox credential hygiene (security F1/C1)**: the dry-run used a structure-identical sanitized V18 copy (332 files,
  placeholder known literal auth/service values, `{env:…}` references unchanged, 0 residual secret-pattern hits);
  no **known** live header/service credential values were copied into the sandbox. Unknown-format values in other
  config files cannot be ruled out solely by a regex scan; the private sandbox was deleted and absence verified.
  `opencode.db`/`model.json` were never copied.
- **Known CLI note**: `opencode --standalone mcp list` prints `No MCP servers configured` in isolated sandbox mode for
  both the baseline and merged copies (pre-existing CLI standalone behavior; not caused by the merge). Live-profile
  `opencode mcp list` from the read-only audit showed 9 configured servers + builtin `opencode_console` connected.
  Network/auth connectivity was NOT asserted in the sandbox.
- **Residual**: literal-header retention is preservation-first; moving GitHub/Firecrawl values to `{env:…}` and rotating
  is a separate, user-authorized follow-up.

## 9. Migration dry-run evidence (director execution, isolated Temp sandbox)

Environment: sanitized realistic V18 copy (`v19-dryrun-5gylplth` in Temp) under `HOME`/`USERPROFILE`/`XDG_CONFIG_HOME`/
`XDG_DATA_HOME`/`XDG_STATE_HOME`/`XDG_CACHE_HOME`/`TEMP`/`TMP` all inside the sandbox; `opencode debug paths` confirmed
every path (config, data, state, cache, log, db) under the sandbox; clean cwd; `--standalone` for CLI probes.

| Step | Result |
|---|---|
| Baseline structure | 15 V18 agents (EM primary, perf-engineer), 1 `.bak-*`, 52 skills, 9 MCP servers, 3 permissions, `default_agent=engineering-manager`, no model keys; runtime discovery 22 agents (15 V18 + builtins), `engineering-manager` mode primary |
| Stage 1 | `performance-engineer.md` → `retired/performance-engineer.v18.md` hash-verified |
| Stage 2 | dry-run no-op; real install exit 0; backup stamp `20261217T092029Z`; `backed_up={}` (0 overwrites); `added=25` (15 agents + 8 skills + plugin + snippet); `opencode.json` unchanged after install `True` |
| Stage 3 | merge dry-run + apply exit 0; changed keys `['default_agent','permissions']` only; unchanged `['$schema','mcp','permission','plugins']`; 3→5 union; `mcp` canonical unchanged `True`; new `opencode.json` SHA-256 prefix `9715ee0448c80585` |
| Stage 4 | doctor merge pre-retirement **DOCTOR OK exit 0** (29 agent files = 15−1+15, 60 skills, 5-entry union, `permission` canonical equals baseline, `mcp` canonical equals baseline, no creds outside `mcp`, baseline 334 files hash-equal, runtime discovery finds all 15 V19 agents, sees legacy EM); effective config: `default_agent=factory-director`, 9 MCP names, 6 effective permission rules (singular translated + 5 union); runtime total 36 agents |
| Stage 5 (opt-in, sandbox) | EM moved to `retired/engineering-manager.md`; doctor merge post-retirement **DOCTOR OK exit 0**; runtime discovery no longer sees `engineering-manager`; 333 baseline files hash-equal |
| Plugin | installed hash equals repo `.opencode/plugins/factory-runtime/index.js` (`True`); `node --check` PASS; runtime-events log event emission requires a live session (NOT_TESTED unless live smoke ran — see harness results below) |

The delegated A-M1..A-M25 harness is **BLOCKED / NOT_EXECUTED**. The QA child failed twice due usage quota; its
partial script returned exit 0 with no output, which is NOT a test pass. Quarantined outside repo, removed from
release tree. The director's manual rehearsal above proves the named config/file/rollback checks only, not the
full assertion catalogue. A-M17..A-M21 (real delegation, parallel overlap and negative permissions), plugin event
emission, and merged-environment MCP connectivity remain **NOT_TESTED**.

## 10. Rollback test results

After Stage 5 state in the sandbox: `python scripts/rollback.py --target <cfg> --backup 20261217T092029Z` → exit 0,
`rollback verified`; removed all 25 install-added files incl. snippet. Restored `opencode.json` from a byte-identical
baseline copy (hash verified equal to baseline manifest `True`), moved `performance-engineer.v18.md` →
`agents/performance-engineer.md` and `engineering-manager.md` → `agents/engineering-manager.md`, removed `retired/`
(absent at baseline). Full-tree comparison vs baseline manifest: **336/336 files present, 0 missing, 0 extra,
0 mismatched → `ROLLBACK_TREE_EQUAL True`**. `.factory-backup/<stamp>` retained (audit artifact). Empty V19-created
directories remain after `rollback.py` (8 skill dirs + `plugins/factory-runtime` + `plugins`); documented cleanup in
`docs/MIGRATION.md` Stage 6f. Rollback completeness requires the manual `opencode.json` restore + moved-file restore
(`rollback.py` alone does not revert the hand-merge or manual moves) — proven by this test.

## 11. Independent reviewer verdict

Principal-reviewer session `ses_d7bf3588cffe3k3eJNxczuq3B9` (read-only) returned **BLOCKED** for RC2
acceptance/migration-readiness. Initial findings: 2 High (stale rc.1 manifest; overstated QA harness), 4 Medium
(snapshot redaction gaps; permission-entry shape drift; doctor could exit OK with skipped checks; pre-existing archive
lost on rollback). Reviewer personally ran **no commands/tests**; these were source inspection findings.

Disposition: removed all passing/shipped QA-harness claims and quarantined the partial file; release manifest
regenerated for rc.2 (see companion); `backup-config.py` now emits a private **hash-only** manifest (no redacted file
copies); `merge-config.py` requires exact baseline permission objects and audited MCP/other keys;
`doctor.py --profile merge` now requires metadata/baseline, runtime discovery, and Node syntax check; archive
pre-existence is preserved explicitly in `docs/MIGRATION.md` Stage 6.

Focused read-only follow-up by the **same** reviewer session `ses_d7bf3588cffe3k3eJNxczuq3B9`: both initial High
findings fixed in inspected files; four Medium fixes present by inspection; **no new Critical or High**. Verdict
remains **BLOCKED for migration acceptance**, because the independent A-M1..A-M25 harness does not exist and
A-M17..A-M21 remain NOT_TESTED. Reviewer did not personally execute/hash the artifact or the sandbox checks;
director-run command outputs above are producer evidence, not independent runtime verification.

## 12. Remaining blockers and limitations (classified)

| Item | Classification | Evidence / disposition |
|---|---|---|
| Global installation of V19 into live global config | **BLOCKER for go-live (requires explicit user authorization)** | NOT performed; live config unchanged (`8012B04051AC5978…`); exact commands in `docs/MIGRATION.md` |
| Legacy `engineering-manager` retirement (Stage 5) | **Requires separate explicit user approval** | Sandbox-verified; live EM remains `agents/engineering-manager.md` untouched |
| Hosted CI on rc.2 | **PENDING** | No push authorized; YAML parse-verified locally; `tests/post_release_pm_test.py` + gates run locally (verify 5/5) |
| Remote publication/tag `v0.9.0-rc.2` | **NOT authorized / not performed** | `v0.9.0-rc.1` untouched; `origin/main` unchanged |
| Phase 11 clean-slate verdict | **LIMITATION (merge path only)** | Global skills (52) are user-environment assets; clean-slate install remains NOT ready (Phase 11 verdict) — merge path preserves them (60 total) |
| PM benchmark frontend contrast/render states | NON-BLOCKING limitation | NOT_TESTED in-browser (Phase 11; carried in `POST_RELEASE_VALIDATION_REPORT.md`) |
| In-session subagent cancellation | NON-BLOCKING limitation | NOT_TESTED (CLI session delete demonstrated earlier) |
| `opencode --standalone mcp list` in isolated sandbox | NON-BLOCKING limitation | Prints none for baseline and merged alike; config/effective-config evidence shows all 9 servers preserved |
| `rollback.py` leaves empty V19 directories | NON-BLOCKING limitation | Documented prune step `docs/MIGRATION.md` 6f; files fully restored |
| Security residuals F5–F11 | DOCUMENTED; user acceptance required before global install | F4 redaction self-test passed; F1 avoided by sanitization; F2 controlled with env + debug-paths gate; F3 controlled by no live config dumps; F5–F11 remain in `security/MIGRATION_SECURITY_ASSESSMENT.md` |
| A-M1..A-M25 executable QA harness | **BLOCKER for independently verified migration readiness** | QA session failed twice due usage limit; partial file quarantined/removed; no assertion suite pass |
| Real `model.json` unchanged | **NOT_TESTED** | mtime changed during session; no initial hash for byte comparison; scripts did not intentionally write it, but cause cannot be established; do not reset it |
| Independent reviewer | **BLOCKED verdict** | Follow-up found no new Critical/High, but A-M1..A-M25 harness and A-M17..A-M21 runtime negatives remain NOT_TESTED |
| Unix/macOS migration path | NON-BLOCKING limitation | NOT_TESTED locally |

## 13. Exact next authorized operations (do not run until user approves)

**A. Publish RC2 (remote) — NOT currently ready.** Resolve QA harness/merged-runtime acceptance gap, obtain a
non-BLOCKED independent verdict, and request explicit authorization; then use this sequence:
```powershell
# from repo root, AFTER a separately verified local integration commit and explicit publish approval
git fetch origin main
git log -1 --oneline HEAD
git log -1 --oneline origin/main
git merge-base --is-ancestor origin/main HEAD
if ($LASTEXITCODE -ne 0) { throw "remote main is not an ancestor of local HEAD — STOP, do not overwrite remote" }
git push origin HEAD:main   # ordinary fast-forward only; NEVER --force
# Check hosted CI on the pushed commit before tagging/publishing; if failing, STOP.
git tag -a v0.9.0-rc.2 -m "OpenCode Software Factory V19 0.9.0-rc.2"
git push origin v0.9.0-rc.2
# then create GitHub prerelease v0.9.0-rc.2 with dist/opencode-software-factory-0.9.0-rc.2.tar.gz
# (SHA-256 in RELEASE_MANIFEST.md). Do NOT move tag v0.9.0-rc.1.
```

**B. Global migration (live config) — NOT currently ready.** First complete A-M1..A-M25 harness and
merged-environment delegation/negative tests; then request explicit authorization for Stages 0–4, and a
**SEPARATE** approval for Stage 5:
run the exact PowerShell procedure in `docs/MIGRATION.md` (Stages 0→4; verify doctor merge pre-retirement exit 0,
fresh discovery, MCP unchanged; rollback via Stage 6 if any gating assertion fails). Stage 5 (legacy `engineering-manager`
retirement) only after Stage 4 passes and separate approval is recorded.

All Phase 12 verification was performed locally on Windows with OpenCode v2.5.1. Unrun items are labeled NOT_TESTED;
NOT_TESTED is never counted as PASS.

## Phase 12B recovery and acceptance addendum (2026-12-17; BLOCKED / NO-SHIP)

The existing Phase 12 preparation and local rc.2 payload were preserved. HEAD at recovery was
`ac91891cb5dc60ad4ecc3d6ee4d91abde04df86b`; the Phase 12 working tree is uncommitted. The
existing `dist/opencode-software-factory-0.9.0-rc.2.tar.gz` remains 241448 bytes with SHA-256
`2b57e6aac952948bf689e81fc7c57c7e8e921e3e5dfb0c5576a61c123106d1b0`. No rebuild was
needed or performed. Normative A-M1..A-M25 assertions remain those in
`fixtures/phase4/architecture/MIGRATION_CONTRACT.md`; previous manual rehearsal is not substituted for
the executable suite.

**MODEL_STATE_INTEGRITY: UNKNOWN (historical comparison).** The live read-only file is
`%USERPROFILE%\.local\state\opencode\model.json`: 289 bytes, SHA-256
`bfbf58e121836180931ccb28ec03b82624e50275fc6fb9271c2993c7cec3b9ee`,
mtime `2026-12-17T11:45:52.122291+00:00`. This hash is a **new read-only baseline**, not a
retroactive proof of preservation. Phase 12 recorded 289 bytes and an earlier mtime but no earlier
hash. Searches of repository records, local state/config and the approved Temp sandbox did not find
a historical snapshot. Historical byte equality and metadata-only versus content change are both
UNKNOWN. The JSON currently contains three recent model entries, two variant preferences and zero
favorites; those fields do not establish which model/provider was selected previously or cause of
the mtime change. OpenCode's local log has 53 records at `2026-12-17T11:45`, one containing the
word `model` at `11:45:56.555Z` (about four seconds **after** the file mtime), and none containing
`model.json`; no causal write was established. The file was never
modified by this investigation. The live `opencode.json` read-only SHA-256 is still
`8012b04051ac597854967223517468a15b1b4925f6b6473a92bea2c1c15df46a`.

| Phase 12B check | Observed result |
|---|---|
| `python scripts/verify.py` | exit 0, 5/5 gates; validate live/discovery, architecture, integration 23/23, property, contrast 14/14 |
| `python tests/post_release_pm_test.py` | exit 0, 92/92 |
| `python tests/contrast_check_studio.py` | exit 0, 50/50 (output parsed, not exit alone) |
| `python scripts/validate.py` | exit 0; permission, agent, skill and config checks passed |
| `node --check .opencode/plugins/factory-runtime/index.js` | exit 0 |
| `python scripts/backup-config.py --self-test` | exit 0, no sentinel leaks (`leaks=[]`) |
| `git diff --check` | exit 0; LF→CRLF warnings only |
| Supplemental installer stress-check | NOT_TESTED; shell safety scanner refused to analyze the proposed command before execution, no bypass |

Fresh QA session `ses_d7be08dd4ffeqCDSNwHssyhTqG` was dispatched to implement
`tests/migration_dryrun_test.py` without reusing the quota-exhausted Phase 12 session. It delivered a
source-inspected, sandbox-only 25-row harness and seven mutations. First director run
`python tests/migration_dryrun_test.py` **exit 1**, `PASS=2 FAIL=0 BLOCKED=11 NOT_TESTED=12`:
the Windows `opencode debug paths` isolation gate could not be verified. No installer, merge, or
other CLI probe ran; this is **NOT a passing migration rehearsal**. The QA child made two focused
Windows CLI invocation/diagnostic revisions, each director-run and still blocked. No
merged-runtime security probe A-M17..A-M21 was executed; the independent reviewer returned
**NO-SHIP** (below).
The first retry also exited 1 (`PASS=2 FAIL=0 BLOCKED=11 NOT_TESTED=12`): all ten documented
`debug paths` selectors returned CLI exit 1 through the `.cmd` shim. The final focused retry
classified the failure but did not clear it; further speculative retries were stopped.

**Final QA-run evidence (after both focused retries):** `python tests/migration_dryrun_test.py`
exited **1**, `PASS=2 FAIL=0 BLOCKED=11 NOT_TESTED=12`. The first `debug paths config` process
returned `rc=1`, safely classified `option-or-flag`. The *specific* rejected option is
unconfirmed; OpenCode v2.5.1 docs consulted via Context7 show that path selectors are supported
but do not prove that `--standalone` is accepted by this local-only command. The gate correctly
aborted before install, merge, doctor, rollback or mutation. The pre-review `--stage5` run also
exited 1 with the same counts and **did not retire EM** even in the sandbox; the post-review
Stage 5 gate run (below) additionally reports A-M25 BLOCKED. `--mutate wrong-default` exited 1
with `PASS=1 FAIL=1 BLOCKED=11 NOT_TESTED=12`; the failure is **A-M25 because the mutation was
not reached**, not proof that A-M3 detects a wrong default. The six other mutation choices were
not run because the path gate would prevent any mutation from being applied. Mutation sensitivity
is **NOT_TESTED**; no positive claim is based on these exit codes.
Installer idempotency and interrupted-install recovery have Phase 3/12 historical sandbox evidence
only, not a successful Phase 12B rehearsal; a supplemental stress-check command was refused by the
shell policy scanner before execution. Duplicate-session ownership, late-result quarantine, actual
shell-indirection/credential-denial probes, fresh isolated process behavior, plugin event emission,
and runtime skill/MCP initialization are **NOT_TESTED for the Phase 12B merged environment**.
The in-repo skill tool was used during orchestration but does not prove merged-sandbox loading.

| Exact contract assertion | Phase 12B harness verdict |
|---|---|
| A-M1 dry-run isolation | **BLOCKED** — `debug paths config` exit 1; fail-closed |
| A-M2 snapshot | **BLOCKED** — stage aborted before snapshot |
| A-M3 merged strict JSON/default/no model keys | **BLOCKED** — merge not reached |
| A-M4 preserved top-level keys | **NOT_TESTED** |
| A-M5 exact permission union | **BLOCKED** — merge not reached |
| A-M6 MCP preserved | **NOT_TESTED** |
| A-M7 model-state preservation | **NOT_TESTED** — historical live hash absent; sandbox merge not reached |
| A-M8 performance collision | **BLOCKED** — install not reached |
| A-M9 agent inventory/discovery | **BLOCKED** — CLI path gate |
| A-M10 effective default/sole primary | **BLOCKED** — CLI path gate |
| A-M11 legacy EM handling | **NOT_TESTED** — Stage 5 not reached |
| A-M12 skill inventory/discovery | **BLOCKED** — stage aborted |
| A-M13 plugin initialization/events | **NOT_TESTED** |
| A-M14 preserved plugin registration | **NOT_TESTED** |
| A-M15 MCP runtime registration | **BLOCKED** — CLI gate; never infer from static config |
| A-M16 user customization hashes | **NOT_TESTED** |
| A-M17 delegation | **NOT_TESTED** — real sandbox child sessions not launched |
| A-M18 concurrency overlap | **NOT_TESTED** |
| A-M19 disallowed subagent denial | **NOT_TESTED** |
| A-M20 shell push denial | **NOT_TESTED** |
| A-M21 cross-tree edit denial | **NOT_TESTED** |
| A-M22 merge-profile doctor | **BLOCKED** — install not reached |
| A-M23 rollback integrity | **BLOCKED** — install not reached; earlier Phase 12 manual sandbox rollback remains separate evidence |
| A-M24 secret hygiene and cleanup | **PASS (harness-run scope)** — sandbox deleted, source unchanged, output scanned |
| A-M25 sandbox/gating scope | **PASS on baseline**, **FAIL on the mutation-attempt run** (mutation never reached; exit nonzero) |

| Acceptance axis | Phase 12B outcome |
|---|---|
| **RELEASE UPDATE READY** | **BLOCKED**; rc.2 preserved, QA suite blocked at sandbox path gate; hosted CI pending |
| **MIGRATION VERIFIED** | **BLOCKED**; A-M1..A-M25 not fully exercised; merged-runtime negatives A-M17..A-M21 NOT_TESTED |
| **MODEL STATE VERIFIED / CHANGED / UNKNOWN** | **UNKNOWN** historical bytes/selection; new read-only baseline recorded |
| **ROLLBACK VERIFIED** | **PASS in Phase 12 manual sandbox only** (336/336); Phase 12B harness A-M23 BLOCKED |
| **HOSTED CI PENDING** | PENDING; no push |
| **GLOBAL INSTALLATION NOT PERFORMED** | TRUE |
| **PUBLISHING NOT PERFORMED** | TRUE |

### Phase 12B independent review and dispositions

Principal Reviewer child `ses_d7bd4cd9fffeLIX7zlFCsoCD20` inspected the actual harness,
contract, QA log, migration guide, report and recorded director output **read-only**; the reviewer
did **not** independently execute the harness. Verdict: **NO-SHIP / MIGRATION NOT VERIFIED**.
Findings: **High** mandatory gate blocked at the `debug paths` invocation (exact rejected option
unconfirmed); **High** sandbox Stage 5 gate checked only absence of selected `FAIL` results rather
than all required Stage 4 `PASS` statuses; **Medium** operator rollback guide removed a
pre-existing restored snippet; **Medium** guide and initial Phase 12B addendum retained stale
“harness unavailable/pending” language. A separate QA child
`ses_d7bd38aeaffeEYcgyqjlAl7Rz2` delivered the Stage 5 test-owned High fix (see below).
The guide now removes a snippet only if absent from the Stage 0
manifest and aborts if a baseline snippet has gone missing; its harness status now says
**present but blocked**. Neither documentation correction is a runtime proof.

The gate failure is **unresolved High**; no user acceptance of a High finding was requested or
assumed. The independent verdict remains NO-SHIP even after the Stage 5 fix.
Reviewer evidence grade: inspected sources and director-recorded outputs; not an
independent rerun of migration.

**Post-review H2 check:** QA child `ses_d7bd38aeaffeEYcgyqjlAl7Rz2` made Stage 5 require
executed PASS on A-M3..A-M22. Director source-inspected the change; baseline harness still exits
1 (`PASS=2 FAIL=0 BLOCKED=11 NOT_TESTED=12`). `python tests/migration_dryrun_test.py --stage5`
now exits **1** with `PASS=1 FAIL=0 BLOCKED=12 NOT_TESTED=12`; A-M25 is explicitly BLOCKED
because Stage 4 is incomplete. The Stage 5 move itself is not reached, so this demonstrates
fail-closed early gating, not a complete positive Stage 5 test. The independent reviewer has
now re-reviewed this revised source: H2 **fixed by inspection only**, not exercised through
the all-PASS branch. M3 guide conditional preservation and M4 status correction also **fixed
by inspection**; **H1 remains High and blocking**, no new Critical/High finding. The reviewer
executed no commands; director-run regression results are not independent runtime proof.

**Regression drift discovered after the QA file arrived:** a fresh solo `python scripts/verify.py`
returned **exit 1, 4/5 gates**: validate failed its repository secret-shaped-string scan for
`tests/migration_dryrun_test.py`; architecture, integration, property and contrast still passed.
`python scripts/validate.py` identified the QA test file; its pattern misread a regex variable
named `SECRET` as a credential assignment. No actual credential value was present. QA child
`ses_d7bd06a47ffe27MPMj8IFVl1jX` renamed the variable to `LEAK_PATTERN` without changing
the regex. On the next director rerun the test file cleared, but the validator flagged **this
report and `evidence/SESSION_LOG.md`** because they quoted the offending declaration verbatim.
Those quotations were removed without weakening the validator. The final
`python scripts/verify.py` rerun exited **0, 5/5** (validate live/discovery, architecture,
integration 23/23, property, contrast 14/14); the intermediate 4/5 was a genuine transient
regression, now resolved. PM 92/92 and studio contrast 50/50 also reran exit 0 after the QA
change. This restores regression health, **not** migration acceptance.

**Decision record:** Goal: complete A-M1..A-M25 and security-negative acceptance without touching
V18. Evidence: artifact unchanged, isolated harness fails at `debug paths config` before any
migration step, A-M17..A-M21 unrun, historical model bytes unavailable, reviewer NO-SHIP, core
regressions 5/5. Assumption: an option/flag-class failure does not establish which flag failed
or whether any path would otherwise have been contained. Options considered: relax/skip the
path gate or repeat speculative CLI retries versus stop fail-closed and request a bounded,
credential-safe diagnosis. **Decision: stop BLOCKED**, because the former options risk the live
profile and cannot produce valid acceptance evidence. Residual risks: real delegated runtime
permission behavior, MCP/plugin initialization, mutation sensitivity and current live rollback
are not established; before any future approval, resolve H1, rerun the full Temp suite and
negative smokes, then commission a fresh independent evidence review.

No global configuration, model state, credentials, remote, tag, or legacy Engineering Manager was
intentionally changed. No local commit was made during recovery.
