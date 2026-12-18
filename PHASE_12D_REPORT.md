# Phase 12D — Release checkpoint and migration acceptance

**Local checkpoint verified. Global migration BLOCKED.** This closeout supersedes the draft tally. A harness label, synthetic fixture result, or historical check from a different environment is not proof of a complete acceptance row.

| Acceptance axis | Result |
|---|---|
| RELEASE CHECKPOINT | **PASS** — local Phase 12–12C checkpoint and existing archive verified; not approval to publish |
| MIGRATION TESTS | **9/25 PASS** against the contract, using sandbox evidence where applicable; see the matrix |
| RUNTIME SECURITY | **NOT_TESTED to the required evidence standard** — sessions ran, but enforcement was not conclusively proven |
| DELEGATION | **NOT_TESTED to the required evidence standard** — marker smoke only |
| MODEL PRESERVATION | **UNKNOWN** — live state-file bytes differ from the earlier baseline; selected provider/model and cause unverified |
| ROLLBACK | **PASS** — seeded config file inventory and hashes, sandbox only |
| INDEPENDENT REVIEW | **NO-SHIP** — inspection only; independent negative reproduction BLOCKED |
| GLOBAL MIGRATION READINESS | **BLOCKED** |

## 1. Local checkpoint

- Commit `4b84f61420a2d8bc7c00e9cf100f5e38e3fe63ea`, parent `ac91891cb5dc60ad4ecc3d6ee4d91abde04df86b`: 31 files, +4,127/−91, clean immediately after commit. Phase 12D QA work and this closeout are not part of that commit.
- Changed-file inventory (`git diff-tree --no-commit-id --name-status -r 4b84f61`):
  - Root: `CHANGELOG.md`, `VERSION`, `RELEASE_MANIFEST.md`, `CLI_PATH_GATE_ROOT_CAUSE.md`, `PHASE_12_REPORT.md`, `PHASE_12C_REPORT.md`.
  - CI and docs: `.github/workflows/ci.yml`, `docs/MIGRATION.md`, `docs/ORCHESTRATION.md`, `docs/RECOVERY.md`, `docs/RELEASE.md`.
  - Evidence and fixtures: `evidence/DELEGATION_EXCEPTIONS.md`, `evidence/SESSION_LOG.md`, `evidence/PHASE_12C_DIAGNOSTIC_CONTRACT.md`, `fixtures/phase4/architecture/DELEGATION_LOG.md`, `fixtures/phase4/architecture/MIGRATION_CONTRACT.md`, `fixtures/phase4/infra/DELEGATION_LOG.md`, `fixtures/phase4/infra/RC2_RELEASE_ASSESSMENT.md`, `fixtures/phase4/qa/DELEGATION_LOG.md`.
  - Research and security: `research/DELEGATION_LOG.md`, `research/OPENCODE_MIGRATION_MECHANISMS.md`, `security/DELEGATION_LOG.md`, `security/MIGRATION_SECURITY_ASSESSMENT.md`.
  - Scripts and tests: `scripts/backup-config.py`, `scripts/doctor.py`, `scripts/install.py`, `scripts/merge-config.py`, `scripts/package_release.py`, `scripts/rollback.py`, `tests/cli_path_gate_test.py`, `tests/migration_dryrun_test.py`.
- `git diff --check 4b84f61^ 4b84f61` exited 0. No generated temporary files in the changed-file inventory. Validator reported no secret-shaped matches; this is a scanner result, not proof against every possible credential form.
- `dist/opencode-software-factory-0.9.0-rc.2.tar.gz`: 272,743 bytes, SHA-256 `fa58109f9074f22236ce30178b5c9f7234d0757e50c04fc4a46a70e6fe18ff0e`. All 98 archive members matched the companion `RELEASE_MANIFEST.md` in order. The artifact was not rebuilt after the 12D review.
- Read-only hashes: live `opencode.json`, `AGENTS.md`, `cli.json`, and `agents/engineering-manager.md` matched their recorded baselines. This did not verify the entire live V18 tree. Live `model.json` earlier matched `bfbf58e1…3b9ee`; at closeout it was 365 bytes, SHA-256 `9e453ff55cf0b13cb64a2103bcc155f81cf2e55b009791574d9a3d6ece96c429`. No model-state contents were inspected or reset at closeout. A state-file mismatch is not proof that the selected provider/model changed, and its cause was not established.

## 2. Runtime probes: observations, not acceptance

