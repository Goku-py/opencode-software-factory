# Browser tooling

Two complementary browser tools are used, and they are not duplicated for the same operation:

| Tool | Kind | Use for |
|---|---|---|
| `opencode-browse` | OpenCode-native browser tool (not an MCP server) | Navigation, exploration, visual review, manual-style testing |
| Playwright MCP | MCP server (`@playwright/mcp`, pinned) | Repeatable tests, screenshot verification, responsive checks, regression detection |

## Selection rule

- Exploring or reviewing a page by hand → `opencode-browse`.
- Asserting behavior reproducibly, capturing evidence, or checking several viewports → Playwright MCP.

Do not invoke both for the same operation.

## Agent routing

Browser capability is granted narrowly and exact-set validated
(`scripts/validate.py`): frontend-specialist, qa-lead, creative-director and
performance-engineer hold the browser permission where configured; other agents are denied and
must route browser work through the director. Playwright tool grants per agent are listed in
[the MCP and plugin manifest](mcp-plugin-manifest.md).

## Setup

- `opencode-browse` is provided by the OpenCode runtime; no credentials.
- Playwright MCP is declared in the template (`npx @playwright/mcp`, pinned). It launches a local
  browser and needs no auth.
- Browser availability is runtime-provided; if `[browser.denied]` appears, the agent has no
  browser permission - use the granted tool or ask the director, and do not retry blindly.

Chrome DevTools MCP and Stitch are not part of the desired V19 configuration.
