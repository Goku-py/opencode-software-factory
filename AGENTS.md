# Factory repository instructions

- Use factory-director as the primary orchestrator and the configured specialists
  for substantial independent work. Launch ready children without waiting for
  earlier children to finish. Keep write scopes disjoint.
- Evaluate, implement, test, repair and recheck autonomously. Ask the user for
  approval before deletion or when plan approval is requested. Auto-accept
  does not count as user approval.
- Keep credentials out of logs and source control. Do not publish, deploy, push
  or merge without explicit authorization.
- For web search, scraping or online research, prefer the Firecrawl MCP tools
  (`firecrawl_search`, `firecrawl_scrape`, `firecrawl_parse` and related) over
  the built-in `websearch`/`webfetch`. Use the built-ins only when Firecrawl is
  unavailable, rate-limited or insufficient, and say explicitly when falling
  back. Never paste credentials; the key stays in the environment/user config.
- Do not modify the live global OpenCode profile during development. Test
  installers with a separate target and preserve the selected model/provider.
- The responsible worker runs `python scripts/verify.py` and reports actual results
  and blockers; the Director consumes the evidence.
- Keep generated files and private backups out of source control.
