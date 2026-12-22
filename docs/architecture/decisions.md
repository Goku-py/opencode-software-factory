# Decisions

Current decisions for configuration **V22** (installer **1.1.0**).

| Area | Decision | Rationale | Status |
|---|---|---|---|
| Configuration version | V22 | Roster consolidation, policy single source of truth, layout migration | DONE |
| Roster | 33 agents: 1 primary + 32 subagents | Six merges, three new roles; capability diff per merge ([V22 roster](v22-roster.md)) | DONE |
| Policy source | Authored `config/policy/{global,agents,paths,shell}.json` | One authored source; `factory_policy.py` is the only runtime loader | DONE |
| Policy schemas | `config/schema/*.schema.json` | A policy file that fails its schema is invalid | DONE |
| Config layout | `config/{source,generated,policy,schema}` | Authored inputs, derived outputs, policy and schemas are distinguishable | DONE |
| Version source | `config/source/versions.json` (schema 2) | Single source of truth for configuration, installer and artifact | DONE |
| Installer version | 1.1.0 (`VERSION` mirrors it) | Installer changes never bump the configuration version | DONE |
| Release artifact | `opencode-software-factory-V22-1.1.0` | Composed by `scripts/package_release.py` | DONE |
| Shell policy | `read_only` allow, `mutating` ask, `destructive_or_network` deny | Classified before execution; strictest segment wins | DONE |
| Push asks | The Director and `platform-engineer` may request `git push` as **ask** - the only destructive/network exceptions | Publishing is requested and approved interactively, never silent; `platform-engineer` still cannot force, mirror, delete, prune, push all, use `+` refspecs or `:branch` deletions, use `git -c/--/-C ... push`, or redirect output to a sensitive path; every other specialist stays push-denied | DONE |
| Write enforcement | Ownership checked for `edit` and shell writes | Static read-only write denies plus the `factory-shell-guard` plugin and post-execution audit | DONE (static); runtime veto needs the plugin |
| Evidence ownership | `evidence/v22/<owner>/` subtrees | Revision-bound, redacted evidence | DONE |
| Profiles | One 33-agent roster always installed; CORE/FULL select skills only | No roster divergence between profiles | DONE |
| Default agent | `factory-director` | Canonical primary | DONE |
| Model/provider | Never touched | User selection must be preserved; no `model` key added anywhere | DONE |
| MCP servers | Seven approved integrations preserved | Merge never duplicates or overwrites servers | DONE |
| Permission enforcement claims | Merged-policy probes are automated; no live per-path tool denial | Runtime denial needs a model session; claims stay bounded | PARTIALLY VERIFIED |

## Evidence boundaries

- Static definitions are NOT runtime enforcement.
- `opencode mcp list` connection success is NOT proof that every agent can or cannot call each tool.
- A marker file or agent name is not proof of delegation; session IDs from actual runs are recorded in `evidence/SESSION_LOG.md`.

## History (V19 era)

The following were V19 decisions. They are superseded and kept as a record:

| Area | Decision | Status then |
|---|---|---|
| V19 payload | Install into the live profile with Merge mode | DONE |
| V18 agents | Preserve all 14 | DONE |
| performance-engineer | Archive V18 copy, install V19 version | DONE |
| engineering-manager | Keep as legacy primary outside V19 scope | PENDING USER STAGE |
| MCP servers | Preserve existing; V19 desired set seven | DONE |
| Supermemory plugin | Preserve 2.3.0 | DONE |
| Factory Runtime plugin | Install and audit | DONE |
| Missing CLI tools (gh, docker, java, ...) | Do not install | SKIPPED |
| Taste Skill | Audit only | PENDING APPROVAL |
| AI Templates skills | Audit sample only | PENDING |
| Repo VERSION mismatch | Resolved in V21: `VERSION` mirrors the version source | FIXED |

See [V21](v21.md) and the [history index](../history/README.md) for the full records.
