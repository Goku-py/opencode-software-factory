# RC2 Release Assessment — OpenCode Software Factory V19 (candidate `0.9.0-rc.2`)

Date: 2026-12-17 · Author: platform-ops (subagent, release engineering support) · Skill applied: **release-checklist** (loaded via skill tool this task; workflow: build/migrations/rollback/regression/reporting with cited evidence, unknowns marked explicitly).

Scope of this artifact: release assessment against local HEAD `ac91891` (Phase 11), color: published prerelease `v0.9.0-rc.1` tag → `19e4fe8`, `origin/main` `236605e`. No build, tag, push, publish, or global install was executed by platform-ops (shell restricted to `python scripts/validate.py *`). All unexecuted commands are labeled **NOT_EXECUTED**; hosted statuses are **HOSTED CI PENDING / PUBLISH NOT AUTHORIZED**.

---

## 1. Version recommendation

**Recommendation: `0.9.0-rc.2`** — a new prerelease on the **same `0.9.0` prerelease line**, as an immutable new tag.

Rationale (evidence-based):
- Changes since rc.1 are additive hardening and validation material (Phase 11): reproducible API acceptance test, post-release fixture, per-owner permission scoping edits, docs updates, CI gate addition. No breaking contract/agent/CLI/installer changes were identified in the dispatch scope, so the `0.9.0-rc.N` prerelease series remains correct; promoting to `0.9.0` stable or `0.9.1` is not justified by additive RC hardening alone (stable promotion requires separate explicit user approval per `GITHUB_PUBLICATION_REPORT.md` line 49).
- **Do not move `v0.9.0-rc.1`** (tag `19e4fe8` is published and immutable). rc.2 is cut as a new tag from the rc.2 release commit.
- `VERSION` currently reads `0.9.0-rc.1` (observed). **Director action (root file, outside platform-ops write scope): bump `VERSION` to `0.9.0-rc.2`, add `CHANGELOG.md` `0.9.0-rc.2` section, update `docs/RELEASE.md` status line, then rebuild manifest.** Only after that bump does `scripts/package_release.py` produce `dist/opencode-software-factory-0.9.0-rc.2.tar.gz`.

## 2. Status summary (differentiated — not one generic PASS)

| Axis | Status |
|---|---|
| RC2 ASSESSMENT | **COMPLETE (this document)** |
| LOCAL VALIDATOR (platform-ops run) | **PASS** — `python scripts/validate.py` → `ALL CHECKS PASSED`, exit 0 on 2026-12-17 (see §7) |
| LOCAL RC2 GATES ON FINAL TREE | **PENDING (director)** — prior Phase 11 tree: `validate --agents-live` 135/0, `verify.py` 5/5, `post_release_pm_test.py` 92/92 (recorded in `POST_RELEASE_VALIDATION_REPORT.md` §8); must be re-run on the rc.2 commit |
| SANDBOX INSTALL + ROLLBACK ON RC2 | **NOT_EXECUTED / PENDING (director)** — installer unchanged since rc.1; re-run required by release checklist |
| ARTIFACT DETERMINISM (rc.2) | **NOT_EXECUTED / PENDING (director)** — commands in §6; prior rc.1 build verified deterministic |
| HOSTED CI (rc.2) | **HOSTED CI PENDING** — workflow updated locally; no push authorized, so no hosted run exists for rc.2 |
| TAG `v0.9.0-rc.2` | **NOT CREATED — PUBLISH NOT AUTHORIZED** |
| PUBLISH / RELEASE | **PUBLISH NOT AUTHORIZED** |
| GLOBAL INSTALL | **NOT PERFORMED / NOT AUTHORIZED** (unchanged from rc.1) |
| INDEPENDENT REVIEWER VERDICT ON RC2 TREE | **PENDING (director)** — rc.1-tree confirmation review recorded READY FOR CONTROLLED GLOBAL INSTALLATION (merge path); new tree needs reviewer check |

## 3. Change inventory since `v0.9.0-rc.1` and payload effect

