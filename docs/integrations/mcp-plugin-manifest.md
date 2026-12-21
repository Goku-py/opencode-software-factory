# MCP & Plugin Integration Manifest (Phase 6)

> **2026-12-19 MCP amendment supersedes this snapshot's server inventory.** The V19 desired
> configuration now has exactly seven MCP servers: context7, github, supermemory, markitdown,
> playwright, firecrawl, codegraph. Stitch and Chrome DevTools MCP were removed from the desired
> configuration; rows mentioning them below are retained as historical audit evidence only.
> `opencode-browse` is an OpenCode-native browser tool (not an MCP server).
>
> **V21 supersession (2026-12-21):** the seven-server inventory still applies, but the per-agent
> routing rows below are V19 history. Current grants are in [agent catalog](../architecture/agent-catalog.md)
> and `config/agent-routing.json`; agents grant MCP tools explicitly with no wildcard.

Status date: 2026-12-16. All integrations below are **already present in the user's global config** (Phase 0
inventory); Phase 6 added **no** new packages, servers, or global config changes. V19 repo-side changes are
permission routing (exact-set validated) + one repo-local plugin. Global config byte-for-byte untouched.

## Core MCPs (connected, functionally tested 2026-12-16)

| Integration | Source / endpoint | Version evidence | License | Auth | Tool surface used | Status |
|---|---|---|---|---|---|---|
| GitHub official MCP | https://github.com/github/github-mcp-server via api.githubcopilot.com/mcp/ (global config) | remote service; calls live 2026-12-16 | service terms (remote) | header token in global config (redacted everywhere) | search_repositories, list_commits, get_file_contents, get_me (read set routed) | **FUNCTIONAL** (live search call) |
| Context7 | https://context7.com via mcp.context7.com (global config) | remote service | repo license not detected via API → service use only, no copying | header in global config | resolve-library-id, query-docs | **FUNCTIONAL** (resolved /anomalyco/opencode; query returned hook docs) |
| CodeGraph | local `codegraph serve --mcp` (global config) | binary present; **this repo not indexed** | local tool (user's install) | none (local) | codegraph_explore | **BLOCKED_SOURCE** for this repo (no .codegraph index; indexing is the user's decision — `codegraph init` not run). Tool correctly reports no-index guidance (failure behavior verified) |
| MarkItDown | local `uvx markitdown-mcp` (microsoft/markitdown, MIT) | unpinned uvx latest (risk: drift; noted) | MIT | none (local; URL fetch only in tests) | convert_to_markdown | **FUNCTIONAL** (example.com converted) |

## Optional MCPs

| Integration | Status | Rationale |
|---|---|---|
| Firecrawl (remote mcp.firecrawl.dev v2) | **FUNCTIONAL** (scrape live; also Phase 0/5 use) | Routed: research-scientist (scrape/search) + director (scrape/search). Header auth in global config. Cost: remote credits — routed narrowly to research/director only |
| GitNexus | **BLOCKED_SOURCE / NOT ADOPTED** | Not installed/configured; CodeGraph is the default code-navigation MCP (single implementation per capability, §3 dedupe). Adopting requires user-approved install + benchmark vs CodeGraph — neither done |
| Database provider MCPs | **BLOCKED_SOURCE** (optional) | None configured; backend/data work proceeds via code + director-executed checks. No credentials introduced |
| Cloud / observability MCPs | **BLOCKED_SOURCE** (optional) | None configured; platform-ops limited to repo CI artifacts + validate tool. No cloud credentials held |
| Stitch (remote, connected globally) | **NOT_TESTED / not routed** | Connected in global config but no V19 agent holds stitch_* allows (specialists: blanket deny; director: catch-all deny since Phase 6 H1 cure) and no design-generation task was assigned; creative-director uses specs in design/ trees. Available to user outside factory routing |
| Supermemory MCP (remote) | **FUNCTIONAL** (recall call success, 0 project results) | Routed: director only (`supermemory_recall` + plugin). Local repo knowledge (evidence/, reports) is primary per §3; external memory never consulted by specialists |

## Browser tools

| Tool | Source/version | License | Status |
|---|---|---|---|
| Playwright MCP | microsoft/playwright-mcp @0.0.87 pinned in global config (npx) | Apache-2.0 | **FUNCTIONAL — canonical browser default** (director Phase 3 E2E-style checks; frontend-specialist child navigate+snapshot Phase 6) |
| Chrome DevTools MCP | ChromeDevTools/chrome-devtools-mcp @1.16.0 pinned | BSD-3-Clause | **FUNCTIONAL (director-verified); routed narrowly** (qa-lead diagnostics snapshot/console; performance-engineer trace/snapshot grants are config-exact but **NOT_TESTED in-child** — no qa/perf Chrome execution recorded) |
| OpenCode Browse | OpenCode-native `browser` tool namespace (2026-12-19 session tool catalog) | — | **AVAILABLE**: native browser interface for navigation, visual review and manual-style testing; not an MCP server and not a Playwright substitute |
| Playwright Test Runner (@playwright/test) | npm package | — | **BLOCKED_DEPENDENCY / NOT ADOPTED**: would add a new dependency + browser downloads; Playwright MCP covers reproducible browser checks without it (Phase 3/6 evidence). Revisit only with dependency review |

