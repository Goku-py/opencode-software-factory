# V24 runtime guide

See [repository harness](harness.md) for optional issue scheduling, MCP
diagnostics, review evidence, remote verification and usage reporting.

Run project services from the project root. For a global installation replace `.opencode/factory-runtime` below with the resolved global `factory-runtime` path.

## Tasks and dispatch

~~~sh
python .opencode/factory-runtime/scripts/tasks.py init
python .opencode/factory-runtime/scripts/tasks.py add T1 --outcome "Implement change" --files src/example.py --check "Tests pass"
python .opencode/factory-runtime/scripts/tasks.py start T1 --role-fit "Assigned writer owns the exact file"
~~~

The orchestrator invokes `v24_dispatch` with the active task ID. The plugin validates the ledger, creates a child session with scoped permissions and records the child ID in its response. Reviewers receive read-only permissions. The ledger supports dependencies, review and progress-based retries. See [workflow policy](workflow-policy.md) for pause conditions and approval boundaries. Use `tasks.py --help` for transitions. The ledger is coordination evidence, and a reviewer must actually inspect the diff before recording acceptance.

Sequential execution is the default. Optional worktree planning accepts a JSON array of tasks with `id`, `files` and `depends`.

~~~sh
python .opencode/factory-runtime/scripts/factory.py worktree-plan tasks.json --writers 2
python .opencode/factory-runtime/scripts/factory.py worktree-plan tasks.json --writers 2 --create
~~~

Creation uses committed HEAD and records branches and paths. Existing dirty worktrees are retained and reported. Initialize a separate task ledger in each worktree before dispatch. For opt-in model workers, prepare each worktree with the V24 installation, an active matching ledger task and mandatory gates. Then run the following command with an authorized model. It can incur provider charges.

~~~sh
python .opencode/factory-runtime/scripts/factory.py worktree-run tasks.json --writers 2 --model provider/model --run
~~~

Workers run in separate OpenCode processes and run their local gates afterward. Dirty worktrees require explicit `--resume-dirty`. Dependencies wait for accepted ledger entries. Live parallel model execution remains untested. The planner never merges branches or deletes worktrees. Review and integrate changes manually, then rerun gates on the combined result. Interrupted creation with a pending record requires inspection of Git's worktree list before resuming.

## Quality and security

~~~sh
python .opencode/factory-runtime/scripts/factory.py detect
python .opencode/factory-runtime/scripts/factory.py gates T1
python .opencode/factory-runtime/scripts/factory.py acceptance
python .opencode/factory-runtime/scripts/factory.py boundaries
python .opencode/factory-runtime/scripts/security.py changes
python .opencode/factory-runtime/scripts/security.py history
~~~

Configure `.opencode/factory.json` in the project. Commands are argument arrays executed locally without a shell. Choose tools already used by the project. For example

~~~json
{
  "gates": [
    {"name": "tests", "command": ["python", "-m", "unittest", "discover"], "mandatory": true, "timeout": 120}
  ],
  "required_reviewers": ["security-reviewer"],
  "boundaries": [{"path": "domain", "forbid": ["framework"]}],
  "no_cycles": true
}
~~~

Gate evidence records exit codes, duration, working directory and a Git fingerprint. Output is withheld to avoid leaking secrets. Mandatory gates must pass, and configured review records must match the current fingerprint. Record a real independent review using `factory.py review T1 --owner coder --reviewer security-reviewer --result PASS`. Identity is recorded by the caller and is not independently authenticated.

Python boundary checks inspect absolute imports. For JavaScript/TypeScript configure existing lint, typecheck, test and build commands as gates. Dependency-cruiser, ast-grep, Knip, Oxlint and anti-slop can be added as project-owned commands. Start opinionated rules as advisory. Gitleaks is optional and returns NOT_TESTED when unavailable. Review baseline findings manually; no automatic suppression is configured.

## Browser verification

Install Python Playwright and its Chromium browser in the target project's test environment if desired. Configure a synthetic local fixture in `factory.json`.

~~~json
{
  "browser": {
    "url": "http://127.0.0.1:3000",
    "start": ["npm", "run", "dev"],
    "timeout": 30,
    "steps": [
      {"selector": "input[name=search]", "fill": "example"},
      {"selector": "button[type=submit]", "click": true},
      {"selector": "main", "text": "example"}
    ],
    "accessibility": true,
    "synthetic_data": true,
    "capture": true
  }
}
~~~

Run `python .opencode/factory-runtime/scripts/factory.py browser`. The verifier checks desktop and mobile viewports, visible steps, console errors and failed requests. Screenshots and Playwright traces require explicit synthetic-data capture. Traces may include page and network data, so use synthetic fixtures only. Add steps for loading, errors, empty states and authentication fixtures as appropriate. Only the process started by the verifier is stopped. Browser verification is untested in this checkout because Playwright is unavailable.

## Knowledge

~~~sh
python .opencode/factory-runtime/scripts/factory.py knowledge-add decision --finding "Verified decision" --evidence "Test and source inspection" --files src/example.py
python .opencode/factory-runtime/scripts/factory.py knowledge-list
~~~

Retrieve entries before planning. Entries contain source hashes and become stale when those files change. Conflicts require manual review. Reflect after completed work and store only verified, non-sensitive findings. Knowledge never overrides permissions or current instructions.

## Optional Sentry triage

Create a project-local JSON configuration with `organization`, `project` and optional `mappings` from issue IDs to relative source paths. Set `SENTRY_AUTH_TOKEN` in the environment for authorized read-only access.

~~~sh
python .opencode/factory-runtime/scripts/triage.py --config sentry.json --fixture issues.json
python .opencode/factory-runtime/scripts/triage.py --config sentry.json --live
~~~

The live command retrieves unresolved issues from Sentry. It retains issue IDs, severity, release and configured source mappings. It omits event messages and user data. The first page only is retrieved. No deployments or credential provisioning occur. Verify a proposed fix with regression tests.

## Live model probe

From the factory checkout, an explicit model and authorization are required. The command can incur provider charges and forwards only the named credential environment variables.

~~~sh
python scripts/live_probe.py --run --model provider/model --credential-env PROVIDER_API_KEY
~~~

The probe uses a disposable project and profile. It checks a model-driven assigned write. The standard verification suite uses direct OpenCode callbacks and tools with a stubbed prompt. Live provider access was not tested during development.
