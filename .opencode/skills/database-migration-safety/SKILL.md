---
name: database-migration-safety
description: Safe schema-change procedure — expand/backfill/contract, compatibility windows, rollback-first planning, and verification. Load before proposing or reviewing any database migration.
metadata:
  opencode/autoinvoke: false
---

# Database Migration Safety

Original V19 skill (inspired by migration-safety practices in MIT-licensed upstream collections; no upstream text copied — see docs/reference/skill-catalog.md).

## When to load
Any task that adds/removes/renames columns, tables, indexes, constraints, or backfills data. Load before writing the migration, not after.

## Procedure
1. **State the change and blast radius**: current schema (evidence: schema file/introspection, not memory), affected readers/writers, data volume, lock risk.
2. **Expand** first: add new structures alongside old; deploy code that reads/writes compatibly with both shapes. Never rename/drop in the same step as adding.
3. **Backfill** in resumable, idempotent batches; verify counts/checksums per batch; keep old data until verified.
4. **Contract** last, in a separate release: drop old structures only after all deployed code stopped using them (prove by grep/logs where feasible).
5. **Rollback plan before forward plan**: every step reversible or explicitly irreversible with data-loss statement; downgrade tested on a copy, never first-run in production.
6. **Verification gate**: migration runs on a disposable copy with production-like volume (or stated smaller), row counts before/after, constraint checks, query-plan sanity for new indexes, app smoke tests. Record exact commands + exit codes; unexecuted steps are NOT_TESTED.
7. **Destructive changes** (drop column/table, type narrowing, data deletion) require explicit human authorization via the Factory Director — present blast radius first, never self-approve.

## Hard rules
- No migration bundled with feature code in one irreversible step.
- No `python -c`/ad-hoc scripts against live data outside an executed, logged run.
- Secrets/credentials via environment references only; never paste connection strings into logs or artifacts.
