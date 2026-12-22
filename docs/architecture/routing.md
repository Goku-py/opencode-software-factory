# Routing: agent to skill to MCP

Configuration **V22**. Routing is derived from the catalog and the generated agent files,
never hand-maintained in a second list.

- Catalog: `config/source/agent-catalog.json`
- Generated routing: `config/generated/agent-routing.json`
  (`python scripts/export-routing.py --check`)
- Generated template: `config/generated/opencode.template.json`
- Policy: `config/policy/{global,agents,paths,shell}.json`, loaded at runtime only by
  `scripts/factory_policy.py`

`scripts/validate.py` resolves the policy rules and probes their effective outcome. The
33-agent roster is in [agent catalog](agent-catalog.md); each catalog entry lists that
agent's skills, MCP tools and handoff.

## Rules

- The Director is the only delegator. Every specialist denies `subagent *`, so a specialist
  cannot route work onward.
- Skills are granted explicitly by ID. There is no `skill * allow`.
- MCP tools are granted explicitly by `<server>_<tool>`. There is no MCP wildcard allow.
- No agent file contains a `model`/`variant` key: the user's model selection is inherited.
- Seven MCP servers are approved: Context7, GitHub, Supermemory, MarkItDown, Playwright,
  Firecrawl and CodeGraph (the dependency manifest under `config/source/`). Credentials are user-global
  and never stored here.
- `opencode-browse` is an OpenCode-native browser tool, not an MCP. Browser availability is
  runtime-provided; if `[browser.denied]` appears the agent has no browser permission and
  must not retry blindly.
- MCP grants are declared frontmatter permissions. Per-agent MCP enforcement has no runtime
  negative proof in this environment (UNVERIFIED); see
  [MCP and plugin manifest](../integrations/mcp-plugin-manifest.md).

## Profiles

CORE/FULL select **skills only**; they no longer change the roster. One 33-agent roster is
always installed. FULL adds the 17 pinned motion skills.

## History

The V19 per-agent routing table is superseded. It is preserved in the
[history index](../history/README.md) and the [V21 decision record](v21.md).
