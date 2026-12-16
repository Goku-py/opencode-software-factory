---
name: system-design
description: Design substantial systems from requirements — functional/nonfunctional requirements, workloads and failure conditions, simplest viable architecture, explicit trade-off comparison, ADRs, and measured assumption-testing. Load before proposing architecture for substantial features.
metadata:
  opencode/autoinvoke: false
---

# System Design

Original V19 skill, distilled from general system-design engineering practice (transcript material treated as educational reference, not authority). Use with `architecture-improvement`/`codebase-design` skills; this skill governs the *process* of substantial design decisions.

## When to load
Any substantial architecture decision: new service boundaries, data model changes with scale implications, caching/queues/replicas/sharding proposals, deployment topology changes.

## Procedure
1. **Requirements first.** Functional requirements (what it must do) and nonfunctional requirements (latency, throughput, availability, consistency, durability, cost — quantified where the decision depends on them). State assumptions explicitly; unknown numbers are labeled assumptions, never invented facts.
2. **Workloads and failure conditions.** Expected load shapes (read/write mix, peak vs average, growth), and how each component fails (crash, timeout, partial outage, corrupt input, dependency loss). Design for the failures you listed, not generic resilience theater.
3. **Simplest viable architecture first.** Start with the smallest design satisfying requirements (monolith before services, single node before replication, synchronous before queues). Complexity must be *earned* by a requirement it provably meets.
4. **Compare alternatives with trade-offs.** At least two viable options scored against the requirements from step 1: consistency guarantees, operational cost, failure blast radius, team/tooling fit. "Industry standard does X" is not a trade-off argument.
5. **Data decisions explicitly.** Database/engine selection by data relationships, transaction needs, consistency model, query patterns, scalability path, and operability (see `database-engineering`); caching/queues/replicas/sharding only with a named bottleneck they relieve.
6. **Record the decision (ADR).** Context, options, decision, consequences, and what would change the decision (revisit triggers). File under the architecture owner's tree.
7. **Define operability upfront.** Failure recovery, monitoring signals/alerts tied to requirements, deployment strategy, rollback path — designed now, not bolted on.
8. **Test critical assumptions measurably.** Load/spike/prototype the riskiest assumption before committing; record numbers, not opinions. Unmeasured assumptions stay labeled.

## Hard rules
- No premature microservices/distributed infrastructure: each split must name the requirement forcing it.
- No technology selection by fashion; every component traces to a requirement from step 1.
- If requirements cannot be quantified enough to decide, the deliverable is the missing measurements/prototype plan — not a guessed architecture.
