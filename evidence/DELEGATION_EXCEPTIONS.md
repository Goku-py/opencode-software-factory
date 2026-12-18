# Delegation Exceptions Log

Rule (factory-director workflow §3): any **substantial** specialist-owned work implemented directly by the
director must be recorded here with reason + scope, in the same commit/session. Trivial director-owned work
(repo scaffolding, contracts, tests, docs, scripts) is not an exception and needs no entry.

| Date (UTC) | Work | Reason delegation was not used | Scope/files |
|---|---|---|---|
| 2026-12-17 | Phase 12 merge/doctor/snapshot safety integration | Substantial migration tooling under shared `scripts/` had no delegated specialist write owner in the activated role permissions; QA delegated only `tests/` and failed twice on usage quota. Director implemented integration-critical scripts as an exception, not as a claim of specialist verification. Independent principal-reviewer was launched; initial verdict BLOCKED, findings addressed where possible. | `scripts/merge-config.py`, `scripts/doctor.py` merge profile, `scripts/backup-config.py`, `docs/MIGRATION.md`, RC2 root release integration/report |
| 2026-12-18 | Phase 12C installer manifest-key canonicalization | `scripts/` has no delegated specialist write owner (platform-ops edit allows infra/workflows only; verified in agent frontmatter). Director applied the 3-line POSIX-key fix demonstrated by QA's token diagnostic (`added-set-mismatch`); QA owned the test-side diagnosis in `tests/`. Not a claim of specialist verification; principal-reviewer gate follows. | `scripts/install.py` (relativized `as_posix()` manifest keys; filesystem backup path unchanged; tested-version text), `scripts/rollback.py` (legacy separator normalization, reviewer L1), `scripts/package_release.py` (+`PHASE_12C_REPORT.md` payload entry) |
