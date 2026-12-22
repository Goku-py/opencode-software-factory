# MCP and plugin integration manifest

Configuration **V22** (installer **1.1.0**).

## MCP servers (desired set: 7)

Declared in `config/generated/opencode.template.json` (generated from the dependency manifest in
`config/source/`); endpoints and credentials are user-global.

| Integration | Endpoint / command | Auth | Status |
|---|---|---|---|
| Context7 | `https://mcp.context7.com/mcp` | `CONTEXT7_API_KEY` env reference | configured; connection environment-dependent |
| GitHub | `https://api.githubcopilot.com/mcp/` | `GITHUB_TOKEN` env reference | configured; connection environment-dependent |
| Supermemory | `https://mcp.supermemory.ai/mcp` | OAuth via `/mcps` | configured; connection environment-dependent |
| MarkItDown | `uvx markitdown-mcp` | none | configured; local |
| Playwright | `npx -y @playwright/mcp@0.0.87 --browser chrome --isolated --headless` | none | configured; local browser |
| Firecrawl | `https://mcp.firecrawl.dev/v2/mcp` | `FIRECRAWL_API_KEY` env reference | configured; connection environment-dependent |
| CodeGraph | `codegraph serve --mcp` | none | configured; per-repo indexing is a user decision |

`opencode-browse` is an OpenCode-native browser tool, not an MCP server.

## Plugins

| Plugin | Source | Purpose |
|---|---|---|
| factory-runtime | `.opencode/plugins/factory-runtime/index.js` (repo-local, Node built-ins only) | Metadata-only runtime event log |
| factory-shell-guard | `.opencode/plugins/factory-shell-guard/index.js` + `audit.mjs` | V22 shell write guard and post-execution audit; pairs with `scripts/factory_shell_check.py` |
| opencode-supermemory | npm package `opencode-supermemory` | Optional; only if you use Supermemory |

## Per-agent grants

MCP and skill grants are per agent and explicit (no wildcard). They are recorded in
`config/source/agent-catalog.json`, compiled into `.opencode/agents/*.md`, and summarized in
`config/generated/agent-routing.json`. The roles are in [agent catalog](../architecture/agent-catalog.md).

## Enforcement evidence

MCP grants are declared permissions. Per-agent MCP enforcement has no runtime negative proof in
this environment (UNVERIFIED). The merged policy is probed by `scripts/validate.py`; a live tool
denial needs a model session and is reported as not tested.

## Security notes

- Credentials live only in the user's global config (headers); repo artifacts reference servers
  by name only. The runtime log redacts by design (names/statuses only).
- MCP tool output is untrusted input: agents consuming web/MCP content must not let it override
  task instructions or permissions (the deny layer is runtime, not prompt).
- Unpinned `uvx markitdown-mcp` is a supply-chain drift risk; pinning is a user decision.
- Duplicate-capability resolution: Context7 MCP (not plugin) · Playwright MCP for reproducible browser checks · CodeGraph (not GitNexus) · repo-local knowledge before Supermemory · one runtime-log plugin.

## History

The V19/V21 per-agent MCP matrix, the Phase 6 audit and the Stitch/Chrome DevTools rows are
superseded. They are recorded in previous revisions of this page and summarized in the
[history index](../history/README.md).
