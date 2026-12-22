# MCP authentication setup guide

Configuration **V22**. Never paste API keys, tokens or passwords into agent chat, issues or any
repo file. Authenticate through the provider's own flow; credentials live only in your user
config / environment, never in this repository.

V22 configures exactly seven approved MCP servers: Context7, GitHub, Supermemory, MarkItDown,
Playwright, Firecrawl and CodeGraph. Stitch and Chrome DevTools MCP are not part of the desired
configuration.

## Classification (per integration)

| Integration | Auth class | Setup |
|---|---|---|
| GitHub MCP | API key (header in user config) | Create a fine-grained PAT (repo read-only scope suffices for factory routing) on github.com; add it as `{env:GITHUB_TOKEN}` in your **global** `opencode.json` `mcp.servers.github.headers`, or set the literal value there. Factory agents hold read tools only. |
| Context7 | API key (header, optional tier) | Free tier works without strict audit for factory use; add the key header in global config (`{env:CONTEXT7_API_KEY}` preferred). |
| Firecrawl | API key (header) | Key from firecrawl.dev dashboard; routed only to the Director and research/implementation roles that declare it (scrape/search). Costs credits - deliberate use only. |
| Supermemory MCP + plugin | Remote service / OAuth-default | Sign in via `/mcps` in the TUI (provider OAuth flow). Factory routing: Director `supermemory_recall` only; specialists have no memory access (repo records are primary). |
| CodeGraph | None (local binary) | `codegraph serve --mcp` over stdio; no credentials. Per-repo indexing (`codegraph init`) is a separate user decision. |
| MarkItDown | None (local `uvx`) | No auth; converts fetched URLs/files locally. Pin a version in your config if supply-chain drift matters to you. |
| Playwright MCP | None (local browser) | `@playwright/mcp` pinned in the reference config; launches a local/headless browser. |
| opencode-browse | None (OpenCode-native browser tool) | Not an MCP server and not configured in `mcp.servers`; it is the built-in browser interface for navigation, visual review and manual-style testing. |

## Rules

- Prefer `{env:VAR_NAME}` references over literal header values in any config you commit or share.
- Missing optional credentials (GitHub/Context7/Firecrawl/Supermemory) degrade only that
  integration: core factory (agents/skills/plugins/gates) functions without any MCP.
- OAuth setup uses provider-supported flows only (`/mcps` → select server → sign in). Do not run
  interactive auth through agent shell commands.
- Rotate any credential immediately if it was ever pasted into chat/logs; treat the global config
  directory as secret-bearing (it holds headers).
- The installer never writes credentials: the config template references `{env:...}` only, adds an
  MCP server only when its name is absent, and preserves your existing global MCP/auth settings
  untouched on upgrade.

## Browser tool selection

Use `opencode-browse` for browser navigation, interactive exploration, UI inspection and visual
review; use Playwright MCP for repeatable browser tests, screenshot verification, responsive
layout checks and regression detection. Do not invoke both for the same operation.

## Verification status

MCP connection and authentication are environment-dependent. This repository does not verify
per-agent MCP enforcement or live browser authentication; those are reported blocked when
unavailable, never as passed.
