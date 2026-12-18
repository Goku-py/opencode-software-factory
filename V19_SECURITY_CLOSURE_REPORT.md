# V19 security closure report

**Commit:** `b3bbbbd8caed9478496b448b7ea42467c8cf3f44` (local checkpoint base). This remediation's changes are uncommitted until the local checkpoint recorded at closeout below; frozen RC2 `4b84f61` and its 98-file artifact are untouched.
**Decision: BLOCKED — SPECIFIC SECURITY PREREQUISITE.** The runtime plugin log-path vulnerability is fixed and locally verified. Merged-profile permission enforcement still cannot be executed on this host, so global activation stays NO-SHIP. Project-scoped use is unaffected.

## Task 1/2 — Plugin log-path containment (fixed, verified locally)

**Root cause** (`.opencode/plugins/factory-runtime/index.js`, pre-fix): the log destination was `join(ctx.location.directory, "evidence")` and the writer used `mkdirSync`/`appendFileSync` per event. The project directory is attacker-controlled content, so a project could ship `evidence` (or `evidence/runtime-events.jsonl`) as a symlink, junction or hardlink and redirect every append to any file the user can write, outside the project. Each event also re-resolved the path, widening the race window.

**Containment implemented:**
- **Trusted destination:** `<XDG_STATE_HOME or ~/.local/state>/opencode/factory-runtime/<16-hex SHA-256 of project path>/runtime-events.jsonl`. The project contributes only a fixed-width hex name, so no project text can traverse or escape the log tree. The legacy project-relative path is never written.
- **Base inside project refused:** both base and project are canonicalized with `realpathSync`, so junction/alias/8.3/case aliases cannot smuggle the base into the project tree.
- **Link refusal:** every component below the state root is created one level at a time (mode `0700`) and refused if it is a symlink, junction/reparse point or resolves elsewhere; a hardlinked log file (`nlink > 1`) is refused. Base symlink refused.
- **TOCTOU:** the file is opened **once** with `O_APPEND` (mode `0600`), the descriptor is checked (`fstat`: regular file, `nlink<=1`) against the path (`lstat`: same inode/device), and the final directory's realpath is rechecked after open to detect a swap during open. All later writes use `writeSync(fd)`: a path swap cannot redirect an open descriptor. A concurrent same-user attacker racing the open is not fully excluded by Node's portable API (no `O_NOFOLLOW`/`openat` on Windows); this is documented, and the project threat is eliminated structurally, not by a string check.
- **Fail-closed:** any check failure disables logging silently (hooks never throw); there is no fallback into the project. Event caps (10,000) unchanged. Fields unchanged: ts/kind/type/tool/status/sessionID.

**Actual negative/positive test results** (`node tests/plugin_log_containment_test.mjs`, director-run, disposable fixtures under Temp, cleaned in `finally`): **15 PASS, 0 FAIL, 1 NOTE**:
1. normal creation + append; 2. cross-sink append preserves prior entries; 3. project `evidence` junction never used, outside sentinel unchanged; 4. junction in the trusted tree disables logging, nothing created in the redirect; 5. hardlinked log file disables logging, sentinel unchanged; 6. traversal project path yields hex-only component inside base; 7. state base inside project refused with nothing created; 8. post-open path swap cannot redirect writes (decoy unchanged, new line only in moved original); 9. initialization failure disables logging without throwing; 10. default base absolute/outside project; 11. XDG override honored; 12. junction at a component below the state root disables; 13. non-file or symlinked log file disables, target unchanged; 14. project alias cannot smuggle the base inside the project; 15. hostile XDG values (NUL, relative, oversized) fall back or stay absolute.
**NOTE (platform limitation):** Windows file-symlink creation requires a privilege this host lacks (`EPERM`); the test substitutes a directory at the log-file path, and directory junctions cover link redirection. Hardlink redirection is covered. A global filesystem-wide write monitor remains NOT_TESTED.

