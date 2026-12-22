# Troubleshooting

Configuration **V22** (installer **1.1.0**). Only signatures actually observed or directly
implied by the code/config are listed. "Confirmed" means reproduced in this repository's checks;
"Likely" is a hypothesis.

## Installer and dependencies

| Signature | Cause | Recovery | Confidence |
|---|---|---|---|
| `opencode` not found | OpenCode CLI absent from PATH | `npm install -g @opencode/cli`, open a new terminal; verify `opencode --version` | Confirmed by design |
| `Missing required dependencies: ...` | git/python/node absent | Rerun without `-SkipDependencies` (winget), or install manually | Confirmed |
| `winget unavailable` | No winget on host | Install Git/Python/Node manually | Confirmed by code |
| `Refusing to write the live profile without -Live` | Safety guard | Use `-DryRun` to preview or `-Live` deliberately | Confirmed |
| `Refusing target inside or above the repository` | Target containment guard | Choose a target outside the checkout | Confirmed |
| `symlink component in write path` / `junction` refused | Reparse point in destination | Remove the junction or pick a real directory | Confirmed (regression test) |
| OpenCode v1 detected | Unsupported major | Upgrade to v2.x | Confirmed by code |
| PATH stale after install | Windows environment refresh | Open a new terminal | Confirmed |

## Configuration

| Signature | Cause | Recovery | Confidence |
|---|---|---|---|
| `permissions: kept existing effect for shell/git push *` | User rule conflicts with template | Expected: user rule wins. Edit manually only if intended | Confirmed (test) |
| `mcp: added server ... (configure credentials separately)` | Server absent from user config | Set the env var (below) or authenticate via `/mcps` | Confirmed |
| `REFUSE unreadable/invalid JSON` during merge | Existing config is malformed | Fix/restore `opencode.json` from `.factory-backup` first | Confirmed |
| `no model/variant keys in V22 agent files` FAIL | A model was written into a factory agent file | Remove the key; the user's selection must be inherited | Confirmed (validator) |
| `model/variant key(s) present ... (user selection preserved)` INFO | The target config already had the user's own model | Expected on a real profile; not a failure and not a rollback trigger | Confirmed |
| Doctor `V22 agent files installed` / `repo skills installed` FAIL | A V22 component is missing | Re-run the installer | Confirmed |
| `config/policy` schema validation fails | Policy file drifted from the catalog or schema | `python config/validate_policy.py`; regenerate from the catalog | Confirmed |
| Extra agent/skill INFO lines | User keeps extra agents/skills | Expected; they are preserved and outside the contract | Confirmed |

## MCP servers

| Signature | Likely cause | Recovery |
|---|---|---|
| Server not in `opencode mcp list` | Not configured, or bad command | Compare with `config/generated/opencode.template.json`; check the executable exists (`uvx`, `npx`, `codegraph`) |
| `STARTUP_FAILED` / immediate exit | Missing package, network, or invalid args | Run the launch command manually; check proxy/network; pin is `@playwright/mcp@0.0.87` |
| `AUTH_REQUIRED` / 401/403 | Missing or expired credential | Set `CONTEXT7_API_KEY`, `FIRECRAWL_API_KEY` or `GITHUB_TOKEN` in the user environment; for Supermemory run `/mcps` OAuth |
| Key set but not seen by server | Environment scope not inherited | Set the variable at user scope and restart OpenCode; verify with `echo $env:NAME` (never print the value) |
| CodeGraph returns no index | Repo not indexed | `codegraph init` in the project (user decision) |

Credential sources: Context7 - context7.com; Firecrawl - firecrawl.dev dashboard; GitHub -
github.com fine-grained PAT (read-only); Supermemory - OAuth via `/mcps`. Never paste secrets
into chat, files or logs. `.env` is gitignored; `env.example` lists names only.

## Agents and skills

| Signature | Cause | Recovery |
|---|---|---|
| Agent not discovered | Malformed frontmatter | `opencode debug agents`; fix YAML; `python scripts/validate.py --agents-live` |
| Skill not loadable | SKILL.md missing / name mismatch / not granted | Check `name` == directory, then add an explicit skill allow to the agent and rerun `validate.py` |
| `[browser.denied]` | Agent has no `browser` permission | Use Playwright MCP if granted, or add a scoped browser grant (requires approval); do not retry blindly |
| `Permission denied: edit` on a tree | Ownership deny rule | Write in an owned tree or route through the owner agent |
| `Permission denied: shell` on `opencode run` | Recursive-orchestration deny | Use `opencode debug ...` or ask the user to run it |
| `Blocked by factory shell policy: ...` | Shell class or write-ownership rule | Read the class/targets in the message; use a read-only command or an owned path |
| Routing manifest stale | Agent files changed | `python scripts/export-routing.py` |

## Plugins

| Signature | Cause | Recovery |
|---|---|---|
| Plugin not loaded | Package missing / config not listing it | `opencode plugin list`; reinstall the npm package; check `plugins` array |
| Runtime log missing | State dir unwritable | Check `<state>\opencode\factory-runtime\<project-hash>\runtime-events.jsonl`; the plugin swallows failures by design |

## Rollback

| Need | Command |
|---|---|
| Undo an install (files) | `python scripts/rollback.py --target <config-dir>` |
| Restore config after rollback | Copy `.factory-backup\pre-bootstrap-<stamp>\opencode.json` back (rollback intentionally does not revert merged config) |
| Full profile restore | `restore.cmd -Stamp <name>` (hash-verified; current config saved first) |

## Escalation checklist

1. Record the exact command, exit code and sanitized error.
2. Run `doctor.cmd -Target <dir>` and `python scripts/validate.py`.
3. Distinguish confirmed cause from hypothesis in the report.
4. Never disable antivirus/firewall/UAC or add credentials to make an error disappear.
