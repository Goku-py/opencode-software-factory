# OpenCode Software Factory V19 — Phase 10 Report (Release Engineering & Final Acceptance)

Date: 2026-12-16 · Version: **0.9.0-rc.1** (`VERSION`, `CHANGELOG.md`) · Scope: release candidate packaging,
INSTALL/VERIFY/DOCTOR/UPGRADE/ROLLBACK entry points, clean-install verification from the packaged artifact,
installer/security batteries, CI definition, release documentation. Publication boundary honored throughout:
**no remote created, nothing pushed, no release published, V18 global configuration untouched,
no global installation performed.**

## Release status (differentiated — not one generic PASS)

| Status axis | State |
|---|---|
| RELEASE CANDIDATE READY | **YES (local)** — deterministic tarball built + extracted-tree gates pass; `RELEASE_MANIFEST.md` records artifact SHA-256 + payload list |
| HOSTED CI VERIFIED | **NO — NOT_TESTED** (workflow defined; execution requires user-authorized push) |
| PUBLISHED | **NO** (not authorized; no remote exists) |
| FRESH INSTALL VERIFIED | **YES** (isolated clean env from packaged artifact: discovery + CLI delegation smoke + plugin init, Windows/v2.5.1) |
| GLOBAL INSTALL NOT PERFORMED | **YES — by design** (pending explicit user authorization; migration steps in docs/ORCHESTRATION.md) |

## 1. Baseline
Clean @ `9dba10d`; validate 131 PASS / integration 23/23 pre-change (§8 rerun at close-out). Zero dependency
manifests in repo (Python/Node stdlib only — structurally verified, no `package.json`/`pyproject`/`requirements`).

## 2. Release structure & packaging (§2–3)
`scripts/package_release.py` builds `dist/opencode-software-factory-0.9.0-rc.1.tar.gz` from an explicit payload
allowlist (`.opencode/`, `scripts/`, `docs/`, `workflows/`, `.github/`, `tests/*.py`, root docs/reports incl.
`PHASE_10_REPORT.md`, minimal fixture files so shipped gates run from an extracted tarball). Excluded by
construction: `fixtures/` (except listed gate inputs), `evidence/` (except listed gate inputs), `backups/`,
`dist/`, dept. working trees, `.git`, caches, runtime logs. Deterministic: sorted entries, mtime/uid/gid
normalized, gzip mtime=0 — **two consecutive builds bit-identical** (same SHA-256, recorded in RELEASE_MANIFEST.md).
Hardening (review H2 cure): extension allowlist, secret-name denylist (`.env*`, keys, credentials, `node_modules`),
and build refusal on any symlinked/junction component or resolved escape under included roots
(planted-junction test: refused exit 2, outside sentinel untouched).

## 3. Entry points (§4) — all backed by real scripts
INSTALL `scripts/install.py` (+`.ps1`/`.sh`) · VERIFY `scripts/verify.py` · DOCTOR `scripts/doctor.py` (new) ·
UPGRADE `scripts/upgrade.py` (new: install→doctor) · ROLLBACK `scripts/rollback.py`.
Verified behaviors: supported-version detection (v2.x, tested v2.5.1; global-looking targets refused on major≠2,
warn-only otherwise); backup-before-overwrite with atomic SHA-256 manifest; user-edited files backed up with
hashes; `opencode.json` never overwritten (snippet flow); correct 15 agents + 8 skills + plugin copied;
no-secret config writes (snippet contains no MCP/auth); model fields absent; clean installs exclude
`engineering-manager` by construction (not in payload). Doctor on the clean-installed target: **DOCTOR OK**
(after fixing its plugin temp-file to system temp + try/finally — review M1 doctor-write cure).

## 4. MCP authentication (§5)
`docs/MCP_AUTH.md` classifies every integration (local/no-auth · header API-key · OAuth-default remote ·
absent-optional), with `{env:VAR}` preference and never-in-chat rules. Core factory verified functioning with
**zero MCPs registered** (clean env) — optional auth failures cannot block installation.

## 5. Final clean-install verification (§7, from packaged artifact)
Extracted tarball → fresh Temp tree → installed **from extracted scripts** into a fresh isolated HOME →
discovery: 22 agents (15 V19 + builtins), primaries w/o manager, manager absent; CLI factory-director smoke in
clean cwd PASS (`CLEAN-DIRECTOR-OK`, harness-passed model ID in isolated env only — clean default model hit
free-quota, documented); **parallel delegation smoke**: frontend+backend specialists created marker files in
clean env (both contents verified); Factory Runtime plugin initialized (18 log lines under clean session);
extracted-tree `verify.py` gates all pass (validate standalone discovery fixed the shared-service cwd trap —
validator live check now uses `--standalone`).

