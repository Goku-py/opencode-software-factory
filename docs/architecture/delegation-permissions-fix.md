# Permission and delegation repair

The director and specialists explicitly allow shell commands. OpenCode's
ordered rules previously denied all shell commands except a few exact strings.
Specialists can now edit project paths outside the original fixture layouts.
The director retains its existing direct-edit restrictions on named product
trees. Scope ownership is coordinated in the task prompt.

The native subagent tool launches background children and returns a session ID
immediately. The director should launch independent tasks without waiting for
each previous child. Actual parallel execution depends on the selected model
and runtime. Configuration alone cannot guarantee scheduling or model behavior.

## Security tradeoff

Unrestricted shell access can modify files outside an agent's edit scope,
read secrets, or run destructive commands. Edit permissions do not sandbox
shell processes. Instructions prohibit unauthorized pushes, deployment and
destructive operations, but are not a security boundary. Use OS-level isolation
or a stricter shell policy for untrusted repositories.

## Verify

Run `python scripts/verify.py` and inspect `opencode debug agents` in a
fresh session. Select factory-director and request independent frontend and
backend changes with separate file scopes. Confirm both child session IDs and
inspect their results. Existing sessions can retain their previous agent.

## Autonomous execution

Agents evaluate, implement, test, repair failures and recheck without routine
supervision. They must obtain explicit user approval before deleting files,
data, branches or other resources. When plan approval is requested, they
present the plan and wait. Auto-accept is never a substitute for a user reply.
These approval requirements are agent instructions. OpenCode shell permission
rules do not reliably identify arbitrary deletion through scripts or other
tools, so they do not provide a hard deletion barrier. Use OS-level controls
where hard enforcement is required. External directory access is allowed to
avoid routine approval prompts. Agents should stay within their assigned scope.
