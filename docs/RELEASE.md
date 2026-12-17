# V19 Release — v0.9.0-rc.1 Published (Prerelease)

Status: **published as GitHub prerelease** `v0.9.0-rc.1` (https://github.com/Goku-py/opencode-software-factory/releases/tag/v0.9.0-rc.1); hosted CI verified (runs #2/#3/#4 green; clean-discovery step guarded). **Global installation has NOT been performed** and requires explicit user authorization (migration steps in docs/ORCHESTRATION.md).
The verified install path is sandbox + clean-environment tested (Phases 2–10).

## Installation instructions (when authorized)
Prerequisites: OpenCode **v2.5.1 tested** (other versions untested — see Compatibility); Python 3.10+; Node 18+ (fixtures only).
1. Snapshot current global config (secret-safe): `python scripts/backup-config.py --source ~/.config/opencode --dest <outside-repo-dir>` plus a private byte-for-byte copy outside source control.
2. Dry-run: `scripts/install.sh <target> --dry-run` (Unix) / `scripts/install.ps1 -Target <target> -DryRun` (Windows). Review the plan.
3. Install into the chosen config dir (default target `~/.config/opencode` only when authorized):
   copies `agents/` (15), `skills/` (8 repo skills), `plugins/factory-runtime/`. Existing `opencode.json` is **never overwritten** — a `factory-opencode.snippet.jsonc` is written for manual merge (set `default_agent: factory-director`, keep all existing MCP/auth settings).
4. Verify fresh process: `opencode debug agents` lists 15 V19 agents; `python scripts/validate.py --agents-live`; `python scripts/verify.py`.
5. Legacy manager retirement (user decision): archive `agents/engineering-manager.md` out of the agents dir after step 1 (see `docs/ORCHESTRATION.md` migration steps) — or keep it non-default. Never delete without the snapshot.

## Configuration manifest
Source of truth: `docs/AGENT_CAPABILITY_MANIFEST.md` (15 agents), `docs/MCP_PLUGIN_MANIFEST.md` (integrations + auth classes),
`docs/SKILL_CATALOG.md` (canonical skills), `docs/AUTONOMY_LEVELS.md` (L0–L4), `docs/EXECUTION_MODES.md`,
`docs/VERIFICATION_CONTRACT.md` (gates), `scripts/validate.py` exact permission sets (machine-enforced).

## Authentication setup guide (per MCP class)
- **No auth (local)**: CodeGraph (local binary; repo indexing is a separate user decision), MarkItDown (`uvx`, unpinned — pin recommended at install time), Playwright MCP, Chrome DevTools MCP — run locally, no credentials.
- **API-key header (global config, user-provided)**: GitHub MCP, Context7, Firecrawl — keys live only in the user's global `opencode.json` headers; **never paste tokens into chat, issues, or this repo**. Rotate if ever exposed; missing keys degrade only that integration.
- **Remote/OAuth-default**: Supermemory MCP + `opencode-supermemory` plugin (2.3.0), Stitch (connected globally, not routed) — authenticate via provider flows (`/mcps` in TUI), never via agent chat.
- **Absent by design**: GitNexus, database/cloud/observability MCPs — no credentials held; core factory functions without them.
- Missing optional credentials must not block core installation (verified Phase 9 clean-env: zero MCPs registered, discovery + director function intact).

## Upgrade
1. Snapshot (above). 2. `git pull` / copy new version over a *sandbox clone first*; run `scripts/verify.py` there.
3. Install with installer (backs up overwritten files to `.factory-backup/<ts>/` with SHA-256 manifest) — or one command: `python scripts/upgrade.py --target <config-dir>` (install + doctor; `--dry-run` supported).
4. Re-merge snippet if global config changed; re-run validate + delegation smoke.

## Rollback
`scripts/rollback.py --target <config-dir>` (or `.ps1`/`.sh`): restores backed-up files hash-verified (corrupt backups refused, target untouched), removes install-added files only if unmodified since install, aborts on path escapes. Partial-install recovery procedure: `docs/RECOVERY.md`.

## Troubleshooting (selected)
- Agent not discovered → run `opencode debug agents` in the config dir; check file placement + frontmatter parse (a single invalid YAML escape drops the whole agent — Phase 6 lesson).
- Skill load fails → ID is path-derived (`<dir>` name); check allowlist triple in `validate.py` and `opencode/autoinvoke: false` (load by exact ID still works).
- MCP not connecting → `opencode mcp list`; auth problems are per-server (re-auth via `/mcps`), core agents still function.
- Clean-env port collision → use `--standalone` or `opencode service set port <free>` in disposable envs (Phase 9 lesson).
- Clean-env CLI run hits free-model quota (`Free usage limit reached`) → the clean env has no model selection by design; pass your authorized model explicitly for the smoke test (`--model <provider/model>`) with your own credentials — never copy tokens from the real global config into a sandbox (Phase 9 lesson).
- Permission denied unexpectedly → exact-set validator lists the intended triples; check action/resource spelling (MCP actions are `<server>_<tool>`).

## Known limitations (carried, explicit)
See `PHASE_9_REPORT.md` §Unresolved, summarized here self-contained: server-side termination only via destructive session-delete (CLI sessions; in-session subagent cancellation NOT_TESTED) · Tab-keyboard walk completed Phase 9 (bar at Tab 10; Space activation + full focus-trap cycle NOT_TESTED) · global skills (52) are user-environment assets, not bundled by the installer (clean env loads agents without them; skill-dependent capabilities degrade to NOT_TESTED until the user installs a skill library) · Unix/macOS installer paths untested locally (CI-defined, execution requires authorized push) · installer without Python/opencode = file-copy only (runtime compat NOT_TESTED) · symlink-creation test privilege-blocked on this Windows host (refusal code-verified + junction-tested) · CodeGraph repo indexing is a user decision (clean env works without it) · OpenCode Browse not found in this environment; Playwright Test Runner not adopted (dependency) · parent-worktree launch untested · CI clean-discovery step is warning-guarded when opencode is absent from the runner (NOT_TESTED there, not a passing gate).

## Security policy (local project)
Report issues to the repo owner directly (no public tracker while unpublished). Never commit credentials; rotate immediately if a header value is ever pasted anywhere. Security boundaries are permission-config-enforced (exact sets), not prompt-only — changes to them require reviewer re-check (PHASE_9 §12 process).

## Release checklist (gate before any authorized publish)
- [ ] `python scripts/verify.py` 5/5 green on the release commit
- [ ] Sandbox install + rollback re-run on the release tree
- [ ] Clean-env discovery re-run (no V18 inheritance)
- [ ] Global hashes recorded pre-install (rollback reference)
- [ ] Licenses/pins re-checked for any newly added dependency (none added Phase 9)
- [ ] Independent reviewer verdict SHIP for the release tree
- [ ] User authorization recorded for publish/global-install steps (never bundled)
