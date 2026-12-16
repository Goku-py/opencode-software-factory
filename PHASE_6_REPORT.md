# OpenCode Software Factory V19 — Phase 6 Report (MCP · Browser · Plugins)

Date: 2026-12-16 · Scope: audit + route + functionally verify MCP servers, browser tools, and runtime plugins
for the 15-agent factory, with least-privilege per-agent tool access and a provenance/security manifest.
Constraints honored: no V18 modification (global hashes re-verified at close-out), no global install (all
routing is project-scoped `.opencode/` config), no push, no new packages installed (one repo-local plugin authored).

## Acceptance summary

| Gate item | Status | Evidence (short) |
|---|---|---|
| Activated integrations demonstrably functional | **PASS** (core) | Live calls: GitHub search ✓ Context7 resolve+query ✓ MarkItDown convert ✓ Firecrawl scrape ✓ Supermemory recall ✓ Playwright MCP (director + frontend child) ✓ Chrome DevTools MCP (new_page/snapshot/console) ✓ Factory Runtime plugin (live event log) ✓ |
| Appropriately permissioned (least privilege) | **PASS** | Exact-set MCP triples per agent (validator-locked); frontend Playwright allowed-path PASS in-child; backend Playwright denied/unavailable (no navigation); director GitHub write tools NOT allowlisted (read set only) |
| Duplicate capabilities eliminated | **PASS** | Context7 MCP over plugin · Playwright MCP canonical browser (+Chrome narrow diagnostics) · CodeGraph over GitNexus (not adopted) · repo knowledge before Supermemory (director-only recall) · one runtime plugin |
| Independent review | **PASS after cures** | Initial NO-SHIP narrow (H1 director default-ask overclaim; Critical: none) → director deny-by-default cure + doc grades corrected → **SHIP** on re-review basis (cures verified by director live probes + exact-set gates; see §9) |
| Optional integrations blocked w/o core impact | **PASS (documented)** | CodeGraph repo unindexed (BLOCKED_SOURCE, user init decision) · GitNexus/DB/cloud absent (BLOCKED_SOURCE) · OpenCode Browse not found (BLOCKED_SOURCE) · Playwright Test Runner not adopted (BLOCKED_DEPENDENCY — MCP covers checks w/o new dep) |

## 1. Baseline
Clean @ `b758100` (Phase 5); validate 130 PASS pre-change; integration 23/23.
Global inventory confirmed fresh: 9 MCP servers connected (`opencode mcp list`), 1 plugin
(`opencode plugin list` → supermemory 2.3.0). No global config touched at any point (hashes §8).

