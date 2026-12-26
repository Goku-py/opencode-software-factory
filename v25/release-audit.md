# V25 release audit

## Outcome

Installed V25 into the active OpenCode profile. The profile directory retains its
legacy name `opencode-v24`. No commit, push or deployment was performed.

## Checks

- Disposable fresh install, managed upgrade, repeated install and Doctor passed.
- Live installer applied successfully and repeated without changes. Existing
  managed files were backed up. Explicit skill linking backed up the existing
  JSON configuration before adding the installed skill directory.
- `python -B scripts/verify.py` and
  `python -B scripts/verify.py --check-opencode` passed, 29 tests each.
- Doctor with `--check-opencode --check-mcp-runtime --check-configured-mcp`
  passed isolated agent discovery, local MCP runtime discovery and configured
  project MCP runtime connection. These checks do not establish every remote
  tool's functionality.
- Global and project defaults both specify Orchestrator. Neither configuration
  disables Build or Plan. Runtime agent discovery showed both and the specialists.
- Live OpenCode model probes completed the skill tool for the requested
  task-routing and frontend-design skills. The latter is an on-demand skill.
- The local test suite covers exact-file scope, denied shell, independent review
  gates, stale evidence, bounded repairs and safe prompt transport. Earlier
  live permission probes passed. This audit did not rerun a full benchmark.
- `git diff --check` passed with line-ending warnings. The current branch is
  `main` and origin is the repository's GitHub remote. No secret-key files were
  listed by the tracked .env/PEM/key filename check, and .env is ignored.

## Changes and limits

Added an opt-in `install --link-skills` path for nonstandard profile locations.
It preserves JSON values and backs up the original configuration. It refuses
commented JSONC rather than rewriting comments. The installer does not change
the selected provider. The README describes the new step.

Doctor reported a missing CONTEXT7_API_KEY. Configured MCP runtime connection
success does not imply that disabled or unconfigured integrations are available.
The OpenCode skill-list HTTP endpoint returned an empty list in the earlier
probe, so skill verification used actual model skill tool calls instead.
The test suite emitted a ResourceWarning from the intentional HTTP 401 test.

The working tree already contains extensive changes, including 94 tracked
deletions, 14 modified tracked files and five untracked entries as reported by
Git. These were preserved. Review and resolve those changes before any future
commit. No remote write was attempted.
