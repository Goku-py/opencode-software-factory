# Verification Artifact Contract (deterministic engineering standard)

Principle: **observed evidence outranks reported success.** A claim without an inspectable artifact is a hypothesis.

## Evidence grades (strongest first)
1. **Executed by verifier** — director/reviewer ran the check fresh (command + exit code + output recorded).
2. **Executed by producer, reproduced** — independent rerun by director/reviewer matched (e.g. ML experiment byte-identical rerun).
3. **Executed by producer, recorded** — verbatim stdout + exit basis in artifact/log; not independently rerun (grade = producer-attested).
4. **Inspected only** — code/docs read; behavior inferred. Never PASS wording for runtime claims.
5. **Asserted** — prose claim without artifact. Treated as NOT_TESTED.

## Rules
- Every substantial implementation claim maps: acceptance item → check (exact command) → artifact (path) → grade.
- `principal-reviewer` verdicts must distinguish grade 1/2 evidence from grades 3–5 explicitly; producer-reported exit codes inferred from tool success are grade 3, disclosed as inferred.
- Unexecuted checks are NOT_TESTED, never PASS-by-inspection. Fabricated or copied-forward results are defects (reviewer flags as High).
- Late/duplicate-session artifacts are quarantined (Phase 3 lifecycle rule): re-verify existence/content at integration time; arriving after task closure ≠ integrated.
- Deterministic gates (validator exact-sets, installer regressions, fetch-skills, CLI path gate, plugin containment) are the arbiters where they exist; prose skills never override a failing gate.

## Gates inventory (executable, in-repo)
| Gate | Command | Scope |
|---|---|---|
| Permission/roster exactness | `python scripts/validate.py --agents-live` | 15 agents exact permission sets, canonical formats, lazy skills, discovery, secret scan |
| Installer/rollback regressions | `python tests/portable_toolkit_regression.py` | merge preservation + idempotence, backup/restore, retention, live-profile guard, dry-run byte-identity, junction refusal, rollback semantics |
| Fetch-skills | `python tests/fetch_skills_regression.py` | pinned checkout, hash verification, idempotence, tamper conflict, destination refusal (offline) |
| CLI path gate | `python tests/cli_path_gate_test.py` | isolated OpenCode CLI path form + rejecting mutation |
| Plugin log containment | `node tests/plugin_log_containment_test.mjs` | symlink/junction refusal, descriptor-pinned append |
| Aggregate runner | `python scripts/verify.py` | runs all gates above (parallel by default) |
