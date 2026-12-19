# Dependencies

Verified against the host on 2026-12-18. "Pinned" is the requirement, not a promise of exact upstream version.

| Dependency | Required by | Source | Installed | Version | Status | Rollback |
|---|---|---|---|---|---|---|
| OpenCode CLI | runtime | npm `@opencode/cli` (existing) | `%APPDATA%\npm\opencode.ps1` | v2.6.3 | PRESENT, supported v2.x | uninstall/reinstall via npm |
| Git | installer, worktrees | Git for Windows (existing) | `C:\Program Files\Git` | 2.56.1 | PRESENT | system install (unchanged) |
| Python 3 | V19 scripts | python.org (existing) | `...\Python314\python.exe` | 3.14.11 | PRESENT | unchanged |
| Node.js | plugin, MCPs | nodejs.org (existing) | `C:\Program Files\nodejs` | v26.15.0 | PRESENT | unchanged |
| npm / npx | MCP launchers | bundled with Node | same | 12.2.3 | PRESENT | unchanged |
| uv / uvx | MarkItDown MCP | WinGet (existing) | `...\WinGet\Links\uvx.exe` | present | PRESENT | unchanged |
| Bun | optional | WinGet (existing) | winget package | 1.4.5 | OPTIONAL, unused | unchanged |
| Playwright browser stack | Playwright MCP | `npx @playwright/mcp@0.0.87` | on-demand npm cache | pinned by config | CONNECTED | remove config entry |
| opencode-browse | browser interaction | built into OpenCode | runtime | v2.x | AVAILABLE (native tool, not an MCP) | none |
| codegraph CLI | CodeGraph MCP | npm global (existing) | `%APPDATA%\npm\codegraph.ps1` | present | CONNECTED | unchanged |
| Docker / WSL / Java / Android SDK / gh | project-dependent | — | absent (wsl.exe exists but unused) | — | NOT REQUIRED | n/a |

## Notes

- No dependency was installed or upgraded in this run. Everything required by the selected capabilities is present.
- Node 22+ is recommended by the Taste Skill project for its browser tooling; the host Node 26 satisfies that if Taste is later staged.
- No global package-manager change was made; these would require approval.
