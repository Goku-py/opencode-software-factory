# Credential actions

No credential value was read or printed. Presence was checked as a boolean only.

| Integration | Auth class | Configured | Credentials present | Tested | Cost / privacy | Required user step |
|---|---|---|---|---|---|---|
| GitHub MCP | API key/token header | yes | `GITHUB_TOKEN` SET | connected | GitHub data leaves host | none (existing token) |
| Context7 | API key header | yes | `CONTEXT7_API_KEY` SET | connected | docs queries | none |
| Firecrawl | API key header | yes | `FIRECRAWL_API_KEY` SET | connected | credits may be consumed; public web content | none |
| Supermemory | remote OAuth/service | yes | managed by plugin/service | connected | memory content leaves host | none |
| MarkItDown | none (local) | yes | n/a | connected | local conversion | none |
| Playwright | none (local) | yes | n/a | connected | local browser | none |
| opencode-browse | none (native tool) | built-in | n/a | available | local browser | none |
| CodeGraph | none (local) | yes | n/a | connected | local index | none |
| Model provider | OpenCode auth | yes | working | a model-backed run succeeded | inference | none |

**USER_ACTION_REQUIRED: none at this time.** All configured integrations are present and connected. If a credential later expires or is rotated, use the provider's own flow (`/mcps` for OAuth, environment variable for keys) and never paste secrets into chat, files or logs.
