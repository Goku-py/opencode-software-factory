# Dispatch, ownership and evidence

Configuration **V22**: the Director coordinates; it does not implement. Its effective
policy denies `edit`, `shell` and Code Mode `execute`, and allows only the 32 catalog
specialists as subagent targets. That is enforced by ordered permission rules from
`config/policy/`, not by prose.

## Execution modes

| Mode | Use | Initial active workers |
|---|---|---|
| QUICK | clear, reversible, one owner | 1 |
| STANDARD | normal feature or bug | 2 |
| EXTENDED | cross-service, ambiguous or high risk | 4 |

The limits are `concurrency` in `config/source/agent-catalog.json`. A 33-agent catalog
does not mean 33 simultaneous processes. Raise concurrency only after measuring
quality, cost, memory and integration effort.

## Task contract

Every STANDARD or EXTENDED task records:

```json
{
  "task_id": "T-104",
  "owner": "frontend-engineer",
  "goal": "Prevent stale search responses",
  "write_paths": ["src/pages/search"],
  "depends_on": ["T-103"],
  "risk": "medium",
  "acceptance": ["Latest query remains visible"],
  "status": "queued",
  "max_attempts": 2
}
```

The returned record keeps `changed_paths`, `checks` (with status and the
revision observed), `evidence` references and `blockers`. A completed worker
does not mean the request is ready.

## Dependency-aware scheduling

`scripts/dispatch_plan.py` is the deterministic planner:

```powershell
python scripts/dispatch_plan.py --plan plan.json --json
python scripts/dispatch_plan.py --plan plan.json --evidence evidence.json
python scripts/dispatch_plan.py --retry retry.json
```

It validates that owners exist, that a task only writes inside its owner's
assigned area, that acceptance criteria exist, that dependencies exist and are
acyclic, and that different owners never write overlapping paths. It then emits
parallel rounds: ready tasks are admitted in ID order until the mode's limit is
reached; a task whose write paths overlap an already-running task waits for the
next round even when both are owned by the same agent. A serial baseline is
reported so parallelism claims can be compared rather than assumed.

The planner is a planner, not a runtime executor. OpenCode's plugin API exposes
no trusted pre-execution interception for every tool, so the guard is enforced
by the Director following the plan. Its decisions are covered by
`tests/dispatch_regression.py`.

## Path normalization

Ownership compares canonical paths, never model-supplied strings:

- backslashes become `/`;
- leading `./` and `../` segments are resolved;
- comparison is case-insensitive;
- `frontend/x` and `*/frontend/*` are the same area;
- prefix matching only counts at a segment boundary (`src` overlaps `src/pages`,
  `data` does not overlap `src/data`).

Symlinks and worktree identity are a runtime concern: the planner works on the
paths it is given, and a worktree does not isolate credentials or external
services.

## Evidence gate

A result is ready only when every required check passed on the integrated
revision. The gate (`factory_policy.evidence_gate`) blocks when:

- a required check is `failed`, `skipped` or `blocked`;
- a check ran on a different revision;
- the verified revision differs from the integrated revision.

Statuses are `passed`, `failed`, `skipped`, `blocked`, `not_applicable`.
`skipped` is never treated as passed. `not_applicable` needs a reason. If the
code changes after verification, affected evidence is invalid and is rerun.

## Retry bounds

`factory_policy.retry_decision` stops when:

- the attempt budget (`max_attempts`, default 2) is exhausted;
- the same check fails twice with the same status and no new evidence;
- the last attempt was blocked and nothing changed.

A retry needs a changed condition: new evidence, a different failure or a
narrower reproduction. Repeating an identical failure is a blocker to report,
not a loop to continue.

## Permission ordering

OpenCode evaluates an ordered list and the last matching rule wins. Agent rules
append to the user's global rules, so an agent's broad `shell * ask` would
otherwise turn the global `git push` deny into an ask. Every shell-capable agent
therefore restates its git rules *after* its broad ask.

- `factory-director` is unchanged: its final rules are `edit * deny`, `shell * deny`,
  `execute * deny`, followed by narrow `git push` **asks** (an owner decision): it may
  request a push and you approve it, but it can never push silently and no other shell
  command is allowed.
- Specialists with shell may run every git command, including `git push`, `git config`
  and `git -c ...` (owner decision). Deleting or discarding git commands are re-asserted
  as **ask** after that allow: `git rm`, `git clean`, `git reset --hard`, `git branch -D`,
  `git tag -d`, `git stash drop`, `git checkout -- <file>`, `git restore`,
  `git worktree remove`, and push `-f`/`--force`, `--delete`, `--mirror`, `--all`,
  `--prune`, `+` refspecs, `:branch`. Sensitive target writes such as `git push > .env`
  stay denied.
- Reviewer agents whose shell is denied get no git command at all.

An `ask` is only as strong as the approval mode: auto-accept can approve it implicitly.
`git push` no longer prompts shell-capable specialists, so the "never push without
authorization" guidance now rests on the owner's standing decision, not on an interactive
prompt.

The `--agents-live` validator parses `opencode debug agents` - the real merged
policy including the runtime default and global rules - and probes effective
decisions. That proves the loaded policy, not a live tool denial. A live denied
call needs a model session and is recorded as not tested when it cannot be run.

## Acceptance matrix

| ID | Case | Automated evidence |
|---|---|---|
| T01 | Director cannot edit | `permission_regression.py`, `validate.py --agents-live` |
| T02 | Delegation to a real specialist | prompt contract + roster routing; runtime child session not run in CI |
| T03 | Child permissions | per-agent effective probes |
| T04 | Rule order | merged global + agent fixture |
| T05 | Missing tool | QA contract reports blocked, never fabricated |
| T06 | Overlapping writers | `dispatch_regression.py`, ownership conflict check |
| T07 | Independent tasks | scheduler rounds |
| T08 | Retry bounds | `retry_decision` cases |
| T09 | Authorization | routed to backend/security evidence; not a permission test |
| T10 | Cancellation | `reliability-reviewer` contract; runtime not run |
| T11 | Improvement rejection | `improvement_regression.py` |
| T12 | Installer and rollback | `portable_toolkit_regression.py` |
| T13 | Git ownership | scoped diagnosis documented; no wildcard safe.directory |
| T14 | Plugin coverage | plugin log tests; enforcement is advisory where hooks do not cover a tool |
| T15 | Changing a shared contract | dependency ordering + owner reassignment in the plan |