Facts from dispatch + observed files:
- `fixtures/post-release-app/` — post-release assignment benchmark fixture (backend `server.mjs`, frontend `index.html` + mirror `styles.css`/`app.js`, per-owner `DELEGATION_LOG.md`). **Excluded from release payload by construction** (`scripts/package_release.py` INCLUDE_DIRS lines 17, 37-40: `fixtures/` not an include directory; only explicit INCLUDE_FILES lines 24-27 are packaged).
- `tests/post_release_pm_test.py` — stdlib-only acceptance test asserting A1–A15, A17 (A16 browser states deferred to `fixtures/phase4/qa/PM_QA_REPORT.md`; printed NOTE, not counted). Boots `fixtures/post-release-app/backend/server.mjs` via `node` on a free loopback port with `PM_STORE_PATH` in a `TemporaryDirectory`, terminates/kills server in `finally`, exits 1 on any failed check (observed lines 35-38, 105-135, 453-537). **Payload effect: AUTOMATICALLY INCLUDED** via `tests/*.py` (lines 42-44) — no `package_release.py` change needed for the test itself.
- Per-owner permission scoping edits in `.opencode/agents/` (frontend/backend/director) + matching exact sets in `scripts/validate.py`. `validate.py` run in this task confirms canonical format and exact permission sets for all 15 agents, including factory-director (72 rules), frontend-specialist (36 rules), backend-specialist (32 rules). Described in dispatch as additive denies scoped to `post-release-app` fixture trees + specialist prose; **does not alter global/outside-tree behavior**.
- Docs updates: `docs/RELEASE.md`, `docs/SKILL_CATALOG.md`, `CHANGELOG.md` (existing payload files; modified in place, no count change).
- Evidence PNGs under `evidence/post-release/` — **excluded from payload** (extension allowlist `ALLOWED_SUFFIXES` line 30 has no `.png`; and only two explicit `evidence/*.md` files are included, line 28).
- `POST_RELEASE_VALIDATION_REPORT.md` (root) — **currently NOT in payload**; director decision (see §4).
- `.github/workflows/ci.yml` — **modified in this task** (new gate step, §5); already a payload file (inside `.github/` include dir).
- `evidence/SESSION_LOG.md` — existing payload file; if updated by Phase 11, content changes only.
- `RELEASE_MANIFEST.md` — root, never in payload by design (self-reference would change the hash it records); director regenerates for rc.2.

**Expected payload count:** rc.1 manifest = 88 files. rc.2 adds `tests/post_release_pm_test.py` (+1) and the two minimal PM fixture inputs (+2) = **91 files**; +1 if `POST_RELEASE_VALIDATION_REPORT.md` is included = 92; +1 if `PHASE_12_REPORT.md` is included = 93. Actual count, size, and SHA-256 must be recorded from the real rc.2 build — none are claimed here.

## 4. Payload additions — director decisions required

`scripts/package_release.py` is outside platform-ops write scope; the director must edit its `INCLUDE_FILES` (lines 18-28). Decision items:

