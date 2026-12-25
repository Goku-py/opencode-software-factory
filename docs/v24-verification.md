# V24 development verification report

Factory 24.0.0-dev, installer 1.0.0, OpenCode 2.6.7 tested on Windows. Python 3.14.11, Node 26.15.1 and Git 2.56.1 were detected.

| Capability | Before | After | Evidence | Limitations |
|---|---|---|---|---|
| Global install | No V23 entry point in install.py | Preview/apply and rollback | Disposable install, idempotence, restore and discovery | Windows ACL confidentiality and other OS paths unverified |
| Project install | V23 project-only | V24 install and explicit matching V23 migration | Unit conflict, migration and failure tests | Divergent files and JSONC nested edits require manual resolution |
| Agent roster | 25 roles | 25 roles | OpenCode discovery | Source checkout retains V23 profile |
| Dispatch | V23 scoped plugin | V24 scoped plugin and global/project coexistence | Real OpenCode direct permission/tool probes | Prompt is stubbed; no live model dispatch |
| Quality | Manual verification | Configurable gates and fingerprints | Unit gate and invalidation tests | Project must configure mandatory gates |
| Worktrees | Sequential | Optional creation, scheduling and opt-in workers | Disposable Git creation and graph tests | Model workers and integration remain untested |
| Security | Scoped permissions | Scoped permission probes, scanner adapter and pinned CI actions | Direct denial tests and workflow inspection | Gitleaks unavailable; independent security review pending |
| Browser | No verifier | Optional Playwright adapter | Source inspection | NOT_TESTED, Playwright unavailable |
| Memory | No project knowledge service | Source-hashed entries | Deduplication and staleness tests | Conflicts require review |
| Review | Ledger review | Diff-bound review records | Self-review guard tests | Independent reviewer not run |
| Sentry | No triage | Read-only adapter | Synthetic grouping tests | Live access NOT_TESTED |
| Recovery | Existing ledger | Bounded retries and guarded installer restore | Unit failure/rollback tests | Crash reconciliation and integration are manual |

## Commands and results

- `python scripts/verify.py` passed, 26 unit tests, zero failures or skips, plus 10 disposable profile checks.
- `python scripts/verify.py --check-opencode` passed the same checks and isolated OpenCode discovery and permission probes.
- `python scripts/security.py changes` returned NOT_TESTED because Gitleaks was unavailable.
- `python scripts/factory.py detect` reported no optional tool executables.
- `python scripts/install.py --version` reported installer 1.0.0.

Runtime probes exercised assigned writes, explicit edit denial, unassigned and junction paths, sensitive reads, shell and subagent denial, and dispatch override rejection. These used real OpenCode tools and permission callbacks with a stubbed child prompt. Global and combined global/project discovery passed in disposable profiles. No model, live Sentry, browser or MCP call was verified.

## Files and commands

The installer, task services, runtime probes and tests are under `scripts/` and the repository root. Documentation includes `docs/installation.md`, `docs/runtime.md`, this report's [capability audit](v24-audit.md), `prompt.md`, and updated README, agent guidance and VERSION. The CI workflow now pins actions and requests read-only contents access. The pre-existing untracked `scripts/global_install.py` was retained and is used for authenticated backup/restore.

The global and project preview/apply, update, doctor, backup and rollback commands are documented in [installation](installation.md). Updates use the same install command. V23 migration requires `--migrate-v23` and matching source files. Backups contain prior configuration bytes. Keep them private. Restore skips files modified since installation. The authenticated archive requires the original user key and source checkout path.

## Release decision

Keep the development version. Live model dispatch, parallel model workers, browser verification, Gitleaks, Sentry, independent security/regression review, and macOS/Linux runtime checks remain outstanding. No global profile, provider selection, remote repository or deployment was changed.