**Independent review of the plugin fix** (Principal Reviewer `ses_d77cd1f2cffe720zIwKQo61qCl`, repository-only inspection, no executions by it): no Critical/High. Six Lows: TOCTOU window, lexical containment, default modes, test gaps, test not gate-wired, stale historical security assessment. Four were addressed (post-open realpath recheck, canonical project compare, `0700/0600` modes, additional tests); the test is deliberately not wired into `verify.py` (no verification-architecture expansion), and `security/MIGRATION_SECURITY_ASSESSMENT.md` remains a historical record superseded by this report. It also confirmed the docs match the code and that the permission-enforcement prerequisite is honestly reported BLOCKED. Verdict: **SHIP local checkpoint / NO-SHIP global.**

## Task 3/4/5/6 items 3-5 and 7-11 (runtime enforcement) — BLOCKED, not run

Exact prerequisite evidence (read-only inventory, no OS changes):
- Windows 11 Pro; Windows Sandbox optional feature `Containers-DisposableClientVM` **Disabled** (`Win32_OptionalFeature.InstallState = 2`, enumeration documented by Microsoft); `WindowsSandbox.exe` absent; `HypervisorPresent` false.
- No VM or container tooling: no VirtualBox, VMware, Docker, Podman or Hyper-V services/commands; `wsl.exe` exists but **zero** WSL distributions are registered. No approved guest exists, and enabling virtualization features requires explicit user approval.
- Even inside a guest, real `opencode run` sessions need an approved execution path: this session's shell denies `opencode run *`, the earlier indirect launcher was rejected as unapproved, and it must not be reused. The Principal Reviewer has shell deny `*`, so it cannot independently reproduce a negative test.
- `HOME`/`USERPROFILE`/`XDG_*` redirection is **not** an OS security boundary (Phase 12E review); no runtime enforcement claim is made from path probes or model prose.

Required to close: an already-approved isolated guest (no host profile mounts, shares, clipboard or credential forwarding), an approved way to launch real OpenCode child sessions, and a reviewer/operator execution route for independent reproduction. Then: one real allowed Frontend Specialist edit + one forbidden backend edit with trusted actor, target, permission decision and before/after sentinel hashes.

## Configuration and model preservation

- Live V18 config: 336 files still hash-equal to the private verified backup; live `opencode.json` `8012B040…DF46A` unchanged. No live config was written.
- `model.json` was **not** modified by this work: `C:\Users\Pratik\.local\state\opencode\model.json`, 726 bytes, mtime `2026-12-18T07:08:51.8995061Z`, SHA-256 `14846d712bdd06c265e9dd5eabb46f8897fa6570eb9e1fc6bc4a5267fda60031`. Upstream source documents it as a recent/favorite/variant preference store with no selection key; the file grew during active app use (289→365→726 bytes across phases), which is consistent with legitimate application writes but is **not** proven. Effective model selection is per session/agent/command/default and remains **UNKNOWN** globally; historical byte equality remains UNKNOWN.
- Frozen release: manifest and `VERSION` unchanged; archive 98 entries, 272743 bytes, SHA-256 `fa58109f…18ff0e`.

## Regressions and rollback preservation

`python scripts/verify.py --skip-live` → 5/5 exit 0; `python scripts/validate.py` → ALL CHECKS PASSED; `python tests/migration_dryrun_test.py` → 15 core PASS, exit 0. Rollback scripts were not changed in this task; the previously verified preservation/refusal checks remain the recorded evidence, and the frozen artifact was not rebuilt.

## Remaining limitations

- Runtime merged-profile permission enforcement, delegation ownership/concurrency, Stage-5 positive branch and independent reviewer reproduction remain NOT_TESTED (blocked, above).
- Plugin runtime load path inside a real OpenCode session is NOT_TESTED; containment is unit-tested against the exported sink, not inside a live session.
- `security/MIGRATION_SECURITY_ASSESSMENT.md` is historical and predates the F7 fix (superseded by this report).
- Windows file-symlink probe unavailable (EPERM); no global filesystem write monitor.

## Final global-installation verdict

**BLOCKED — SPECIFIC SECURITY PREREQUISITE:** an approved isolated guest plus an approved OpenCode execution path plus independent reproduction capability. The plugin containment blocker is closed pending runtime proof; nothing was installed, pushed, published or retired, and no permission was weakened.