| Item | Current payload state | Recommendation / decision required |
|---|---|---|
| `tests/post_release_pm_test.py` | Auto-included via `tests/*.py` (lines 42-44) | No decision needed. Ships with payload. |
| `fixtures/post-release-app/backend/server.mjs` | NOT included | **Required** for the shipped PM test to run from an extracted tarball. Add to `INCLUDE_FILES`. Already present in git checkout for CI. |
| `fixtures/post-release-app/frontend/index.html` | NOT included | **Required** for the shipped PM test (`A15` serves/index.html, `A17` scans it; CSS/JS are inlined per line 7 comment). Add to `INCLUDE_FILES`. |
| `fixtures/post-release-app/frontend/styles.css`, `app.js` | NOT included | **Not required** by the test (inline mirrors only). Exclude to keep payload minimal; state in manifest if asked. |
| `fixtures/post-release-app/**/DELEGATION_LOG.md` | NOT included | Exclude (not needed for gate execution; logs are evidence, not runtime input). |
| `POST_RELEASE_VALIDATION_REPORT.md` | Root file, not in INCLUDE_FILES | **Director decision.** Recommendation: **include** for rc.2 transparency (precedent: `GITHUB_PUBLICATION_REPORT.md` and `PHASE_*_REPORT.md` are shipped). Caveat: it references rc.1 artifact hash/tag and will read as historical unless updated or labeled; if shipped, prefer adding an rc.2 note or keeping it clearly scoped as rc.1 validation. |
| `PHASE_12_REPORT.md` | Does not exist at assessment time (root listing checked 2026-12-17) | **Director decision.** If Phase 12 produces a report and rc.2 ships it (precedent: `PHASE_10_REPORT.md` in rc.1 payload), create the file and add to `INCLUDE_FILES`; otherwise omit and record why. |
| `VERSION`, `CHANGELOG.md`, `docs/RELEASE.md`, `RELEASE_MANIFEST.md` | Existing / root | Director updates for rc.2 (root files; not platform-ops scope). `RELEASE_MANIFEST.md` stays outside payload. |

Packaging-side checks the director should keep in mind: `find_violations` refuses symlinks/junctions/hardlinks and secret-shaped content (lines 68-115); new PM fixture files are plain `.mjs`/`.html` under allowlist suffixes (line 30) and contain no secret-shaped strings per current repo secret scan (validate PASS). No `.env` or credential files are being added.

## 5. CI workflow change (this task)

File: `.github/workflows/ci.yml` (owned). Minimal change in the `gates` job, immediately after the integration suite step:

```yaml
      - name: Post-release PM API acceptance (A1-A17, 92 checks)
        run: python tests/post_release_pm_test.py
```

