# Component source registry

Configuration **V22**. Rule: a source is listed only when it can be verified. Unknown
provenance is recorded as UNRESOLVED, never invented. Machine-readable companions:
`config/source/skills.inventory.json`, `config/generated/agent-routing.json`,
`config/source/versions.json`, and the dependency manifest under `config/source/`.

## Agents (33)

Agent definitions are authored once in `config/source/agent-catalog.json` and generated into
`.opencode/agents/*.md`. The catalog is the source; a generated file is not edited by hand.
`config/policy/agents.json` restates the roster for the runtime policy and is validated against
the catalog. No agent contains a model field.

## Skills

| Class | Count | Source | Redistribution |
|---|---|---|---|
| Repo-owned CORE | 13 | `.opencode/skills/<id>/SKILL.md` | Bundled (factory repository) |
| Pinned motion skills | 17 | `https://github.com/emilkowalski/skills`, pin `82d613b2...` | Fetched and hash-verified in FULL |
| User-inherited | 53 | the user's global library | Not redistributed |

The 13 CORE skill IDs are `database-engineering`, `database-migration-safety`,
`factory-delegation`, `feature-map-statechart`, `git-worktree-isolation`, `interactive-media`,
`motion-system`, `premium-web-direction`, `product-specification`, `project-verification`,
`recall`, `reliability-engineering` and `system-design`. The inventory totals 95 entries.

## MCP servers (desired 7)

| MCP | Endpoint / command | Auth |
|---|---|---|
| context7 | `https://mcp.context7.com/mcp` | `CONTEXT7_API_KEY` env reference |
| github | `https://api.githubcopilot.com/mcp/` | `GITHUB_TOKEN` env reference |
| supermemory | `https://mcp.supermemory.ai/mcp` | OAuth via `/mcps` |
| markitdown | `uvx markitdown-mcp` | none |
| playwright | `npx -y @playwright/mcp@0.0.87 --browser chrome --isolated --headless` | none |
| firecrawl | `https://mcp.firecrawl.dev/v2/mcp` | `FIRECRAWL_API_KEY` env reference |
| codegraph | `codegraph serve --mcp` | none |

No credentials are stored in the repository. `opencode-browse` is a native browser tool, not an
MCP. Upstream provider documentation: `https://opencode.ai/docs`.

## Plugins

| Plugin | Source | Version |
|---|---|---|
| factory-runtime | `.opencode/plugins/factory-runtime/index.js` (repo-local, Node built-ins only) | repo |
| factory-shell-guard | `.opencode/plugins/factory-shell-guard/` (repo-local) | repo |
| opencode-supermemory (optional) | npm package `opencode-supermemory` | verify locally in your profile |

## Design Studio

`docs/design/design-studio.md`, design skills in the inherited library and the 17 motion skills.

## Installer dependencies (Windows)

REQUIRED: Windows 10/11, PowerShell, Git, Python 3.10+, Node.js 18+ (npm for the OpenCode CLI).
CONDITIONAL: `uv`/`uvx` (MarkItDown), `npx` (Playwright), `codegraph` CLI (CodeGraph MCP), Chrome
(Playwright browser). OPTIONAL: Bun, winget (automatic dependency install). OpenCode CLI:
`npm install -g @opencode/cli` (v2.x supported).

## History

The V19 component-source registry (15 named agents, the V19 skill classes and the pstack
amendments) is superseded. See the [V21 record](../architecture/v21.md) and the
[history index](../history/README.md).
