---
name: database-engineering
description: Select and evolve databases by data relationships, transactions, consistency, query patterns, scalability and operations; justify caching/queues/replicas/sharding; document transaction and concurrency guarantees. Load before database selection or major schema/topology changes.
metadata:
  opencode/autoinvoke: false
---

# Database Engineering

Original V19 skill (general engineering practice; complements `database-migration-safety` for change execution). See docs/reference/skill-catalog.md.

## When to load
Choosing a database/engine, changing consistency or transaction requirements, adding caches/replicas/shards/queues, or revising schema relationships at scale.

## Procedure
1. **Model the data first.** Entities, relationships (1:1/1:N/M:N), invariants, access patterns (read/write ratio, query shapes, hot paths). Engine choice follows the model, never precedes it.
2. **State transaction/consistency needs.** Atomicity scope, isolation level actually required, read-your-writes needs, tolerance for staleness — per use case, not globally. Stronger guarantees than needed cost performance/availability; weaker ones cost correctness. Choose deliberately.
3. **Select by fit + operations.** scoring criteria: relationship/query fit, transaction support, consistency options, scaling path (vertical → read replicas → partitioning/sharding, in that order of operational cost), backup/HA story, team operability, cost. Document the runner-up and why it lost.
4. **Caching only with invalidation design.** Name the cached data, TTL/invalidation trigger, stampede behavior, and what stale reads break. Cache is an optimization with a correctness budget, not a default layer.
5. **Queues only with delivery semantics.** At-least-once vs at-most-once, ordering needs, idempotent consumers, dead-letter handling, backpressure limits. No queue without a consumer contract.
6. **Replicas/sharding only when measured.** Horizontal scaling requires measured bottleneck (CPU/io/connections), a sharding key matching query patterns, and cross-shard query answers. Premature sharding is an anti-pattern: it trades simple transactions for distributed ones.
7. **Document guarantees.** Isolation, durability, consistency model, failover behavior, backup/restore evidence — written where implementers will read them (ADR/contract), with NOT_TESTED labels on unverified claims.
8. **Concurrency correctness.** Unique constraints and transactions enforce invariants in the database, not only in application code checked racily. Test concurrent writers on disposable copies.

## Hard rules
- No denormalization, sharding, or polyglot persistence without a measured requirement recorded in an ADR.
- Application-level checks never substitute for database constraints on invariants that matter.
- Schema evolution follows `database-migration-safety` (expand/backfill/contract); this skill governs selection/topology, that one governs change execution.
