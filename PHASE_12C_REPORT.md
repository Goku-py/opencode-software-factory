# Phase 12C — CLI path-gate diagnosis and migration acceptance recovery

**Status: CORE HARNESS PASS — runtime smokes A-M17..A-M21 and independent review pending.**
Normative acceptance contract: `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` A-M1..A-M25.
Scope: bounded CLI defect and verification only. No global V18 installation, model change,
engineering-manager retirement, push, publication, or tag action is authorized or performed.

## Recovery baseline (read-only, rechecked 2026-12-18)

HEAD `ac91891cb5dc60ad4ecc3d6ee4d91abde04df86b`; Phase 12/12B work preserved uncommitted.
Read-only sampled live global V18 SHA-256 (rechecked this session, unchanged):
`opencode.json` `8012b04051ac597854967223517468a15b1b4925f6b6473a92bea2c1c15df46a`.
Live `model.json` SHA-256 `bfbf58e121836180931ccb28ec03b82624e50275fc6fb9271c2993c7cec3b9ee`
matches the Phase 12B **new** baseline; historical byte equality remains UNKNOWN.
Environment CLI is now **v2.6.3** (was v2.5.1 in Phases 12/12B) ◪ — supported range v2.x
per installer preflight; all Phase 12C CLI evidence below is v2.6.3.

## Root cause 1 — CLI path gate (demonstrated, `CLI_PATH_GATE_ROOT_CAUSE.md`)

`opencode --standalone debug paths <selector>` is rejected by v2.5.1 and v2.6.3
(rc1, rejected token exactly `--standalone`, shim and direct exe alike, identical
sandbox env/cwd). The unflagged path-only form returns rc0 with the exact isolated
config path; installed `--help` lists `--standalone` generically despite rejecting it
on this subcommand. Fix (test-only, QA-owned): omit `--standalone` **only** for
`debug paths` selectors in `tests/migration_dryrun_test.py:cli_paths()`; server-backed
probes keep it. Fresh director run 2026-12-18: `python tests/cli_path_gate_test.py`
**exit 0** — all ten selectors rc0 inside sandbox, config-exact, deliberate
`XDG_CONFIG_HOME` sibling redirect correctly refused, cleanup PASS (global
outside-write monitor NOT_TESTED).

## Root cause 2 — installer manifest keys (demonstrated, cured)

With the path gate fixed the harness passed A-M1/A-M2 then BLOCKED at
`install-dryrun-manifest`. QA (session `ses_d78b595dfffewMl5tZRIRdg6v9`) split the
guard into eight finite allowlisted reason tokens (no assertion weakened); director
rerun returned `added-set-mismatch`. Root cause: `scripts/install.py` built manifest
keys with `str(dst.relative_to(target))` — win32 backslash keys — while every other
tool (`backup-config.py:86`, `package_release.py`) and the harness use POSIX keys.
Cure (director, `scripts/` has no specialist write owner; recorded in
`evidence/DELEGATION_EXCEPTIONS.md`): manifest keys now `rel_path.as_posix()`;
the filesystem backup path still uses the `Path` object. `scripts/rollback.py`
consumes keys via `target / rel`, which accepts POSIX separators on win32.

## Director-run harness evidence (2026-12-18, fresh processes)

| Run | Exit | Result |
|---|---|---|
| `python tests/cli_path_gate_test.py` | 0 | all-ten containment + negative redirect + cleanup PASS |
| `python tests/migration_dryrun_test.py` | **0** | **PASS=15 FAIL=0 BLOCKED=0 NOT_TESTED=10** — all 15 required core assertions PASS |
| `--mutate wrong-default` | 1 | FAIL A-M3/A-M10/A-M11/A-M22/A-M25 |
| `--mutate missing-agent` | 1 | FAIL A-M9/A-M10/A-M22 (+A-M24/A-M25) |
| `--mutate permission-expansion` | 1 | FAIL A-M5/A-M22 (+A-M24/A-M25) |
| `--mutate broken-mcp` | 1 | FAIL A-M4/A-M6/A-M22 (+A-M24/A-M25) |
| `--mutate model-key` | 1 | FAIL A-M3/A-M4/A-M7/A-M22 (+A-M24/A-M25) |
| `--mutate modified-user-file` | 1 | FAIL A-M16/A-M22/A-M23/A-M25 |
| `--mutate corrupt-backup` | 1 | FAIL A-M23/A-M25 |
| `--stage5` (sandbox opt-in) | 1 | BLOCKED by design: A-M11/A-M25 blocked because A-M3..A-M22 are not *all* PASS (runtime rows NOT_TESTED); sandbox EM not retired |
| `python scripts/verify.py` | 0 | 5/5 gates (after QA log wording cure for scanner false-positive) |
| `python scripts/validate.py` | 0 | ALL CHECKS PASSED |
| `python tests/post_release_pm_test.py` | 0 | 92/92 |

