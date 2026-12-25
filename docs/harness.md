# V24 repository harness

## Repository map

The orchestrator owns assignments and integration. The 25 roles are defined in
`config/team.json` and [the agent roster](agent-roster.md). Agent instructions and skills live in
`.opencode/agents` and `.opencode/skills`. The dispatcher in
`scripts/v24_dispatch.mjs` enforces scoped child tools. `scripts/tasks.py` owns
task transitions. `scripts/factory.py` owns gates, fingerprints and review
acceptance. `scripts/workflow_policy.py` routes work and manages local lessons.
The installer packages these components for global or project use.

Read [workflow policy](workflow-policy.md) for approvals and repairs,
[runtime](runtime.md) for execution and [installation](installation.md) for
recovery. Preserve credentials, existing changes and the selected provider.
Ask before deleting files or Git refs, changing permissions, sharing data with a
new destination, pushing, merging, releasing or deploying.

## Setup and checks

From the repository root:

```sh
python scripts/preflight.py
python scripts/verify.py
python scripts/verify.py --check-opencode
python scripts/workflow_policy.py route --tags security ui --risk high
```

The last verification command needs the supported OpenCode CLI. It uses a
disposable home and project and does not call a model. Task ownership uses
exact project-relative paths. Create tasks with `tasks.py add` and use
`--tag security`, `--tag ui` or other route tags and `--risk-level high` to
select additional reviewers. Run gates on the current diff. Record a separate
review session and resolve findings before accepting.

## Optional issue execution

Copy and edit `docs/examples/issue-runner.json` as
`.opencode/issue-runner.json` in the target project. Enable it explicitly.
Set `GH_TOKEN` in the host environment for private repositories. The token is
not passed to the OpenCode child. Review what repository content and issue data
the configured model provider will receive before authorizing a run.

```sh
python .opencode/factory-runtime/scripts/issue_runner.py diagnose
python .opencode/factory-runtime/scripts/issue_runner.py run --authorize-provider
python .opencode/factory-runtime/scripts/issue_runner.py status
python .opencode/factory-runtime/scripts/issue_runner.py cancel RUN_ID
python .opencode/factory-runtime/scripts/issue_runner.py reconcile
python .opencode/factory-runtime/scripts/issue_runner.py recover RUN_ID --confirm-worker-stopped
```

From the factory checkout use `python scripts/issue_runner.py`. The runner
performs one poll per invocation and reads up to 100 open issues. It creates
detached worktrees at committed HEAD, stores claims in
`.opencode/runs/issues.sqlite3` and retains worktrees for inspection. Uncommitted
source changes are excluded. A process exit of zero means the CLI exited
successfully, with verification still unknown. Review and integrate manually.
No issue, branch or PR is modified. Local interactive mode needs no GitHub.

Concurrency is shared through the database. Failed runs retry on a later poll
after exponential backoff, up to the configured retry count. The issue is
checked again before dispatch. Cancellation stops the owned CLI process.
Reconciliation marks abandoned or unresponsive records interrupted and keeps
their claims reserved. Inspect processes and worktrees before confirming
recovery. A live worker might have lost its heartbeat. Successful and stale
records are not automatically redispatched.

Optional `max_seconds`, `max_tokens` and `max_cost` stop a worker when the
observed limit is reached. Token and cost checks depend on OpenCode emitting
step usage. Missing final usage fails a run with the corresponding budget
configured. Event-based limits can overshoot between reports. Provider cost
units must be consistent. `stall_seconds` detects silence, including a
permission prompt waiting for input. It does not prove lack of progress.
There is no default task budget.

## Optional diagnostics and review

```sh
python scripts/harness.py mcp
python scripts/harness.py mcp --authorize-probe
python scripts/harness.py review-plan --tags security api --risk high
python scripts/harness.py triage snapshot.json
python scripts/harness.py triage --github OWNER/REPO --authorize-github
python scripts/harness.py usage
python scripts/harness.py budget RUN_ID limits.json
```

MCP inspection reads the project configuration. Probing explicitly invokes
OpenCode's MCP listing and can contact configured servers or launch configured
local commands. Output contains server names and status only. Unknown output
formats stay NOT_TESTED. No login command is called. OpenCode may use its
existing credentials when connecting. The optional MCPorter tool is not
installed or required.

