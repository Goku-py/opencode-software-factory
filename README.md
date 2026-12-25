# OpenCode V23

V23 is a **project-local OpenCode configuration** that gives an existing project a software-factory workflow with **25 agents**: one `orchestrator` and 24 specialists. This repository contains the V23 profile source: agent definitions, skills, the task ledger and scoped-dispatch plugin, installer, verification suite, and documentation. It does not install or modify a global OpenCode profile.

**Install or update an existing project:** use the [canonical cross-platform install/update prompt](prop.md). It is the single detailed manual procedure for Windows, macOS, and Linux and covers updating the local checkout, source verification, backups, preview/apply, conflicts, preservation of the global profile and credentials, and `NOT_TESTED` limits. The prompt is manual and is not run automatically after clone, pull, push, or deployment. For a quick view of the installer, see [Quick install or update](#quick-install-or-update).

## Architecture: 25 agents

The [agent roster](AGENT-ROSTER.md) defines the responsibilities. The [team catalog](config/team.json) supplies the agent definitions and skill mappings used to generate `.opencode/agents/`.

| Group | Agents | Roles |
| --- | --- | --- |
| Coordination | 1 | `orchestrator` |
| Research and planning | 5 | `researcher`, `web-researcher`, `architect`, `designer`, `debugger` |
| Implementation and editing | 7 | `coder`, `frontend-coder`, `backend-engineer`, `api-engineer`, `data-engineer`, `editor`, `test-engineer` |
| Verification | 11 | `reviewer`, `integration-reviewer`, `regression-reviewer`, `security-reviewer`, `data-reviewer`, `performance-checker`, `accessibility-reviewer`, `visual-reviewer`, `api-reviewer`, `reliability-reviewer`, `dependency-reviewer` |
| Agent maintenance | 1 | `agent-maintainer` |

The `orchestrator` is the default primary agent. The 24 specialists are subagents. All non-writer specialists—including reviewers, researchers, planners, designers, debuggers, and `agent-maintainer`—are read-only; only code and documentation writers can edit, and only paths assigned to them through scoped dispatch. Built-in `plan` and `build` remain available, while `general` and `explore` are disabled in `opencode.json`.

## Scoped workflow

- The orchestrator owns assignments, integration, and final reporting. It alone may call `v23_dispatch`, and only with a task ID; agent and path overrides are rejected.
- Substantial work is recorded in the local task ledger with `scripts/tasks.py`: owner, exact project-relative paths, outcome, acceptance checks, dependencies, risks, verification, and required reviewers. Role-fit is recorded with `start ID --role-fit "reason"` before dispatch.
- Only one writing task can hold the implementation slot at a time. Independent read-only assignments may run in parallel after their dependencies reach review or acceptance.
- Dispatch creates a child session with deny-by-default permissions and edit grants for the task's exact paths. The plugin rechecks active ledger scope and canonical paths when evaluating edits. Native subagent dispatch and child shell access are denied.
- Writers finish and independent reviewers check the work. `check --requires-peer` requires a second peer check recorded with `--verifies`. No agent reviews its own work. The ledger records coordination evidence, not access control.

See [workflow details](ROSTER-IMPLEMENTATION.md) and `python scripts/tasks.py --help` for the ledger commands. The plugin is an application-level boundary: it depends on OpenCode loading it and is not an OS sandbox. Host access, a disabled or missing plugin, and concurrent filesystem races require separate environmental controls.

### Numeric efficiency mechanics and claim limits

These counts are workflow controls for routing and scope, not a performance promise:

- **25 roles are a catalog, not a per-task fan-out.** The orchestrator routes only specialists relevant to the task and risk; the roster does not require invoking every agent.
- **One implementation slot.** `scripts/tasks.py` allows one active writing task at a time, while independent read-only checks can overlap. This limits write collisions and concurrent review scope.
- **13 bundled project skills load on demand.** Skills under `.opencode/skills/` are guidance for relevant tasks, not extra always-active agents. Project skills take precedence over user-global skills.
- **Exact path grants and required independent reviews** keep edits and verification scoped to the assigned files and acceptance checks.

No benchmark is bundled. V23 makes no measured claim that it is faster, cheaper, or lower-token than another workflow.

## Quick install or update

The complete procedure is the [canonical install/update prompt](prop.md). The installer itself accepts only an existing target directory and optional `--apply`:

```text
python scripts/install.py "PROJECT_PATH"
python scripts/install.py "PROJECT_PATH" --apply
```

Replace `PROJECT_PATH` with the absolute path of an existing project outside the V23 source checkout and not a parent directory of it. Run Python 3 with the platform's launcher (`py -3` or `python` on Windows; `python3` on macOS/Linux when needed). The first command is a preview: it writes nothing and lists the files that would be created, plus any compatible `opencode.json` merge. `--apply` writes those planned files.

The installer copies project agents, skills, the team catalog, the dispatch plugin and coordination scripts. It merges `opencode.json` key by key: existing keys not defined by V23 are preserved, matching nested objects are merged recursively, and any other incoming value must be absent or equal to the existing value. A different existing scalar or array, or an object/non-object mismatch, stops with a `Configuration conflict at <key path>` error. Existing unrelated keys, including the selected model and provider, are preserved. It refuses alternate configuration files (`opencode.jsonc`, `.opencode/opencode.json`, `.opencode/opencode.jsonc`), a symlinked `opencode.json`, path escapes, and existing files whose contents differ from the source. Those are conflicts to resolve before applying. Preflight checks assume a trusted, non-concurrent filesystem; stop manually on any alternate-config symlink or reparse point, including a dangling link.

The installer does not create backups and does not roll back a failed apply. Preview and apply both check for conflicts before writing, but a write failure can leave earlier writes in place. Follow [prop.md](prop.md) for the required backup, conflict handling, recovery, and verification steps, especially when updating an existing install. Modified installed files are reported as conflicts rather than overwritten.

## MCP setup

The configuration defines **5 MCP server entries**: GitHub, Context7, Firecrawl, MarkItDown, and Supermemory. Set `GITHUB_TOKEN`, `CONTEXT7_API_KEY`, and `FIRECRAWL_API_KEY` as needed. MarkItDown requires `uvx`. Authenticate Supermemory through OpenCode if required. Where supported, inspect connections with `opencode mcp list` or `/mcps`; a configured server is not proof of a working connection. Set a server's `disabled` field to true to keep it disconnected.

## Temporary skills

The project includes [find-skills](.opencode/skills/find-skills/SKILL.md), adapted from Vercel's MIT-licensed skill. On substantial tasks, agents use it to decide whether additional guidance would help. The orchestrator coordinates searches and avoids duplicate downloads.

```text
python scripts/task_skills.py search react accessibility
python scripts/task_skills.py stage TASK owner/repo skill-name --ref COMMIT
python scripts/task_skills.py clean TASK skill-name
```

Search uses the pinned Skills CLI (`skills@1.12.2`) and requires Node.js and `npx`. The search command runs `npx --yes skills@1.12.2 find ...`, which downloads and executes that package; ask the user before the first search and treat it as a network and package-execution action. Staging downloads a public GitHub skill at a resolved commit into the task cache under `.opencode/tasks/skill-cache/`. The orchestrator discloses the selected skill, source, license, commit, purpose, and limitations before applying it. Agents read the staged `SKILL.md` and relevant references directly. Bundled scripts remain subject to normal command permissions.

The task cache is ignored by Git and sits outside OpenCode's permanent skill directories. Clean the staged copy after the task. Cleanup refuses modified files. Search and staging need network access and can fail if GitHub or the registry is unavailable.

## Verification

Run these from the V23 source checkout:

```text
python scripts/verify.py
python scripts/verify.py --check-opencode
```

The first command checks that generated agent definitions match the catalog, runs the repository tests, and repeats the profile tests in a fresh disposable project copy. It needs Python 3 and Node.js on PATH, but no network access or credentials. The second option additionally requires OpenCode **v2.6.7** and checks isolated discovery of all 25 roles plus an isolated plugin/runtime probe. Other OpenCode versions are `NOT_TESTED` by that probe.

The runtime probe uses an isolated fixture, an explicit parent-session dispatch grant, and stubbed prompt delivery. Live model-driven dispatch, native subagent dispatch, provider behavior, live MCP authentication, and host-level filesystem isolation remain `NOT_TESTED`; verify those separately in the target environment.

## Documentation map

The [documentation index](docs/README.md) lists current entry points, design records, and historical documents. Start with:

- [Canonical install/update prompt](prop.md)
- [Agent roster](AGENT-ROSTER.md)
- [Workflow and ledger details](ROSTER-IMPLEMENTATION.md)
- [Repository instructions for agents](AGENTS.md)
