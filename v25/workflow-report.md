# V25 OpenFactory patterns · implementation report

## Implemented

- Two versioned, local blueprints for web experiences and backend services.
  They specify leads, writer roles, independent reviewers, repair limits and
  acceptance criteria.
- Explicit-file workspace copies with unique writer ownership. The source
  project is left unchanged. Inputs outside the writer scope are checked for
  changes before runs and acceptance.
- Persistent task state, atomic state writes, per-task OS locking, saved
  dispatch reports and explicit resume. A read-only review can consume
  locally collected verification artifacts.
- An acceptance gate checks independent reviewer approval, the current
  assigned-file revision, criterion coverage and artifact hashes.
- Restricted OpenCode overlays deny unlisted tools, shell and external tools.
  Web tasks require a host-approved direction. A reviewer cannot authorize
  a direction change on the host's behalf.
- Installer inventory, usage guide and tests updated. OpenCode remains the
  execution baseline. No new runtime package is required.

See [workflow-guide.md](workflow-guide.md) for commands and receipt examples.

## Upstream review

The [Warp specification](https://github.com/warpdotdev/open-factory-spec)
informed declarative blueprints. Its [license](https://github.com/warpdotdev/open-factory-spec/blob/main/LICENSE)
is MIT. [BeeverForge's legacy OpenFactory](https://github.com/BeeverForge/openfactory-core)
informed isolated execution and independent validation. Its
[license](https://github.com/BeeverForge/openfactory-core/blob/main/LICENSE)
is Apache-2.0. [Agently OpenFactory](https://github.com/AgentlyLabs/openfactory)
informed the separation of roles, workflows, checks and human decisions.
Its [license](https://github.com/AgentlyLabs/openfactory/blob/main/LICENSE)
is MIT. The implementation is original V25 code. No upstream code was copied
or bundled.

## Verification

On Windows with OpenCode 2.6.7, both commands passed 24 tests.

```powershell
python -B -m unittest discover -s v25 -p 'test_*.py' -v
python -B scripts/verify.py --check-opencode
```

Tests cover disposable installation and discovery, restricted permission
rules loaded by OpenCode, workspace isolation, resume, rejected paths,
reviewer/host separation, stale revisions and changed artifacts. The permission
test inspects OpenCode's loaded rules and evaluates matching rules locally.
It does not execute a prohibited tool.
The existing MCP authentication test emitted a Python ResourceWarning about
an unclosed simulated HTTP 401 response. The suites passed.

A disposable live OpenCode backend dispatch reached Backend Lead and Backend
QA but blocked for missing evidence. A separate read-only live review of a
known SQLite fixture, with three passing local tests supplied as evidence,
completed with QA approval and no findings. The source remained unchanged.
An earlier review exposed an unrelated visual-review prompt in the backend
path and missing failure-path coverage. The prompt was corrected and the
fixture expanded before the successful review.

## Limits

The live checks did not demonstrate an autonomous writer-to-final-acceptance
run. The complete receipt gate was tested with a simulated dispatch in unit
tests. Model review can still block or produce incomplete evidence.

Workspace isolation is a file copy, not an OS sandbox. It does not install
dependencies, execute test commands automatically, merge changes or publish.
The host supplies and verifies local test evidence. Receipts are not signed
and cannot establish the truth of an artifact by themselves. File-name
checks cannot detect secrets embedded in ordinary source files. A crashed
model process may require host inspection before resuming.

## Changed paths

- `v25/blueprints.json`, `v25/workflow.py`, `v25/test_workflow.py`
- `v25/workflow-guide.md`, `v25/workflow-report.md`
- `v25/scope.py`, `v25/dispatch.py`, `v25/handoffs.py`
- `v25/factory.py`, `v25/README.md`

No benchmark application, global profile or provider configuration was changed.
No push or deployment occurred.

## Autonomous recovery verification

The backend runner now launches OpenCode through its native executable with
prompts on standard input. Independent QA runs in a separate read-only session
and must return revision-bound evidence with explicit approval. Missing or
invalid responses are retried at most three times.

Backend workflows execute local unittest discovery and require at least one
passing test. Failures are routed through Backend Lead to the assigned writers
and retested within the repair limit. Resume checks existing assigned files
before requesting changes. The gate requires a current passing test artifact
and an approved independent review.

A live Windows trial with OpenCode 2.6.7 completed both an implementation run
and a recovery run. The recovery run recorded failing tests, a Backend Lead
handoff to Backend Engineer, a passing retest, independent Backend QA approval,
and a completed acceptance gate. A preceding recovery attempt was rejected
for insufficient transaction and failure-path test coverage. Its rejection
was preserved. No generated code was manually repaired.

The current regression suite includes launcher argument safety, invalid and
empty QA responses, and automatic test-failure routing. Tests run on the host
with the permissions of the invoking process. File-copy isolation remains
unsuitable as a security boundary for untrusted code.
