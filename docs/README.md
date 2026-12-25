# V23 documentation index

V23 is a project-local OpenCode configuration with one orchestrator and 24 specialists. Current behavior comes from the source files and their `--help` output, not from historical plans or research notes.

## Start here

- [README](../README.md) - repository purpose, 25-agent architecture, scoped workflow, numeric efficiency mechanics and claim limits, quick installer commands, MCP setup, and verification.
- [prop.md](../prop.md) - the canonical detailed cross-platform manual install/update prompt for setup agents. It covers the latest local checkout, preview/apply, backups, conflicts, preservation of the global profile and credentials, verification, and `NOT_TESTED` limits.
- [AGENT-ROSTER.md](../AGENT-ROSTER.md) - the 25 roles: one orchestrator and 24 specialists, plus ownership and review rules.
- [ROSTER-IMPLEMENTATION.md](../ROSTER-IMPLEMENTATION.md) - scoped dispatch, task-ledger commands, independent review checks, and runtime-boundary limits.
- [AGENTS.md](../AGENTS.md) - repository instructions for agents working in this checkout.

## Configuration and verification sources

- [opencode.json](../opencode.json) - OpenCode project configuration, default agent, permissions, and MCP server definitions.
- [config/team.json](../config/team.json) - team catalog used to generate agent definitions and map skills.
- [scripts/install.py](../scripts/install.py) - project-local installer. It supports only an existing target directory and optional `--apply`.
- [scripts/verify.py](../scripts/verify.py) - source verification and optional isolated OpenCode v2.6.7 discovery/runtime probe.
- [scripts/tasks.py](../scripts/tasks.py) - local task ledger and single implementation-slot enforcement.
- [VERSION](../VERSION) - V23 configuration version, separate from the OpenCode CLI version.

## Design records and history

- [Agent redesign implementation plan](agent-redesign/implementation-plan.md) - implementation plan and historical verification record for the 25-role roster and scoped dispatch. It is evidence from that change, not a substitute for current source checks. Isolated OpenCode v2.6.7 proof does not establish native subagent dispatch, live model-driven dispatch, host-level access control, or concurrent filesystem race protection.
- [Global install implementation plan](global-install/implementation-plan.md) - approved plan for a **future** global installation mode. It is **not implemented**: no global installer or `install.cmd`/`update.cmd` entrypoint ships here. Do not follow it as current instructions. Current installation is project-local through [scripts/install.py](../scripts/install.py) and [prop.md](../prop.md).
- [Repository comparison](../REPOSITORY-COMPARISON.md) - dated comparison of other repositories; its 20-specialist figure is historical. It is not the current roster definition; use [AGENT-ROSTER.md](../AGENT-ROSTER.md) and [config/team.json](../config/team.json) for the current 24 specialists plus orchestrator.
- [Agent ecosystem research](../RESEARCH-AGENT-ECOSYSTEM.md) - earlier research and a six-role proposal that was superseded by the current roster. Treat it as historical context and research limitations, not setup guidance.

## Status terms

- `NOT_TESTED` means a step was not run or the required runtime, model, network, or credentials were unavailable. It is not a pass.
- Source verification (`python scripts/verify.py`) covers configuration, workflow tests, and a disposable project copy. `python scripts/verify.py --check-opencode` requires OpenCode v2.6.7 and checks isolated discovery plus the plugin/runtime probe. Live model-driven dispatch, native subagent dispatch, provider behavior, MCP authentication, and host-level isolation remain separate checks.
- No benchmark is bundled. V23's role counts, skill count, single implementation slot, and read-only parallel work are workflow mechanics, not measured speed, token, or cost claims.
