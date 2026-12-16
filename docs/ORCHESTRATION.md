# Orchestration Consolidation (Phase 3, Step 2)

## Decision

`factory-director` is the **sole primary agent in V19**. The V18 `engineering-manager` role is retired
*within V19 scope* — its useful behaviors were merged into `factory-director` (below), its conflicting rule
removed. **V18 global configuration is untouched** (byte-for-byte verified by hash in `docs/BASELINE.md`);
the global manager remains the default *outside this repo* until a separately authorized global-install decision.
Within any session whose project config loads `.opencode/opencode.jsonc`, `default_agent: factory-director` applies
(verified mechanism: `opencode debug config` shows project config merged after global).

Limitation (honest): OpenCode has no verified project-level "hide this global agent" field in the docs consulted
Phase 0, so retirement is enforced by (a) project `default_agent`, (b) repo `AGENTS.md`, (c) exactly-one-primary
repo agent set asserted by `scripts/validate.py`, (d) this document. It does **not** delete/disable V18.

## Responsibility map: engineering-manager → factory-director

| V18 engineering-manager responsibility | Disposition in V19 |
|---|---|
| Classify work, select task playbook; load `engineering-workflow` skill (explicit-only) | **Merged** — director workflow §Routing; `engineering-workflow` skill allowlisted |
| Inspect repo, establish baseline before judging | **Merged** — workflow steps 1/8 (evidence before claims) |
| Acceptance criteria + dependency-aware task graph; one owner per surface | **Merged** — workflow §5 DAG |
| Implement small changes directly; delegate only when payoff (parallelism/expertise) | **RETIRED (conflict)** — replaced: trivial direct OK; *substantial specialist-owned work must delegate*; exceptions recorded in `evidence/DELEGATION_EXCEPTIONS.md`. The old rule let the manager absorb all work compliantly; that failure mode is the reason V19 exists |
| "May spawn only named specialists in V18 package; depth 1" | **Merged + enforced** — subagent allowlist permission (frontend/backend specialists + `senior-reviewer` for verification); specialists subagent-denied |
| Integration loop + final acceptance ownership | **Merged** — workflow §8–9 |
| Independent review before acceptance | **Strengthened** — director must launch `senior-reviewer` for substantial/risky work; Critical/High findings block acceptance |
| Decision record (goal/evidence/assumptions/options/decision/risks/verification) | **Merged** — §Decision record |
| 12 engineering operating principles (outcome-first, no fictional certainty, minimal surface, explicit risk boundaries…) | **Merged in substance** — workflow + report rules; verbatim duplication avoided (one definition of orchestration in V19) |
| Keep user informed of material decisions/blockers | **Merged** — workflow §11 |
| Handoff contract format | **Merged** — report requirements (§11) |
| Preferred-skills list (17 skills) | **Retired as a list** — director allowlists only `factory-delegation` + `engineering-workflow`; specialists load task skills lazily per manifest (no skill sprawl, no duplicate controllers) |

## Domain → owner map (director classification input)

| Domain | V19 owner today | Status |
|---|---|---|
| Frontend implementation/UI | `frontend-specialist` | ACTIVE |
| Backend/API/services | `backend-specialist` | ACTIVE |
| Independent review/verification | `senior-reviewer` (global V18 agent, read-only) | ACTIVE (verification only) |
| Design, data/AI/ML, analytics, platform/infra, security eng., quality eng., research, product, release, performance, architecture, technical writing | — | NOT ACTIVATED (see `docs/AGENT_CAPABILITY_MANIFEST.md`); director reports BLOCKED for substantial work in these domains instead of absorbing it |

## Enforcement verified in repo

- `.opencode/agents/`: exactly one `mode: primary` (`factory-director`); specialists are `mode: subagent` + `subagent` deny `*` (validate.py asserts both, semantically).
- `.opencode/opencode.jsonc`: `default_agent: factory-director`, no `model`, no MCP duplication.
- No `engineering-manager` agent file exists in this repo (validate.py asserts).
- Director cannot launch non-allowlisted agents (deny `*` first, specific allows after; evaluated last-match-wins per rule with any-deny precedence for multi-resource ops, per OpenCode docs). Live-tested Phase 3: launching built-in `explore` → `Permission denied: subagent`.
- **Honest limits (review H5):** director edit/shell denies are scoped to the *fixture* specialist trees; outside them the director is broadly trusted, and the exceptions log is self-reported (validator checks its existence/format, not its completeness against git history). preventing director absorption of substantial work in arbitrary future trees requires per-project tree-scoped permissions at activation time — specified in the manifest gate, not yet runtime-enforced generally. Duplicate-session commits are governed procedurally (single-integration-owner rule in factory-director.md), not by a runtime git-commit deny (the owning director session legitimately commits; push is denied).
