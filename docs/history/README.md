# History index

This page indexes superseded documentation. Historical records are kept, not deleted:
they explain how the current V22 configuration was reached. They are **not** current
instructions, and a roster, version or path in them may be obsolete.

## Version records

| Record | Location | Covers |
|---|---|---|
| V21 architecture decision record | [../architecture/v21.md](../architecture/v21.md) | 36-agent roster, non-writing Director, ownership and verification model |
| V20 delegation contract | [../architecture/v20.md](../architecture/v20.md) | Root-cause analysis of V19 absorption, V20 dispatch rules, ten-card decisions |
| V20 to V21 migration | [../getting-started/migration-v20-v21.md](../getting-started/migration-v20-v21.md) | Safe upgrade from the 15-agent V20 roster to the 36-agent V21 catalog |
| V19 capability manifest | [../architecture/agent-capabilities.md](../architecture/agent-capabilities.md) | Per-agent V19 skill/MCP grants, retained with V21 amendments |
| V20 dashboard contracts | [../contracts/](../contracts/) | Dashboard, layout, source and ownership contracts from V20 |

## Superseded notes folded out of active pages

These notes used to sit as banners on top of active documents. The active page now
states current V22 behavior; the note is preserved here.

- **Routing (V19 table, superseded by V21 then V22).** The V19 per-agent skill/MCP table
  in [routing](../architecture/routing.md) is history. V21 replaced it with the
  catalog-driven routing manifest; V22 keeps that approach under
  `config/generated/agent-routing.json` and the policy files.
- **MCP manifest (V21 supersession, 2026-12-21).** The seven-server MCP inventory is
  unchanged, but the per-agent routing rows in
  [mcp-plugin-manifest](../integrations/mcp-plugin-manifest.md) are V19 history. Current
  grants are in [agent catalog](../architecture/agent-catalog.md) and
  `config/generated/agent-routing.json`.
- **MCP manifest (V19 amendment, 2026-12-19).** Stitch and Chrome DevTools MCP were
  removed from the desired configuration; remaining rows that mention them are audit
  evidence only.
- **Skill catalog (V21 update, 2026-12-21).** `config/source/skills.inventory.json` is
  the machine-readable authority (80 entries: 10 repo-owned CORE skills, 17 pinned
  motion skills, 53 user-inherited). The V19 audit below the note in
  [skill-catalog](../reference/skill-catalog.md) is retained as history.
- **V21 status of the config layout.** V21 used a flat `config/`; V22 moves to
  `config/{source,generated,policy,schema}`. The flat paths in the V21 record are
  historical.

## Dependency note

`scripts/validate.py` lists `docs/architecture/v21.md` and
`docs/getting-started/migration-v20-v21.md` as required files. They must stay at their
current paths, so they are marked historical with a banner rather than moved into
`docs/history/`.
