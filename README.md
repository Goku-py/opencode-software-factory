# OpenCode V23

V23 is a project-local OpenCode configuration with **21 agents**. One orchestrator coordinates 20 specialists in research, planning, design, coding, editing, diagnosis and verification. The [agent roster](AGENT-ROSTER.md) lists each responsibility.

## Installation

Preview installation into an existing project directory, then apply it when ready.

```powershell
python scripts/install.py D:\\path\\to\\project
python scripts/install.py D:\\path\\to\\project --apply
```

The installer copies agents, skills, the team catalog and coordination tools. It preserves the selected model and provider and stops on conflicting files or configuration. Resolve alternate JSONC configuration files before installing. Run OpenCode from the target project.

## Prompt for your setup agent

Open your agent in the cloned V23 repository and replace `PROJECT_PATH` with the absolute path of the project you want to configure. Copy this prompt into the agent.

```text
Install OpenCode V23 into PROJECT_PATH and make it ready to use.

Read the V23 README and inspect the target project's existing OpenCode configuration. Run python scripts/verify.py in the V23 repository. If OpenCode is installed, also run python scripts/verify.py --check-opencode.

Preview with python scripts/install.py "PROJECT_PATH". If the preview succeeds, apply with python scripts/install.py "PROJECT_PATH" --apply. Preserve the project's selected model and provider. If files or configuration conflict, explain the conflict and ask me how to resolve it before overwriting anything.

From the target project, check that OpenCode discovers the 21 V23 agents and the find-skills skill. Check MCP connection status with opencode mcp list. Tell me which credentials, browser sign-ins or local tools are still needed. Never print or store credential values.

Verify the installed files against the V23 source and report the commands, results and any remaining setup steps. Leave the global OpenCode profile unchanged. Do not push, deploy or publish.
```

## MCP setup

The configuration defines GitHub, Context7, Firecrawl, MarkItDown and Supermemory. Set `GITHUB_TOKEN`, `CONTEXT7_API_KEY` and `FIRECRAWL_API_KEY` as needed. MarkItDown requires `uvx`. Authenticate Supermemory through OpenCode if required. Use `opencode mcp list` or `/mcps` to inspect connections. Set a server’s `disabled` field to true to keep it disconnected.

## Coordination and skills

The orchestrator routes independent reviews in parallel and requests peer checks of disputed findings. The task ledger records a writer and required reviewers. Skills under `.opencode/skills/` cover planning, architecture, testing, review, design, motion, performance, security and instruction evaluation.

The ledger cannot intercept direct edits or establish who performed a check. See [workflow details](ROSTER-IMPLEMENTATION.md) for its commands.

## Temporary skills

The project includes [find-skills](.opencode/skills/find-skills/SKILL.md), adapted from Vercel's skill. On substantial tasks, agents use it to decide whether additional guidance would help. The orchestrator coordinates searches and avoids duplicate downloads.

```powershell
python scripts/task_skills.py search react accessibility
python scripts/task_skills.py stage TASK owner/repo skill-name --ref COMMIT
python scripts/task_skills.py clean TASK skill-name
```

Search uses the pinned Skills CLI and requires Node.js and npx. Staging downloads a public GitHub skill at a resolved commit into the task cache under `.opencode/tasks/skill-cache/`. The orchestrator discloses the selected skill, source, commit, purpose and limitations before applying it. Agents read the staged `SKILL.md` and relevant references directly. Bundled scripts remain subject to normal command permissions.

The task cache is ignored by Git and is outside OpenCode's permanent skill directories. Clean the staged copy after the task. Cleanup refuses modified files. Search and staging need network access and can fail if GitHub or the registry is unavailable.

## Verification

```powershell
python scripts/verify.py
python scripts/verify.py --check-opencode
```

The first command checks configuration and workflow behavior. The second also checks isolated OpenCode agent discovery. Live MCP authentication and model-driven delegation require separate checks in the target environment.
