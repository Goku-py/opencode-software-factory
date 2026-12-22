# Permission and delegation repair

Configuration **V22**. This note records the delegation and shell-permission behavior and its
limits.

## Delegation

The native `subagent` tool launches background children and returns a session ID immediately.
The Director launches independent tasks without waiting for each previous child. Actual
parallel execution depends on the selected model and runtime; configuration alone cannot
guarantee scheduling or model behavior. The Director is the only delegator; each specialist
denies `subagent *`.

## Shell and write permissions

- Shell commands are classified by `config/policy/shell.json`: `read_only` allow, `mutating`
  ask, `destructive_or_network` deny. Under an owner decision, shell-capable specialists may
  run every git command (including `git push`, `git config` and `git -c ...`); git commands
  that delete or discard work or history ask, and sensitive target writes stay denied. The
  Director is unchanged: only `git push` is an ask.
- Writes are checked against ownership for the `edit` tool **and** shell writes. Read-only
  agents (empty `write_paths`) get static write denies for redirects and write verbs.
- The `factory-shell-guard` plugin and `scripts/factory_shell_check.py` provide the runtime
  veto and a post-execution audit. This is defense in depth, not an OS sandbox.

## Security tradeoff

Shell access can still modify files outside an agent's edit scope, read secrets or run
destructive commands if the OS permits it. Edit permissions do not sandbox shell processes.
Instructions discourage unauthorized pushes, deployment and destructive operations, but
instructions are not a security boundary. Since shell-capable specialists may now run
`git push` without an interactive approval (owner decision), that guidance relies on the
owner's standing decision, and `git config`/`git -c` can execute persistent code. Use
OS-level isolation or a stricter shell policy for untrusted repositories.

## Verify

```powershell
python scripts/verify.py
```

Then inspect `opencode debug agents` in a fresh session. Select factory-director and request
independent frontend and backend changes with separate file scopes. Confirm both child
session IDs and inspect their results. Existing sessions can retain their previous agent.
`validate.py --agents-live` proves the loaded policy, not a live tool denial; a live denied
call needs a model session and is reported as not tested when it cannot run.

## Autonomous execution

Agents evaluate, implement, test, repair failures and recheck without routine supervision.
They must obtain explicit user approval before deleting files, data, branches or other
resources. When plan approval is requested, they present the plan and wait. Auto-accept is
never a substitute for a user reply. These approval requirements are agent instructions.
OpenCode shell permission rules do not reliably identify arbitrary deletion through scripts
or other tools, so they are not a hard deletion barrier. Use OS-level controls where hard
enforcement is required. Agents stay within their assigned scope.
