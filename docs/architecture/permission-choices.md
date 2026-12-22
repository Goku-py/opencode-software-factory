# Permission choices

Configuration **V22**. The authored policy is
`config/policy/{global,agents,paths,shell}.json`, validated against
`config/schema/*.schema.json` and loaded at runtime only by `scripts/factory_policy.py`.
OpenCode evaluates an ordered rule list and the **last matching rule wins**.

## Shell classes

Every shell command is classified before execution (`config/policy/shell.json`):

| Class | Effect | Examples |
|---|---|---|
| `read_only` | allow | `git status`, `git diff`, `ls`, `Get-Content`, `rg`, `npm test`, version queries |
| `mutating` | ask | package installs, `git add/commit/merge/checkout`, `mkdir`, `Copy-Item`, redirects, `python scripts/verify.py` |
| `destructive_or_network` | deny | `rm`, `Remove-Item`, `git reset --hard`, `git push`, `curl`, `ssh`, publish/deploy commands |

A compound command is split outside quotes and every segment is classified; the strictest
result wins. A command is never allowed because its first segment is read-only.

The `destructive_or_network` class is denied by default, and agent rules narrow it:

- **Specialists with shell may run every git command**, including `git push`,
  `git config` and `git -c ...` (owner decision). Git commands that delete or discard
  work or history are re-asserted as **ask**: `git rm`, `git clean`, `git reset --hard`,
  `git branch -D`, `git tag -d`, `git stash drop`, `git checkout -- <file>`,
  `git restore`, `git worktree remove`, and the destructive push forms (`-f`/`--force`,
  `--mirror`, `--delete`, `--all`, `--prune`, `+` refspecs, `:branch` deletions).
  Pushes and other commands that redirect output to a sensitive path (for example
  `git push > .env`) stay denied.
- **The Director is unchanged:** its `git push` is an **ask**, and every other shell
  command stays denied, including every other destructive/network command.
- **Reviewer agents whose shell is denied are unchanged:** they get no git command.

Every other destructive/network command stays denied for every agent.

## Static write denies

A write is a redirect operator or a write verb (`Set-Content`, `Out-File`, `cp`, `mv`,
`tee`, ...). For a read-only agent (empty `write_paths`) these are denied after the broad
shell ask, so last-match-wins yields the deny. For an owning agent, a write must target its
owned trees; an owned write still asks. Opaque prefixes (`python -c`, `node -e`, `iex`, ...)
cannot be resolved statically and are handled by the opaque rule.

The runtime veto is `scripts/factory_shell_check.py` with the `factory-shell-guard` plugin;
it records an audit of actual writes. This is defense in depth, not an OS sandbox.

## Files and directories

Allow shell, project edits, reads, search, specialist launches, skills, web, MCP tools and
Code Mode where the role is granted them. Ask for external directories and sensitive
`.env` reads. `git push` is an **ask** for the Director and permitted for shell-capable
specialists under the owner's standing decision; deleting or discarding git commands ask,
and sensitive target writes stay denied. Request user approval for formal plans.

Environment template files (`*.env.example`, `*.env.sample`, `*.env.template`) are an
explicit exception: every agent may `read` them, and agents that can edit (implementer and
maintainer profiles) may edit them only after an interactive `edit` ask. Real secret-bearing
files - `.env`, `.env.local`, `.env.production` and every other `*.env.*` - stay
`read` ask / `edit` deny. Because rules resolve last-match-wins, the template rules come
after the `*.env.*` rules. The exception is defined in the policy and
`config/generated/opencode.template.json`; the human-managed project config
`.opencode/opencode.jsonc` is unchanged.

Sensitive paths (credentials, environment files, private keys, `.git`,
`.opencode/opencode.jsonc`) are denied by `config/policy/paths.json`, not by prose.

## Limits

Shell patterns cannot detect every script or every deletion performed through an edit tool
or a script. Agents must request explicit approval in chat before destructive or external
actions. An `ask` is only as strong as the approval mode: auto-accept can turn it into an
implicit allow, so the policy intends an interactive human approval - use interactive mode
and OS controls for stronger enforcement. MCP grants cover the seven configured servers.

## Residual risks of full git access (owner-accepted)

The owner accepted these after review when deciding that shell-capable specialists may run
every git command:

- A specialist can push **without an interactive approval**. The repository guidance "never
  push without authorization" now relies on the owner's standing decision, not on a prompt.
- `git config` and `git -c alias.x='!cmd' x` can execute persistent code (aliases, hooks,
  pager and other configured commands).
- `git clone <url> <path>` and `git worktree add` write outside the detected ownership
  checks.
- Reviewer agents (shell deny) are unchanged.
