---
name: feature-map-statechart
description: Document user-visible features as a feature map with valid states, transitions, error/recovery paths, persistence behavior and invariants — each linked to executable verification. Load when specifying or reviewing stateful behavior.
metadata:
  opencode/autoinvoke: false
---

# Feature Map & Statechart (documentary)

Original V19 skill. Upstream evaluation (2026-12-16): cursor/plugins `pstack/skills/statechart` is a TLA+/Lean formal-verification visualizer requiring TLC/Java or Lean 4.34.1 toolchains — evaluated and **not adopted** (heavyweight, network installs); this skill captures its state-machine modeling idea in lightweight documentary form that links to executable tests instead of provers. See docs/reference/skill-catalog.md.

## When to load
Specifying or reviewing any feature with lifecycle states (create→active→done/archived, pending→paid/failed…), error/recovery paths, or persisted state.

## Deliverable shape (one artifact, in the architecture owner's tree)
1. **Feature inventory**: user-visible features, each with entry points (UI/API) and owner.
2. **Statechart**: entities/states (valid states only), transitions as a table (from-state, event/command, guard, to-state, side effects) — a Mermaid `stateDiagram` block may accompany the table, never replace it.
3. **Error & recovery conditions**: per transition — validation failures, conflicts, partial failures, retry/idempotency semantics, terminal states and their exits.
4. **Persistence behavior**: what survives restart/redeploy, where stored, migration/versioning notes (link `database-migration-safety` when schema changes).
5. **Invariants**: numbered statements (I-*) the system must always satisfy, each linked to the executable check that enforces it (integration test name, property check, or architecture check) — or explicitly marked NOT_TESTED with the gap stated.

## Rules
- Every transition in the table must trace to code/contract evidence (file:line) or be labeled PROPOSED.
- Invariants without a linked executable check are documentation debt: list them as open verification gaps, never as verified.
- Formal methods (TLA+/Lean/provers) only for justified high-risk invariants (money, safety, security cores) with scope/assumptions recorded — default is executable tests, not proofs.
- Keep the map current: behavior changes update the map in the same task, or the map is wrong — drift is a defect found in review.
