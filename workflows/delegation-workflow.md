# Delegation Workflow (Phase 2 definition)

1. **Intake & classify** — complexity (trivial/small/substantial) × risk (data/security/irreversible/blast-radius).
2. **Contract** — if ≥2 owners must agree, director writes the shared contract first. No contract → no parallel delegation.
3. **DAG** — task → single owner → owned paths → dependencies → acceptance check. Ready frontier = dependencies met.
4. **Launch frontier together** — one step, parallel subagent calls, disjoint write scopes. Trivial tasks bypass delegation.
5. **Specialist logs** — each writes `DELEGATION_LOG.md` (ISO timestamps, files, checks+exit codes, blockers verbatim).
6. **Director verifies** — reads actual outputs, runs integration tests, checks timestamp overlap + out-of-scope writes.
7. **Failure path** — record → one narrower retry/reassignment → BLOCKED/FAIL. Never fake success; never absorb-and-claim-delegation.
8. **Report** — per-item PASS/FAIL/BLOCKED/NOT_TESTED with session IDs, log paths, commands, exit codes.

Runtime backstops (permissions in `.opencode/agents/*.md`): director subagent allowlist; director edit-deny on
specialist trees; specialists edit-scoped to own tree and subagent-denied; project config denies `git push`.
Machine-checkable version of this workflow: `.opencode/skills/factory-delegation/SKILL.md` + `scripts/validate.py`.