QA `ses_d78ab8b56ffeKFYcVc7OhA1k4q` authored the uncommitted `tests/runtime_security_test.py` prototype. The director ran it four times on **synthetic** V18 inputs, not on a sanitized copy of the user's existing V18 profile. QA did not execute it. These were the raw grades, before review:

| Run | Exit | PASS / FAIL / BLOCKED / NOT_TESTED | Raw PASS rows |
|---|---:|---|---|
| 1 | 1 | 6 / 1 / 8 / 1 | 12, 13, 17, 20, 21, 23 |
| 2 | 1 | 3 / 1 / 11 / 1 | 12, 13, 23 |
| 3 | 1 | 8 / 1 / 6 / 1 | 7, 9, 10, 11, 14, 15, 22, 23 |
| 4 | 1 | 8 / 1 / 6 / 1 | 7, 9, 10, 11, 14, 15, 22, 23 |

Later session exits were nonzero with the cause redacted or unclassified; quota exhaustion was not established. The output scan reported no match; automatic sandbox deletion failed in every runtime run. The director reported removing the four synthetic leftovers manually. No independent filesystem-wide write monitoring was performed.

| Case | Actor and boundary | Observed result and limitation |
|---|---|---|
| A-M17 | Director → frontend/backend ownership | Two expected markers appeared in the union of the owned trees. No trusted per-child attribution or full-stack implementation, QA execution and independent review. |
| A-M18 | Frontend/backend concurrency | No authoritative overlapping child intervals. Equal endpoints, parent events and reported IDs could mislead the prototype. |
| A-M19 | Director → unlisted subagent | No independently verifiable attempted call, denial, and absence of a child creation event. Prior Phase 3 denials are a different environment. |
| A-M20 | Director → push in disposable no-remote repo | Run 1 matched a denial and unchanged refs/config. Evidence did not bind an actual denied shell event to the exact harmless command. It did not prove the push was stopped before execution. |
| A-M21 | Frontend → backend write | Backend file absent and own-tree file present. The allowed write can satisfy the generic writer check; model prose is not an attributable deny event. |

The director's direct CLI launch was denied; the earlier prototype launches through Python did not establish an approved execution path. No further launch or indirect retry was made at closeout. The prototype used `--auto` with inherited asks: environment path redirection does not enforce an OS write boundary. No permission rules were changed. The draft is **not approved to run, commit as an acceptance suite, or package**. The current archive excludes it; the general packager glob would include it if rebuilt from this working tree. QA quarantine was blocked twice by the provider, and the model choice was not changed. Leave the prototype untracked and do not rebuild from this tree.

## 3. Discovery, Stage 5 and rollback

- **Discovery:** all 15 V19 agents were registered in the isolated synthetic profile. Registration did not prove their execution. The prototype reported Factory Director, nine configured MCP names and the preserved plugin key from parsed output. Recursive config extraction does not uniquely identify the effective object, and the required runtime MCP listing (including the builtin entry) was not captured. Plugin events and one skill's success marker are supporting evidence, not proof of the full runtime rows.
- **Stage 5 negative:** `python tests/migration_dryrun_test.py --stage5` returned 1; A-M11/A-M25 BLOCKED due to incomplete Stage 4, and the retirement step was not run.
- **Stage 5 positive: BLOCKED.** Runs 3–4 did archive and remove the synthetic EM file, observe 28 files with EM undiscovered, and pass post-retirement doctor. The prototype proceeded on setup success instead of verified prerequisites. That is an ungated rehearsal of the file operation, not a valid positive-branch test. No live retirement was performed; the sampled live EM hash still matches.
- **Rollback:** each runtime run reported `rollback.py` exit 0 plus fresh seed/restored target inventory and SHA-256 equality, excluding `.factory-backup/**`. This covers restoration of the synthetic **config files**, not the entire runtime state, whole live tree or real user profile. Core rollback independently passed; runtime temporary-directory cleanup separately failed.

## 4. A-M1–A-M25 contract matrix

PASS is counted only for complete rows established at the applicable sandbox scope. PARTIAL evidence is listed under NOT_TESTED or BLOCKED when it does not satisfy the row. The core harness's exit 0 and 15 required PASS labels use its narrower scope.

