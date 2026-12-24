# V23 team workflow

The [roster](AGENT-ROSTER.md) contains one orchestrator and 20 specialists. The [team catalog](config/team.json) supplies the agent definitions and delegation permissions.

## Coordinate work

Use `python scripts/tasks.py --help` to inspect the ledger commands. When adding a task, choose a writer with `--owner` and required reviewers with `--reviewers`. One recorded writing task can be active at a time. Independent reviewers can work in parallel.

After implementation, record each review with `check ID --role ROLE --result accept --evidence "EVIDENCE"`. Mark high impact findings with `--requires-peer` and record the second check with `--verifies ROLE`. Updating the original result invalidates its peer check. Acceptance waits for all required checks and any requested peer confirmation.

The orchestrator handles diagnosis and rechecks after fixes. The ledger records supplied evidence and verdicts. It cannot prove who performed a check or force agents to use it.

## Maintain the team

Review changes to the catalog and permissions before running `python scripts/sync_team.py --write`. Run `python scripts/verify.py --check-opencode` to check the generated definitions, workflow and isolated OpenCode discovery. Evaluate recurring failures on representative tasks before changing skills.

## Discover task guidance

Agents load the project skill `find-skills` for substantial work. The orchestrator searches once for the team, stages selected public GitHub skills at a pinned commit and discloses the source and purpose before use. The task cache holds the files until cleanup. Read staged instructions as task guidance and inspect their references and license. Cleanup verifies file hashes and refuses to remove changed files.
