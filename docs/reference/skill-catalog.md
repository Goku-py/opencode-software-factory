> **V21 update (2026-12-21):** `config/skills.inventory.json` is the machine-readable authority (80 entries: 10 repo-owned CORE skills, 17 pinned motion skills, 53 user-inherited). V21 adds the repo-owned `product-specification` and `project-verification` skills; see [v21](../architecture/v21.md). The V19 audit below is retained as history.

# V19 Canonical Skill Catalog, Source Audit & Deduplication (Phase 5)

Status date: 2026-12-16. Statuses: PLANNED · CREATED (repo-local, unproven) · DISCOVERED (registered/visible to agents) ·
LOADED (actually loaded via skill tool in a session) · FUNCTIONAL (loaded + representative task executed + director-verified) ·
BLOCKED · NOT_TESTED. A skill existing as a file is never claimed FUNCTIONAL.

## 1. Upstream source audit (verified via GitHub API/webfetch, 2026-12-16)

Audit method (director-attested, Step-10 review M3): HEAD SHAs + license keys from GitHub API
(`search_repositories`/`list_commits`) executed by the director session 2026-12-16; cursor per-plugin MIT verified by
reading `advisor/LICENSE`; vercel-labs absence-of-LICENSE by failed file fetch. Independent corroboration exists only
for obra/superpowers (research-scientist webfetch audit - confirms
MIT/`.opencode`/skill presence, no SHA exposed). Other rows are director-attested API readings, reproducible only by
re-querying GitHub (HEADs drift; pins below are the audited values).

| Source | URL | HEAD commit (audited) | License | Entry points | Platforms / OpenCode | Disposition |
|---|---|---|---|---|---|---|
| Matt Pocock | https://github.com/mattpocock/skills | `4cf254eb8ad1036500595515332f8b3030c25cce` (2026-12-15) | MIT | `skills/{engineering,productivity,deprecated,in-progress,misc}/<name>/` | `.agents` convention (generic agent-skills); no OpenCode-specific dir observed | REFERENCE (concepts compared; nothing copied — existing globals already cover overlapping capabilities with local evidence) |
| Lauren Tan / Poteto (Cursor) | https://github.com/cursor/plugins | `65f7ce609b20660d4aee5dd5bd748df433459a0c` (2026-12-16) | MIT per-plugin (verified `advisor/LICENSE`, Cursor ©2026) | `<plugin>/skills/<name>/` per plugin dir | Cursor + Claude plugin formats (`.cursor-plugin`, `.claude-plugin`); OpenCode indirect via shared SKILL.md convention | REFERENCE ONLY (plugin packaging differs; no component adopted) |
| Jesse Vincent (Obra) | https://github.com/obra/superpowers | `522986dabe61efd8bee711a6ffe30df679cf6195` (2026-12-12, v7.1.0) | MIT | `skills/<name>/SKILL.md` (systematic-debugging, verification-before-completion, using-git-worktrees, dispatching-parallel-agents, subagent-driven-development, writing-plans…) | Multi-platform incl. **`.opencode` dir present** — strongest OpenCode compatibility of the five | REFERENCE + concept adaptation for `git-worktree-isolation` (original text, MIT noted; no text copied) |
| Addy Osmani | https://github.com/addyosmani/agent-skills | `57d90c8b288b6d87787e6451f24af6e095ef4488` (2026-12-03, v0.6.19) | MIT | `skills/<name>/` (spec-driven-development, api-and-interface-design, security-and-hardening, performance-optimization, test-driven-development…) | `.opencode` dir present; Claude/Codex/Gemini plugin dirs | REFERENCE (capability comparison; existing globals retained where proven) |
| Vercel Labs | https://github.com/vercel-labs/agent-skills | `18e8440f8e9eebe072fe1617bf19af957e942a97` (2026-12-11) | **No LICENSE file found** | `skills/<name>/` (react-best-practices, web-design-guidelines…) | Vercel/agent-skills.sh ecosystem | **REFERENCE ONLY — nothing copied** (no license = no reuse rights). React capability routed to existing global `modern-web-guidance` instead |

Runtime/dependencies: adopted components add **zero** runtime dependencies (all skills are markdown instructions;
the two repo-local skills have no scripts). No upstream code was executed during this audit (API/web reads only);
no packages installed.

## 2. Canonical capability catalog (25 targets → one canonical implementation each)

Existing global skills (user-provided, `~/.config/opencode/skills/`, 52 installed) are retained as canonical where
they already function in Phases 2–4 evidence — replacing a working capability with an unproven copy would violate
dedupe rule "do not silently replace working capability with less capable alternative (or unproven one)".

