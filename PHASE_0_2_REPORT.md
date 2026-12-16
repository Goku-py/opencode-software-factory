# OpenCode Software Factory V19 — Phase 0–2 Report

Date: 2026-12-16 · Machine: OpenCode v2.5.1, Node v26.15.0, Python 3.14.10, Git 2.56.1
Stop condition honored: **stopped after Phase 2 verification.** No global install, no remote push, no remaining agents installed.

## Verdict summary

| # | Acceptance item | Result | Evidence (short) |
|---|---|---|---|
| 1 | Factory Director creates real specialist child sessions | **PASS** | CLI `factory-director` session `ses_d82e69158ffe1c8l7oGQHFLoOw` launched `frontend-specialist` child `ses_d82e66fa1ffeKnjG1f2lIrDucV`, waited, verified output. Plus two concurrent specialist sessions in the bootstrap session (below). |
| 2 | Frontend Specialist receives UI task | **PASS** | Session `ses_d82e7c42affe13N492z2AlKmqx`; delivered `frontend/index.html` + log |
| 3 | Backend Specialist receives API task | **PASS** | Session `ses_d82e7c429ffe1kClXIIKC72H0a`; delivered `backend/server.mjs` + log |
| 4 | Concurrent execution after contract established | **PASS** | Contract written before launch; both launched in one step; logs: both start `2026-12-16T04:24:34Z`, backend end `04:25:08Z`, frontend end `04:25:11Z` (full overlap) |
| 5 | Writable work isolated appropriately | **PASS** | Disjoint trees verified by listing; V19 agents permission-scope edits (frontend↔backend deny); CLI check: new `frontend-specialist` wrote only its scoped file |
| 6 | Director collects actual results | **PASS** | Director read both DELEGATION_LOGs + fixture tree, did not rely on claims |
| 7 | Integration tests pass | **PASS** | `python tests/integration_test.py` → 11/11 checks PASS, exit 0 (director-run, fresh server) |
| 8 | Failed specialists handled correctly | **PASS (detection+procedure) / NOT_TESTED (live injection)** | Procedure in skill/workflow/agent prompts (record → 1 narrower retry → BLOCKED/FAIL, never fake success). Failure *detection* exercised: dead-base run exits 1 with FAIL printed. No live specialist failure was injected. |
| 9 | No unauthorized filesystem/remote changes | **PASS** | Live global config SHA-256 identical before/after (below); git local-only, no remote, no push; sandbox install test cleaned up |

