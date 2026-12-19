# V19 Component Dependency Matrix

Every proposed change must survive this matrix. "Impact if removed" is the reason a component is not in the removal list.

## Agent dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| factory-director | 14 V19 specialists; factory-delegation, engineering-workflow, git-worktree-isolation, prove-it-works, recall; github/context7/codegraph/firecrawl/supermemory/markitdown tools; `default_agent` | default routing | whole V19 orchestration breaks |
| 14 V19 specialists | own skills; own MCP tools; edit scopes | factory-director | director loses that domain owner |
| engineering-manager | 14 V18 subagents; legacy skills | (currently no one) | V18 specialists become unreachable as subagents; they stay discoverable but no agent can launch them |
| V18 specialist agents | - | engineering-manager | preserved capability lost; no V19 dependency |
| principal-reviewer (V19) | code-review, security-review; github read | director | independent review gate lost |

Critical edge: in the live profile `engineering-manager` declares allow rules for the 14 V18 subagents. `factory-director` declares only the V19 IDs - its single name overlap is `performance-engineer`, which is the V19 agent (the V18 file of that name is archived). A check across all 35 agents in the rehearsal copy found **no wildcard `subagent` allow** on any agent, built-ins included. After retirement, no custom agent can launch the V18 specialists; they remain discoverable but unreachable as subagents. V19 capability is unaffected.

## Skill dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| V19 8 skills | none external | V19 agents (see `config/agent-routing.json`) | the owning agent loses a documented capability |
| engineering-workflow | none | factory-director | director routing skill lost |
| prove-it-works | none | factory-director | evidence-gate skill lost |
| design-taste-frontend | Node 22+ (scripts, not executed), staging project | creative-director, frontend-specialist, qa-lead, principal-reviewer (staging allow only) | Design Studio loses the optional direction layer; benchmark evidence only |
| other inherited skills | none | no agent dependency proven | available capability lost; no V19 workflow breaks |

No skill in the 60 depends on another skill for loading.

## MCP dependencies

| Server | Depends on | Required by (declared tools) | Impact if removed |
|---|---|---|---|
| github | `GITHUB_TOKEN` | 7 agents | their github tools break |
| context7 | `CONTEXT7_API_KEY` | 10 agents | docs lookups break for them |
| firecrawl | `FIRECRAWL_API_KEY` | research-scientist, factory-director | web extraction breaks |
| supermemory | OAuth/service | factory-director recall; supermemory plugin | memory workflows break |
| markitdown | `uvx` | director, research-scientist | document conversion breaks |
| playwright | npx, Node, Chrome | frontend, qa, creative | browser verification breaks |
| codegraph | `codegraph` CLI, an indexed repo | director, chief-architect | graph queries fail until indexed |
| opencode_console | runtime | - | console integration lost |

## Plugin dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| factory-runtime | Node; `XDG_STATE_HOME` or `~/.local/state`; project dir | runtime evidence logging | loses metadata-only session/tool audit trail |
| opencode-supermemory | supermemory MCP service + OAuth; npm runtime | memory recall in sessions | memory features lost even if MCP stays |

## Configuration dependencies

| Component | Depends on | Impact if changed |
|---|---|---|
| `default_agent: factory-director` | `agents/factory-director.md` must exist and be primary | if missing, OpenCode falls back to `build` |
| global `permissions` array | all agents (merged before agent rules) | changes affect every agent |
| `mcp.servers` block | agents' MCP tool IDs | renaming/removing a server breaks declared tools |
| `plugins` array | npm plugin packages | startup failure if a package is missing |
| model/provider + auth | user-owned | must never be altered by cleanup |

## Removal-safety conclusions

1. Safe to archive now (rehearsed): `agents/engineering-manager.md.bak-20261215-mcp-fix` (inactive file).
2. Requires approval and has a measured trade-off: `engineering-manager.md` retirement (loses V18-subagent launchability; V19 unaffected).
3. Not safe to remove: all MCPs routed to V19 agents, both plugins, the 8 V19 skills, engineering-workflow, prove-it-works, the V19 roster.
4. No evidence justifies removing any of the 50 other inherited skills.
5. Stitch and Chrome DevTools MCP are outside the V19 desired configuration (2026-12-19 amendment); the live global profile still contains them and removing them there requires separate authorization.