| # | Capability | Canonical V19 implementation | Upstream considered | Status |
|---|---|---|---|---|
| 1 | Requirements discovery | global `domain-modeling` (+ `interrogate` reference) | addy `interview-me`, `spec-driven-development` (ref) | DISCOVERED |
| 2 | Domain modeling | global `domain-modeling` | mattpocock engineering set (ref) | FUNCTIONAL (chief-architect explicit load + DOMAIN.md Phase 5; backend/ml/data usage Phase 4) |
| 3 | Specification writing | global `to-spec`/`implement-spec` + chief-architect ADR practice | addy `spec-driven-development` (ref) | FUNCTIONAL (Phase 4 ADR + AI_DESIGN artifacts) |
| 4 | Task decomposition | repo `factory-delegation` + global `engineering-workflow` (multi-phase playbook) | obra `writing-plans`, `subagent-driven-development` (ref) | FUNCTIONAL (Phases 2–4 DAGs) |
| 5 | Architecture analysis | global `architecture-improvement` + `codebase-design` | mattpocock (ref) | FUNCTIONAL (chief-architect Phase 4 ADR) |
| 6 | Codebase navigation | agent read/grep/glob tooling + `codebase-design` | — | FUNCTIONAL (all phases; tooling, no skill file needed) |
| 7 | Test-driven development | global `tdd` | obra/addy `test-driven-development` (ref; global canonical chosen, upstream not copied to avoid duplicate IDs) | FUNCTIONAL (Phase 2–4 test artifacts; Phase 5 explicit-load exercised via qa-lead routing — ml explicit-load NOT_TESTED) |
| 8 | Systematic debugging | global `diagnosing-bugs` | obra `systematic-debugging` (ref — near-duplicate; global retained) | FUNCTIONAL (qa-lead loaded + applied to AC-09 baseline→measurement Phase 5) |
| 9 | Code review | global `code-review` | cursor `pr-review-canvas` (ref) | FUNCTIONAL (principal-reviewer F5 + Step-9 reviews) |
| 10 | Verification before completion | global `prove-it-works` | obra `verification-before-completion` (ref) | FUNCTIONAL (director gates Phases 2–4; allowlisted to director Phase 5) |
| 11 | Parallel task execution | repo `factory-delegation` + global `swarm` (ref) | obra `dispatching-parallel-agents` (ref) | FUNCTIONAL (concurrency proofs Phases 2–4) |
| 12 | Git worktree isolation | **repo-created `git-worktree-isolation`** (original text; concept after obra `using-git-worktrees`, MIT) | obra (adapted-concept) | LOADED (director loaded by exact ID + applied read-only `git worktree list` check Phase 5; concurrent-writer worktree dispatch NOT_TESTED — worktrees unused while specialist trees are permission-disjoint in one checkout; FUNCTIONAL grade requires a dispatched worktree task) |
| 13 | Refactoring | global `unslop` (+ `codebase-design`) | addy `code-simplification` (ref) | DISCOVERED |
| 14 | Technical research | global `research` + `source-audit` | mattpocock (ref) | FUNCTIONAL (research-scientist Phase 4 + Phase 5 source-audit test) |
| 15 | Session handoff | global `session-handoff` | — | DISCOVERED |
| 16 | Engineering retrospective | global `retro` | — | DISCOVERED |
| 17 | Production readiness | global `release-checklist` | addy `shipping-and-launch` (ref) | FUNCTIONAL (platform-ops CI_PLAN + Phase 3 release gates) |
| 18 | React best practices | global `modern-web-guidance` (canonical; vercel `react-best-practices` REFERENCE-ONLY, no license — not copied) | vercel-labs (ref only) | LOADED (frontend-specialist loaded Phase 5; its npx search workflow NOT_EXECUTED under shell deny — content guidance NOT_TESTED) |
| 19 | Security review | global `security-review` + `threat-model` + `privacy-review` | addy `security-and-hardening` (ref) | FUNCTIONAL (security-officer Phase 4 + principal reviews) |
| 20 | Database migration safety | **repo-created `database-migration-safety`** (original; no global skill existed) | addy `deprecation-and-migration` (ref) | FUNCTIONAL (backend-specialist loaded exact ID + produced MIGRATION_SAFETY.md review Phase 5; execution gates NOT_TESTED by design) |
| 21 | ML experimentation | global `tdd`+`domain-modeling` applied in ml/ (no dedicated ML skill exists upstream in audited sets) | — | FUNCTIONAL (ml-scientist experiment ×2 + director rerun) |
| 22 | ML model evaluation | ml-scientist practice + `benchmark-checklist` (ref) | — | PARTIAL (single-split metrics; CV/CIs NOT_TESTED — model card honest) |
| 23 | LLM/RAG evaluation | ai-systems-architect eval design (AI_DESIGN §7 golden cases) | — | CREATED-as-design (design artifact only; runtime eval NOT_TESTED) |
| 24 | Data quality validation | data-pipeline-engineer schema validation practice | — | FUNCTIONAL (pipeline run: 6 valid/2 rejected with reasons) |
| 25 | Performance profiling | global `benchmark-checklist` + `diagnosing-bugs` | addy `performance-optimization` (ref) | FUNCTIONAL (perf baseline ×2 runs, variance reported) |
| 26 | System design | **repo-created `system-design`** (requirements→workloads/failures→simplest-first→trade-offs→ADR→measured assumptions; anti-premature-distribution) | Eric Tech lesson principles (educational ref); obra writing-plans (ref) | FUNCTIONAL (chief-architect ADR-0001: premature microservices/sharding/cache/Kafka REJECTED with triggers; SCENARIOS.md S1–S7) |
| 27 | Reliability engineering | **repo-created `reliability-engineering`** (failure-mode inventory, timeouts, bounded retries+idempotency, degradation, bounds, user-impact monitoring, rehearsed rollback) | standard SRE practice (ref) | FUNCTIONAL (platform-ops RELIABILITY.md; fault-injection F-1…F-11 NOT_TESTED) |
| 28 | Database engineering | **repo-created `database-engineering`** (selection by relationships/transactions/consistency/query patterns/scalability/ops; justified cache/queue/replica/sharding only) | addy `api-and-interface-design` (ref) | FUNCTIONAL (backend DB_SELECTION.md: embedded SQLite chosen, sharded/NoSQL/cache/queue/replicas rejected with reasons) |
| 29 | Feature map / statechart | **repo-created `feature-map-statechart`** (documentary; invariants linked to executable checks) | cursor/pstack `statechart` EVALUATED — TLA+/Lean formal tool (TLC/Java, Lean 4.34.1 pins), NOT adopted; concept reference only | FUNCTIONAL (chief FEATURE_MAP.md: 9 invariants, 3 NOT_TESTED-gap, 6 PARTIAL links) |
| 30 | Architecture enforcement + verification artifacts | repo scripts `validate.py` / `verify.py` + `tests/` regression suites + `docs/engineering/verification.md` | pstack `create-verification-skill`/`maintain-verification-skill` (ref: project-specific verification scripts as gates) | FUNCTIONAL (positive PASS + mutated-negative FAIL executed; records in `evidence/SESSION_LOG.md`) |
| 31 | Autonomy ladder, issue dedupe, recall | `docs/architecture/autonomy-levels.md` (L0–L4 testable) + repo `recall` skill (adapted from pstack recall concept; repo-record based, no transcript mining) + `tests/issue_dedupe.py` | pstack `recall` (adapted-concept, MIT) | FUNCTIONAL (dedupe: director-executed positive 3/2/1 exact + mutated negative merges-variants/keeps-distinct/flags-INVALID; autonomy probes denied verbatim; recall LOADED by director + applied to this session's pickup reconciliation — full multi-session pickup cycle NOT_TESTED) |
| 32 | Codebase gardening (bounded) | `validate.py` secret scan + repo hygiene checks - **report-only, no auto-rewrite** | pstack principle-fix-root-causes (ref) | FUNCTIONAL (report-only gates; fixes dispatched to owners) |

Count honesty: 32 rows cataloged (25 Phase-5 targets + 7 deterministic/trust/system-design additions rows 26–32); FUNCTIONAL claims rest on cited phase evidence, not file existence. **Grading caveat (review M2):** FUNCTIONAL for rows whose canonical implementation is a *global* skill means functional in the author's merged environment (global library present); in a payload-only clean install those skills are absent (agent DISCOVERED, skill UNAVAILABLE) until the user installs a skill library — the bundled release carries only the 8 repo-local skills.
Capabilities 1, 13, 15, 16 remain DISCOVERED (present + routable, no dedicated live-load task this phase); 18 is LOADED-only.
Status enum note (review M1): rows 22–24 use PARTIAL / design-artifact grades — they name accountable practices/roles, not routable skill files; "one canonical implementation" for those rows means one accountable owner + method, not a SKILL.md. Row 22's canonical is ml-scientist practice (benchmark-checklist is performance-engineer's, not routed to ml).

