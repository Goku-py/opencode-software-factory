---
name: factory-delegation
description: Factory Director delegation protocol — classify, contract-first, launch the ready frontier concurrently, verify outcomes, handle specialist failure, and record concurrency evidence. Load when coordinating specialist subagents.
metadata:
  opencode/autoinvoke: false
---

# Factory Delegation Protocol

1. Classify complexity (trivial/small/substantial), risk, and domain. Trivial → do directly. Substantial/specialist-owned → delegate. (Director permissions: subagent allowlist = all 14 V19 specialists incl. principal-reviewer for verification; specialist fixture trees are edit-denied to the director. Unactivated domains are BLOCKED — the exceptions log never applies to them.)
2. Establish the shared contract before delegating interdependent work. Put it in the project repo (e.g. `docs/contracts/<name>.md`); reference its path in every delegation prompt.
3. Build a dependency DAG: task → owner → owned paths → dependencies → acceptance check. Ready frontier = tasks whose dependencies are met. **Dedupe before parallelizing (Trust Ladder):** group issues by root cause (`tests/issue_dedupe.py`); duplicates of one root cause get ONE owner/task carrying all member ids — only distinct root-cause groups are parallel candidates.
4. Launch all ready-frontier tasks in a single step (parallel subagent calls) so they execute concurrently in separate child sessions with disjoint write scopes.
5. Each specialist writes `DELEGATION_LOG.md` in its owned tree: ISO-8601 start/end timestamps, files changed, checks run + exit codes, blockers verbatim.
6. Director integrates: reads actual outputs, runs integration tests, checks timestamps overlap for concurrency claims, checks no out-of-scope files changed.
7. Specialist failure: record, one narrower retry or reassignment, then BLOCKED/FAIL. Never claim success for failed work; never hide a failure by doing substantial specialist work yourself and calling it delegation.
8. Report per acceptance item: PASS / FAIL / BLOCKED / NOT_TESTED with evidence pointers (session ids, log paths, command + exit code).
