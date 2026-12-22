# Credential handling

Configuration **V22**. No credential value is read or printed by the factory's checks. Presence,
when checked, is a boolean only.

Credentials are user-global. They live in your OpenCode config or environment, never in this
repository. The template references `{env:...}` names only, and the installer never writes a
credential.

## Auth classes

| Integration | Auth class | Where the credential lives |
|---|---|---|
| GitHub MCP | API key/token header | user global config / `GITHUB_TOKEN` |
| Context7 | API key header | user global config / `CONTEXT7_API_KEY` |
| Firecrawl | API key header | user global config / `FIRECRAWL_API_KEY` |
| Supermemory | remote OAuth/service | managed by the plugin/service via `/mcps` |
| MarkItDown | none (local) | n/a |
| Playwright | none (local) | n/a |
| opencode-browse | none (native tool) | n/a |
| CodeGraph | none (local) | n/a |
| Model provider | OpenCode auth | OpenCode's own auth store |

## Rules

- Never paste a secret into chat, a file, a log or an issue.
- Use `{env:VAR_NAME}` references in any config you commit or share.
- Rotate immediately if a value is exposed.
- `.env` is gitignored; `env.example` lists names only.
- Backups may contain credentials - keep them outside source control.

Connection status is environment-dependent and is not asserted by this repository. If a
credential expires or is rotated, use the provider's own flow (`/mcps` for OAuth, an environment
variable for keys) and re-verify locally.
