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

## Why `engineering-manager` is still visible in this repo (Phase 6 audit, 2026-12-16)

Exact source: `~/.config/opencode/agents/engineering-manager.md` (V18 **global** agents dir; SHA-256
`791C784B…14A5` — identical to the Phase 0 baseline; untouched). OpenCode loads global agents for every project,
so `opencode debug agents` inside this repo lists 36 agents in total (measured): the 15 V19 repo agents, the
global V18 agent set (incl. `engineering-manager`, `mode: primary`), and built-ins incl. hidden
`compaction`/`title`/`summary` (breakdown arithmetic is approximate — totals overlap/shadowing make naive sums unreliable; the measured total is 36).

Visibility vs function:
- **Visible:** yes — global agents are always discovered (no verified project-level hide mechanism in consulted docs).
- **Selectable:** yes — a user can pick `engineering-manager` in the agent picker even inside this repo.
- **Default in V19:** no — merged config order is global `opencode.json` (`default_agent: engineering-manager`)
  then project `.opencode/opencode.jsonc` (`default_agent: factory-director`); project wins. This session itself
  runs as `factory-director` (evidenced live by director permission denies applying to its shell/edit tools).
- **Acting as V19 orchestrator:** no — director subagent allowlist contains only the 14 V19 specialists
  (exact-set validated); `engineering-manager` is not launchable as a subagent (primary-mode barrier probed
  Phase 3: "cannot run as a subagent") and no V19 agent file delegates to it (sole mention within `.opencode/` is the retirement note
  in `factory-director.md`). Exactly one primary exists *in the V19 repo agent set* (validator-asserted);
  the global manager is inherited, dormant-by-default inside V19-project sessions, still default outside them.

## Final-install migration (prepared, NOT executed — requires explicit user authorization)

The authoritative procedure, compatibility matrix, exact Windows commands, security controls, and rollback steps are
in **`docs/MIGRATION.md`** (contract: `fixtures/phase4/architecture/MIGRATION_CONTRACT.md`, assertions A-M1..A-M25).
Summary of the merge path:

1. Snapshot global config: `python scripts/backup-config.py --source %USERPROFILE%\.config\opencode --dest <outside-repo>` (private hash-only manifest; no content copies) **plus** a private byte-for-byte copy outside source control (the only credential-bearing copy; never committed/logged).
2. Rehearse in an isolated sandbox first (director manual rehearsal completed in Phase 12; the A-M1..A-M25 executable QA harness is BLOCKED by specialist usage limits, not a passing gate). Live global config stays untouched.
3. Archive the V18 `agents/performance-engineer.md` collision to `retired/performance-engineer.v18.md` (hash-verified), then install: `python scripts/install.py --target %USERPROFILE%\.config\opencode` (never overwrites `opencode.json` — writes `factory-opencode.snippet.jsonc`).
4. Merge snippet with `python scripts/merge-config.py --target %USERPROFILE%\.config\opencode --dry-run` then `--apply` — sets `default_agent: factory-director`, unions `permissions` (preserves the existing 3 entries incl. `external_directory: ask`), preserves `mcp`/`plugins`/`permission`/`$schema`, adds no `model`/`variant`.
5. Verify: `python scripts/doctor.py --target %USERPROFILE%\.config\opencode --profile merge --phase pre-retirement --baseline <manifest.json>` exits 0; fresh-process discovery shows the 15 V19 agents with `factory-director` default; MCP names unchanged; `python scripts/validate.py --agents-live`.
6. Legacy manager retirement is a **separate user-approved stage**: move `agents/engineering-manager.md` to `retired/engineering-manager.md` (move, never delete), then re-run doctor with `--phase post-retirement`.
7. Rollback: `scripts/rollback.py --target %USERPROFILE%\.config\opencode --backup <stamp>` **plus** restore `opencode.json` from the private byte copy (hash-verified against the Stage 0 manifest) **plus** restore moved V18 files and remove `retired/` if absent at baseline; re-hash against `docs/BASELINE.md`.