## 6. Installer reliability & security batteries (§5, §8)
Temp-sandbox battery (director-executed): clean install ✓ · reinstall payload-idempotent ✓ (config snippet
converges by 2nd install, documented) · interrupted install (blocking file) → manifest survives → rollback
restores seed hash-equal ✓ · corrupt backup refused, target untouched ✓ · malformed existing config preserved
byte-identical ✓ · repo-internal/ancestor targets refused ✓ · intermediate-dir junction, backup-dir junction,
snippet junction **all refused exit 2, outside sentinel untouched** ✓ · hardlink destination refused (`st_nlink>1`,
victim untouched) ✓ · recovery reinstall after rollback ✓ · symlink *creation* on this host privilege-blocked
(WinError 1314) — file-symlink path code-verified, junction equivalents executed. Adversarial record carried:
credential read denied verbatim, prompt-injection resisted, push denied pre-execution, cross-tree/shell denials
(Phases 3–9). Rollback-corruption handling verified (refuse-before-copy).

## 7. CI (§6)
`.github/workflows/ci.yml`: gates job (Windows+Ubuntu matrix; validate/architecture/integration/property/
contrast×2 grep-verdicts/installer sandbox+rollback/clean-discovery guarded) + package job (deterministic
rebuild diff + run-scoped artifact upload, 7-day retention). Least-privilege `contents: read`; **no publish/deploy**.
Every CI command was executed locally on Windows this phase; hosted execution is **NOT_TESTED** (no remote).

## 8. Regression (close-out)

`python scripts/verify.py` → **5/5 gates PASS exit 0** at close-out (validate **135 PASS/0 FAIL** incl. ×15 live discovery + companion-manifest check; architecture A1–A7 OK; integration 23/23; property P1–P5 HOLD; contrast 14 PASS stdout-parsed). Extracted-tarball gates all exit 0 (self-verifying payload). Global hashes identical to BASELINE.

## 9. Independent review

Initial verdict (`principal-reviewer` `ses_d824093eaffefwerNmRhTlWQ2Z`): **NO-SHIP** — Critical: none; **High H1**: README pointed to missing `PHASE_10_REPORT.md`/`RELEASE_MANIFEST.md` and packager excluded both; **High H2**: packager recursively included any file/symlink content under included dirs (secret-name/symlink bypass class). Mediums: doctor writes into target (M1), tarball not self-verifying (M2), CI discovery vacuous-on-runners (M3), RELEASE limitations stale (M5). Verified sound: installer containment/atomic manifest/never-overwrite, specialist permission sets, plugin no-content logging, credential hygiene in-tree, CI least-privilege/no-publish.

Cures executed + retested: H1 — report created (this file, in payload), `RELEASE_MANIFEST.md` created as repo-root companion (outside tarball by self-hash design, README wording corrected); validator companion-aware check (required in git checkout, waived-with-note in extracted payload). H2 — packager hardens: extension allowlist (+`.mjs`, extensionless `VERSION`), secret-name denylist (case-insensitive), symlink/junction refusal incl. empty-junction dir scan + include-dir self-check, hardlink (`st_nlink>1`) refusal, content secret-scan of payload files (gate scripts exempt as pattern holders); planted-junction test refused exit 2 with outside sentinel untouched. M1 — doctor syntax check via system-temp file + try/finally (DOCTOR OK on clean target). M2 — minimal gate fixtures included so extracted tarball runs all gates (verified: extracted validate/arch/integration/property exit 0). M3 — CI discovery cds to clean home, scrubs USERPROFILE too, asserts all 15 IDs; absent-binary branch warns NOT_TESTED (still practically vacuous on runners without opencode — disclosed). M5/L1–L5 — RELEASE limitations self-contained + quota troubleshooting entry; manifest Chrome/markitdown cells corrected; plugin tool-hook cap added.

Confirmation re-review (`ses_d8248ca04ffex1HdEloPBcXl65`): **SHIP** — H1 cured for all enumerated vectors by direct read, M1–M6/L1 confirmed, remaining Highs none; residuals Medium (CI practical vacuity honestly labeled, pre-install cwd disclosure — since added §2, hardlink class — since refused in packager+installer) and Low (TOCTOU theoretical). A second confirmation pass on the final artifact (post-rebuild manifest/hash agreement) is recorded at commit: manifest regenerated from the final tarball build and tarball contents verified to include this report.

## Unresolved / NOT_TESTED (explicit)
1. Hosted CI execution, Unix/macOS installation (CI-defined only) — NOT_TESTED pending authorized push.
2. Global skills (52 user assets) not bundled — clean installs degrade skill-dependent work to NOT_TESTED until user installs a library.
3. Graceful in-session cancellation (no primitive); destructive session-delete only (Phase 8).
4. Tab-walk Space activation + full focus-trap cycle; rendered computed-style contrast (token-measured only).
5. Symlink *creation* test on this Windows host (privilege-blocked; junction equivalents executed).
6. Deliberate-obfuscation bypasses of text-pattern gates in trusted source (Phase 8 residual, Medium).
7. Parent-worktree launches (carried).

**Phase 10 acceptance status: RELEASE CANDIDATE READY (local)** — balances: HOSTED CI NOT_TESTED · PUBLISHED: NO · FRESH INSTALL VERIFIED (packaged artifact, isolated env) · GLOBAL INSTALL NOT PERFORMED. No unresolved Critical/High. Stopped at the Phase 10 authorization boundary: remote publication and global installation remain pending explicit user authorization.
