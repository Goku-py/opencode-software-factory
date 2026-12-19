---
name: reliability-engineering
description: Design and review for failure recovery, graceful degradation, timeouts/retries with budgets, monitoring tied to user impact, and safe deployment/rollback. Load when a change affects availability paths, retries, queues, caches, or recovery behavior.
metadata:
  opencode/autoinvoke: false
---

# Reliability Engineering

Original V19 skill (general engineering practice; see docs/reference/skill-catalog.md).

## When to load
Changes touching request paths, retries/timeouts, background jobs/queues, caches, failover, deployment, or recovery procedures. Also for post-incident reviews.

## Procedure
1. **Failure-mode inventory first.** For each dependency: how it fails (timeout, crash, slow, corrupt, overload), blast radius, and user-visible effect. No mechanisms before this list.
2. **Timeouts everywhere a wait exists**, sized from measured latency budgets, not guesses. A missing timeout is a bug found in review.
3. **Retries only with budgets**: bounded attempts, exponential backoff with jitter, idempotency keys where retries can duplicate effects. Retry storms are a failure mode — cap total retry load.
4. **Graceful degradation**: define what the user sees when a dependency is down (cached/stale reads, queued writes, feature shed) and what must never happen (silent data loss, corrupt state, unbounded queue growth).
5. **Backpressure and bounds**: every queue/buffer/cache has a size limit and a defined overflow behavior; unbounded growth is a defect.
6. **Monitoring tied to user impact**: signals = saturation, errors, latency percentiles vs budget, queue age — not vanity metrics. Alerts need an owner and a runbook link; an alert nobody acts on is noise to delete.
7. **Deployment/rollback safety**: reversible deploys, migration compatibility windows (see `database-migration-safety`), kill switches/feature flags for risky paths, rollback rehearsed on a copy before it is needed in anger.
8. **Verify by fault injection on disposable systems**: kill a dependency, delay it, fill its queue — record observed behavior vs designed behavior. Untested recovery paths are hypotheses, labeled NOT_TESTED.

## Hard rules
- No retries without idempotency analysis. No silent swallow-and-continue on data-path errors.
- No unbounded queues, retries, or timeouts-by-omission.
- Recovery procedures that were never rehearsed are documented as unproven (NOT_TESTED), never claimed ready.
