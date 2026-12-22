# Verification artifact contract

Configuration **V22**. Principle: **observed evidence outranks reported success.** A claim
without an inspectable artifact is a hypothesis.

## Evidence grades (strongest first)

1. **Executed by verifier** - the verifier ran the check fresh (command + exit code + output recorded).
2. **Executed by producer, reproduced** - independent rerun matched.
3. **Executed by producer, recorded** - verbatim stdout + exit basis in an artifact/log; not independently rerun (producer-attested).
4. **Inspected only** - code/docs read; behavior inferred. Never PASS wording for runtime claims.
5. **Asserted** - prose claim without artifact. Treated as NOT_TESTED.

## Rules

- Every substantial implementation claim maps: acceptance item → check (exact command) → artifact (path) → grade.
- Reviewer verdicts must distinguish grade 1/2 evidence from grades 3-5 explicitly; producer-reported exit codes inferred from tool success are grade 3, disclosed as inferred.
- Unexecuted checks are NOT_TESTED, never PASS-by-inspection. Fabricated or copied-forward results are defects.
- Late/duplicate-session artifacts are quarantined: re-verify at integration time.
- Deterministic gates are the arbiters where they exist; prose skills never override a failing gate.
- Evidence is revision-bound and written under `evidence/v22/<owner>/`.

## Gates inventory (executable, in-repo)

`python scripts/verify.py` runs 15 gates:

| Gate | Command | Scope |
|---|---|---|
| Validate | `python scripts/validate.py` (live merged policy when OpenCode is available) | catalog, policy, effective permissions, discovery, ownership, hygiene |
| Generate agents | `python scripts/generate-agents.py --check` | catalog matches committed agent files |
| Roster | `python tests/roster_regression.py` | 33 agents, one primary, V22 mapping, disjoint ownership |
| Permissions | `python tests/permission_regression.py` | last-match-wins, Director read-only, ownership, path equivalence |
| Dispatch | `python tests/dispatch_regression.py` | dependencies, concurrency caps, retries, evidence gate |
| Improvement | `python tests/improvement_regression.py` | evidence, review, rollback, no self-granted power |
| Portable toolkit | `python tests/portable_toolkit_regression.py` | install/merge/backup/restore/rollback |
| Fetch-skills | `python tests/fetch_skills_regression.py` | pinned checkout, hash verify, idempotence, tamper |
| CLI path gate | `python tests/cli_path_gate_test.py` | isolated path form + rejecting mutation |
| Plugin containment | `node tests/plugin_log_containment_test.mjs` | symlink/junction refusal, descriptor-pinned append |
| Project verifier | `python tests/verify_project_regression.py` | structured statuses, timeouts, redaction |
| Release artifact | `python tests/release_artifact_check.py` | extract + shipped validator |
| Manifest | `python scripts/export-manifest.py --check` | exported manifest matches sources |
| Routing | `python scripts/export-routing.py --check` | exported routing matches agent files |
| Docs claims | `python scripts/check_docs_claims.py` | README/CHANGELOG/active docs match config |

Additional checks that are available but not part of the 15-gate runner:

- `python tests/policy_corpus_check.py` - shared policy scenario corpus.
- `python tests/shell_guard_cli_test.py` - shell guard classification.
- `python tests/gate_mutation.py` - mutation check that each gate can fail.

## Not verified here

A live denied tool call in a model session, real delegation with a paid model, browser/MCP
authentication, the npm `opencode.cmd` shim form and clean agent discovery on a bare machine
are reported as blocked or not tested, never as passed.
