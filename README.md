# OpenCode Software Factory

![A cinematic miniature software factory with connected luminous modules](docs/assets/factory-v25-poster.png)

A task-driven software factory for OpenCode. Plan with a lead, activate specialists when needed, and verify the result with independent QA.

**V25 development preview** · Python 3.11+ · OpenCode

## Quick start

Clone the repository and enter its directory.

```sh
git clone https://github.com/Goku-py/opencode-software-factory.git
cd opencode-software-factory
```

Preview the global installation, then apply it only after reviewing the changes.

```sh
python v25/factory.py install
python v25/factory.py install --apply
python v25/factory.py doctor
```

Use `python3` if your system names Python that way. The installer preserves existing OpenCode settings and refuses conflicting files. After installation, OpenCode provides `/install` and `/doctor` commands. Doctor checks managed files and configuration locally. Live MCP connectivity requires separate verification.

The installer prints the active user's OpenCode `.env` path. Put
`FIRECRAWL_API_KEY`, `CONTEXT7_API_KEY` and `GITHUB_TOKEN` there privately as
needed. The default is `~/.config/opencode/.env`. Use the installed
`factory-v25/launch.py` wrapper to load that file into a fresh OpenCode process.
See the [setup guide](v25/README.md) for custom profiles and launch commands.

For an isolated trial, pass `--target /path/to/disposable/config` to both commands. Start OpenCode with that directory selected through `OPENCODE_CONFIG_DIR`.

## Copy a setup prompt

Copy [prompt.md](prompt.md) into your coding agent, or copy this short prompt.

```text
Clone https://github.com/Goku-py/opencode-software-factory into a local directory and follow its V25 setup instructions.
Preview the global installer and ask me before applying changes. For an existing custom profile, preview skill linking before requesting approval. Run Doctor, verify agent and skill discovery, and report any MCP checks you could not run.
Tell me the exact .env path in my active OpenCode configuration directory and the variable names FIRECRAWL_API_KEY, CONTEXT7_API_KEY and GITHUB_TOKEN for private MCP key entry.
Finish with Success, Partial, or Blocked, including evidence and any next steps.
```

## How the team works

| Area | Ownership |
| --- | --- |
| Coordination | Orchestrator routes the task to relevant specialists. |
| Design | Creative Director gathers requirements and obtains host approval. Frontend, motion and 3D specialists implement approved direction. |
| Backend | Backend Lead coordinates server, API and database specialists. Backend QA verifies integrated behavior. |
| Verification | Test, visual, accessibility, security and performance roles verify their areas. |
| Improvement | Agent Quality Steward reviews evidence and proposes improvements. |

Skills are scoped to roles. External skills and MCP services can be configured as needed. The [MCP example](v25/mcp.example.json) contains environment-variable references for credentials. Review it before merging settings into your own OpenCode configuration.

## Verify

```sh
python -m unittest discover -s v25 -p "test_*.py" -v
```

The tests use disposable directories. OpenCode discovery is checked when the CLI is available. A passing local test does not establish live model dispatch or remote service connectivity.

## Guides

- [V25 setup and diagnostics](v25/README.md)
- [Implementation ledger](v25/implementation-ledger.md)
- [Change history](CHANGELOG.md)
- [Workflow guide](v25/workflow-guide.md)
