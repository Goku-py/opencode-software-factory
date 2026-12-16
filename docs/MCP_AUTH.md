# MCP Authentication Setup Guide (Phase 10)

Never paste API keys, tokens, or passwords into agent chat, issues, or any repo file. Authenticate through the
provider's own flow; credentials live only in your user config / environment, never in this repository.

## Classification (per integration)

| Integration | Auth class | Setup |
|---|---|---|
| GitHub MCP | API key (header in user config) | Create a fine-grained PAT (repo read-only scope suffices for factory routing) on github.com; add as header value in your **global** `opencode.json` `mcp.servers.github.headers` — or use env reference `{env:GITHUB_TOKEN}` instead of a literal. Factory agents hold read tools only. |
| Context7 | API key (header, optional tier) | Free tier works without strict audit for factory use; add key header in global config the same way (`{env:CONTEXT7_API_KEY}` preferred). |
| Firecrawl | API key (header) | Key from firecrawl.dev dashboard; routed only to director + research-scientist (scrape/search). Costs credits — deliberate use only. |
| Supermemory MCP + plugin | Remote service / OAuth-default | Sign in via `/mcps` in the TUI (provider OAuth flow). Factory routing: director `supermemory_recall` only; specialists have no memory access (repo records are primary). |
| Stitch | Remote OAuth-default | Connected in the user's global config in the reference environment; **not routed** to any factory agent (`stitch_*` denied by catch-all). Authenticate via `/mcps` only if you intend local use outside the factory. |
| CodeGraph | None (local binary) | `codegraph serve --mcp` over stdio; no credentials. Per-repo indexing (`codegraph init`) is a separate user decision. |
| MarkItDown | None (local `uvx`) | No auth; converts fetched URLs/files locally. Pin a version in your config if supply-chain drift matters to you. |
| Playwright MCP | None (local browser) | `@playwright/mcp` pinned in reference config; launches local/headless browser. |
| Chrome DevTools MCP | None (local browser) | Pinned in reference config; local only. |

## Rules
- Prefer `{env:VAR_NAME}` references over literal header values in any config you commit or share.
- Missing optional credentials (GitHub/Context7/Firecrawl/Supermemory) degrade only that integration: core factory (agents/skills/plugin/gates) functions without any MCP — proven in the Phase 9/10 clean environment (zero MCPs registered).
- OAuth setup uses provider-supported flows only (`/mcps` → select server → sign in). Do not run interactive auth through agent shell commands.
- Rotate any credential immediately if it was ever pasted into chat/logs; treat the global config directory as secret-bearing (it holds headers).
- The installer never writes credentials: its config snippet contains no `mcp` block at all; your existing global MCP/auth settings are preserved untouched on upgrade.