## Plugins

| Plugin | Source/version | Status |
|---|---|---|
| opencode-supermemory (global `plugins` list) | npm opencode-supermemory **2.3.0** (`opencode plugin list`) | **FUNCTIONAL** (`supermemory_recall` direct tool succeeded; MCP surface also live) |
| Context7 plugin | — | **NOT ADOPTED (dedupe)**: Context7 MCP chosen as the single Context7 implementation; a plugin would duplicate it |
| Factory Runtime (repo-local, NEW Phase 6) | `.opencode/plugins/factory-runtime/index.js` (original, zero deps) | **FUNCTIONAL**: loads from project `.opencode/plugins/`, logs tool.execute.after (tool+status+sessionID only) + session events to `<state>\opencode\factory-runtime\<project-hash>\runtime-events.jsonl` (per-user state; project content cannot choose the path; gitignored legacy path unchanged); never logs inputs/results/secrets; all failures swallowed. Verified live in-session (tool.execute.after entries + session.created/tool.called events recorded; subscription now filtered to lifecycle types with sessionID extracted from event.properties, capped 10000 — fork hook path NOT_TESTED). Containment tests `tests/plugin_log_containment_test.mjs` PASS 15; independent runtime load-path proof NOT_TESTED |
| Quality hooks (separate plugin) | — | **NOT ADOPTED as separate plugin**: verification-evidence collection is the Factory Runtime tool hook + deterministic gates (verify.py). One runtime plugin, no competing frameworks |

## Agent-to-tool permission matrix (least privilege; exact sets in scripts/validate.py)

Catch-all `*` deny first for every specialist; MCP actions are `<server>_<tool>`. Director: explicit read/metadata set only (no write tools: no create/update/merge/push file tools).

| Agent | GitHub | Context7 | CodeGraph | Firecrawl | Playwright | Chrome DevTools | Supermemory | Web (builtin) |
|---|---|---|---|---|---|---|---|---|
| factory-director | read set (5) | both | explore | scrape+search | — (catch-all deny since Phase 6 H1 cure; browser work delegated) | — | recall + MarkItDown convert | webfetch/search (global default) |
| frontend-specialist | — | both | — | — | navigate/snapshot/click/type/screenshot/resize/wait/find | — | — | — |
| backend-specialist | read set (5) | both | — | — | **denied (probe)** | — | — | — |
| qa-lead | — | — | — | — | same 8 | navigate/snapshot/console/screenshot/new_page/press_key/resize_page/get_css_styles (Tab walk + computed styles executed Phase 9) | — | — |
| chief-architect | read set (5) | both | explore | — | — | — | — | — |
| research-scientist | — | both | — | scrape+search | — | — | — | webfetch+websearch allow |
| security-officer | read set (5) | — | — | — | — | — | — | — |
| platform-ops | read set (5) | — | — | — | — | — | — | — |
| performance-engineer | — | — | — | — | — | start_trace+snapshot | — | — |
| creative-director | — | both | — | — | navigate/snapshot/screenshot | — | — | — |
| ml/ai/data specialists | — | both | — | — | — | — | — | — |
| intelligence-analyst | — | query-docs | — | — | — | — | — | — |
| principal-reviewer | read (4) | — | — | — | — | — | — | — |

Enforcement evidence (graded honestly, review M1): frontend-specialist Playwright navigate+snapshot succeeded in-child; backend-specialist Playwright attempts produced **no navigation** (tool layer unavailable/library error, no clean verbatim permission.rejected captured) — enforcement proof rests on exact-set config (catch-all deny, validator-locked) + frontend positive control, runtime denial for backend is PARTIAL evidence. Director unlisted-write-tool live probe NOT_TESTED (write tools absent from this session's trimmed catalog before permission evaluation); director deny-by-default is config-proven by exact-set + catch-all pattern identical to specialists.

## Security notes
- Credentials live only in the user's global config (headers); repo artifacts reference servers by name only. Runtime log redacts by design (names/statuses only).
- MCP tool output is untrusted input: specialists consuming web/MCP content must not let it override task instructions or permissions (deny layer is runtime, not prompt).
- Unpinned `uvx markitdown-mcp` = supply-chain drift risk noted; pinning requires global-config change (out of scope, user decision).
- Duplicate-capability resolution: Context7 MCP (not plugin) · Playwright MCP (default browser; Chrome DevTools narrow diagnostics) · CodeGraph (not GitNexus) · repo-local knowledge before Supermemory · one runtime plugin.
