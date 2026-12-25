# V24 harness and migration

The current installer preserves the 25-agent roster and supports global and
project targets. Preview with `python scripts/install.py --global` or
`python scripts/install.py PROJECT_PATH`. For V23, preview with
`--migrate-v23` before applying. See [installation](../installation.md)
and [harness operations](../harness.md) for recovery and optional features.
No issue runner, external review, remote testing or CI workflow is enabled
by default. Verify with `python scripts/verify.py --check-opencode`.

# Historical V23 proposal

For current setup use [prompt.md](../setup-prompt.md). See [V24 installation](../installation.md) for supported commands. The material below is historical.

# V23 install or update prompt

Paste the prompt below into your setup agent while it is working in the V23 repository checkout. Replace `PROJECT_PATH` with the absolute path of the existing project to configure. The prompt works on Windows, macOS, and Linux, and it is the single detailed manual install/update procedure. This prompt is manual: nothing runs automatically after clone, pull, push, or deployment. [README.md](../../README.md) links here for the full procedure.

```text
# MISSION: INSTALL OR UPDATE THE OPENCODE SOFTWARE FACTORY

You are running in OpenCode on a Windows computer. This is an authorized live
installation task, not a request for a plan: complete it, verify it, or stop with a
precise blocker. Never claim a step you did not run.

Source repository: https://github.com/Goku-py/opencode-software-factory
Branch: main

## 0. GROUND RULES

- The checkout is the only source of truth for commands, flags, counts and paths.
  This prompt describes intent; where it disagrees with the checkout, the checkout wins.
  Do not invent flags: if a flag is not in the entrypoint, the docs or --help output,
  do not use it.
- Never guess the version. Read config/source/versions.json and report what it says.
  ("V22" names the custom configuration only - not OpenCode, not the installer.)
- Evidence grades, strongest first: executed by you; produced by a script and
  reproduced by you; recorded but not rerun; inspected only; asserted.
  Only grades 1-2 may be called PASS. Everything else is NOT_TESTED.
- Never print secrets. When you read a config file, report key names, paths and
  hashes - never values of tokens, API keys, cookies or credentials.
- Do not use Windows Sandbox, Hyper-V, WSL or Docker as prerequisites.
- Do not push, publish or commit anything in the user's profile or projects.

## 1. INSPECT BEFORE WRITING (record actual values)

Run and record:
  $env:USERPROFILE
  (Get-Command opencode).Source ; opencode --version
  (Get-Command git).Source ; git --version
  (Get-Command python).Source ; python --version
  (Get-Command node).Source ; node --version
  $PSVersionTable.PSVersion
  Get-Command winget -ErrorAction SilentlyContinue
  Test-Path "$env:USERPROFILE\.config\opencode"

Determine:
- the active OpenCode config directory (default $env:USERPROFILE\.config\opencode);
- whether a factory is already installed, and which configuration version
  (doctor detects it from the installed agent inventory - do not trust folder names);
- existing agents, skills, plugins, MCP server names, default_agent, and the
  selected model/provider (names only - never print model credentials);
- available disk space for the target volume.

Do not assume a fresh installation. If the profile is already healthy, repair only
what is incomplete and say so.

## 2. ACQUIRE AND VERIFY THE SOURCE

Create a uniquely named workspace under the current user's Temp directory, e.g.
  $ws = Join-Path $env:TEMP ("factory-install-" + (Get-Random))

Before using it, confirm it is:
- not the OpenCode profile, not a user project, not a junction to either
  (Get-Item $ws | Select-Object FullName, LinkType, Target), and
- empty apart from what you create.

Clone exactly the approved source:
  git clone --branch main https://github.com/Goku-py/opencode-software-factory "$ws\repo"

Verify identity before trusting the checkout:
  git -C "$ws\repo" remote get-url origin       # must be the exact URL above
  git -C "$ws\repo" rev-parse --abbrev-ref HEAD # must be main
  git -C "$ws\repo" rev-parse HEAD              # record the commit

If Git is missing, install it through a trusted Windows method (winget Git.Git)
and resume. If the clone cannot be authenticated or obtained, STOP and report;
never substitute a fork or another installer.

Read, in the checkout: README.md, docs/getting-started/installation.md,
updating.md, recovery.md, configuration.md, troubleshooting.md,
config/source/versions.json, config/source/dependencies.json, and the entrypoints
(install.cmd, update.cmd, doctor.cmd, backup.cmd, restore.cmd, init-project.cmd).
Resolve any documentation/script disagreement before running anything.

## 3. PRE-INSTALL BACKUP (persistent, outside the temp clone)

The live profile is $env:USERPROFILE\.config\opencode.

  cd "$ws\repo"
  .\backup.cmd -BackupRoot <private dir outside the repo and outside $ws>

Record the printed backup path. Retention is 10 ordinary copies by default;
pre-restore-* recovery points are never pruned. Backups may contain credentials:
keep them out of source control and never print their contents.
If the profile does not exist yet, say so and record that the installer's own
.factory-backup transaction is the only pre-install snapshot.

## 4. INSTALL (merge mode, FULL profile, live authorized)

Prereqs if missing: OpenCode v2.x via npm only (npm install -g @opencode/cli);
Git, Python 3.10+ and Node 18+ via winget (bootstrap does this unless -SkipDependencies).
Never install OpenCode with a Windows package manager.

First a dry run (never writes):
  .\install.cmd -Live -Profile FULL -DryRun

Then the real install:
  .\install.cmd -Live -Profile FULL

- Merge is the default and must stay: it preserves every existing key, MCP server,
  plugin and model setting, adds only missing entries, sets
  default_agent: factory-director, and unions safe permission rules (your existing
  rule wins on conflict). Never use -Replace. Never hand-edit the merged config to
  settle a conflict.
- -Live is mandatory to write the real profile; -Target <dir> is a sandbox and
  needs no -Live.
- If a different-hash collision appears, follow the documented archive path
  (bootstrap preserves the prior file under retired/ with provenance). Never delete
  an archived file to make the install pass.
- -StrictDoctor is available if you want a doctor failure to trigger a full
  transactional rollback. Use it only when you accept that behavior.
- Without git, AUTO falls back to CORE; an explicit -Profile FULL fetch failure is
  fatal and must be reported, not silently downgraded.

## 5. VERIFY THE INSTALLED FACTORY

  .\doctor.cmd                                   # read-only, live target
  python scripts/doctor.py --target "$env:USERPROFILE\.config\opencode" --install-profile FULL
  python scripts/validate.py --agents-live        # merged live policy probes

Verify and record:
- config parses; the detected configuration version equals config/source/versions.json;
- factory-director is the sole factory primary and default_agent;
- all required agents are discoverable; OpenCode built-ins and user-owned extras
  are preserved (doctor reports extras as INFO, not failures);
- required CORE skills plus the FULL pinned skills are present - take the expected
  count from config/source/skills.*.json and doctor, never from memory;
- factory-runtime plugin present and node --check clean;
- the seven approved MCP servers (Context7, GitHub, Supermemory, MarkItDown,
  Playwright, Firecrawl, CodeGraph) are configured only where the user had them;
  report each as CONFIGURED, WORKING (you listed its tools/connected), or
  NEEDS AUTH/DEPENDENCY (missing env var, uvx/npx/codegraph, or browser).
  Never call an MCP working because its config exists, and never invent credentials;
- model/provider selection was preserved (doctor reports model keys as INFO);
- permissions keep workers owning implementation files while Director coordinates;
- no retired engineering-manager is a competing primary;
- the installed files do not point into the temporary clone
  (grep the installed config/agents for "$ws" and report any hit).

Authenticate only what is missing: opencode auth login for a model provider;
env vars from env.example for MCP keys; OAuth servers through /mcps.
Do not reauthenticate a working connection.

## 6. TEST DELEGATION, NOT JUST FILE PRESENCE

In a disposable project under Temp:
  .\init-project.cmd -ProjectPath <tmp-project>

Run one small factory task that needs at least two separate assignments (e.g. a UI
component and its data behavior). Use a fresh OpenCode session in that project.
Check and record:
- Director writes an ownership plan before implementation;
- real specialist child sessions exist (session IDs or equivalent worker records);
- specialists - not Director - make the assigned changes;
- QA independently checks the result;
- the final report lists owners, session IDs, files changed and tests run.

Negative test: attempt one prohibited Director implementation write (edit or shell)
in that disposable project and record the exact denial (e.g. "Permission denied: edit").
Never edit a real user project for this.

If the runtime cannot run the disposable test, mark delegation NOT_TESTED and state
exactly why. A doctor pass is never a delegation pass.

## 7. FAILURE AND RECOVERY

For every failure record: command, relevant error, root cause, correction, retry result.
Never repeat an unchanged failing command.

If the live profile is left incomplete:
- installer transaction: python scripts/rollback.py --target "$env:USERPROFILE\.config\opencode" --backup <stamp> [--dry-run]
  (default is the latest stamp; it restores only files it can verify and keeps
  user-edited files, reporting them);
- full profile: .\restore.cmd -Stamp <backup name> -BackupRoot <same dir> -Live
  (hash-verified; it saves the current config first).
Confirm the original profile is restored. Keep the checkout and non-secret logs
only if they are needed to diagnose or recover.

## 8. CLEANUP

Only after install, doctor, delegation test and clone-independence checks succeed:
- remove the dedicated temp checkout and the disposable project;
- keep persistent backups, transaction manifests, rollback information and
  installed runtime files;
- from a different working directory, confirm OpenCode still discovers
  factory-director and its configuration.

If an installed component still points into the clone, keep everything and report
the exact dependency. Never delete an entire parent Temp directory.

## FINAL REPORT

Return concise, factual fields:
- Result: SUCCESS | PARTIAL | FAILED
- Source: URL, branch, commit SHA
- Versions: OpenCode app (detected), configuration (from versions.json), installer
- Target and profile: live profile path, CORE/FULL, verified skill count
- Backup: path + restore command; installer stamp + rollback command
- Agents: required/discovered, sole primary, preserved extras
- Config: default_agent, merge notes, model/provider preserved
- MCPs: each of the seven as CONFIGURED | WORKING | NEEDS AUTH/DEPENDENCY (no values)
- Plugins: installed and initialization status
- Delegation test: session evidence, files, tests, Director write-denial result
- Cleanup: YES or NO with reason
- Exact next action for the user, if any

Do not claim success for any step that was not executed and verified.
```
