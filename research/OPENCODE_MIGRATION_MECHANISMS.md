# OpenCode v2.5.1 configuration mechanisms — evidence brief for a safe V18→V19 merge migration

- **Prepared by:** research-scientist subagent (Batch A), Phase 12 dispatch
- **Date:** 2026-12-17 (date-only; no clock tool in this session)
- **Scope:** mechanism questions only, answered from official docs (`opencode.ai/docs`) plus the canonical source repository `github.com/anomalyco/opencode`. The live global config directory (`C:\Users\Pratik\.config\opencode`) was **not** read, per dispatch.
- **Version anchor:** docs fetched 2026-12-17; the docs site documents the V2 line. `v2.5.1` is the release dated **2026-12-09** (`https://github.com/anomalyco/opencode/blob/dev/CHANGELOG.md` — "## v2.5.1 — 2026-12-09"; also `https://opencode.ai/changelog` — "Dec 9, 2026 [v2.5.1]"). Docs are not version-pinned, so a docs statement is evidence for the *current* V2 line, not proof of v2.5.1-specific behaviour. Where I also read source, it is the `dev` branch at commit `f97d5ac93d9557c61bf361801044fbc32d22fd53`, **not** the v2.5.1 tag — flagged where it matters.
- **Canonical repo:** `anomalyco/opencode`. The v2 config schema package lives there (`packages/schema/src/config/*`, `packages/core/src/config/plugin/agent.ts`), and `opencode.ai` docs link to `github.com/anomalyco/opencode/issues`. `sst/opencode` was not consulted as canonical.

---

## 1. Verdict table

