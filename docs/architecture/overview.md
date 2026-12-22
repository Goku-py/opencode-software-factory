# Factory Architecture

Configuration **V22** (installer **1.1.0**), one 33-agent roster: the `factory-director`
primary plus 32 specialist subagents.

## Principle

Natural-language instructions are a preference, not a guarantee. Every critical behavior
has a **runtime (permission-config) backstop** plus a **verifiable evidence artifact**:

| Behavior | Prompt rule | Runtime backstop | Evidence |
|---|---|---|---|
| Director delegates only to real specialists | factory-director dispatch contract | `subagent` deny `*`, then allow only the 32 V22 catalog specialists | `validate.py --agents-live` merged-policy probes; child session IDs in `evidence/SESSION_LOG.md` |
| Director doesn't implement specialist work | workflow / catalog contract | `edit`, `shell` and Code Mode `execute` deny for the Director; static write denies for read-only agents | `validate.py` semantic checks; merged-policy probes |
| Specialists stay in their tree | specialist catalog contract | `edit` allow own / deny other; `subagent` deny `*`; shell classified per command | `permission_regression.py`; ownership checks in `dispatch_plan.py` |
| Shell writes are checked | policy + guard | `config/policy/shell.json` classes (`read_only` allow, `mutating` ask, `destructive_or_network` deny) plus the `factory-shell-guard` plugin and static read-only write denies | `policy_corpus_check.py`, `shell_guard_cli_test.py` |
| Independent work runs concurrently | "launch ready frontier in one step" | subagents always run in background child sessions (platform behavior) | planner rounds in `dispatch_plan.py` + `dispatch_regression.py` |
| No model hijack | - | no `model` field in project config or agents | `validate.py` asserts absence |
| No config clobbering | - | installer never overwrites an existing `opencode.json`; backs up before any overwrite | sandbox install/rollback test with hash verification |

Live per-tool denial still needs a model session; the merged effective policy and
ownership probes are automated, a live denial is reported as not tested.

## Layout

```
AGENTS.md                  repo instructions (director + safety rules)
.opencode/
  opencode.jsonc           project config: default_agent=factory-director, no model, no MCP duplication
  agents/                  factory-director (primary) + 32 specialist subagents (generated)
  skills/                  10 bundled lazy skills (factory-delegation is the delegation protocol)
  plugins/factory-runtime/ metadata-only runtime event log
  plugins/factory-shell-guard/ V22 shell write guard (runtime veto + audit)
config/
  source/                  authored inputs: agent-catalog, versions, skills inventory, improvement registry, dependencies
  generated/               derived outputs: opencode.template.json, agent-routing.json, component-manifest.json
  policy/                  authored policy: global.json, agents.json, paths.json, shell.json
  schema/                  JSON Schemas for the policy files
scripts/                   bootstrap.ps1, install.py, rollback.py, backup-config.py, doctor.py, validate.py, verify.py, factory_policy.py, factory_shell_check.py, ...
tests/                     installer, configuration and policy regression tests
docs/                      living documentation (architecture, engineering, design, integrations, reference) + history
.github/workflows/ci.yml   installer/config gates on ubuntu/windows
evidence/                  operational evidence records (session log, delegation exceptions, v22 owner subtrees)
fixtures/                  v21 plans and phase-4 fixtures used by regression tests
```

## Status

The 33-agent V22 roster is active and documented in [agent catalog](agent-catalog.md);
orchestration is consolidated under the non-writing `factory-director`
([orchestration](orchestration.md), [dispatch and ownership](dispatch-and-ownership.md)).
The version is **V22**, installer **1.1.0**, artifact
`opencode-software-factory-V22-1.1.0`, sourced from `config/source/versions.json`. This
repository is the installer only: historical reports, example applications and demo
fixtures are kept outside it. The live global profile is managed only through the
installer/update/rollback commands - see [recovery](../getting-started/recovery.md).
