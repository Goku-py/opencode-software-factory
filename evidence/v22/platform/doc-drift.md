# V22 Phase 0 - Documentation Drift Inventory

Date: 2026-12-22. Author: platform-engineer. Read-only scan; no doc was edited.

## 1. Method and current-state authority

Searched `docs/`, `README.md` and the repository text files for V19/V20/V21 labels,
"supersession" notes, "Phase 2/3" language and roster/count claims, then compared each hit
with the current configuration:

| Fact | Current value | Source |
|---|---|---|
| Agent roster | **36 agents = 1 primary (`factory-director`) + 35 subagents** | `config/agent-catalog.json` |
| Skill ownership | **80 entries = 10 repo-owned CORE (8 CORE_V19 + 2 CORE_V21) + 17 pinned motion + 53 user-inherited** | `config/skills.inventory.json` |
| MCP servers | **7** (Context7, GitHub, Supermemory, MarkItDown, Playwright, Firecrawl, CodeGraph) | `config/opencode.template.json` |
| Configuration version | **V21** | `config/versions.json:2` |
| Installer version | **1.0.0** | `config/versions.json:3`, `VERSION` |
| Director permissions | `edit "*" deny`, `shell "*" deny` (push `ask`), `execute "*" deny` | `.opencode/agents/factory-director.md:218-238` |
| Specialist shell | `shell "*" ask`, push `deny` (no `node --check` rule exists in any agent file) | e.g. `.opencode/agents/frontend-engineer.md:98-112` |

## 2. Required drift findings

| # | File:line | Claim as written | Current config value | Class |
|---|---|---|---|---|
| 1 | `docs/architecture/orchestration.md:66` | "director edit/shell denies are scoped to worker-owned trees ... Outside those trees the director is broadly trusted" | The Director is denied **everywhere**: `edit "*" deny`, `shell "*" deny`, `execute "*" deny` (`factory-director.md:218-238`) | **STALE FACT - high** (describes V20 behavior; contradicts V21 rules) |
| 2 | `docs/architecture/orchestration.md:72-74` | "`opencode debug agents` ... lists 36 agents in total: the 15 V19 repo agents, the global V18 agent set ... and built-ins" | The repo alone defines **36** agents (1 + 35). A debug listing would be 36 repo + global + builtins, not 36 total | **STALE FACT - high** (number reused for a different set) |
| 3 | `docs/architecture/overview.md:12` | Specialists: "**shell deny-by-default** (only `node --check *` ...)" | Specialists have `shell "*" ask`; no `node --check` rule exists in any of the 36 agent files | **STALE FACT - high** (understates shell capability) |
| 4 | `docs/architecture/agent-capabilities.md:19` | "**All 15 agents** have definitions in `.opencode/agents/` and are ACTIVE" | 36 agents (1 primary + 35 subagents) | **STALE FACT - high** (historical doc, but the line reads as current status) |
| 5 | `docs/architecture/agent-capabilities.md:39` | "`senior-reviewer` (global V18) -> **`principal-reviewer`** (V19-owned, in-repo) Superseded inside V19" | `principal-reviewer` is **not** in the V21 catalog; the independent-review role is now `code-reviewer` | **STALE FACT - high** (names a retired agent as the current owner) |
| 6 | `docs/architecture/decisions.md:8` | engineering-manager: "Keep as legacy primary outside V19 scope ... **PENDING USER STAGE**" | `docs/architecture/v20.md:67` says it was "already retired on this host"; it is not in the V21 roster | **CONTRADICTION between docs** (one says pending, another says done) |
| 7 | `docs/reference/component-dependencies.md:9-10` | "factory-director \| **14 V19 specialists**" and "**14 V19 specialists** \| own skills..." | 35 subagents allowed by the Director | **STALE FACT - medium** (whole doc is V19-era with no banner) |
| 8 | `docs/reference/component-sources.md:33` | "**8 V19-owned** (database-engineering, ... system-design)" | **10** repo-owned CORE skills: those 8 + `product-specification` + `project-verification` | **STALE FACT - medium** (missing the two CORE_V21 skills) |

## 3. Additional hits (lower priority, same class)

| File:line | Claim | Current value |
|---|---|---|
| `docs/architecture/routing.md:42-45` | Browser granted "only to frontend-specialist, qa-lead, creative-director and performance-engineer"; "33 installed skills granted to no V19 agent" | None of those four agent IDs exists in V21; the table below the V21 banner is V19 history |
| `docs/integrations/mcp-auth.md:6-7` | "V19 configures exactly seven approved MCP servers ... not part of the V19 configuration" | Count **7 is correct**; the version label is stale (V21) |
| `docs/getting-started/troubleshooting.md:1,26,28` | "V19 Installation Troubleshooting"; "V19 agent files installed" | Active install docs still labeled V19 |
| `docs/architecture/decisions.md:11` | "V19 desired set is seven" | Count correct; label stale |
| `docs/getting-started/recovery.md:6-7,46` | "Phase 2 ... installing into the real global config is a Phase 3 decision" | The installer now supports `-Live`; the wording still presents install as a pending decision |
| `docs/architecture/overview.md:22` | Project config "deny git push" | No such rule in `.opencode/opencode.jsonc`; the Director's push rule is `ask` |
| `docs/architecture/overview.md:5` | "Every critical behavior in Phase 2 ..." | Phase language in an active architecture doc |

## 4. Supersession-banner inventory

Banners exist in `docs/README.md:4`, `docs/reference/skill-catalog.md:1`,
`docs/architecture/routing.md:3`, `docs/architecture/agent-capabilities.md:3`,
`docs/architecture/orchestration.md:3` and `docs/integrations/mcp-plugin-manifest.md:3`.
Verdict: banners are good practice but they do not expire - the content below them is still
being read as current (see rows 1-5). Recommendation: move history to `docs/history/`
(or regenerate the tables) instead of relying on an inline banner.

## 5. Version-literal inventory

Scan scope: all text files (`.md .py .json .jsonc .js .yml .yaml .ps1 .cmd .txt .sh`) outside
`.git/`, `backups/`, `dist/` and `node_modules/`. Counts are a snapshot taken during this run.

| Category | V21 files | V21 occurrences |
|---|---|---|
| docs | 12 | 32 |
| scripts | 7 | 21 |
| tests | 6 | 15 |
| config | 4 | 14 |
| evidence | 2 | 11 |
| root (`README.md`, etc.) | 2 | 9 |
| `.opencode` (plugin, project config) | 2 | 3 |
| archive | 2 | 2 |
| benchmarks | 1 | 1 |
| **Total** | **38** | **108** |

Cross-version scale (same scope): **V19 = 172 occurrences in 40 files**, **V20 = 126 in 39 files**,
**V21 = 108 in 38 files**.

Implication for the single-source-of-truth refactor: only `config/versions.json` (and the
mirrored `VERSION` for the installer) is authoritative today; 108 literals duplicate it.
But V19/V20 literals are mostly **history that must be preserved** - a blind search-and-replace
would destroy the decision records and the archive. The refactor needs an explicit
current-vs-historical distinction (e.g. a `CONFIG_VERSION` constant read from `versions.json`
for current claims, while historical documents keep their literal labels).