| # | Question | Verdict | Source (URL) | Confidence |
|---|---|---|---|---|
| 1a | How are global and project config merged? | **Deep-merge by precedence.** Global `~/.config/opencode/opencode.json(c)` is lowest; project configs override matching keys; system `/etc/opencode` (Windows `%ProgramData%\opencode`) overrides all. "Settings that do not conflict are preserved." | https://opencode.ai/docs/config/ | High |
| 1b | Is `default_agent` project-overrides-global? | **Yes.** It is an ordinary top-level scalar, so normal precedence applies; the loader takes the value from the highest-precedence document (`Config.latest(...)`). | https://opencode.ai/docs/config/ + https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/core/src/config/plugin/agent.ts | High (docs) / Medium (source is `dev`, not v2.5.1 tag) |
| 1c | Are JSONC comments allowed? | **Yes.** "OpenCode supports JSON and JSONC. Use JSONC when you want comments or trailing commas." | https://opencode.ai/docs/config/ | High |
| 2a | Is singular `permission` (object, e.g. `{"supermemory_recall": "allow"}`) valid in v2.x? | **Valid but deprecated (V1 syntax).** The published schema still defines `permission` with `"deprecated": true`; V2's key is `permissions` (ordered rule array). Both coexist at top level. | https://opencode.ai/config.json + https://opencode.ai/docs/migrate-v1/ | High |
| 2b | Is `permissions` (array of `{action, resource, effect}`) valid? | **Yes — the native V2 form.** "V2 uses one ordered `permissions` array"; "The last matching rule wins". | https://opencode.ai/docs/permissions/ | High |
| 2c | Can both be preserved in one file without breaking? | **Yes at top level**, with a precedence caveat: "a valid native V2 value takes precedence regardless of JSON key order". **No inside a single agent/provider/command/model entry** — nested mixing is not inferred; keep each entry in one format. | https://opencode.ai/docs/migrate-v1/ | High |
| 3a | Which `agents/` dirs load agents? | Global `~/.config/opencode/agents/<name>.md`, project `.opencode/agents/<name>.md`, plus system `/etc/opencode/agents/`. Legacy `agent/`, `mode/`, `modes/` are still discovered. | https://opencode.ai/docs/agents/ + https://opencode.ai/docs/config/ + https://opencode.ai/docs/migrate-v1/ | High |
| 3b | Duplicate agent IDs between global and project scope: override, shadow, or error? | **Merge/override, not error.** "Agent definitions merge in configuration order. Later scalar values replace earlier values, request maps merge by key, and permission rules append." No error path exists in the loader; it updates the existing agent by ID. | https://opencode.ai/docs/agents/ + agent.ts source | High for built-ins/config merge; Medium for two *files* with the same ID across scopes (no explicit doc sentence) |
| 3c | Do two global primary agents (e.g. `engineering-manager` and new `factory-director`) both remain discovered? | **Yes.** Multiple primaries coexist (built-ins `build` and `plan` are both `primary`); `default_agent` only chooses which one a new session starts with. | https://opencode.ai/docs/agents/ | High |
| 3d | Does `default_agent` select which primary runs? | **Yes, for sessions that have not selected one.** "The selected default must exist, be visible, and support primary use. Otherwise OpenCode uses `build`, then the first visible primary-capable agent. Changing this setting does not replace the agent stored on an existing session." | https://opencode.ai/docs/agents/ | High |
| 4a | How are plugins loaded — `plugins/` dir auto-load vs config key? | **Both.** Config key `plugins` (array; V1 `plugin` is deprecated) **plus** auto-discovery: "OpenCode also loads direct `.ts` and `.js` files and immediate plugin package directories from every discovered `.opencode/plugins/` directory"; globally under `~/.config/opencode/plugins/`. | https://opencode.ai/docs/plugins/ | High |
| 4b | Do plugin arrays merge across config files or replace? | **Accumulate**: "Plugin arrays from applicable config files are applied from lowest to highest precedence instead of replacing one another." (Differs from `mcp.servers`, which replaces per-name — see 5c.) | https://opencode.ai/docs/plugins/ | High |
| 4c | Is there a `tui.jsonc` plugin key? | **No, not in V2.** V2 replaced layered `tui.json(c)` with one global `~/.config/opencode/cli.json`; terminal-only plugins go in `cli.json`'s `plugins` key. "Only the global `tui.json` is read. Project-local `tui.json` files and `tui.jsonc` are not migrated." | https://opencode.ai/docs/cli/config/ + https://opencode.ai/docs/plugins/ | High |
| 5a | `mcp.servers` schema | V2 requires servers **under `mcp.servers`** ("V2 does not place server names directly under `mcp`"). Local: `type:"local"`, `command`, `cwd`, `environment`, `disabled`, `codemode`, `timeout`, `protocol`, `pool`. Remote: `type:"remote"`, `url`, `headers`, `oauth`, `disabled`, `codemode`, `timeout`, `protocol`, `pool`. | https://opencode.ai/docs/mcp-servers/ | High |
| 5b | `timeout` shape | Object with `startup` / `catalog` / `execution` (ms; defaults 30 s / 30 s / 12 h), settable globally under `mcp.timeout` and overridden per server. V1's scalar `timeout` is legacy. | https://opencode.ai/docs/mcp-servers/ + https://opencode.ai/docs/migrate-v1/ | High |
| 5c | Is preserving the `mcp` block verbatim sufficient for registrations + auth headers? | **Yes for registration and `headers`**, but with a sharp edge: "A higher-precedence project config replaces the entire server object with the same name. Use different names for separate connections or accounts; otherwise repeat every required field in the override." So a project file re-declaring a server name silently drops global `headers`/`oauth`. | https://opencode.ai/docs/mcp-servers/ | High |
| 5d | Where are OAuth tokens stored if not in config? | **Documented only as "outside project configuration".** "OAuth is enabled for remote servers unless `oauth` is `false`… Credentials are stored outside project configuration." `opencode mcp logout <name>` removes them; sign-ins are "stored per name". Exact file/DB path is **UNVERIFIED**. | https://opencode.ai/docs/mcp-servers/ | High (that it is outside config) / UNVERIFIED (location) |
| 6a | Config `model` field vs session/user-level selection | **Both exist.** Top-level `model` = "Default model to use when no session or agent model is selected"; a session then stores its own selection: "A session stores its selected model separately. Selecting a primary agent by ID does not change that model." | https://opencode.ai/config.json + https://opencode.ai/docs/agents/ | High |
| 6b | Does adding `default_agent` affect model selection? | **No.** Agent selection and model selection are separate; an agent's own `model` only applies when that agent is used, and a session's stored model is unaffected by changing `default_agent`. | https://opencode.ai/docs/agents/ | High |
| 6c | Where is the user's recent model state stored? | **UNVERIFIED as "recent model".** The only documented client-preference store is `kv.json` "in the state directory", read once when `cli.json` is created. v2.5.1 notes pickers follow the *session's* model across clients, i.e. model choice is session state. | https://opencode.ai/docs/cli/config/ + https://opencode.ai/changelog | Medium (kv.json documented) / UNVERIFIED (recent-model specifically) |
| 7a | `opencode debug agents` behaviour/output shape | **Command exists; shape undocumented.** The CLI reference lists `opencode debug agents` with **no description**; "List configuration sources" describes `debug config`. No JSON shape, `mode`/`hidden`/`permissions` fields documented. | https://opencode.ai/docs/cli/commands/ (raw: https://opencode.ai/docs/cli/commands.md) | High (exists) / **UNVERIFIED** (output shape) |
| 7b | `opencode debug config` | Documented as "List configuration sources." | https://opencode.ai/docs/cli/commands/ | High |
| 7c | `opencode debug paths` | "Show global paths."; selector accepts `db, home, data, config, cache, state, tmp, bin, log, repos`; prints path + newline; "does not start a server or open the database". | https://opencode.ai/docs/cli/ + https://opencode.ai/docs/cli/commands/ | High |
| 7d | `opencode mcp list` | "List servers and their current connection state from any project"; shows `connected` / `needs authentication`. | https://opencode.ai/docs/mcp-servers/ + https://opencode.ai/docs/cli/commands/ | High |
| 7e | `--standalone` | "Use `--standalone` to run with a private server" (vs the shared background service); also recommended for CI so the private server receives the API key. | https://opencode.ai/docs/cli/ | High |
| 7f | Env vars to isolate config/data dirs | `OPENCODE_CONFIG_DIR` replaces **only** the config root (source-verified); `XDG_CONFIG_HOME` documented for `cli.json`; `XDG_DATA_HOME`/`XDG_CACHE_HOME`/`XDG_STATE_HOME` honoured (source-verified, not in prose docs); `OPENCODE_DB` documented; `OPENCODE_TEST_HOME` source-only. `OPENCODE_CONFIG` **UNVERIFIED** against current docs. | See §7 below | Medium–High per variable |
| 8 | `{env:VAR}` in config values (incl. headers) | **Confirmed.** "Use `{env:VARIABLE_NAME}` to substitute environment variables"; unset → empty string. Explicitly used in MCP headers: `"CONTEXT7_API_KEY": "{env:CONTEXT7_API_KEY}"`. `{file:path}` also supported. | https://opencode.ai/docs/config/ + https://opencode.ai/docs/mcp-servers/ | High |
| 9a | Unknown/legacy keys in config | **Warn and continue, per docs**: "malformed values, unsupported legacy fields, and conflicting V1/V2 values produce warnings while unrelated valid settings continue to load." The published schema is `additionalProperties: false` at top level, so editors flag unknown keys. | https://opencode.ai/docs/migrate-v1/ + https://opencode.ai/config.json | High (documented class of keys) / UNVERIFIED (a genuinely unknown key) |
| 9b | Duplicate JSON keys in one file | **UNVERIFIED.** Not documented. | — | UNVERIFIED |
| 9c | Both `opencode.json` and `opencode.jsonc` in the same config dir | **UNVERIFIED.** Docs write `opencode.json(c)` without stating a rule when both exist. Third-party guides claim `.jsonc` merges last and wins; not official. | — | UNVERIFIED |

