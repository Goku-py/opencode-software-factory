# Historical V23 proposal

For current setup use [prompt.md](prompt.md). See [V24 installation](docs/installation.md) for supported commands. The material below is historical.

# V23 install or update prompt

Paste the prompt below into your setup agent while it is working in the V23 repository checkout. Replace `PROJECT_PATH` with the absolute path of the existing project to configure. The prompt works on Windows, macOS, and Linux, and it is the single detailed manual install/update procedure. This prompt is manual: nothing runs automatically after clone, pull, push, or deployment. [README.md](README.md) links here for the full procedure.

```text
# MISSION: INSTALL OR UPDATE THE OPENCODE V23 SOFTWARE FACTORY

Install or update the project-local OpenCode V23 profile in PROJECT_PATH, verify
what can actually be verified, and report precise blockers. Never claim a step
passed unless you ran it and observed the result.

Source repository: https://github.com/Goku-py/opencode-software-factory
Expected branch: main

This procedure is cross-platform. It runs on Windows, macOS, or Linux. Use the
platform's native shell and a Python 3 launcher (py -3 or python on Windows;
python3 on macOS or Linux when python is not Python 3). Commands below show
python; substitute the equivalent Python 3 launcher. Quote paths that may
contain spaces. Do not assume PowerShell-only syntax.

## 0. GROUND RULES

- The latest local checkout and its command help are the source of truth. Read
  VERSION, README.md, prop.md, AGENTS.md, AGENT-ROSTER.md,
  ROSTER-IMPLEMENTATION.md, opencode.json, config/team.json,
  scripts/install.py, scripts/verify.py, and relevant --help output before
  installing. Do not rely on remembered documentation.
- V23 is the project configuration version. Record the installed OpenCode CLI
  version separately. scripts/install.py accepts only a target directory and
  optional --apply; scripts/verify.py accepts optional --check-opencode. Do
  not invent flags or assume a global installer exists.
- Preserve the selected model and provider, existing credentials, user files,
  and unrelated project settings. Never change the global OpenCode profile,
  global configuration, shell profiles, or any existing file outside the
  authorized project-local installation, source update, and backup described
  below.
- Never print tokens, API keys, cookies, authorization headers, file contents,
  or other secrets. Report only key names and whether they are available.
- Ask before overwriting conflicting files or settings, deleting user files,
  moving or deleting alternate configuration, installing system tools,
  fetching or merging updates to the source checkout, running npx package
  downloads, or making external writes. Do not commit, push, publish, or
  deploy.
- Use the repository's installer. Do not bypass its conflict checks, edit the
  installer to make an install pass, or change the source to resolve a target
  conflict. Treat source inspection, CLI discovery, runtime probes, and live
  agent delegation as separate checks.
- Stop if the target, source checkout, or authorization is ambiguous. Report
  the exact paths, keys, and options involved instead of guessing.

## 1. CONFIRM THE LATEST LOCAL CHECKOUT

- Locate the source root: the directory containing VERSION, opencode.json, and
  scripts/install.py. Confirm VERSION and record the configuration version.
- Record the operating system and available tool versions: git --version,
  python --version (or python3 --version / py -3 --version), node --version,
  and opencode --version where available. Check npx and uvx for optional skill
  search and MCP dependencies. Report missing tools without guessing paths.
- Check the source checkout before using it:
  - git rev-parse --show-toplevel
  - git rev-parse --abbrev-ref HEAD
  - git rev-parse HEAD
  - git status --short --branch
  - git remote get-url origin
- Do not echo or paste raw output from git remote get-url origin. Report only
  a credential-stripped origin (host and repository path); never print
  embedded userinfo or tokens.
- Confirm origin matches the expected repository and the branch is main. If
  this is not a Git checkout, origin differs, the branch is not main, or HEAD
  is detached, record the commit or note that none is available. Do not fetch,
  pull, reset, or overwrite anything; report the situation and ask before
  continuing.
- To use the latest remote checkout, require branch main, a clean working tree,
  and the expected origin. Ask the user before running git fetch origin. With
  approval:
  - git fetch origin
  - Compare HEAD with origin/main (for example
    git rev-list --left-right --count HEAD...origin/main).
  - If HEAD is strictly behind origin/main, ask the user before running
    git merge --ff-only origin/main unless the user explicitly approved both
    steps together.
  - If HEAD is ahead or diverged, do not reset or overwrite anything. Report
    the exact status and ask whether to continue with the current local commit.
  - If fetching fails, approval is declined, or the remote is unavailable,
    record the current commit and state that the latest remote revision could
    not be verified. Do not claim the checkout is latest. With the user's
    agreement, continue with the current commit and report the latest-remote
    check as NOT_TESTED.
- After any approved source update, re-read VERSION and the files listed above
  because the checkout may have changed.

## 2. INSPECT THE TARGET BEFORE WRITING

- Resolve PROJECT_PATH to an existing directory outside the source checkout.
  It must not be the source root, inside the source checkout, or a parent
  directory that contains the source checkout. The installer rejects a target
  equal to or inside the source; also avoid targeting a parent of the source.
- Check for symbolic links, junctions, or other reparse points in the
  destination path that could redirect writes outside PROJECT_PATH. The
  installer rejects destination escapes, but report any suspicious link before
  proceeding.
- Inspect PROJECT_PATH for opencode.json, opencode.jsonc,
  .opencode/opencode.json, .opencode/opencode.jsonc, .opencode/agents,
  .opencode/skills, and existing coordination scripts. Record agent and skill
  names, MCP names, default agent, and model/provider names only. Do not print
  configuration values that may contain secrets. Check available disk space.
- If an alternate configuration exists (opencode.jsonc,
  .opencode/opencode.json, or .opencode/opencode.jsonc), the installer will
  refuse to run. Stop, report the exact alternate path, and ask the user how
  to resolve it. Also treat any symlink or reparse point at those paths as a
  conflict even if its target is missing; do not rely on installer detection
  for a dangling link. Do not delete, rename, or merge it yourself.
- If opencode.json is a symbolic link, the installer will refuse it. Stop and
  report it. Do not replace the link.
- If V23 is already installed, compare target files with the source and
  identify identical, missing, and conflicting files. Record the target's
  current commit or version if it can be determined. Do not overwrite local
  edits to make the install pass.

## 3. VERIFY THE SOURCE

From the source root run

  python scripts/verify.py

If OpenCode v2.6.7 is installed, also run

  python scripts/verify.py --check-opencode

The first command checks that generated agents match the catalog, runs the
repository tests, and repeats profile tests in a fresh disposable project copy.
It requires Python 3 and Node.js on PATH, but no network access or credentials.
Stop and report the command and sanitized error if this core check fails.

The optional --check-opencode command requires OpenCode v2.6.7. It checks
isolated discovery of all 25 roles and runs an isolated plugin/runtime probe.
If OpenCode is absent or another version is installed, record that check as
NOT_TESTED with the reason and continue with the project-local installation;
do not claim it passed and do not install, upgrade, or downgrade system tools
without approval. If v2.6.7 is present and the check fails, stop and report the
failure.

The verify.py output is evidence for the source checkout and its isolated
fixture only. Do not use it as evidence that live model-driven dispatch, MCP
connections, or the target project's runtime behavior passed.

## 4. PREVIEW THE INSTALL OR UPDATE

From the source root run

  python scripts/install.py "PROJECT_PATH"

The preview writes nothing. It prints only files that would be written: new
files and, when a compatible merge changes opencode.json, opencode.json
itself. Existing files with identical contents are left untouched.

Review every proposed path. The installer stops before writing if it finds:

- an alternate configuration file, a symlinked opencode.json, or a destination
  path that escapes PROJECT_PATH;
- an existing destination file whose contents differ from the source, or a
  destination that cannot be read as a regular file (reported as
  "Existing file conflicts: <path>");
- opencode.json values that are incompatible with the V23 configuration
  (reported as "Configuration conflict at <key path>").

Stop manually on any alternate-config symlink or reparse point, including a
dangling link the installer may not detect. These containment and conflict
checks are preflight checks, not a sandbox against concurrent filesystem
changes; use a trusted target and do not run apply while paths may be changing.

Configuration merge behavior: existing keys not defined by V23 are preserved,
including the selected model and provider. Nested objects are merged
recursively. Existing values that are equal to the incoming value are accepted.
A different existing scalar or array, or an object/non-object mismatch, at an
incoming key—such as a different permissions array or an MCP server field—is a
conflict and stops the install.

If the preview fails or reports any conflict or error, stop. Report the exact
paths or keys involved and ask the user before resolving them. Never delete,
overwrite, rename, or edit target files or configuration to bypass a conflict.
If the preview reports that no files need writing, record that result and
confirm it with the installed-file checks later; --apply would report
"Installed 0 files."

## 5. BACK UP THE TARGET BEFORE APPLY

The installer does not create a backup. Before applying changes, create a
private, timestamped backup outside both the source checkout and PROJECT_PATH.
Include every existing file that the preview says will be changed; at minimum
back up the existing opencode.json when it is present. Record the original
paths, which destination files existed or did not exist, and the backup
location without printing file contents or secrets. Use restrictive
permissions appropriate to the platform and keep backups out of source
control. If there is nothing to back up, state that explicitly.

Do not apply if the backup is incomplete, unreadable, or placed inside the
source or target project.

## 6. APPLY THE PROJECT-LOCAL CHANGES

Only after the preview succeeds and the backup is complete, run

  python scripts/install.py "PROJECT_PATH" --apply

The installer copies project agents, permanent skills, config/team.json, the
v23-dispatch plugin, and coordination scripts, and writes the compatible
opencode.json merge. It writes each planned file through a temporary file in
the destination directory and an atomic replace. It is not a transaction
across files: if a write fails partway through, earlier writes can remain.
Do not assume a failed apply was rolled back, and do not retry blindly.

Record the command output and result. An update is conflict-protected rather
than an automatic overwrite: if an installed agent, skill, script, or config
value differs from the updated source, the preview or apply stops with an
exact conflict. Report it and ask the user how to resolve it; preserve the
user's version until authorized otherwise. Never delete extra user-owned files.

## 7. VERIFY THE INSTALLED PROJECT

- Compare installed agents, skills, config/team.json, the plugin, and the
  coordination scripts with the source checkout. Check opencode.json for the
  V23 entries and for preservation of existing values, including the selected
  model and provider and unrelated keys. Confirm the installer changed no
  files outside PROJECT_PATH; separately account for the user-created backup
  and any source-checkout update the user explicitly approved. Confirm the
  global OpenCode profile and credentials were left untouched.
- Run OpenCode from PROJECT_PATH. Check the installed CLI's help for supported
  discovery commands. Where supported, use `opencode debug agents` and verify
  that the orchestrator and all 24 catalog specialists are discoverable: 25 V23
  roles total. Confirm default_agent is orchestrator, the orchestrator is
  primary, and the specialists are subagents. Report extra user-owned agents
  separately. If a global setting affects discovery, report it without
  changing the global profile.
- Check that find-skills and the other permanent project skills are
  discoverable. Report any discovery command that is unsupported by this
  OpenCode version as NOT_TESTED.
- Confirm the repository configuration keeps all non-writer specialists
  read-only (including reviewers, researchers, planners, designers, debuggers,
  and agent-maintainer), denies native subagent dispatch and child shell
  access, and routes file edits through scoped dispatch. These are
  configuration and runtime checks, not proof of live model-driven behavior.
- Run `opencode mcp list` from PROJECT_PATH where supported. Report GitHub,
  Context7, Firecrawl, MarkItDown, and Supermemory individually as configured,
  connected, or needing authentication or dependencies. A configured server
  alone is not proof of a working connection. If the command is unavailable,
  mark live MCP status NOT_TESTED.
- GitHub, Context7, and Firecrawl use GITHUB_TOKEN, CONTEXT7_API_KEY, and
  FIRECRAWL_API_KEY respectively. MarkItDown requires uvx. Supermemory may
  require OAuth. Tell the user what is missing and request sign-in where
  needed. Do not invent credentials, print values, or reauthenticate working
  connections. Supermemory is optional external memory; if enabling or
  disabling it conflicts with the project's session-memory expectations, ask
  before changing it.

## 8. CHECK DELEGATION AND SKILLS IN DISPOSABLE PROJECTS

If a model and the OpenCode runtime are available, create a new disposable
project outside both the source checkout and PROJECT_PATH. Install V23 there
with the same preview/apply procedure. Ask the orchestrator to make a small
change with one writer and independent reviewers. Verify actual specialist
sessions or equivalent runtime evidence, ledger ownership, review results, and
tests. Check that a specialist cannot delegate. Do not test destructive
permission behavior on a real user project.

For substantial tasks, verify that find-skills guides discovery. From the
disposable project the orchestrator may run

  python scripts/task_skills.py search react accessibility

The search command runs `npx --yes skills@1.12.2 find ...`, which downloads
and executes the pinned npm CLI; ask the user before the first search and
treat it as a network and package-execution action. If additional guidance is
useful, disclose the selected skill, source,
license, pinned commit, purpose, and limitations before staging it with the
script's documented arguments (stage TASK owner/repo skill-name --ref COMMIT,
plus --path only when the skill path is ambiguous). Read the staged SKILL.md
and relevant references. Inspect bundled scripts before executing them. Clean
the task copy with the documented clean command after use; cleanup refuses
modified files. Search and staging require network access and can fail.

If live delegation, runtime discovery, MCP connections, or network skill
search cannot be tested, report each as NOT_TESTED with the reason. File
presence and source checks do not prove delegation or live runtime behavior.

## 9. FAILURE AND RECOVERY

Record the failed command, sanitized error, cause if known, and retry result.
Inspect the target for partial writes. The installer has no rollback. If
recovery is needed, explain the affected paths and ask before restoring backup
files or removing new files. Restore only verified installer changes from the
recorded backup and preserve any subsequent user edits. Keep the backup until
the user confirms recovery is complete.

## 10. CLEANUP

Remove only the dedicated disposable test files and temporary staged skill
copies you created, with approval before deletion. Keep persistent backups and
anything needed for recovery. Verify the target works without referring to the
source checkout. Never remove the source checkout or a parent temporary
directory.

## FINAL REPORT

Return:

- Result: SUCCESS, PARTIAL, or FAILED
- Source URL, branch, commit, V23 configuration version, and whether the local
  checkout was verified as latest
- Operating system, Python launcher, OpenCode version, target path, and backup
  location
- Source check results, preview and apply results, installed-file comparison,
  and preserved model/provider and unrelated settings
- Agents and skills discovered, default agent, and whether global profile and
  credentials were preserved
- Each MCP's status and any authentication or dependency needed, or NOT_TESTED
- Live delegation, runtime probe, and skill-search evidence, or NOT_TESTED with
  a reason for each
- Conflicts found, cleanup status, and exact remaining actions for the user

Never report success for an unverified step. Do not claim live model-driven
dispatch, provider behavior, MCP authentication, host-level filesystem
isolation, or concurrent filesystem race protection from an isolated probe.
```
