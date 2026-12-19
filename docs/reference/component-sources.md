# V19 Component Source Registry (2026-12-19)

Rule: a source is listed only when it can be verified. Unknown provenance is recorded as
UNRESOLVED, never invented. Machine-readable companions: `config/skills.inventory.json`,
`config/agent-routing.json`, `config/versions.json`, `dependencies.json`.

## Agents (15)

| Agent | Repository source | Status |
|---|---|---|
| factory-director | `.opencode/agents/factory-director.md` | Synced with global (intent step) |
| chief-architect | same tree | Byte-identical to global |
| creative-director | same tree | Synced (8 skill grants) |
| frontend-specialist | same tree | Synced (8 skill grants) |
| backend-specialist | same tree | Byte-identical |
| qa-lead | same tree | Synced (4 grants), Chrome DevTools grants removed |
| security-officer | same tree | Byte-identical |
| platform-ops | same tree | Byte-identical |
| research-scientist | same tree | Byte-identical |
| principal-reviewer | same tree | Synced (1 grant) |
| ml-scientist | same tree | Byte-identical |
| ai-systems-architect | same tree | Byte-identical |
| data-pipeline-engineer | same tree | Byte-identical |
| intelligence-analyst | same tree | Byte-identical |
| performance-engineer | same tree | Synced (2 grants), Chrome DevTools grants removed |

Global reference: `~/.config/opencode/agents/<id>.md`. No model field in any agent.

## Skills

| Class | Source | Redistribution |
|---|---|---|
| 8 V19-owned (database-engineering, database-migration-safety, factory-delegation, feature-map-statechart, git-worktree-isolation, recall, reliability-engineering, system-design) | `.opencode/skills/<id>/SKILL.md` | Bundled (license: V19 repository) |
| 17 motion skills | Reported `https://github.com/emilkowalski/skills`; pin UNRESOLVED | Not redistributed until provenance is recorded |
| checklist-design | UNRESOLVED (global only) | Not redistributed |
| 52 other inherited | UNRESOLVED (global only) | Not redistributed |

Motion IDs are established by installation timestamps, not name guessing: animate, gestures,
animation-performance, improve-animations, review-animations, interrupt-ui, emil-design-eng,
fix-layout-shift, choreograph, apple-design, break-ui, find-animation-opportunities,
remove-animations, learn-taste, mobile-native, ui-research, animation-vocabulary.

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
MCP. Upstream provider documentation: `https://opencode.ai/docs` (config/agents/skills/MCP).

## Plugins (2)

| Plugin | Source | Version |
|---|---|---|
| factory-runtime | `.opencode/plugins/factory-runtime/index.js` (repo-local, Node built-ins only) | repo |
| opencode-supermemory | npm package `opencode-supermemory` | 2.3.0 as observed in the live profile |

## Design Studio

Repo: `docs/design/design-studio.md`, design skills in the inherited
library (design-system-audit, visual-parity, design-md, extract-design-md, checklist-design,
accessibility-audit, modern-web-guidance, apple-design, emil-design-eng, learn-taste, unslop)
and the 17 motion skills. Browser verification is currently blocked by agent permissions.

## pstack amendments

- Intent step: `.opencode/agents/factory-director.md` §Required workflow 1a.
- Recurring-error enforcement: inherited `engineering-workflow` skill (global), section
  "Recurring errors (enforce, do not restate)" - not bundled in this repo.
- Reference-only workflows (not installed): poteto-mode, reframe, sharpen,
  in-your-own-words, arena, swarm, create-verification-skill, blast-radius, interrogate,
  correct, no-prose, automate-me.

## Installer dependencies (Windows)

REQUIRED: Windows 10/11, PowerShell, Git, Python 3.10+, Node.js 18+ (npm for the OpenCode CLI).
CONDITIONAL: `uv`/`uvx` (MarkItDown), `npx` (Playwright), `codegraph` CLI (CodeGraph MCP),
Chrome (Playwright browser). OPTIONAL: Bun, winget (automatic dependency install).
OpenCode CLI: `npm install -g @opencode/cli` (v2.x supported).