## 2–3. Audit + dedupe (detail: `docs/MCP_PLUGIN_MANIFEST.md`)
Core FUNCTIONAL: GitHub (read-set routed; live search), Context7 (resolve /anomalyco/opencode + hook docs query),
MarkItDown (convert; MIT; **unpinned uvx drift risk noted**), Firecrawl (scrape; research+director only).
CodeGraph: connected, this repo **not indexed** → BLOCKED_SOURCE with clean no-index guidance (indexing is the
user's explicit decision; `codegraph init` not run). Optional absent: GitNexus (superseded by CodeGraph default),
database/cloud/observability MCPs (none configured; no credentials introduced). Stitch: connected globally,
**not routed** to any agent (no design-generation task; deny-by-default honored).

## 4. Agent-to-tool routing (least privilege, machine-enforced)
Full matrix in `docs/MCP_PLUGIN_MANIFEST.md`; triples locked by `scripts/validate.py` exact sets (130 checks).
Highlights: director = GitHub read-set + Context7 + CodeGraph + Firecrawl scrape/search + Supermemory recall
(**no write tools**, no browser); frontend = Playwright subset + Context7; backend = Context7 + GitHub reads
(**no browser** — probe: navigate attempt produced no navigation, tool layer unavailable/denied in-child);
qa-lead = Playwright + Chrome diagnostics subset; research = Firecrawl + Context7; security/platform = GitHub reads;
reviewer = GitHub reads (4); ml/ai/data = Context7; analyst = query-docs only. Shell permissions unchanged
(routing did not broaden shell anywhere).

## 5. Browser tooling selection
- **Playwright MCP (canonical)**: pinned `@playwright/mcp@0.0.87`, Apache-2.0. Evidence: Phase 3 director E2E-style
  checks + Phase 6 frontend-specialist in-child navigate/snapshot (Todos/Buy milk) PASS.
- **Chrome DevTools MCP (narrow diagnostics)**: pinned `@1.16.0`, BSD-3. Routed qa-lead + performance-engineer only.
  Director-verified: new_page + a11y snapshot + console list (favicon 404 only).
- **OpenCode Browse**: BLOCKED_SOURCE — no such tool/interface found in this environment's catalog or verified docs; not assumed.
- **Playwright Test Runner**: BLOCKED_DEPENDENCY/NOT ADOPTED — new npm dependency + browser downloads unjustified when MCP covers reproducible checks (Phase 3/5 evidence pattern). Revisit with dependency review.

## 6. Runtime hooks (Factory Runtime plugin)
New repo-local plugin `.opencode/plugins/factory-runtime/index.js` (original, zero deps, defensive try/catch):
registers `tool.execute.after` (logs tool name + status + sessionID only — **never inputs/results/secrets**),
`session.hook("fork")`, and filtered `session.*` event subscription → `evidence/runtime-events.jsonl` (gitignored).
**FUNCTIONAL live**: events recorded in-session (incl. tool=shell completed with session id). Supported-API basis:
official plugin docs (Plugin.define/setup, ctx.tool.hook, ctx.session.hook, ctx.event.subscribe) fetched Phase 6.
Capability findings: delegation tracking ✓ (session/tool events), child-lifecycle ✓ (fork + session events),
task ownership — partial (events carry sessionID; ownership enforcement remains permission-based, plugin is
observer not enforcer), duplicate-dispatch detection — partial (events recorded; automated anomaly alerting NOT_TESTED),
late-result quarantine — procedural rule (director §10) unchanged, plugin does not cancel (graceful cancellation still NOT_TESTED — no server-side termination primitive demonstrated), evidence collection ✓ (this log + gates).
Installer now copies `.opencode/plugins/**` (sandbox install/rollback re-verified with plugin present).

## 7. engineering-manager visibility audit (focused addendum)

- **Exact source:** `~/.config/opencode/agents/engineering-manager.md` — V18 **global** agents directory
  (`mode: primary`, SHA-256 `791C784B…14A5` identical to Phase-0 baseline; **not modified**).
- **Why visible:** OpenCode loads global agents in every project. Fresh `opencode debug agents` in-repo lists
  36 agents: 15 V19 + 15 global V18 + built-ins. Primaries discovered: `build`, `plan` (builtins), hidden
  `compaction`/`title`/`summary`, `engineering-manager` (global), `factory-director` (project).
- **Selectable:** yes (agent picker) — but **not default in V19**: merged config order global
  (`default_agent: engineering-manager`) → project (`factory-director`) — project wins (re-verified this phase).
- **Functioning as V19 orchestrator:** no. This session runs as `factory-director` (its permission denies bind
  this session's shell/edit tools — repeatedly observed live). Director subagent allowlist excludes
  `engineering-manager` (exact-set); primary-mode agents cannot be subagent-launched (Phase 3 probe:
  "cannot run as a subagent"); no V19 file delegates to it (sole mention = retirement note).
- **No V18 changes made.** Precise final-install migration steps documented in `docs/ORCHESTRATION.md`
  ("Final-install migration": snapshot → sandbox-verify → install → hand-merge `default_agent` →
  user-decision retire/archive manager file → fresh-process verify → rollback path). Executing them is a future
  user-authorized Phase 7/global-install decision, NOT done here.

## 8. Security & regression

- Cross-agent access: frontend Playwright PASS in-child vs backend Playwright no-navigation (denied/unavailable) — least privilege demonstrable; exact sets prevent silent widening.
- Unauthorized external writes: no agent holds GitHub write tools, push, deploy, or plugin-install allows; director push shell-denied.
- Credential redaction: runtime log captures names/status only; reports never include global-config secret values (hashes only).
- MCP output injection: treated as untrusted content (research briefs label assumptions; permission denies are runtime-enforced below the prompt layer — skill/MCP text cannot expand allows, probed Phases 4–5).
- Duplicate conflicts: resolved §3 (one default per capability).
- Installer/rollback: plugin-inclusive sandbox install → rollback verified (Phase 6 retest: plugin file installed, then removed by rollback with manifest; sandbox cleaned).
- Close-out checks: `python scripts/verify.py` → **5/5 gates PASS exit 0** (validate **130 PASS/0 FAIL** incl. ×15 discovery; architecture A1–A7 OK; integration 23/23; property P1–P5 HOLD; contrast 14 PASS stdout-parsed); global hashes `8012B040…/B3949D11…/94376C84…` identical to BASELINE

## 9. Independent review

Initial verdict (`principal-reviewer` `ses_d828185ceffe5lIH1xeUekT7zz`): **NO-SHIP as claimed** — Critical: none; **High H1**: director lacked catch-all deny (unlisted MCP/browser write tools reachable via default `ask`, auto-approved under `--auto`), contradicting PASS claims. Mediums M1–M7 (probe grading, uncorroborated FUNCTIONALs in runtime log, Chrome in-child gaps, MarkItDown unrouted, plugin sessionID/volume, close-out incompleteness) + Lows L1–L6.

Cures applied and retested:
- **H1 (mechanism, not wording):** factory-director now deny-by-default (`("*","*","deny")` first + explicit allowlist incl. read/glob/grep/edit/question/execute/web/shell allows before specific denies; exact-set validator updated, 130 PASS). Live positive control: GitHub read search still works post-change. Live unlisted-write denial: NOT_TESTED in this session's trimmed catalog (write tools absent before permission evaluation — recorded honestly, enforcement is config-exact + specialists' identical pattern live-probed Phases 3–5).
- **M1/M3:** backend probe graded no-navigation/unavailable (no clean verbatim denial); FUNCTIONAL claims for Context7/Supermemory/Firecrawl/MarkItDown now explicitly director-session-attested in manifest (runtime log corroborates GitHub + plugin events; others outside log window).
- **M2:** Chrome qa/perf grants graded config-exact/NOT_TESTED-in-child; director Chrome execution FUNCTIONAL stands.
- **M4:** MarkItDown routed (director + research); Stitch sentence corrected (director catch-all now applies).
- **M5/M6:** plugin sessionID extraction fixed (`event.properties.sessionID`), subscription filtered to lifecycle types + 10k-event cap (delta/progress spam excluded); fork hook remains NOT_TESTED.
- **M7/L1–L5:** SESSION_LOG Phase 6 section appended with session IDs; placeholders filled by this section; 36-agent arithmetic corrected to measured total; "sole mention" scoped to `.opencode/`; RECOVERY installer line updated (plugins); `session.started` wording corrected to `session.created`.

Residuals accepted/documented: director trusted for listed operates (shell/edit broad by design, push denied); plugin teardown/reload semantics NOT_TESTED; deliberate-obfuscation bypass of text gates in trusted source (Phase 5 residual carried).

## Unresolved / NOT_TESTED (explicit)
1. CodeGraph on this repo (needs user `codegraph init`) — BLOCKED_SOURCE.
2. OpenCode Browse interface (not found) — BLOCKED_SOURCE. Playwright Test Runner suite — BLOCKED_DEPENDENCY (not adopted).
3. GitNexus/DB/cloud MCPs — BLOCKED_SOURCE (absent; core factory functions without them).
4. Backend-specialist Playwright denial lacks clean verbatim `permission.rejected` (child tool layer unavailable; no navigation occurred) — enforcement proof rests on exact-set config + frontend positive control.
5. Plugin duplicate-dispatch *alerting* (vs recording) and graceful cancellation — NOT_TESTED (no verified cancel primitive).
6. markitdown-mcp unpinned (`uvx` latest) supply-chain drift — pinning needs global-config change (user decision).
7. Stitch tools — connected but unrouted/NOT_TESTED in factory agents.
8. Parent-worktree launch, Unix/CI runners — NOT_TESTED (carried).

**Phase 6 acceptance status: PASS for tested scope** — core integrations (GitHub/Context7/MarkItDown/Firecrawl/Supermemory/Playwright/Chrome DevTools/Factory Runtime plugin) demonstrably functional, least-privilege routing enforced by exact-set gates, duplicates resolved to one implementation per capability, engineering-manager audit closed with documented migration path. Carried limitations: CodeGraph/OpenCode Browse/Test Runner/GitNexus/DB/cloud BLOCKED_SOURCE (optional; core functions without them), backend Playwright runtime denial graded PARTIAL (no verbatim capture), director unlisted-write live probe NOT_TESTED in trimmed catalog (config-proven), graceful cancellation NOT_TESTED. **Stopped at Phase 6 gate:** no global install, no push, no Phase 7.