## 3. Deduplication decisions (summary)

- **tdd:** global `tdd` canonical; obra/addy same-name skills NOT copied (duplicate ID collision + unproven locally).
- **systematic debugging:** global `diagnosing-bugs` canonical over obra `systematic-debugging` (equivalent intent; global already routed).
- **verification-before-completion:** global `prove-it-works` canonical over obra same-capability skill.
- **React:** modern-web-guidance canonical; vercel skill reference-only (no license) — capability covered without copying.
- **Spec/planning:** repo `factory-delegation` + global `engineering-workflow`/`to-spec` canonical; addy spec-driven + obra writing-plans reference-only.
- **Migration safety:** gap in global set → one new repo skill authored (not copied from addy deprecation-and-migration, which is broader release-deprecation guidance).
- **Worktree isolation:** gap → one new repo skill (concept after obra, original text).
- No skill was deleted from the global library (user-owned, outside repo); dedupe operates on routing/allowlist + catalog canonicity inside V19.

## 4. Lazy loading & routing

Skills are advertised by ID/description only; specialists load via `skill` tool on task demand. Allowlist enforcement:
specialists are covered by the blanket `("*","*","deny")` first rule with explicit per-skill allows after it (director additionally has an explicit `(skill,"*",deny)` triple) — exact-set validated, format-count checked. Repo skills use
`opencode/autoinvoke: false` (loadable by exact ID, not advertised) — same pattern as `factory-delegation`; validator enforces autoinvoke+name↔dir for every repo skill.
Full agent→skill matrix: `docs/architecture/agent-capabilities.md`. Skill instructions never expand permissions:
exact-set permission denies are evaluated by the runtime regardless of skill text (live-probed Phase 5: qa/ml shell attempts denied while skills loaded/loaded-context).