- Runs on both matrix legs (`ubuntu-latest`, `windows-latest`) because it is in the shared `gates` job.
- Node 20 is already provisioned (`actions/setup-node@v4`, lines 16-18); the test invokes `node` (override via `NODE` env if ever needed) and Python stdlib only.
- Fixture inputs are present in the git checkout (`fixtures/post-release-app/backend/server.mjs`, `fixtures/post-release-app/frontend/index.html`), so CI works as-is without packaging changes. Packaging change (§4) is only so the test also runs from an extracted tarball.
- No publish/deploy steps added; job-level `permissions: contents: read` unchanged; no secrets or new actions introduced.
- **YAML validity reasoning:** both added scalar values are plain scalars with no `:` followed by space (the run #1 failure mode — unquoted `summary: 14 PASS…` in a plain scalar). String values contain only letters, digits, parentheses, commas, hyphens, and spaces; indentation matches sibling list items (6 spaces for `- name:`, 8 spaces for `run:`). No flow collections, anchors, or block scalars introduced. **YAML parser execution is NOT_TESTED in this task** (shell restricted to `validate.py`; no YAML linter available to platform-ops) — the director's push/CI run will provide parser validation. Static inspection only.
- Note: the updated workflow file is itself inside the release payload (`.github/`), so the rc.2 tarball will carry the new step.

## 6. Release checklist status (from `docs/RELEASE.md` lines 49-56)

- [ ] `python scripts/verify.py` 5/5 green on the release commit — **PENDING.** Recorded evidence on the Phase 11 tree: `POST_RELEASE_VALIDATION_REPORT.md` §8 (director-run: validate 135 PASS/0 FAIL, verify exit 0 / 5/5 gates, post-release PM test 92/92, Windows / OpenCode v2.5.1). Must be re-run by director on the final rc.2 commit after `VERSION`/payload edits.
- [ ] Sandbox install + rollback re-run on the release tree — **NOT_EXECUTED / PENDING (director).** Installer and rollback scripts untouched since rc.1; commands in §7. Mark untested until run.
- [ ] Clean-env discovery re-run (no V18 inheritance) — **NOT_EXECUTED / PENDING (director); hosted step guarded/NOT_TESTED when opencode is absent on runners** (ci.yml lines 42-57; `GITHUB_PUBLICATION_REPORT.md` line 19).
- [ ] Global hashes recorded pre-install (rollback reference) — **PENDING / NOT APPLICABLE until global install is authorized** (baseline reference `docs/BASELINE.md`; global install remains not authorized).
- [x] Licenses/pins re-checked for any newly added dependency — **PASS by inspection:** no dependency manifests in repo; all gate/test code stdlib-only Python; fixture server/test use Node 20 stdlib only (observed `tests/post_release_pm_test.py` imports lines 21-33; `server.mjs` lines 1-4). No new external dependencies introduced. No license files added.
- [ ] Independent reviewer verdict SHIP for the release tree — **PENDING (director).** rc.1-tree confirmation review recorded `READY FOR CONTROLLED GLOBAL INSTALLATION (merge path)` / READY WITH LIMITATIONS (`POST_RELEASE_VALIDATION_REPORT.md` §8); rc.2 tree (new CI step, payload additions, VERSION bump) requires reviewer re-check — not requested in this task.
- [ ] User authorization recorded for publish/global-install steps — **NOT GRANTED (PUBLISH NOT AUTHORIZED).** No tag, push, release, or global install performed or attempted.

## 7. Exact Windows commands for director (rc.2 rebuild + manifest)

Run from repo root `D:\College\Me\Projects\test\opencode-software-factory` in PowerShell. **All of the following were NOT_EXECUTED by platform-ops** (shell limited to `validate.py`). Preconditions: director has bumped `VERSION` to `0.9.0-rc.2`, updated `CHANGELOG.md` / `docs/RELEASE.md`, optionally decided §4 payload items, and edited `scripts/package_release.py` INCLUDE_FILES.

```powershell
# 0) Confirm version/workflow content
Get-Content VERSION
python scripts/validate.py --agents-live
python scripts/architecture_check.py
python tests/integration_test.py
python tests/post_release_pm_test.py      # expected: 92/92 checks passed, exit 0
python scripts/property_checks.py
python tests/contrast_check.py            # expect "summary: 14 PASS, 0 FAIL"
python tests/contrast_check_studio.py     # expect "summary: 50 PASS, 0 FAIL"
python scripts/verify.py --sequential     # expected exit 0, 5/5 gates passed

# 1) Build rc.2 artifact
python scripts/package_release.py --out-dir dist
(Get-FileHash dist\opencode-software-factory-0.9.0-rc.2.tar.gz -Algorithm SHA256).Hash
(Get-Item dist\opencode-software-factory-0.9.0-rc.2.tar.gz).Length

# 2) Determinism check: rebuild and compare hash + bytes
$h1 = (Get-FileHash dist\opencode-software-factory-0.9.0-rc.2.tar.gz -Algorithm SHA256).Hash
python scripts/package_release.py --out-dir dist
$h2 = (Get-FileHash dist\opencode-software-factory-0.9.0-rc.2.tar.gz -Algorithm SHA256).Hash
if ($h1 -eq $h2) { "deterministic rebuild OK $h1" } else { "DETERMINISM FAIL $h1 vs $h2"; exit 1 }

# 3) Extract tarball into a temp sandbox and run shipped gates from the extracted tree
$extract = Join-Path $env:TEMP "rc2-extract"
Remove-Item -Recurse -Force $extract -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $extract | Out-Null
tar -xzf dist\opencode-software-factory-0.9.0-rc.2.tar.gz -C $extract
Push-Location $extract
python scripts/validate.py
python tests/integration_test.py
python tests/post_release_pm_test.py
python scripts/architecture_check.py
python scripts/property_checks.py
Pop-Location

# 4) Sandbox install + rollback (never the live global config)
$sb = Join-Path $env:TEMP "rc2-install-sandbox"
Remove-Item -Recurse -Force $sb -ErrorAction SilentlyContinue
python scripts/install.py --target $sb --dry-run
python scripts/install.py --target $sb
python scripts/doctor.py --target $sb
python scripts/rollback.py --target $sb

# 5) Record manifest (director edits RELEASE_MANIFEST.md root file):
#    version 0.9.0-rc.2, artifact dist\opencode-software-factory-0.9.0-rc.2.tar.gz,
#    SHA-256 = $h1, size bytes = (Get-Item ...).Length, file count + payload list
#    from the package_release.py output / tarball listing.
#    Verify: tar -tzf dist\opencode-software-factory-0.9.0-rc.2.tar.gz
```

Do **not** run tag/push/release/global-install commands until explicit user authorization is recorded; those steps are outside this task and outside platform-ops authority (`PUBLISH NOT AUTHORIZED`).

## 8. Release notes bullet draft (`0.9.0-rc.2`)

- Added reproducible post-release API acceptance test `tests/post_release_pm_test.py` (A1–A15, A17; 92 checks) covering PM dashboard contract, persistence across restart, corruption fail-fast, and rejected-request no-write invariants; A16 rendered browser states remain covered by QA evidence.
- Added CI gate step running the post-release PM acceptance test on Ubuntu and Windows (least-privilege, no publish steps).
- Added post-release benchmark fixture `fixtures/post-release-app/` (excluded from release payload except the minimal `backend/server.mjs` + `frontend/index.html` needed by the shipped test, pending director payload edit).
- Scoped per-owner permission denials for the `post-release-app` fixture trees (frontend-specialist, backend-specialist, factory-director) with matching exact-set validator updates; no model/provider changes.
- Docs updates: `RELEASE.md`, `SKILL_CATALOG.md`, `CHANGELOG.md`; post-release validation report and Phase 12 report included per director decision.
- Installer/rollback scripts unchanged from `0.9.0-rc.1`; same prerequisites: OpenCode v2.5.1 tested (v2.x supported), Python 3.10+, Node 18+ (fixtures/tests).
- No breaking changes identified since `v0.9.0-rc.1`; `v0.9.0-rc.1` remains published and immutable. Hosted CI for rc.2 pending authorized push; publish pending explicit user authorization.

## 9. Compatibility notes

- **OpenCode:** v2.5.1 tested; v2.x supported, v1.x unsupported (observed `RELEASE_MANIFEST.md` line 9). No agent frontmatter/agent-roster changes to discovery semantics observed: `validate.py` confirms 15-agent roster, one primary (`factory-director`), exact permission sets, canonical 3-line format, lazy skills unchanged.
- **Model/provider:** no `model` or `variant` keys in project config or agent files (validate PASS lines "no model field (user selection preserved)" and "no model/variant keys anywhere"); user model selection preserved.
- **Permission changes:** additive denies scoped to `post-release-app` fixture trees + specialist prose per dispatch; exact sets in `scripts/validate.py` updated in lockstep; validator PASS in this task. Residual noted by rc.1 reviewer: post-release edit denies lack backslash variants — consistent with pre-existing `fullstack-todo`/`phase4` convention, carried as non-blocking Low.
- **Installer/rollback:** unchanged since rc.1 (`scripts/install.py`, `rollback.py`, `doctor.py`, `upgrade.py`, `backup-config.py`, shell/ps1 wrappers untouched in Phase 11 change list). Upgrade path from rc.1 = re-run installer/upgrade over sandbox first, `verify.py` there, snippet re-merge only if config changed; rollback via `rollback.py` hash-verified restore.
- **Runtime:** Python 3.10+ (stdlib only), Node 18+ (tests/fixtures; CI uses Node 20). No new dependencies, no new MCP auth requirements (none bundled), no secret material added.
- **CI runners:** workflows upgrade no action versions; `contents: read`; `actions/upload-artifact@v4` unchanged; matrix ubuntu-latest + windows-latest.

## 10. Known limitations (carry-forward)

From `docs/RELEASE.md` line 44 and `POST_RELEASE_VALIDATION_REPORT.md` §Unresolved (explicit, unchanged unless director updates):
1. Global-skill dependence: clean-slate installs get 8 repo skills only; 52 user-global skills not bundled; merge-into-existing-global is the supported path.
2. Graceful in-session cancellation NOT_TESTED (destructive CLI session-delete demonstrated for CLI sessions only).
3. Rendered computed-style contrast + Tab/SR walks measured/inspected only; no screen-reader walk.
4. PM-app contrast pairs not measured (token family measured in studio scripts — disclosed gap).
5. Hosted CI clean-discovery step guarded when opencode absent on runners (hosted discovery NOT_TESTED).
6. Director general-tree trust is procedural outside fixture trees (Phase 3 H5 residual); text-pattern gates can be bypassed by deliberate obfuscation in trusted source.
7. Unix/macOS installer paths untested locally (CI-defined; execution requires authorized push); installer without Python/opencode = file-copy only; symlink-creation test privilege-blocked on Windows host (refusal code-verified + junction-tested).
8. Legacy `engineering-manager` retirement is a user decision (never deleted automatically).
9. rc.1 reviewer carried M3–M6 / L2/L4/L5 as named residual Lows/Mediums; not re-adjudicated here — see `POST_RELEASE_VALIDATION_REPORT.md` §8. Residual Lows explicitly cited there: A17 scans served `index.html` only (not `app.js` mirror); SESSION_LOG records one session ID per role rather than per round; post-release edit denies lack backslash variants.
10. Hosted CI for rc.2 NOT_EXECUTED (HOSTED CI PENDING); artifact rc.2 build and determinism NOT_EXECUTED by platform-ops; install/rollback on rc.2 tree NOT_EXECUTED; reviewer verdict on rc.2 tree PENDING.

## 11. Blast radius & rollback notes

- **Blast radius:** release payload consumers (rc.2 tarball gains one test + two minimal fixture files; optional reports if director includes them), CI gate matrix (one added step, ~seconds runtime, no network writes), repo agents (scoped denies only inside fixture trees). No change to installer, plugin, global config, user model selection, or MCP registrations. No public tag/push/publish.
- **Rollback:** `v0.9.0-rc.1` tag and prerelease remain untouched and installable; if rc.2 is defective, keep rc.1 as the last candidate and cut rc.3 from a revert commit. Do not delete/move rc.1 or rc.2 tags without explicit authorization. Installed-target rollback remains `python scripts/rollback.py --target <config-dir>` (hash-verified restore; see `docs/RECOVERY.md`).
- **Observability:** no new runtime services; CI job logs and artifact digest are the release signals; validator output is the local gate signal.

## 12. Evidence + unknowns

- Executed by platform-ops this task (2026-12-17): `python scripts/validate.py` → `ALL CHECKS PASSED`, exit 0 (135-ish checks incl. all 15 exact permission sets, canonical rules, no model fields, lazy skills, secret scan; output recorded in `fixtures/phase4/infra/DELEGATION_LOG.md`). Also `--agents-live` not run this task (no opencode live discovery requested/executed).
- Source inspection citations: `scripts/package_release.py` lines 17-28, 30-33, 37-57, 68-115, 117-148; `tests/post_release_pm_test.py` lines 35-38, 105-135, 453-537; `fixtures/post-release-app/frontend/index.html` line 7; `.github/workflows/ci.yml` lines 1-78 + edit; `docs/RELEASE.md` lines 1-56; `POST_RELEASE_VALIDATION_REPORT.md` lines 82-96; `RELEASE_MANIFEST.md` lines 1-12; `CHANGELOG.md` lines 1-25; `VERSION` line 1; `GITHUB_PUBLICATION_REPORT.md` lines 16-25, 46-50.
- Unknowns / NOT_TESTED: YAML parser validation of edited workflow (inspection only); rc.2 artifact hash/size/file count (depends on director payload decisions and VERSION bump); hosted CI for rc.2; rc.2 sandbox install/rollback; clean-env discovery for rc.2; reviewer verdict for rc.2 tree; whether `POST_RELEASE_VALIDATION_REPORT.md` / `PHASE_12_REPORT.md` will be shipped (director decisions).
