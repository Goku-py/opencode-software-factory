# V24 development audit

Evidence was collected on Windows with Python 3.14.11, Node 26.15.1, Git 2.56.1 and OpenCode 2.6.7. Factory version is 24.0.0-dev and installer version is 1.0.0. The source checkout retains its V23 OpenCode profile. Git ownership required a command-scoped safe-directory override during inspection. No global Git or OpenCode profile was changed.

| Capability | Status | Evidence | Gap | Required action |
|---|---|---|---|---|
| 25-agent roster | IMPLEMENTED | OpenCode isolated discovery | One runtime version | Test additional versions |
| Global installation | IMPLEMENTED | Disposable install, discovery, rollback tests | Windows ACL confidentiality unverified | Review archive permissions |
| Project installation | IMPLEMENTED | Disposable install and conflict tests | Legacy conflicts require review | Preview migration |
| Scoped permissions | PARTIAL | OpenCode direct tool/callback probe | Model-driven dispatch untested | Run opt-in live probe |
| Worktrees | PARTIAL | Disposable Git create/resume and graph tests | No automatic worker execution or integration | Coordinate and review manually |
| Quality gates | IMPLEMENTED | Gate and fingerprint tests | Project commands require configuration | Configure mandatory checks |
| Architecture | PARTIAL | Python import tests | JS rules use external configured gates | Configure dependency-cruiser or ast-grep |
| Security | PARTIAL | Path tests and scanner adapter inspection | Gitleaks unavailable | Run scanner when installed |
| Browser | NOT_TESTED | Playwright unavailable | No web application fixture | Configure local test application |
| Memory | IMPLEMENTED | Deduplication and stale-hash tests | Conflict resolution manual | Review conflicting entries |
| Independent review | PARTIAL | Review record and self-review guard tests | Independent reviewer not run | Obtain external role review |
| Sentry | NOT_TESTED | Synthetic grouping tests | No live credentials used | Opt in to authorized read-only triage |
| Task recovery | PARTIAL | Ledger state and retry tests | Process crash reconciliation manual | Inspect pending records |
| Model dispatch | NOT_TESTED | Direct probes stub model prompt | No provider call authorized or made | Run opt-in live probe |

## Upstream assessment

Public repository names were checked through GitHub metadata. No external code or skills were downloaded or executed.

| Source | Decision |
|---|---|
| [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack), [poteto/noodle](https://github.com/poteto/noodle), [poteto/how](https://github.com/poteto/how) | Retain role routing and explicit playbooks in the existing roster. Cursor-specific components need adaptation. |
| [brainmaxxing](https://github.com/poteto/brainmaxxing) | Use local source-hashed knowledge and manual conflict review. |
| [spec-kit](https://github.com/github/spec-kit) | Retain acceptance criteria in the ledger. Avoid another task system. |
| [worktrunk](https://github.com/max-sixty/worktrunk) | Native Git worktrees cover the current scope. |
| [anti-slop](https://github.com/dmmulroy/anti-slop), [Oxc](https://github.com/oxc-project/oxc) | Optional project-owned advisory lint gates. Anti-slop requires compatible Oxlint rules. |
| [dependency-cruiser](https://github.com/sverweij/dependency-cruiser), [Knip](https://github.com/webpro-nl/knip), [ast-grep](https://github.com/ast-grep/ast-grep) | Optional commands for JS boundaries, unused code and patterns. |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Optional local scanner adapter. |
| [reviewdog](https://github.com/reviewdog/reviewdog) | Optional future PR annotations. Publishing needs authorization. |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp), [agent-browser](https://github.com/vercel-labs/agent-browser), [React Doctor](https://github.com/millionco/react-doctor) | Playwright is the smallest implemented browser adapter. Other tools remain optional project gates. |
| [sentry-for-ai](https://github.com/getsentry/sentry-for-ai) | Use a narrow read-only Sentry API adapter. No account or source-map setup. |

Configuration behavior was checked against [OpenCode configuration](https://opencode.ai/docs/config/), [permissions](https://opencode.ai/docs/permissions/), [agents](https://opencode.ai/docs/agents/) and [plugins](https://opencode.ai/docs/plugins/). Documentation may change independently of the tested version.

## Release blockers

A live model-driven dispatch, independent security/regression review, real web browser run, Gitleaks execution, and live Sentry integration remain unverified. Global/project coexistence across other OpenCode versions and operating systems remains unverified. No production-readiness claim is made.
