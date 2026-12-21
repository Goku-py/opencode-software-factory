# Decisions

| Area | Decision | Rationale | Status |
|---|---|---|---|
| V19 payload | Install into the live profile with Merge mode | User explicitly authorized the V19 Merge installation in the prior turn; Merge preserves user config | DONE |
| V18 agents | Preserve all 14 | Master prompt and prior task both say preserve; no V18 file is V19-owned | DONE |
| performance-engineer | Archive V18 copy to `retired/performance-engineer.v18.md`, install V19 version | Documented collision mechanism in `bootstrap.ps1`; hash verified | DONE |
| engineering-manager | Keep as legacy primary outside V19 scope | Retirement from the global profile is a separate user-approved stage; inside V19 `factory-director` is the sole primary | PENDING USER STAGE |
| Default agent | `factory-director` | V19 canonical primary; merge sets it deterministically | DONE |
| Model/provider | Never touched | User selection must be preserved; no `model` key added anywhere | DONE |
| MCP servers | Preserve existing registrations; V19 desired set is seven (2026-12-19 amendment) | Merge never duplicates or overwrites servers | DONE |
| Supermemory plugin | Preserve 2.3.0 | Already functional; document says preserve when functional | DONE |
| Factory Runtime plugin | Install and audit | Approved V19 runtime extension; real-session logging verified | DONE |
| Missing CLI tools (gh, docker, java, …) | Do not install | No selected capability requires them; project-dependent only | SKIPPED |
| Taste Skill | Audit only, do not install | Requires approval for upstream package execution; contains scripts and a hook | PENDING APPROVAL |
| AI Templates skills | Audit sample only | Claude Code-origin; per-item license/compat review required | PENDING |
| PowerShell module-path quirk | Work around in-process | Environment issue, not a repo defect; no system change | FIXED (session-scoped) |
| Repo VERSION mismatch (0.9.0-rc.2 vs installer 1.0.0) | Resolved in V21: VERSION mirrors `config/versions.json` and is validated | The V21 rebuild authorized version management; one authoritative source per version | FIXED |
| Permission enforcement claims | Structural probes of the documented last-match-wins model; no live per-path write test | Runtime semantics not exercised in CI; claims stay bounded | PARTIALLY VERIFIED |

## Evidence boundaries

- Static definitions are NOT runtime enforcement.
- `opencode mcp list` connection success is NOT proof that every agent can or cannot call each tool.
- A marker file or agent name is not proof of delegation; session IDs from actual runs are recorded in `evidence/SESSION_LOG.md`.