Triage accepts an issue/PR JSON array or reads the first 100 open GitHub
issue and PR summaries with explicit authorization. It produces advisory recommendations.
Similar normalized titles and textual resolution references are leads for
human inspection. It never closes issues or merges PRs. Budget files contain
numeric limits keyed by `cost`, `tokens`, `duration` or `retries`. Unknown
values stop a configured budget check.

Use `harness.py review-record --help` to record reviewer identity, separate
session, findings, evidence and resolution against the current fingerprint.
The identity is caller-supplied. Reviewers must actually inspect the diff.
For an explicitly authorized second model, first prepare and inspect a
sanitized diff with `harness.py sanitize diff.patch`. Then use
`harness.py second-review APPROVED_FILE --model PROVIDER/MODEL --authorize-provider`.
Pattern filtering cannot guarantee removal of secrets. The tool uses a
temporary directory with tools denied in its project configuration. Existing
global policies may affect effective permissions. Findings require independent
assessment before recording acceptance. No live model invocation was tested.

## Optional remote tests and CI

Crabbox is optional. Configure an existing lease using
`docs/examples/remote-verification.json`, enable it, and authorize transfer of
the working tree to the remote environment. Run
`python scripts/harness.py remote --authorize-remote CONFIG.json -- COMMAND ARGS`.
The adapter never requests a new lease. Timeout and estimated rate must fit
the configured cost limit. This estimate cannot cap provider billing or
guarantee remote termination after a local timeout. Inspect the existing lease
after a timeout. Its owner remains responsible for release. No Docker, WSL or
Hyper-V is required by this repository.

The inert `docs/examples/ci-review.yml` can be copied into a target
repository's workflow directory after authorization. It uses read-only
contents permission, a pinned checkout action, no persisted credentials and
no secrets. It runs untrusted pull request tests on a hosted runner. Avoid
pull_request_target and privileged self-hosted runners for untrusted code.
Publishing comments, pushing and merging remain separate approved actions.

## Installation and recovery

The installer includes the harness scripts in both global and project runtime
directories. Optional configuration and CI examples are not activated by
installation. For a global install, replace `.opencode/factory-runtime` in
commands with the global `factory-runtime` directory and run from the target
project. Preserve run databases and worktrees during updates. Inspect status
before recovery. Use the installation guide for backup and rollback.

## Research decisions

The [AGENTS.md format](https://github.com/agentsmd/agents.md),
[harness field guide](https://github.com/lopopolo/harness-engineering),
[OpenAI Cookbook](https://github.com/openai/openai-cookbook) and
[agent scripts](https://github.com/steipete/agent-scripts) informed concise
entry instructions, linked guides and executable checks.

[Symphony's specification](https://github.com/openai/symphony/blob/main/SPEC.md)
and [Elixir reference](https://github.com/openai/symphony/blob/main/elixir/lib/symphony_elixir/orchestrator.ex)
informed isolated workspaces, claims, retries and status. Its Codex app-server
protocol is intentionally not used. [acpx](https://github.com/openclaw/acpx)
supports ACP sessions, while the [Python](https://github.com/openai/openai-agents-python)
and [JavaScript](https://github.com/openai/openai-agents-js) Agents SDKs offer
their own execution and tracing abstractions. None is needed for the current
OpenCode CLI backend. No additional framework is installed.

[MCPorter](https://github.com/openclaw/mcporter) provides scripted MCP
discovery and calls. Native OpenCode listing avoids a second configuration
source. [Dimillian Skills](https://github.com/Dimillian/Skills),
[Codex Security](https://github.com/openai/codex-security) and
[Oracle](https://github.com/steipete/oracle) informed focused security review,
evidence and opt-in second-model assessment. No external reviewer is enabled.

[Crabbox](https://github.com/openclaw/crabbox) supports existing leases and
workspace sync. [Codex Action](https://github.com/openai/codex-action)
informed CI trust boundaries. [ClawSweeper](https://github.com/openclaw/clawsweeper)
informed advisory triage. [CodexBar](https://github.com/steipete/CodexBar)
informed explicit unknown usage values. No savings are claimed without a
measured baseline.

## Verification boundaries

Automated tests cover mocked workers, claim conflicts, retry backoff, stale
issues, failures, redaction, budgets and configuration guards. The isolated
OpenCode check exercises real CLI discovery and permissions. Live GitHub
Issues, model execution, MCP connections, remote leases and CI execution
require separately authorized environments and remain unverified here.