Exact-combination caveat: the *concurrent pair* ran under the V18-registered specialist names
(`frontend-engineer`/`backend-engineer`, this session's registry predates the project agents) acting under the
V19 specialist contracts; the *new V19 agent names* were proven at runtime via the CLI `factory-director` →
`frontend-specialist` delegation (single task). Concurrent-pair-under-new-names was **NOT_TESTED** as one exact
combination — its two components (new-name delegation; concurrent background children) are each PASS.

## Phase 0 — Safety and baseline (detail: docs/BASELINE.md)

- Global config inventoried: `default_agent: engineering-manager`, 9 MCP servers all connected, plugin `opencode-supermemory`, 14 agents, 52 skills, **no `model` field** (user selection preserved throughout; CLI check inherited `muse-ember-1.1-free`).
- Docs verified via Firecrawl against opencode.ai/docs (agents/permissions/skills/config).
- `Opencode setup.md` (V18): not found in bounded search — V18 taken from live config itself.
- Secret-safe snapshot: `backups/baseline-20261216-095507/` (336 files hashed, redacted copies; gitignored). Live config never modified.
- Baseline failure mode (by inspection, `docs/BASELINE.md`): V18 manager may implement everything itself — prompt permits it, no runtime backstop, no factory-director existed. V19 fix is structural (permission allowlist + edit-denies), not prose-only.
- Live-config integrity after all Phase 0–2 work: `opencode.json` `8012B040…DF46A`, `AGENTS.md` `B3949D11…A60`, `cli.json` `94376C84…B31` — **identical to baseline**.

## Phase 1 — Repository foundation

Created in `opencode-software-factory/` (own `git init -b main`, local only, **not published**):
concise `AGENTS.md`; `.opencode/agents/` (3 agents); lazy skill `.opencode/skills/factory-delegation/` (`autoinvoke: false`);
`workflows/delegation-workflow.md`; project permissions in `.opencode/opencode.jsonc` (deny `git push`, ask on `.env` reads/deploy-flavored shell, no model, no MCP duplication);
`scripts/` validation + install/rollback/backup (Python core, `.ps1` + `.sh` wrappers); `docs/` (BASELINE/ARCHITECTURE/RECOVERY);
`.github/workflows/ci.yml` (validate + integration, ubuntu/windows); `.gitignore` (backups, env, node_modules).

Installer safety (sandbox-tested, `docs/RECOVERY.md`): dry-run changes nothing; pre-overwrite backup with SHA-256 manifest under
`.factory-backup/<ts>/`; existing `opencode.json` never overwritten (merge snippet instead); rollback restores hash-verified and removes added files.
Sandbox result: install ✓, config hash unchanged ✓, snippet written ✓, rollback verified ✓, old file restored hash-equal ✓, sandbox cleaned ✓.

## Phase 2 — Delegation prototype + acceptance fixture

DAG: `CONTRACT.md` (director) → {frontend, backend in parallel} → director integration test.
Contract: Node stdlib only; `GET /api/health`, `GET/POST /api/todos`, `POST /api/todos/:id/toggle`, contract error shapes; frontend same-origin relative fetch.

Specialist evidence:
- Backend (`ses_d82e7c429ffe1kClXIIKC72H0a`, 04:24:34Z→04:25:08Z): `node --check` exit 0; live curl checks all contract points; stderr empty; server stopped.
- Frontend (`ses_d82e7c42affe13N492z2AlKmqx`, 04:24:34Z→04:25:11Z): only 3 contracted `/api/` references; no external assets; loading/empty/error states; JS syntax OK exit 0; one intermediate quoting failure recorded honestly in its log.
- Director integration (independent re-run): **11/11 PASS, exit 0** — health, todos shape, create 201, empty-title 400, toggle, unknown-id 404, malformed-JSON 400, unknown-route 404, `GET /` serves frontend HTML referencing `/api/todos`.
- Negative run (`TODO_API_BASE=http://127.0.0.1:9`): FAIL printed, **exit 1** — failures are surfaced, not masked.
- CLI runtime check: `opencode run --agent factory-director --auto` → director launched new-name `frontend-specialist` (`ses_d82e66fa1ffeKnjG1f2lIrDucV`), waited for background job, read back `2026-12-16T04:26:04Z CLI-DELEGATION-OK`, reported PASS, exit 0. (Check file removed after recording; director itself is edit-denied on that tree.)
- Agent discovery: `opencode debug agents` in-repo lists all three new agents with permissions loaded; `opencode debug config` shows project `.opencode/opencode.jsonc` merged after global.

Runtime-level delegation checks implemented: director `subagent` allowlist (deny `*` → allow only the two specialists);
director `edit` deny on both specialist fixture trees; specialists `subagent` deny `*` + edit allow-own/deny-other;
project shell deny `git push *`. Caution: permission *patterns* for edit are path-based and should be re-verified with
`opencode debug agents` after any rename/move of the fixture trees (validate.py asserts the patterns are present).

## Checks run (exact)

- `opencode --version` → v2.5.1 · `opencode mcp list` → 9 connected · `opencode debug agents/config` → project agents+config merged
- `python tests/integration_test.py` → 11/11 PASS exit 0 · negative run → exit 1
- `python scripts/backup-config.py --source ~/.config/opencode --dest backups/baseline-20261216-095507` → 336 files hashed
- Sandbox install/rollback (install.py/rollback.py, seeded fake target) → all hash checks True, rollback verified
- `opencode run --agent factory-director --auto --title v19-cli-delegation-check …` → PASS exit 0 (session ids above)
- `python scripts/validate.py --agents-live` → **37/37 PASS, exit 0** (incl. live discovery of all 3 agents; first run exposed a Windows npm-shim subprocess bug in the validator itself, fixed via `cmd /c` shim handling and re-verified)

## NOT_TESTED / limitations (explicit)

- Concurrent pair under the *new* V19 agent names in one CLI session (components individually PASS).
- Live specialist-failure injection (procedure + detection PASS; injection itself NOT_TESTED).
- Browser/visual rendering of the fixture UI (verified statically + served-HTML; no browser screenshot).
- Unix `.sh` wrappers and CI workflow on real runners (defined, not executed; no remote push authorized).
- Global installation of V19 (by design — Phase 3 decision; sandbox mechanism PASS).
- Rollback against the *real* global config (would touch live config; sandbox-only per stop conditions).

## Risks

- Orchestrator overlap: global `engineering-manager` vs project `factory-director` — scoped apart for now, must be consolidated before any global install.
- Edit-permission path patterns are brittle to tree renames; validate.py guards presence, `debug agents` guards loading.
- Specialist shell `ask` rules can stall background children in interactive contexts; CLI check used `--auto` for the scripted run. Phase 3 should define per-agent shell allowlists for routine test commands.
- Parent repo at `D:/College/Me` has a dubious-ownership warning (unrelated to this repo; left untouched).

## Phase 3 recommendations

1. Decide orchestrator consolidation (retire/merge `engineering-manager` vs `factory-director`) before any global install; avoid two controllers.
2. Run the exact concurrent-pair test under new names via CLI/`factory-director`, plus one injected specialist failure (e.g. break contract in a copy) to close items 4/8 fully.
3. Add browser verification (render fixture, screenshot, a11y pass) and execute CI after authorized first push.
4. Install decision: sandbox-proven installer + backup → real global install only with explicit authorization; then re-hash + `debug agents` verification.
5. Add remaining specialists one at a time with the same permission pattern (allowlist delegation, tree-scoped edits, DELEGATION_LOG evidence); audit the 52 global skills for duplicates before promoting any into this repo.
6. Clean up legacy global artifacts (`.bak` files, duplicate `command/`+`commands/`) as a separately-authorized change.

**Milestone claim:** Phase 0–2 implemented and verified as itemized above — real specialist delegation and safe concurrent execution demonstrated. Production readiness is **not** claimed; global installation has not occurred.
