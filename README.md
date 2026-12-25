# OpenCode Software Factory

An OpenCode development workflow for planning, building, reviewing and verifying
software with a team of 25 agents.

[![Verify factory](https://github.com/Goku-py/opencode-software-factory/actions/workflows/verify.yml/badge.svg)](https://github.com/Goku-py/opencode-software-factory/actions/workflows/verify.yml)
`V24.0.0-dev` · Python 3.11+ · Windows, macOS and Linux

## What it does

| Capability | How it works |
| --- | --- |
| Planning | The orchestrator routes work to specialists and tracks tasks. |
| Development | Agents work within assigned file scopes, with optional isolated worktrees. |
| Review | Independent reviewers assess the current diff and record evidence. |
| Verification | Project gates run tests and other configured checks. |
| Learning | Verified project lessons inform future tasks. |
| Optional integrations | GitHub issue scheduling, MCP diagnostics, remote tests and usage reports. |

## Get started

Install Python 3.11+, Node.js and OpenCode. The isolated runtime probe supports
OpenCode 2.6.7. Your existing model and provider settings are preserved.

From this checkout, preview a project installation.

```sh
python scripts/install.py /path/to/project
```

Apply the previewed changes when ready.

```sh
python scripts/install.py /path/to/project --apply
```

For a user-wide installation, use `--global` instead of the project path.
On Windows, `install.cmd` also previews the global installation.
Use `python3` if your system names the Python launcher that way.

Open the target project in OpenCode to use the orchestrator. See the
[installation guide](docs/installation.md) for migration, backups and recovery.

## Verify

```sh
python scripts/verify.py
python scripts/verify.py --check-opencode
```

The second command checks OpenCode discovery and permissions in a disposable
environment. It does not call a model. Live integrations require separate
authorization and configuration.

## Repository layout

```text
.github/       CI and release workflows
.opencode/     Agent definitions and skills
config/        Team catalog and configuration
docs/          Guides, examples and historical records
scripts/       Installer, runtime and verification tools
tests/         Automated tests
AGENTS.md      Instructions for coding agents
CHANGELOG.md   Release notes
install.cmd    Windows global installer shortcut
opencode.json  Development profile
VERSION        Factory version
```

## Guides

- [Runtime and tasks](docs/runtime.md)
- [Agent roster](docs/agent-roster.md)
- [Workflow policy](docs/workflow-policy.md)
- [Optional harness integrations](docs/harness.md)
- [Version control and releases](docs/version-control.md)
- [Setup prompt](docs/setup-prompt.md)
- [Documentation index](docs/README.md)

V24 is a development build. Live model dispatch, remote services and release
approval settings still require environment-specific verification.
