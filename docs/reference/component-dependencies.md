# Component dependency matrix

Configuration **V22**. Every proposed change must survive this matrix. "Impact if removed" is
the reason a component is not on the removal list. The authored dependency list is
`config/source/`.

## Agent dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| factory-director | 32 V22 specialists; skills factory-delegation, recall, product-specification, git-worktree-isolation, project-verification, system-design, feature-map-statechart; github/context7/codegraph/firecrawl/markitdown/supermemory tools; `default_agent` | default routing | whole orchestration breaks |
| 32 V22 specialists | own skills; own MCP tools; owned edit scopes | factory-director | the Director loses that domain owner |
| qa-verifier | verification skills; approved test commands | Director, implementation owners | independent verification gate lost |

There is no wildcard `subagent` allow on any agent: only the Director delegates, and it can
launch only catalog IDs.

## Skill dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| 13 repo-owned CORE skills | none external | V22 agents (see `config/generated/agent-routing.json`) | the owning agent loses a documented capability |
| 17 pinned motion skills | pinned upstream checkout | FULL profile and design/frontend roles | motion/design capability lost in FULL |
| 53 user-inherited skills | the user's global library | whichever agents declare them | that capability is unavailable until the user installs it |

The inventory is `config/source/skills.inventory.json` (95 entries). No skill depends on another
skill for loading.

## MCP dependencies

| Server | Depends on | Impact if removed |
|---|---|---|
| github | `GITHUB_TOKEN` | GitHub read tools break for agents that declare them |
| context7 | `CONTEXT7_API_KEY` | docs lookups break for them |
| firecrawl | `FIRECRAWL_API_KEY` | web extraction breaks |
| supermemory | OAuth/service | memory workflows break |
| markitdown | `uvx` | document conversion breaks |
| playwright | npx, Node, Chrome | browser verification breaks |
| codegraph | `codegraph` CLI, an indexed repo | graph queries fail until indexed |

## Plugin dependencies

| Component | Depends on | Required by | Impact if removed |
|---|---|---|---|
| factory-runtime | Node; `XDG_STATE_HOME` or `~/.local/state`; project dir | runtime evidence logging | loses the metadata-only session/tool audit trail |
| factory-shell-guard | Node; `scripts/factory_shell_check.py` | shell write veto and audit | write enforcement falls back to static policy only |
| opencode-supermemory (optional) | supermemory MCP service + OAuth; npm runtime | memory recall in sessions | memory features lost even if the MCP stays |

## Configuration dependencies

| Component | Depends on | Impact if changed |
|---|---|---|
| `default_agent: factory-director` | `agents/factory-director.md` exists and is primary | if missing, OpenCode falls back to `build` |
| `config/source/versions.json` | `VERSION` mirrors the installer version | version drift; validated |
| `config/policy/*.json` | `config/schema/*.schema.json`, the catalog | invalid or drifting policy |
| `config/generated/*` | `config/source/*` | drift is a verification failure |
| global `permissions` array | all agents (merged before agent rules) | changes affect every agent |
| `mcp.servers` block | agents' MCP tool IDs | renaming/removing a server breaks declared tools |
| `plugins` array | npm plugin packages | startup failure if a package is missing |
| model/provider + auth | user-owned | must never be altered by cleanup |

## Removal-safety conclusions

1. Not safe to remove: all MCPs routed to V22 agents, the runtime-log and shell-guard plugins,
   the 13 CORE skills, the V22 roster.
2. The optional supermemory plugin may be omitted if you do not use Supermemory.
3. Stitch and Chrome DevTools MCP are outside the desired configuration; removing them from a
   live profile requires separate authorization.

## History

The V19/V21 version of this matrix (with V18/V19 agent IDs and the `engineering-manager` edge)
is superseded. See the [V21 record](../architecture/v21.md) and the
[history index](../history/README.md).
