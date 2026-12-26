# Local factory workflows

V25 provides two versioned blueprints in `blueprints.json`. The web blueprint
routes through Creative Director and Visual QA. The backend blueprint routes
through Backend Lead and Backend QA. OpenCode remains the only model runner.
The existing scope overlay grants exact files to one writer each. Workflow
runs additionally deny unlisted tools, including shell and external tools.
The host must approve design direction before starting a web task. Direction
changes reported during review stop for host approval. External writes,
destructive operations and deployments require separate host approval and are
outside this runner's capabilities.

## Start a task

Create a task specification outside the source tree or in a file you intend to
keep. This example describes a local backend change.

```json
{
  "task": "Implement the approved local health endpoint and its tests.",
  "files": ["service.py", "test_service.py"],
  "assignments": {
    "backend-engineer": ["service.py"],
    "test-engineer": ["test_service.py"]
  }
}
```

List every source file needed for context under `files`. Assigned files may
be new. Only listed files are copied. Use a private workspace store outside
the source tree. The task directory must not already exist. For
`web-experience`, include `"host_approved_direction": true` only after the
host approves the design direction.

```powershell
python v25/workflow.py init --store D:/factory-work --id health-01 --source D:/my-project --spec task.json --blueprint backend-service
python v25/workflow.py run D:/factory-work/health-01
python v25/workflow.py status D:/factory-work/health-01
```

Backend workflows run local Python unittest discovery after each implementation
or repair. At least one test must pass, and failures route through Backend Lead
to scoped writers within the blueprint repair limit. Tests execute on the host
in the copied workspace, so use trusted tasks and review generated code before
running in environments that require stronger isolation. The passing output
is hashed and supplied to independent QA. QA responses are retried up to three
times and must contain revision-bound evidence and explicit approval.

The source tree is never modified or automatically merged. The isolated copy
is in `work/`. A run uses the installed OpenCode profile and selected provider.
No global settings are changed. Supply any required environment variables to
the process through the existing secure environment. The runner does not copy
dotenv files or credentials. It refuses an existing OPENCODE_CONFIG rather
than merging it implicitly.

State, manifests and review reports are stored beside `work/`. A failed or
interrupted run can be inspected and explicitly resumed with
`python v25/workflow.py run TASK --resume`. Resume starts a new bounded
OpenCode dispatch using the existing work. When all assigned files exist,
resume checks the existing revision first and routes failing tests to the lead.
It does not restore a model
conversation or automatically retry after a crash. OS locks prevent concurrent
runs on the same task. A failed initialization may leave an incomplete new
directory for inspection.

## Accept evidence

A successful dispatch leaves the task awaiting evidence. The reviewer must
approve the current file revision with no findings. Supply a separate
receipt with one passing artifact for every criterion in the selected
blueprint. The revision is in the final review event of the saved report.
Artifacts are ordinary files under `work/`, such as a local test output or a
browser report. Compute SHA-256 with `Get-FileHash` or equivalent.
Backend runs automatically collect test artifacts. For additional evidence,
after collecting trusted local evidence in `work/`, request a fresh read-only
review of those artifacts. Repeat `--evidence` for each file.

```powershell
python v25/workflow.py review D:/factory-work/health-01 --evidence evidence/tests.txt --evidence evidence/review.txt
```

```json
{
  "reviewer": "backend-qa",
  "revision": "<revision from the review event>",
  "criteria": {
    "contract": {"status": "pass", "artifacts": [{"path": "evidence/tests.txt", "sha256": "<sha256>"}]},
    "persistence": {"status": "pass", "artifacts": [{"path": "evidence/tests.txt", "sha256": "<sha256>"}]},
    "security": {"status": "pass", "artifacts": [{"path": "evidence/review.txt", "sha256": "<sha256>"}]}
  }
}
```

```powershell
python v25/workflow.py gate D:/factory-work/health-01 --receipt receipt.json
```

The gate checks the dispatch report digest, current assigned-file revision,
reviewer role, criterion coverage and hashes of the artifacts supplied to the
read-only review. It does not execute
artifact commands, authenticate the receipt author or determine whether a
test output is truthful. A human must verify the evidence and approve any
subsequent transfer from the workspace. Do not include secrets in task
descriptions, inputs, receipts or artifacts. File-name checks cannot detect
secrets embedded in ordinary source files.

## Scope and provenance

These are original V25 implementations of general patterns. No upstream code
or runtime dependency is included. The following sources informed the design.

- [Warp Open Factory Spec](https://github.com/warpdotdev/open-factory-spec)
  describes versioned blueprints and independent roles. Its
  [license](https://github.com/warpdotdev/open-factory-spec/blob/main/LICENSE)
  is MIT.
- [BeeverForge legacy OpenFactory](https://github.com/BeeverForge/openfactory-core)
  describes isolated execution and independent validation. Its
  [license](https://github.com/BeeverForge/openfactory-core/blob/main/LICENSE)
  is Apache-2.0.
- [Agently OpenFactory](https://github.com/AgentlyLabs/openfactory) describes
  roles, workflows, checks and human decisions in local files. Its
  [license](https://github.com/AgentlyLabs/openfactory/blob/main/LICENSE)
  is MIT.

This is file-copy isolation, not an OS sandbox or a Git worktree. OpenCode
permissions constrain tools, and the host must trust the local runtime and
workspace. The runner does not provision containers, merge branches, publish,
or support remote triggers.