All seven mutations reached their stage and were detected by the targeted assertion
(not merely nonzero exit) — mutation sensitivity PASS. Note: several mutation runs
also FAIL A-M24 (captured-output secret scan trips on doctor output under mutation);
recorded honestly, does not affect baseline PASS.

## Acceptance axes

| Axis | Status |
|---|---|
| CLI PATH GATE | **PASS** (v2.6.3; root cause + all-ten + negative redirect) |
| A-M1..A-M25 harness core (15 required) | **PASS** exit 0 |
| A-M7 model state | **NOT_TESTED** live-historical (no initial hash); sandbox subchecks PASS within harness |
| A-M10 effective default | **NOT_TESTED** (unsafe to probe via `debug config`; file/config checks PASS) |
| A-M12 skill runtime discovery | **NOT_TESTED** (52+8 file hashes PASS) |
| A-M13 plugin auto-load/event | **NOT_TESTED** (file hash + `node --check` PASS; no session smoke) |
| A-M15 MCP runtime registration | **NOT_TESTED** (offline harness by design; canonical config PASS) |
| A-M17..A-M21 runtime delegation/negatives | **NOT_TESTED** in merged sandbox (separate smoke required) |
| MUTATION SENSITIVITY | **PASS** (7/7 detected) |
| ROLLBACK | **PASS** in harness (full-tree baseline equality after rollback.py + restores) |
| MODEL STATE (live) | **UNKNOWN** historically; new baseline hash unchanged this session |
| INDEPENDENT REVIEW | pending (principal-reviewer, this report) |
| MIGRATION READINESS | **NOT YET** — pending reviewer verdict on NOT_TESTED runtime rows |
| GLOBAL INSTALLATION / PUBLICATION | **NOT PERFORMED / NOT AUTHORIZED** |

Scope notes (reviewer M2): the default-run PASS labels for A-M9, A-M11 and A-M22 cover the
**pre-retirement sub-aspects** only (post-retirement halves are exercised only by the gated
Stage-5 branch); A-M1's PASS is sandbox/source-scoped (the live-baseline half rests on the
director's sampled read-only hashes above, not the harness). The Stage-5 positive branch is
**unreachable in-harness** because A-M7/A-M10/A-M12/A-M13/A-M15 can never become PASS there —
it is NOT_TESTED and fail-closed; a future integrated runtime smoke would be needed to
exercise it. "Core harness PASS" must not be read as "migration verified".

Independent review (principal-reviewer `ses_d78b1d17fffeIs1D05MoR2zFPy`, read-only inspection,
no executions): **(a) local rc.2 rebuild READY WITH LIMITATIONS; (b) migration acceptance
NO-SHIP** (correct withholding; no Critical/High code defects). Mediums M1 (contract text
prescribing the rejected flag form) and M2 (label scope above) cured in documentation;
L1 (legacy manifest normalization in `rollback.py`) cured in code; L2/L3 recorded.
Focused confirmation re-review (same session): M1/M2/L1/L2 **cured by inspection**, no new
Critical/High/Medium, verdicts unchanged; L3 remains an open NOT_TESTED follow-up.

Decision record: goal = clear the path-gate blocker with demonstrated cause, then
execute A-M1..A-M25 + mutations + rollback. Evidence above. Options: relax/skip gate
(rejected — unsafe), test-side separator normalization (rejected — leaves installer
manifest non-portable and inconsistent), installer-side canonical POSIX keys
(**chosen**). Risks: v2.6.3 not the originally tested v2.5.1 (v2.x supported range;
documented); runtime rows remain unproven; A-M24 mutation-run scan trips noted.
Verification: exact commands/exits above; nothing inferred from inspection alone
for harness verdicts (all director fresh-process runs).

## Package

`scripts/install.py`, `scripts/package_release.py` (`PHASE_12C_REPORT.md` payload
entry), and the two new test files change the rc.2 payload, so the previous artifact
(SHA-256 `2b57e6aa…`, 241448 bytes, 95 files) is superseded. Rebuild + determinism
check recorded in `RELEASE_MANIFEST.md` (companion, outside tarball; this report and
`SESSION_LOG.md` are frozen before the final build). No publication authorized.
