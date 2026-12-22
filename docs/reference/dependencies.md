# Dependencies

Configuration **V22**. The authored requirement list is the dependency manifest under
`config/source/`; the versions below were recorded on the reference host and may differ on
yours. "Pinned" is the requirement, not a promise of an exact upstream version.

| Dependency | Required by | Source | Version (reference host) | Status | Rollback |
|---|---|---|---|---|---|
| OpenCode CLI | runtime | npm `@opencode/cli` | v2.6.3 | PRESENT, supports v2.x (`>=2 <3`) | uninstall/reinstall via npm |
| Git | installer, worktrees, pinned skill fetch | Git for Windows | 2.56.1 | PRESENT | system install (unchanged) |
| Python 3 | factory scripts | python.org | 3.14.11 | PRESENT (>=3.10) | unchanged |
| Node.js | plugins, MCPs | nodejs.org | v26.15.0 | PRESENT (>=18) | unchanged |
| npm / npx | MCP launchers | bundled with Node | 12.2.3 | PRESENT | unchanged |
| uv / uvx | MarkItDown MCP | WinGet | present | PRESENT | unchanged |
| Bun | optional | WinGet | 1.4.5 | OPTIONAL, unused | unchanged |
| Playwright browser stack | Playwright MCP | `npx @playwright/mcp@0.0.87` | on-demand npm cache | PINNED by config | remove config entry |
| opencode-browse | browser interaction | built into OpenCode | v2.x | AVAILABLE (native tool, not an MCP) | none |
| codegraph CLI | CodeGraph MCP | npm global | present | CONNECTED when indexed | unchanged |
| Docker / WSL / Java / Android SDK / gh | project-dependent | - | absent | NOT REQUIRED | n/a |

## Notes

- No dependency is installed or upgraded by the documentation or by `verify.py`.
- MCP servers are external, user-global assets. Their endpoints and credentials are not stored in
  this repository; see [MCP auth](../integrations/mcp-auth.md).
- Missing optional dependencies degrade only the associated integration.
- A global package-manager change requires approval.
