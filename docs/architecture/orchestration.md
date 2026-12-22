# Orchestration

Configuration **V22**: `factory-director` is the sole primary agent (1 primary + 32
subagents = 33). It coordinates and never implements. Its effective policy denies `edit`,
`shell` and Code Mode `execute`, and it may launch only the 32 catalog specialists.

## Decision

The Director is the one orchestrator. It classifies the task, records a contract,
assigns one owner per writable area, launches every independent ready child immediately,
integrates only verified results and reports. It cannot absorb specialist work because
its own write permissions are denied, not because a prompt asks it not to.

Specialists are `mode: subagent` and deny recursive delegation, so there is no
manager-to-manager chain. Enforcement is by ordered permission rules (last match wins),
validated by `scripts/validate.py`.

## Current roster

The 33 current roles and their owned scopes are in [agent catalog](agent-catalog.md).
Retired V21 IDs and the merges that absorbed them are in the [V22 roster](v22-roster.md).

## Enforcement verified in the repository

- `.opencode/agents/`: exactly one `mode: primary` (`factory-director`); 32 specialists
  are `mode: subagent` with `subagent` deny `*` (`validate.py` asserts both).
- `.opencode/opencode.jsonc`: `default_agent: factory-director`, no `model`, no MCP
  duplication.
- The Director cannot launch a non-catalog agent (deny `*` first, specific allows after;
  last-match-wins).
- Ownership is disjoint after normalization; `dispatch_plan.py` rejects overlapping
  writers.

## Honest limits

- Director edit/shell/execute denies are enforced by the merged policy; live per-tool
  denials are **not** exercised by CI (they need a model session).
- The shell guard is a runtime veto plus a post-execution audit, not an OS sandbox. A
  script invoked by an agent can still do what the OS allows; use OS-level isolation for
  untrusted repositories.
- The exceptions log is self-reported; the validator checks its existence and format, not
  its completeness against git history.

## History

The V19 consolidation record - retiring `engineering-manager` into `factory-director`,
the V18/V19 agent visibility analysis and the prepared final-install migration - is
superseded. See the [history index](../history/README.md) and the
[V21 decision record](v21.md).
