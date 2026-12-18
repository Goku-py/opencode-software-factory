# Delegation Log — research-scientist (Phase 12, source-backed evidence brief)

- Date: 2026-12-17 (date-only — no clock tool in this session; date is the task-given date "Thu Dec 17 2026", time not obtainable without shell, which is prohibited)
- Task: Phase 12 dispatch — source-backed evidence brief on OpenCode v2.5.1 configuration mechanisms relevant to a safe V18→V19 merge migration. Answer 9 questions (config precedence/merge, `default_agent`, `permission` vs `permissions`, agent discovery/duplicates, plugins, MCP schema + OAuth storage, model selection, CLI/debug commands + env isolation, `{env:}` syntax, config validation). Write `research/OPENCODE_MIGRATION_MECHANISMS.md` and this log. Owned tree only: `research/*`, `fixtures/phase4/research/*`. No implementation code, no shell, no delegation.
- Role/skill: research-scientist subagent; `research` skill loaded at task start.
- Web policy: Firecrawl MCP tools were available in this session and were used exclusively (per the global Firecrawl-first preference). No `websearch`/`webfetch` fallback was needed.

## Files

- Read: `fixtures/phase4/research/DELEGATION_LOG.md` (73 lines — existing log format, for consistency)
- Created: `research/OPENCODE_MIGRATION_MECHANISMS.md`
- Created: `research/DELEGATION_LOG.md` (this file)
- Attempted and denied (recorded, no workaround attempted): `grep` on `C:\Users\Pratik\.local\share\opencode\tool-output\tool_28341876e001RZWUyX3KEVXSqu` — rejected by the `external_directory` permission rule. This was a Firecrawl tool-output cache of the fetched `config.json`, **not** the live global config dir. No attempt was made to read `C:\Users\Pratik\.config\opencode`, per dispatch.

## Sources consulted (all fetched 2026-12-17, via Firecrawl)

1. https://opencode.ai/docs/config/ — precedence order, JSONC support, system/managed layers, `model`, `default_agent`, `permissions`, `agents`, `mcp`, `plugins`, `{env:}` / `{file:}` substitution.
2. https://opencode.ai/docs/agents/ — discovery locations, ID derivation, `default_agent` selection rules, modes, merging, built-ins, per-agent permissions.
3. https://opencode.ai/docs/permissions/ — rule shape `{action, resource, effect}`, last-match-wins, action list, base defaults, agent rule append order.
4. https://opencode.ai/docs/plugins/ — `plugins` key forms, `plugins/` auto-discovery (global + `.opencode`), cross-file array accumulation, disable directives, `cli.json` terminal plugins.
5. https://opencode.ai/docs/mcp-servers/ — `mcp.servers` schema (local/remote), headers, OAuth fields, timeouts, per-name whole-object replacement, `opencode mcp list`.
6. https://opencode.ai/docs/migrate-v1/ — V1→V2 renames, `permission`→`permissions`, top-level coexistence and "native V2 wins" rule, nested-mixing limits, agent-file format detection, plugin rename, `tui.json(c)`→`cli.json`, warning behaviour.
7. https://opencode.ai/docs/cli/ — `--standalone`, `debug paths` selectors and guarantees.
8. https://opencode.ai/docs/cli/commands/ and https://opencode.ai/docs/cli/commands.md — debug/mcp/plugin command surface; the `.md` was fetched specifically to resolve a description-to-command pairing ambiguity in the HTML rendering.
9. https://opencode.ai/docs/cli/config/ — `cli.json`, `XDG_CONFIG_HOME`, legacy `tui.json` migration (and that `tui.jsonc` is not migrated), `kv.json`, "unknown settings are ignored".
10. https://opencode.ai/docs/troubleshooting/ — `~/.local/state/opencode/service.json`, `~/.config/opencode/service.json`, `opencode.db`, `OPENCODE_DB`, log paths.
11. https://opencode.ai/config.json — published schema: `default_agent`, `permissions` (Permission.Ruleset) vs deprecated `permission` (PermissionConfig), `mcp.servers`, `plugins`, root `additionalProperties: false`.
12. https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/core/src/config/plugin/agent.ts (raw) — `legacySources` patterns, duplicate-ID merge (no error branch), `Config.latest(loaded.documents, "default_agent")`, V2/V1 file-format detection via `nativeKeys`.
13. https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/cli-rs/crates/local/src/paths.rs (via search result body) — `OPENCODE_CONFIG_DIR`, `XDG_DATA_HOME`/`XDG_CACHE_HOME`/`XDG_STATE_HOME`, `OPENCODE_TEST_HOME`, Windows `USERPROFILE`/`TEMP` precedence.
14. https://opencode.ai/changelog and https://github.com/anomalyco/opencode/blob/dev/CHANGELOG.md — v2.5.1 = 2026-12-09; model picker follows session model/agent.
15. https://www.turboai.dev/docs/opencode/config — **secondary**, recorded only as the source of the unverified "`.jsonc` wins over `.json`" claim.

