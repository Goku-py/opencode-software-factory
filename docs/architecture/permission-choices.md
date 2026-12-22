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

The `destructive_or_network` class is denied by default. Two interactive push requests
are the only exceptions: the **Director's `git push`** and **`platform-engineer`'s
`git push`** are `ask`, so publishing can be requested and approved interactively,
never allowed silently. For `platform-engineer` the ask is narrow: force
(`-f`/`--force`), `--mirror`, `--delete`, `--all`, `--prune`, `+` refspecs, `:branch`
deletions, `git -c ... push`, `git --... push`, `git -C ... push` and pushes that
redirect output to a sensitive path stay denied. Every other specialist stays
push-denied, and every other destructive/network command stays denied, including for
the Director.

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
`.env` reads. `git push` is `ask` only for the Director and `platform-engineer`; every other
specialist is push-denied. Request user approval for formal plans.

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