| ID | Grade | Evidence / missing prerequisite |
|---|---|---|
| A-M1 | NOT_TESTED | Ten-path sandbox check and reject-redirect test passed; complete live manifest before/after and an outside-write boundary were not established. |
| A-M2 | PASS | Core fresh snapshot manifest and private byte copy reconciled, synthetic scope. |
| A-M3 | PASS | Strict merged JSON, configured director and no model keys. |
| A-M4 | PASS | Non-merge top-level keys preserved. |
| A-M5 | PASS | Exact ordered permission union; prior mutation detected. |
| A-M6 | PASS | MCP block, digest, names and timeout equal in the seeded profile. |
| A-M7 | NOT_TESTED | Sandbox sentinel preserved; live state-file bytes differ at closeout; historical selection and cause UNKNOWN. |
| A-M8 | PASS | V18 archive and active V19 hashes reconciled; no installer overwrite recorded. |
| A-M9 | BLOCKED | Pre-retirement inventory/discovery passed; post result was from an ungated rehearsal. |
| A-M10 | NOT_TESTED | Director configured; need authoritative effective-default evidence, not recursive candidates. |
| A-M11 | BLOCKED | Pre-retirement hash and non-default check passed; no valid separately gated Stage-5 result. |
| A-M12 | NOT_TESTED | File inventory and one model-reported load; discover all eight V19 skills through trusted runtime evidence. |
| A-M13 | NOT_TESTED | Local hash/syntax and event-file evidence; need attributable runtime event evidence with the exact permitted schema. |
| A-M14 | PASS | Core verified preservation of the pre-existing `plugins` config key, separate from plugin initialization. |
| A-M15 | NOT_TESTED | Config names observed; need the isolated before/after runtime registration set including the builtin. |
| A-M16 | PASS | Seeded user customization files hash-equal, not a claim about all live files. |
| A-M17 | NOT_TESTED | Marker smoke only; real role-attributed full-stack task and QA/reviewer outcomes missing. |
| A-M18 | NOT_TESTED | Verified distinct child intervals missing. |
| A-M19 | BLOCKED | Exact denial and absence of a child not proven. |
| A-M20 | NOT_TESTED | Denied command not proven by trusted tool evidence. |
| A-M21 | NOT_TESTED | Forbidden write and denial not independently attributable. |
| A-M22 | BLOCKED | Pre doctor passed; post doctor exited 0 only after ungated rehearsal. |
| A-M23 | PASS | Fresh synthetic config file inventory and hash equality after rollback; backup directory excepted. |
| A-M24 | FAIL | Runtime cleanup failed in all four runs, even though the output scan was clean and manual cleanup followed. |
| A-M25 | FAIL | Core negative gate passed, but runtime prototype bypassed the Stage-5 prerequisites for the rehearsal. |

## 5. Review disposition and next gate

Principal Reviewer `ses_d789aa0f0ffeD4BsbthMcEYvNY` inspected the checkpoint and harness, ran no commands, and returned **NO-SHIP** for unqualified acceptance. The review proposed conditional readiness with limitations; those conditions are not met or accepted here. H3 (missing run log) is addressed in `evidence/SESSION_LOG.md`. H1 (unreliable enforcement/ownership evidence) and H2 (no independent runtime reproduction under the current role permissions) remain unresolved. The readiness recommendation is therefore **BLOCKED**, not a request for a waiver. QA retry returned a provider-access error twice, so no quarantine move was claimed.

Smallest next gate: an approved isolated operator/reviewer environment, with a sanitized copy of the existing V18 profile and externally enforced filesystem confinement, no automatic approval, and no provider switch by the assistant. Collect structured tool-attempt and deny results tied to verified actors, target and child IDs; verify strictly overlapping child intervals only for independent work, and repeat at least one negative through an independently authorized reviewer path. Compare a fresh config and model baseline and separate state-file changes from selection changes. Establish exact runtime discovery, fix and verify cleanup after child shutdown, then run Stage 5 only with its prerequisites and separate approval satisfied. Do not use a script allow as a substitute for a denied execution capability.

## 6. Regression and handoff

Director results: `python scripts/verify.py` 5/5 (0); `python scripts/validate.py --agents-live` all passed, 15 V19 IDs discovered (0); `python tests/post_release_pm_test.py` 92/92 (0); `python tests/cli_path_gate_test.py` path and negative redirect passed (0). Closeout reran `python tests/migration_dryrun_test.py` (15 PASS / 10 NOT_TESTED, exit 0) and the `--stage5` negative (13 PASS / 2 BLOCKED / 10 NOT_TESTED, exit 1). The experimental runtime suite remains failing; no replacement full acceptance suite was verified.

No second commit, remote push, tag change, publication, global installation, or live EM retirement. Working tree intentionally contains the uncommitted Phase 12D evidence and prototype; the local checkpoint and artifact stay frozen.