Searches run (Firecrawl `search`): config/`default_agent`/permissions; `opencode debug agents` + `debug config`; env vars / XDG / config dir; both-json-vs-jsonc + invalid config; `"unknown top-level config fields are ignored"` (returned zero results); `opencode v2.5.1 release`.

## Checks

- **Version anchoring:** v2.5.1 confirmed as the 2026-12-09 release from two sources (`opencode.ai/changelog`, `CHANGELOG.md`). Docs are not version-pinned; the brief states that explicitly rather than implying v2.5.1-specific proof.
- **Canonical repo determination:** `anomalyco/opencode` confirmed as canonical for v2.x — the docs' issue links point there, and the v2 config schema packages (`packages/schema/src/config/*`) live there. `sst/opencode` not used.
- **Quote discipline:** every claim in §1 and §2 of the brief carries a URL and a quoted snippet copied from the fetched page/source. Where the page structure was ambiguous (debug-command descriptions), the raw `.md` was fetched and the pairing convention (description precedes command) was checked before quoting.
- **Primary-vs-secondary separation:** only one secondary source (turboai.dev) is cited, and only as the origin of a claim explicitly labelled UNVERIFIED.
- **Scope compliance:** no file outside `research/` was written; no implementation code produced; no delegation; no shell. The live global config dir `C:\Users\Pratik\.config\opencode` was never read — the one denied `grep` targeted a Firecrawl tool-output cache under `C:\Users\Pratik\.local\share\opencode\tool-output\`, a different path.
- **Secrets:** none read; no credential values appear in the brief. `{env:...}` examples are placeholder names only.
- **Runtime verification:** NOT_TESTED for all commands (`opencode debug agents`, `debug config`, `debug paths`, `mcp list`, `--standalone`) — no shell permitted in this dispatch. This is stated in the brief's UNVERIFIED table rather than papered over.
- **Source-freshness caveat:** the two GitHub source files were read at `dev` @ `f97d5ac93d9557c61bf361801044fbc32d22fd53`, not at tag `v2.5.1`; the brief labels source-derived conclusions "Medium" confidence and lists re-reading at the tag as the settling step.

## Blockers

- None blocking.
- Recorded limitations (verbatim, not blockers):
  1. No clock tool in this session → timestamps are date-only (2026-12-17).
  2. `grep` on the Firecrawl tool-output cache was denied by the `external_directory` permission rule: `{"error":{"type":"permission.rejected","message":"Permission denied: external_directory"}}`. Consequence: the tail of the `config.json` scrape (individual `$defs` such as `Mcp.RemoteConfigEncoded`) could not be re-read from the saved output; the brief relies on the official MCP docs page for remote-server fields instead, which is sufficient for every question asked.
  3. No official source found for: `opencode debug agents` output shape, duplicate JSON keys, both-`opencode.json`-and-`opencode.jsonc` precedence, exact MCP OAuth credential path, `OPENCODE_CONFIG` on current docs, "most recent model" persistence. All are listed as UNVERIFIED with the sandbox step that would settle each.

## End timestamp

- End: 2026-12-17 (date-only; same no-clock limitation as start)