---

## 2. Evidence with quoted snippets

### Q1 — precedence and merge

> "OpenCode searches from the current directory to the filesystem root. It first merges direct `opencode.json(c)` files from the farthest directory to the closest, then merges files inside `.opencode` directories in the same order. This means every discovered `.opencode` config overrides every direct config."
> — https://opencode.ai/docs/config/

> "1. `~/.config/opencode/opencode.json` … 4. `/etc/opencode/opencode.json`. The package config overrides matching settings from the repository config, which overrides the global config. The system config overrides all of them. Settings that do not conflict are preserved."
> — https://opencode.ai/docs/config/

> "OpenCode supports JSON and JSONC. Use JSONC when you want comments or trailing commas."
> — https://opencode.ai/docs/config/

Managed layers (highest): system dir + macOS MDM `ai.opencode.managed` + Windows `HKLM\SOFTWARE\Policies\opencode` `Config` value — "Managed settings have the highest precedence, so users and projects cannot override the values they set" (https://opencode.ai/docs/config/). A V18→V19 merge must not assume global beats system.

`default_agent` is a plain scalar (`"default_agent": { "type": "string", "description": "Default primary agent to use when no session agent is selected" }` — https://opencode.ai/config.json), so it merges like any scalar. The loader confirms the highest-precedence document wins:

```ts
const configuredDefault = Config.latest(loaded.documents, "default_agent")
if (configuredDefault !== undefined) editor.default(Agent.ID.make(configuredDefault))
```
— https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/core/src/config/plugin/agent.ts

**Merge consequence:** if V18 global sets `default_agent: "engineering-manager"` and a project file sets `default_agent: "factory-director"`, the project value wins in that project. If V19 wants the factory director as the machine default, it must be set in the **global** file and no higher layer may set it.

### Q2 — `permission` vs `permissions`

Published schema (https://opencode.ai/config.json) contains **both**:

```json
"permissions": { "$ref": "#/$defs/Permission.Ruleset",
  "description": "Ordered tool permission rules applied to agent tool use" },
...
"permission": { "$ref": "#/$defs/PermissionConfig", "deprecated": true }
```

and `PermissionConfig`'s object form ends with `"additionalProperties": { "$ref": "#/$defs/PermissionRuleConfig" }` — i.e. **arbitrary tool/permission names are schema-valid**, which is what makes `{"permission": {"supermemory_recall": "allow"}}` acceptable. Values are constrained to `"ask" | "allow" | "deny"`.

Migration guidance:

> "V1 groups permission effects by tool. V2 uses one ordered `permissions` array, making precedence and exceptions explicit … Permission actions also changed: `bash` is now `shell`, `task` is now `subagent`, and `write` and `patch` are now `edit`."
> — https://opencode.ai/docs/migrate-v1/

> "supported V1 and native V2 fields may coexist at the top level. When both forms set the same canonical value, a valid native V2 value takes precedence regardless of JSON key order."
> — https://opencode.ai/docs/migrate-v1/

> "Nested mixing is intentionally bounded. OpenCode recognizes mixed V1 and V2 members within `mcp`, `compaction`, and `experimental`, but it does not recursively infer formats inside individual agents, providers, commands, or models. Keep each of those nested entries entirely in one format."
> — https://opencode.ai/docs/migrate-v1/

**Safe-merge rule for Q2:** keep the V18 singular `permission` object **verbatim at top level** (it stays valid, deprecated) and, if you add V2 rules, add them as a sibling `permissions` array. Do **not** put `permission` and `permissions` in the same `agents.<id>` entry, and do not mix V1 fields into a Markdown agent that already uses any of `permissions`, `request`, `system`, or `disabled`:

> "A file that uses any of `permissions`, `request`, `system`, or `disabled` is read as V2, and V1 fields in it, such as `tools`, `permission`, or `temperature`, are ignored with a warning in the log."
> — https://opencode.ai/docs/migrate-v1/

Because native V2 wins on the same canonical value, do not express the same intent twice (e.g. `permission.supermemory_recall: "allow"` **and** a `permissions` rule for the same action) — the V2 rule wins silently.

### Q3 — agent discovery and duplicates

> "Save Markdown agents globally for all projects or inside a project: `~/.config/opencode/agents/<name>.md`, `.opencode/agents/<name>.md`. OpenCode discovers project `.opencode` directories from the current directory to the filesystem root. A nested path becomes part of the agent ID."
> — https://opencode.ai/docs/agents/

> "The system directory works like the global directory. Besides `opencode.json(c)`, it loads `agents/`, `commands/`, `skills/`, and `plugins/` for every user on the machine."
> — https://opencode.ai/docs/config/

> "V1 agent files may use `agent/`, `agents/`, `mode/`, or `modes/`. V2 still discovers all four directories. … Files under a V1 `mode/` or `modes/` directory represent primary agents. When moving one into `agents/`, add `mode: primary` to its frontmatter."
> — https://opencode.ai/docs/migrate-v1/

Duplicate/override semantics:

> "Override a built-in by using the same ID." / "Agent definitions merge in configuration order. Later scalar values replace earlier values, request maps merge by key, and permission rules append."
> — https://opencode.ai/docs/agents/

> "Any `agents.<id>` entry in `opencode.jsonc` must match that same ID to merge with the file, or omit `name` to keep the path-derived ID."
> — https://opencode.ai/docs/agents/

Source-level confirmation that duplicates are merged, never fatal (the loader looks up by ID and mutates the existing agent; there is no duplicate-ID error branch):

```ts
const exists = editor.get(agentID) !== undefined
editor.update(agentID, (agent) => { ... if (item.mode !== undefined) agent.mode = item.mode ... })
```
— https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/core/src/config/plugin/agent.ts

**Practical answer to the V18/V19 case:** a global `engineering-manager` with `mode: primary` and a new global `factory-director` are both discovered and both remain selectable; `default_agent` decides which one a fresh session starts with, and changing it does not rewrite existing sessions. If V19 ships `factory-director` in the **project** `.opencode/agents/` and V18's `engineering-manager` lives in **global**, both are still discovered (different IDs); if both files were named `engineering-manager.md`, the higher-precedence (project) file's scalars would win and the other's would be merged under them.

### Q4 — plugins

> "Plugin arrays from applicable config files are applied from lowest to highest precedence instead of replacing one another."
> — https://opencode.ai/docs/plugins/

> "OpenCode also loads direct `.ts` and `.js` files and immediate plugin package directories from every discovered `.opencode/plugins/` directory. … Global plugins use the same discovery layout under the OpenCode config directory. `~/.config/opencode/plugins/`. A `plugins/` directory beside a project-root `opencode.json(c)` is not discovered automatically."
> — https://opencode.ai/docs/plugins/

> "Rename `plugin` to `plugins`. Replace a package-and-options tuple with an object … V2 discovers local plugins from both `.opencode/plugin/` and `.opencode/plugins/`."
> — https://opencode.ai/docs/migrate-v1/

> "V2 replaces layered V1 `tui.json(c)` files with one global terminal client configuration file: `~/.config/opencode/cli.json` … Only the global `tui.json` is read. Project-local `tui.json` files and `tui.jsonc` are not migrated."
> — https://opencode.ai/docs/cli/config/

Terminal-only plugin key lives in `cli.json`:
> "`plugins` | array | Declares ordered enablement directives and external plugins."
> — https://opencode.ai/docs/cli/config/

**Consequence:** `opencode-supermemory`-style npm names belong in `plugins` (server side) or `cli.json.plugins` (terminal-only). Because arrays **append** rather than replace, a merge that concatenates V18 and V19 plugin lists will enable both sets — deduplicate by package name, and note the disable syntax (`"-acme.reviewer"`, `"*"`, `".*"`) is order-sensitive: "Plugin entries are processed in order… A later ID re-enables a plugin."

### Q5 — MCP

> "To configure a server by hand, give it a unique name under `mcp.servers`. V2 does not place server names directly under `mcp`."
> — https://opencode.ai/docs/mcp-servers/

> "A higher-precedence project config replaces the entire server object with the same name. Use different names for separate connections or accounts; otherwise repeat every required field in the override."
> — https://opencode.ai/docs/mcp-servers/

> "OAuth is enabled for remote servers unless `oauth` is `false`. OpenCode discovers the authorization server, signs in with PKCE, and refreshes tokens. Credentials are stored outside project configuration."
> — https://opencode.ai/docs/mcp-servers/

> "Timeouts are positive integer milliseconds. Set defaults under `mcp.timeout`; a server's `timeout` object overrides matching defaults." (`startup` 30 s, `catalog` 30 s, `execution` 12 h)
> — https://opencode.ai/docs/mcp-servers/

V1→V2 shape change (relevant if the V18 block is V1-shaped):
> "V2 groups servers under `mcp.servers`, replaces `enabled` with the inverse `disabled`, and separates timeout purposes … Remote OAuth fields use snake case: `clientId` becomes `client_id` …"
> — https://opencode.ai/docs/migrate-v1/

OAuth pre-registered client fields are `client_id`, `client_secret`, `scope`, `callback_port`, `redirect_uri`, `auth_server_metadata_url` (https://opencode.ai/docs/mcp-servers/).

**Merge-safety:** copying the `mcp` block verbatim preserves registrations, `headers` (with `{env:…}`), and `oauth` settings. It does **not** carry sign-ins (stored outside config, keyed per server name) — so renaming a server in the merge loses its OAuth sign-in and forces re-auth. Verbatim copying of a V1 block still works (deprecated `enabled` is accepted by the schema's legacy branch), but converting `enabled`→`disabled` and scalar `timeout`→`{catalog, execution}` is the documented V2 shape.

### Q6 — model selection

> "Set the default model in `provider/model` format. The root default currently does not retain a `#variant`; agent and command model references can select one."
> — https://opencode.ai/docs/config/

> "A subagent uses its configured model, or inherits the parent session's model when none is configured. A session stores its selected model separately. Selecting a primary agent by ID does not change that model."
> — https://opencode.ai/docs/agents/

> "The composer's model and agent pickers update when another client changes the session's model or agent."
> — https://opencode.ai/changelog (v2.5.1, "Model picker follows other clients")

Client-preference store:
> "When `cli.json` is missing, the CLI creates it from the supported settings in the global `tui.json` next to it and from the saved preferences in `kv.json` in the state directory."
> — https://opencode.ai/docs/cli/config/

**Consequence:** adding/changing `default_agent` is model-neutral. It does not migrate a user off their current model and does not override a session's stored model.

### Q7 — CLI/debug and environment isolation

> "## debug — Provides debugging and troubleshooting tools." followed by `$ opencode debug agents`, then "List configuration sources." then `$ opencode debug config`, then "Write a heap snapshot…" then `$ opencode debug heap-dump` …
> — https://opencode.ai/docs/cli/commands.md (raw markdown; in this doc the description **precedes** its command block, so "List configuration sources" belongs to `debug config`, and `debug agents` carries no description)

`debug paths`:
> "The optional selector accepts `db`, `home`, `data`, `config`, `cache`, `state`, `tmp`, `bin`, `log`, or `repos` and prints only the path and a newline. … This command does not start a server or open the database."
> — https://opencode.ai/docs/cli/

`--standalone`:
> "Use `--standalone` to run with a private server, or `--server` to connect to a specific server URL."
> — https://opencode.ai/docs/cli/

Documented file locations useful for isolation checks:
> "The shared server registers itself at: `~/.local/state/opencode/service.json`. Its private service configuration is stored separately at: `~/.config/opencode/service.json`. The database normally lives at: `~/.local/share/opencode/opencode.db`. `OPENCODE_DB` can override the database location."
> — https://opencode.ai/docs/troubleshooting/

`XDG_CONFIG_HOME` (documented):
> "When `$XDG_CONFIG_HOME` is set, OpenCode uses: `$XDG_CONFIG_HOME/opencode/cli.json`."
> — https://opencode.ai/docs/cli/config/

`OPENCODE_CONFIG_DIR` / `XDG_DATA_HOME` / `XDG_CACHE_HOME` / `XDG_STATE_HOME` / `OPENCODE_TEST_HOME` (source-verified; these are **not** in the current prose docs I fetched):
```rust
/// Empty XDG values are unset. `OPENCODE_CONFIG_DIR` replaces only config; locks and registration stay in state.
let data  = root("XDG_DATA_HOME",  &[".local", "share"]);
let cache = root("XDG_CACHE_HOME", &[".cache"]);
let state = root("XDG_STATE_HOME", &[".local", "state"]);
let config = set("OPENCODE_CONFIG_DIR").unwrap_or_else(|| root("XDG_CONFIG_HOME", &[".config"]));
```
— https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/cli-rs/crates/local/src/paths.rs

Windows home/temp resolution (source): `home_dir(Flavor::Windows, …)` prefers `USERPROFILE` and falls back to `HOME`; temp prefers `TEMP` then `TMP` (`paths.rs` tests). So on Windows, isolating via `HOME` alone is **not** sufficient — `USERPROFILE` wins.

`OPENCODE_CONFIG` ("path to config file; loaded between global and project configs") appears only in older/third-party docs; I could not confirm it on a current official page → **UNVERIFIED**.

### Q8 — `{env:VAR}`

> "Use `{env:VARIABLE_NAME}` to substitute environment variables … If the environment variable is not set, it will be replaced with an empty string."
> — https://opencode.ai/docs/config/

> "Use `{env:NAME}` for environment substitution. Shell expressions such as `$NAME` are not expanded in JSON strings."
> — https://opencode.ai/docs/mcp-servers/

Header example that proves the headers case:
```jsonc
"headers": { "CONTEXT7_API_KEY": "{env:CONTEXT7_API_KEY}" }
```
— https://opencode.ai/docs/mcp-servers/

### Q9 — validation

> "Supported V1 syntax remains quiet by itself; malformed values, unsupported legacy fields, and conflicting V1/V2 values produce warnings while unrelated valid settings continue to load."
> — https://opencode.ai/docs/migrate-v1/

> The schema's root object ends with `"additionalProperties": false`
> — https://opencode.ai/config.json

For terminal client settings only (different file, useful contrast): "Unknown settings are ignored. Keep `$schema` so your editor flags invalid values." — https://opencode.ai/docs/cli/config/

Duplicate keys and the both-`.json`-and-`.jsonc` case: no official statement found. Secondary claims (not citable as authoritative): `https://www.turboai.dev/docs/opencode/config` — "Within one directory `opencode.jsonc` loads after `opencode.json`, so it wins when both exist." Treat as **UNVERIFIED**.

---

## 3. Merge-safety recommendations for V18→V19 (mechanism-level only)

1. **One config file per scope.** Since the both-`.json`-and-`.jsonc` rule is undocumented, land the merged V19 config as exactly one file (`.jsonc` if you keep comments) and delete/rename the other in the same directory. Do not rely on a tie-break.
2. **Never lower a layer accidentally.** Global edits cannot beat a project file, a system file, or Windows `HKLM\SOFTWARE\Policies\opencode`. Verify with `opencode debug config` (lists config sources) after the merge.
3. **`default_agent` goes in the global file**, must name an existing, visible, primary-capable agent, and does not retro-fit existing sessions. Keep a fallback primary (e.g. `engineering-manager`) present so the "otherwise OpenCode uses `build`" fallback is not the only safety net.
4. **Preserve `permission` (singular) verbatim at top level; do not duplicate its intent in `permissions`.** If you add V2 rules, put them in a sibling `permissions` array and remember native V2 wins on the same canonical value.
5. **Keep each agent entry (and each `agents.<id>` object) in a single format.** A Markdown agent containing any of `permissions`, `request`, `system`, `disabled` is parsed as V2 and its V1 fields are dropped with a log warning.
6. **Copy `mcp.servers` verbatim per name, and never re-declare a server name in a project file** unless you repeat every field — the whole object is replaced, which silently drops `headers`/`oauth`.
7. **Deduplicate plugin lists**; arrays append across layers, and disable directives are order-sensitive.
8. **Do not expect OAuth state to travel in the config.** Tokens live outside config, keyed per server name; renaming a server forces `opencode mcp auth <name>` again.
9. **Preserve non-config artifacts in the global config dir.** Documented to live there: `service.json`, `agents/`, `commands/`, `skills/`, `plugins/`, `AGENTS.md`, `cli.json` (https://opencode.ai/docs/config/, /docs/troubleshooting/, /docs/cli/config/). A "replace the config dir" migration that keeps only `opencode.json` would drop these.
10. **Verify with named commands, not assumptions:** `opencode debug config`, `opencode debug agents`, `opencode debug paths`, `opencode mcp list`, `opencode plugin list`, `opencode models`. `opencode reload` reloads config without restarting the server.

---

## 4. UNVERIFIED / open items (explicit)

| Item | Why unresolved | What would settle it |
|---|---|---|
| Output shape of `opencode debug agents` (JSON? fields `mode`/`hidden`/`permissions`?) | CLI reference lists the command with no description and no sample output | Run it in a sandbox (`opencode debug agents`) and record raw stdout — requires shell, out of scope here |
| Runtime behaviour for a genuinely unknown top-level key | Docs only cover "unsupported legacy fields" and "malformed values"; schema is strict | Sandbox run + log line capture |
| Duplicate JSON keys within one file | Not documented | Sandbox run |
| `opencode.json` **and** `opencode.jsonc` in the same dir | Docs write `opencode.json(c)` with no tie-break rule; only third-party claims | Sandbox run of `opencode debug config` with both present |
| Exact storage path of MCP OAuth credentials | Docs say only "outside project configuration" | Inspect data/state dirs in a sandbox after `opencode mcp auth` |
| `OPENCODE_CONFIG` env var semantics | Not on any current official page I fetched; older/third-party docs only | Official docs page or `opencode --help` |
| Where the "most recent model" is persisted | Only `kv.json` in the state dir is documented, and only as a `cli.json` migration source | Sandbox inspection of state dir |
| v2.5.1-tag-specific source behaviour | Source reads are from `dev` @ `f97d5ac`, not the v2.5.1 tag | Re-read the same files at tag `v2.5.1` |
| Windows isolation via `HOME` | Source shows `USERPROFILE` precedence on Windows; not documented in prose | Official docs statement or sandbox `opencode debug paths home` with `HOME` set |

---

## 5. Sources consulted

| # | URL | Used for |
|---|---|---|
| 1 | https://opencode.ai/docs/config/ | precedence, JSONC, system/managed layers, `model`, `default_agent`, `permissions`, `agents`, `mcp`, `plugins`, `{env:}`/`{file:}` |
| 2 | https://opencode.ai/docs/agents/ | discovery dirs, IDs, selection/`default_agent`, modes, merging, `permissions`, `hidden`, built-ins |
| 3 | https://opencode.ai/docs/permissions/ | rule shape, last-match-wins, actions, defaults, agent rule append order |
| 4 | https://opencode.ai/docs/plugins/ | `plugins` key, `plugins/` auto-discovery, array accumulation, disable directives, cli.json plugins |
| 5 | https://opencode.ai/docs/mcp-servers/ | `mcp.servers` schema, local/remote fields, OAuth, timeouts, per-name replacement, `mcp list` |
| 6 | https://opencode.ai/docs/migrate-v1/ | V1→V2 key renames, `permission`→`permissions`, coexistence rule, warnings, agent files, plugins, tui→cli.json |
| 7 | https://opencode.ai/docs/cli/ | `--standalone`, `debug paths` selectors, shared service |
| 8 | https://opencode.ai/docs/cli/commands/ (+ `.md`) | `debug agents`/`debug config`/`debug paths`, `mcp`, `plugin` command surface |
| 9 | https://opencode.ai/docs/cli/config/ | `cli.json`, `XDG_CONFIG_HOME`, legacy `tui.json`/`tui.jsonc`, `kv.json`, unknown settings |
| 10 | https://opencode.ai/docs/troubleshooting/ | `service.json` paths, `opencode.db`, `OPENCODE_DB`, logs |
| 11 | https://opencode.ai/config.json | schema: `default_agent`, `permissions` vs deprecated `permission`, `mcp.servers`, `plugins`, `additionalProperties:false` |
| 12 | https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/core/src/config/plugin/agent.ts | agent source discovery, duplicate-ID merge, `Config.latest("default_agent")` |
| 13 | https://github.com/anomalyco/opencode/blob/f97d5ac93d9557c61bf361801044fbc32d22fd53/packages/cli-rs/crates/local/src/paths.rs | `OPENCODE_CONFIG_DIR`, XDG roots, Windows home/temp resolution |
| 14 | https://opencode.ai/changelog + https://github.com/anomalyco/opencode/blob/dev/CHANGELOG.md | v2.5.1 dated 2026-12-09; model-picker-follows-session note |
| 15 | https://www.turboai.dev/docs/opencode/config | **secondary only** — `.jsonc` wins over `.json` claim (recorded as UNVERIFIED) |

No secrets were read or reproduced. No file outside `research/` was written.
