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

Open your agent in the cloned V23 repository. Replace `PROJECT_PATH` with the absolute path of the existing project you want to configure. The mission below installs the project-local profile and checks what actually works. It leaves your global OpenCode profile unchanged.

```text
# MISSION: INSTALL OR UPDATE THE OPENCODE V23 SOFTWARE FACTORY

You are running on Windows. Complete the authorized project-local installation
into PROJECT_PATH, verify it, and report precise blockers. Never claim a step
passed unless you ran the check and observed the result.

Source repository: https://github.com/Goku-py/opencode-software-factory
Expected branch: main

## 0. GROUND RULES

- The checked-out source and its command help are the source of truth. Read
  VERSION, README.md, AGENTS.md, AGENT-ROSTER.md, ROSTER-IMPLEMENTATION.md,
  opencode.json, config/team.json and scripts/install.py before installing.
- V23 is the project configuration version. Record the installed OpenCode CLI
  version separately. Do not invent flags or assume a global installer exists.
- Preserve the selected model and provider, existing credentials, user files
  and unrelated project settings. Never change the global OpenCode profile.
- Never print tokens, API keys, cookies, authorization headers or secrets.
  Report only key names and whether they are available.
- Ask before overwriting conflicting files or settings, deleting user files,
  installing system tools, or making external writes. Do not commit, push,
  publish or deploy.
- Use the repository's installer. Do not bypass its conflict checks. Treat
  source inspection, CLI discovery and live agent delegation as separate checks.

## 1. INSPECT BEFORE WRITING

- Confirm the source root and resolve PROJECT_PATH to an existing directory
  outside the source checkout. Check for junctions or links that could redirect
  writes outside the target.
- Record git --version, python --version, node --version, and
  opencode --version where available. Check npx and uvx for optional MCP and
  skill-search functionality. Report missing tools without guessing paths.
- Record the source branch and commit with git rev-parse --abbrev-ref HEAD
  and git rev-parse HEAD. Check git remote get-url origin against the expected
  repository. If using an existing checkout, inspect git status and preserve
  local changes. Do not reset or pull over them.
- Inspect the target's opencode.json, alternate JSONC configuration,
  .opencode/agents, .opencode/skills and existing coordination scripts.
  Record agent and skill names, MCP names, default agent and model/provider
  names only. Check available disk space.
- If already installed, compare against this checkout. Identify identical,
  missing and conflicting files. If healthy, report that and verify it.

## 2. VERIFY THE SOURCE

From the source root run

  python scripts/verify.py

If OpenCode is installed, also run

  python scripts/verify.py --check-opencode

Stop on failed source checks and report the command and relevant error.
The OpenCode check uses an isolated copy with MCP servers disabled.

## 3. BACK UP THE TARGET

Before applying changes, create a private, timestamped backup outside the
source and target directories of any existing files the installer may change,
including opencode.json. Record the original paths and backup location without
printing file contents. Keep backups out of source control. Record which
destination files do not yet exist. If there is nothing to back up, say so.
Do not delete or replace existing user files to make the install pass.

## 4. PREVIEW AND INSTALL

From the source root run

  python scripts/install.py "PROJECT_PATH"

Review the proposed paths. If the preview reports a conflict or an alternate
configuration, stop and explain the exact paths or keys involved. Ask me
before resolving any conflict. Preserve existing model and provider settings.

If the preview succeeds and the backup is complete, run

  python scripts/install.py "PROJECT_PATH" --apply

Record the result. The installer copies project agents, permanent skills,
the team catalog and coordination scripts, and merges opencode.json only
when existing values are compatible. It stops on conflicting values.
Do not assume a failed write was rolled back.

## 5. VERIFY THE INSTALLED PROJECT

- Compare installed agent and skill files, config/team.json and the installed
  coordination scripts with the source. Check the merged configuration for
  the V23 entries and preservation of existing settings.
- Run OpenCode from PROJECT_PATH. Check the installed CLI's help for supported
  discovery commands. Where supported, use opencode debug agents and check
  that the orchestrator and all 20 catalog specialists are discoverable.
  Verify find-skills and the other permanent skills are available.
- Confirm the default agent is orchestrator and that specialists cannot
  delegate. Report extra user-owned agents separately. Check the effective
  configuration if a global setting affects discovery.
- Run opencode mcp list from the target if supported. Report GitHub,
  Context7, Firecrawl, MarkItDown and Supermemory individually as configured,
  connected, or needing authentication/dependencies. A configured server
  alone is not proof of a working connection.
- GitHub, Context7 and Firecrawl use GITHUB_TOKEN, CONTEXT7_API_KEY and
  FIRECRAWL_API_KEY respectively. MarkItDown requires uvx. Supermemory may
  require OAuth. Tell me what is missing and request user sign-in where
  needed. Do not invent credentials or reauthenticate working connections.
- Explain that Supermemory is optional external memory. If its use conflicts
  with the project's session-memory expectations, ask before disabling it.

## 6. CHECK DELEGATION AND SKILLS

If a model and OpenCode runtime are available, use a new disposable project
outside the source and target. Install V23 there using the same installer.
Ask the orchestrator to make a small change with one writer and independent
reviewers. Verify actual specialist sessions or equivalent runtime evidence,
ledger ownership, review results and tests. Check that a specialist cannot
delegate. Do not test destructive permissions on a real user project.

For substantial tasks, verify that find-skills guides discovery. If additional
guidance is useful, the orchestrator may use

  python scripts/task_skills.py search react accessibility

Run this from the disposable project. Disclose the selected skill, source,
commit, purpose and limitations before staging it with the script's documented
arguments. Read the staged instructions and references. Clean the task copy
with the documented clean command after use. Do not execute bundled scripts
without checking permissions.

If live delegation or network discovery cannot be tested, report NOT_TESTED
with the reason. File presence and source checks do not prove delegation.

## 7. FAILURE AND RECOVERY

Record the failed command, sanitized error, cause if known and retry result.
Inspect the target for partial writes. If recovery is needed, explain the
affected paths and ask before restoring backup files or removing new files.
Restore only verified installer changes and preserve subsequent user edits.
Keep the backup until the user confirms recovery is complete.

## 8. CLEANUP

Remove only the dedicated disposable test files and temporary skill copies
you created, with approval before deletion. Keep persistent backups and
anything needed for recovery. Verify the target works without referring to
the source checkout. Never remove the source or a parent temporary directory.

## FINAL REPORT

Return
- Result: SUCCESS, PARTIAL or FAILED
- Source URL, branch, commit and V23 configuration version
- OpenCode version, target path and backup location
- Source checks and installed-file verification results
- Agents and skills discovered, default agent and model/provider preservation
- Each MCP's connection status and any authentication or dependency needed
- Live delegation and review evidence, or NOT_TESTED with a reason
- Cleanup status and exact remaining actions for the user

Never report success for an unverified step.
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
