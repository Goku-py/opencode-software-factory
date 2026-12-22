# V22 Phase 0 - QA Baseline

Date: 2026-12-22
Repo: D:\College\Me\Projects\test\opencode-software-factory
Revision: HEAD 3cb47c7b6536b653d744dda02fd537e0dcd74958
Working tree: DIRTY at start - 44 modified tracked files (mostly .opencode/agents/*.md), no deletions by this run.
Environment: Windows (win32), Python 3.14.11, node v26.15.1, opencode.exe (WinGet direct exe at
C:\Users\Pratik\AppData\Local\Microsoft\WinGet\Links\opencode.exe). opencode.cmd (npm shim) NOT found on PATH.

All commands below were run from the repo root against the working tree above.

## 1. python scripts/verify.py

Command: `python scripts/verify.py`
Exit code: 0
Result: PASS - 14/14 gates passed.

Per-gate verdicts (from the captured output):

| # | Gate | Verdict |
|---|------|---------|
| 1 | validate (36-agent roster, effective permissions, discovery, hygiene) | PASS exit=0 |
| 2 | generate-agents (catalog matches committed agent files) | PASS exit=0 |
| 3 | roster (36 agents, one primary, V20 mapping, disjoint ownership) | PASS exit=0 |
| 4 | permissions (last-match-wins, Director read-only, ownership, path equivalence) | PASS exit=0 |
| 5 | dispatch (dependencies, concurrency caps, retries, evidence gate) | PASS exit=0 |
| 6 | improvement (evidence, review, rollback, no self-granted power) | PASS exit=0 |
| 7 | portable toolkit (installer/merge/backup/restore/rollback regressions) | PASS exit=0 (31/31) |
| 8 | fetch-skills (pinned checkout, hash verify, idempotence, tamper) | PASS exit=0 (6/6) |
| 9 | CLI path gate (isolated path form + rejecting mutation) | PASS exit=0 |
| 10 | plugin log containment | PASS exit=0 (SUMMARY PASS 19 NOTE 0) |
| 11 | project verifier (structured statuses, timeouts, redaction) | PASS exit=0 (13/13) |
| 12 | release artifact (extract + shipped validator) | PASS exit=0 |
| 13 | manifest (exported component manifest matches sources) | PASS exit=0 |
| 14 | routing (exported routing matches agent files) | PASS exit=0 |

Final line: `14/14 gates passed`
Raw output: evidence/v22/qa/verify.out

## 2. python scripts/validate.py --agents-live

Command: `python scripts/validate.py --agents-live`
Exit code: 0
Result: PASS - `ALL CHECKS PASSED` (includes live `opencode debug agents` discovery of all 36
agents and merged-policy probes for Director deny + per-specialist subagent/env deny).
Raw output: evidence/v22/qa/validate-live.out

## 3. doctor

Command: `python scripts/doctor.py --target .opencode`
Exit code: 0
Result: PASS - `DOCTOR OK`
Note: doctor.cmd with no target diagnoses the live user profile. To honour the "never touch the
live global profile" constraint this run pointed doctor at the repo's own `.opencode` payload
(read-only) instead. Config parse, no model/variant keys, no credential-shaped strings and
default_agent=factory-director all PASS.
Raw output: evidence/v22/qa/doctor.out

## 4. python benchmarks/run_benchmark.py

Invocation (from README/docstring; no README section found, docstring used):
`python benchmarks/run_benchmark.py --label v22-baseline --out evidence/v22/qa/bench-baseline.json`
Exit code: 0
Result: PASS - 6 deterministic tasks passed, 0 failed:

- config-validate, installer-isolation, plugin-log-containment, python-compile,
  release-packaging, project-verifier -> PASSED
- agent-frontend-feature, agent-backend-feature, agent-cross-file-refactor -> NOT_RUN
  (reason: "Requires paid model execution and credentials; not run in this environment.")

Summary line: `summary: passed=6`
Agent-execution tasks are honestly reported NOT_RUN, not passed.
Raw output: evidence/v22/qa/benchmark.out ; JSON: evidence/v22/qa/bench-baseline.json

## Baseline verdict

| Gate | Result |
|------|--------|
| verify.py (14 gates) | PASS |
| validate --agents-live | PASS |
| doctor (.opencode) | PASS |
| benchmark (deterministic) | PASS (6 passed, 3 agent tasks NOT_RUN) |

No command was BLOCKED and no command failed. No claim of PASS is made without the exit code above.
The dirty working tree is recorded as context, not attributed to this run.
