# Browser tooling

Configuration **V22**. Two complementary browser tools are used, and they are not duplicated
for the same operation:

| Tool | Kind | Use for |
|---|---|---|
| `opencode-browse` | OpenCode-native browser tool (not an MCP server) | Navigation, exploration, visual review, manual-style testing |
| Playwright MCP | MCP server (`@playwright/mcp`, pinned) | Repeatable tests, screenshot verification, responsive checks, regression detection |

## Selection rule

- Exploring or reviewing a page by hand → `opencode-browse`.
- Asserting behavior reproducibly, capturing evidence, or checking several viewports → Playwright MCP.

Do not invoke both for the same operation.

## Agent routing

Browser capability is granted narrowly and exact-set validated (`scripts/validate.py`). In the
V22 catalog, Playwright MCP tools are granted to roles such as `frontend-engineer`,
`qa-verifier`, `design-reviewer`, `bug-reproducer` and `accessibility-reviewer`; other agents are
denied and must route browser work through the Director. Per-agent grants are listed in
[agent catalog](../architecture/agent-catalog.md) and
[the MCP and plugin manifest](mcp-plugin-manifest.md).

## Setup

- `opencode-browse` is provided by the OpenCode runtime; no credentials.
- Playwright MCP is declared in the template (`npx @playwright/mcp`, pinned). It launches a local
  browser and needs no auth.
- Browser availability is runtime-provided; if `[browser.denied]` appears, the agent has no
  browser permission - use the granted tool or ask the Director, and do not retry blindly.

Browser/MCP authentication is not verified by this repository; it is reported blocked when
unavailable. Chrome DevTools MCP and Stitch are not part of the desired configuration.
