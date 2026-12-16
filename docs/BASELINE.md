# Phase 0 Baseline — observed 2026-12-16 (redacted, hashes only)

Machine: OpenCode **v2.5.1** (`opencode --version`), service on 127.0.0.1 (pid recorded at inspection),
Node v26.15.0, Python 3.14.10, Git 2.56.1.windows.2. Global config: `~/.config/opencode/`.
Docs consulted: opencode.ai/docs (agents, permissions, skills, config) via Firecrawl scrape.

## Global configuration inventory (V18, preserved untouched)

- `opencode.json`: `default_agent: engineering-manager`; permissions ask on external_directory and `*.env*` reads;
  9 MCP servers (context7, github, supermemory, markitdown, playwright, chrome-devtools, firecrawl, stitch, codegraph) — all `connected` per `opencode mcp list`.
  Credential header values exist in this file and were **redacted in every repo artifact** (only see `docs/RECOVERY.md` for the safe-snapshot procedure).
  No `model` field → user's selected model/provider is session-level and must be preserved (V19 sets none).
- Plugins: `opencode-supermemory`. Legacy artifacts present: `opencode.json.bak-20261215-*` (2), `agents/engineering-manager.md.bak-20261215-mcp-fix`, both `command/` and `commands/` dirs.
- Agents (14): backend-engineer, data-ai-engineer, design-engineer, engineering-manager, frontend-engineer,
  performance-engineer, platform-engineer, product-engineer, quality-engineer, release-engineer,
  research-engineer, security-engineer, senior-reviewer, system-architect, technical-writer (+1 .bak).
- Skills: 52 directories under `~/.config/opencode/skills`.
- `AGENTS.md` (global): Firecrawl-first web research preference.

SHA-256 (baseline, for later integrity comparison):
- opencode.json `8012B04051AC597854967223517468A15B1B4925F6B6473A92BEA2C1C15DF46A`
- AGENTS.md `B3949D119F01AAABEC2AA32C8AA58BC45CD8C522E8C387466BF2F4E8339A1A60`
- cli.json `94376C84D8BB908D3D0302BEEEC6D9EA142E29DB83EC9C162BAF036572CB1B31`
- agents/*.md hashes recorded in `backups/baseline-20261216-095507/manifest.json` (gitignored) at snapshot time.

## Conflicts / risks identified

1. **Two orchestrators:** V18 `engineering-manager` (global default) vs new V19 `factory-director` (project default in this repo only).
   No runtime conflict — different scopes — but conceptual overlap. Phase 3 must decide: retire/merge one. V19 does not disable V18.
2. **Duplicate skill names/order:** project `.opencode/skills` outranks global skills of the same ID. V19 adds exactly one new skill (`factory-delegation`, lazy/autoinvoke-off) — no name collision with the 52 global skills.
3. **Legacy dirs:** both `command/` and `commands/` exist globally; V19 adds neither.
4. **Parent git repo:** this project sits inside `D:/College/Me` git repo with a dubious-ownership warning for the current user.
   V19 repo gets its own `git init`; no global `safe.directory` change was made.
5. **`Opencode setup.md` (V18):** not found in bounded searches of the project parent and global config dir. V18 behavior was taken from the live config/agents themselves.

## Current-manager delegation failure mode (by inspection, not a reproduced run)

V18 `engineering-manager` instructs: implement directly, delegate "only when parallelism or independent expertise
has a real payoff", and — critically — **nothing at runtime prevents it from implementing substantial specialist
work itself** (its permissions don't deny specialist trees, and it may launch any/none). There was also no
`factory-director` agent and no contract-first/concurrency evidence requirement. A model that prefers doing work
itself therefore complies with its prompt while defeating delegation. V19's fix is structural, tested in Phase 2:
a dedicated primary agent whose `subagent` permission is an allowlist of exactly the two specialists, and whose
`edit` permission denies the specialist-owned fixture trees (verified loaded via `opencode debug agents`).

## Recovery snapshot taken

`python scripts/backup-config.py --source ~/.config/opencode --dest backups/baseline-20261216-095507`
→ 336 files hashed; redacted top-level copies written. `backups/` is gitignored. Live config was not modified
(re-verify hashes in PHASE_0_2_REPORT.md close-out).
