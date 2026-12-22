# V22 Phase 0 - QA Findings Register

Classifications: CONFIRMED (observed true), NOT_REPRODUCED (could not observe),
ACCEPTED_RISK (known residual, recorded not fixed), OBSOLETE (superseded / no longer current).
Baseline for comparison: evidence/v22/qa/baseline.md (verify 14/14, validate --agents-live PASS,
doctor DOCTOR OK, benchmark 6 passed / 3 agent tasks NOT_RUN).

## V21 known limitations (docs/architecture/v21.md:145-160)

| # | Item (file:line) | Classification | Evidence |
|---|------------------|----------------|----------|
| L1 | No live per-tool denial exercised in CI; merged effective policy and ownership probes are automated (docs/architecture/v21.md:147-148) | CONFIRMED | `validate.py --agents-live` (exit 0) proves the loaded merged policy and effective decisions, but no model session was run, so an actual denied tool call remains unexercised. |
| L2 | `opencode.cmd` npm shim form NOT_TESTED; OpenCode is a direct WinGet executable (docs/architecture/v21.md:149-150) | CONFIRMED | `where.exe opencode.cmd` -> not found; only `...\WinGet\Links\opencode.exe`. Baseline cli-path gate passed on the direct executable form only. |
| L3 | Browser/MCP capabilities depend on user-global authentication and are reported blocked when unavailable (docs/architecture/v21.md:151-152) | CONFIRMED | Not exercised in this baseline; no MCP/browser authentication was attempted. The dependency remains conditional. |
| L4 | Agent-execution benchmarks and real subagent delegation not run without credentials; deterministic gates were (docs/architecture/v21.md:153-154) | CONFIRMED | `benchmarks/run_benchmark.py` -> passed=6 with agent-frontend-feature, agent-backend-feature, agent-cross-file-refactor all NOT_RUN ("Requires paid model execution and credentials"). |
| L5 | Permission matching is case-sensitive in the runtime while ownership normalization is case-insensitive on Windows; Director passes canonical paths; residual risk recorded (docs/architecture/v21.md:155-157) | ACCEPTED_RISK | Static ownership normalization is case-insensitive (scripts/factory_policy.py:83 lowercases segments; permission_regression path-equivalence checks pass). Runtime matching case-sensitivity cannot be observed without a model session, so it is neither reproduced nor refuted. |
| L6 | factory-runtime logs events but cannot enforce ownership; no trusted pre-execution hook covers every tool; guard is Director-followed and testable, not a sandbox (docs/architecture/v21.md:158-160) | CONFIRMED | No permission enforcement exists in .opencode/plugins/factory-runtime/index.js (matches for "permission" are comments only); the plugin only appends to a contained log FD (plugin log containment 19 checks PASS). |

## Evidence drift

| Item | Classification | Evidence |
|------|----------------|----------|
| SESSION_LOG.md:336 records `python scripts/verify.py` "9/9 gates" and SESSION_LOG.md:335 records `scripts/verify_project.py` "(11/11 regression checks)", while CHANGELOG.md:92 records "14/14 gates" and CHANGELOG.md:95 "project verifier 13/13" | OBSOLETE | The 9/9 and 11/11 figures are historical V21-rebuild entries made before the 36-agent migration added five gates and two project-verifier checks. SESSION_LOG.md:353 (later entry) already records 14/14, and this baseline measured 14/14 gates and project verifier 13/13. The older lines are append-only history, not the current claim, but are misleading if read out of order. |

## Gate-mutation findings

See gate-mutation-report.md. All 14 gates were seeded and detected (each returned exit 1 with the fault).

## Assumptions

- doctor was run against the repo `.opencode` payload (read-only) rather than the live user profile, to honour the no-live-profile constraint.
- Benchmarks use the deterministic task set; agent-execution tasks are honestly NOT_RUN.
