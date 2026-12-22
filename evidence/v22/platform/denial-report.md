# V22 Phase 0 - Permission Denial Report

Date: 2026-12-22. Author: platform-engineer. Read-only evidence gathering; no source,
config, test or doc file was modified.

## 1. Method and sources

- Permission rules read from `config/opencode.template.json` (5 project-level rules),
  `.opencode/opencode.jsonc` (2 rules) and the per-agent frontmatter in `.opencode/agents/*.md`
  (36 files; frontmatter is the main policy layer, 107,503 chars of YAML rules).
- Denial records mined from `evidence/SESSION_LOG.md` (verbatim `permission.rejected` payloads)
  and `evidence/v20-dashboard/*.md` (write-route matrices with verbatim denials).
- Runtime events mined from `evidence/runtime-events.jsonl` (7,487 lines, 51 sessions,
  3,193 tool events, 2026-12-16T06:12Z to 2026-12-18T08:05Z).
- Rule names use the form `<file>:<action> "<resource>" <effect>`.

### Evidence availability (three cases kept separate)

| Case | Source | What it shows |
|---|---|---|
| **A. Denials observed** | `evidence/SESSION_LOG.md` (32 matches for denial patterns), `evidence/v20-dashboard/write-route-matrix.md`, `follow-up-2-evidence.md` | Verbatim `{"error":{"type":"permission.rejected",...}}` payloads with the acting agent, tool and path/command. These are the only provable denials. |
| **B. Log exists, no denial records** | `evidence/runtime-events.jsonl` | 3,193 tool events: 3,129 `completed`, 64 `error`. **Zero** occurrences of `permission`, `denied` or `rejected`. The factory-runtime plugin records only tool name, status and session ID, so a permission rejection and an execution error are indistinguishable, and a denied call may emit no tool event at all. |
| **C. No log data available** | - | No V21-era session transcripts exist in the repo (all denial evidence is V18-V20, 2026-12-16..20, while V21 was generated 2026-12-21). Live per-path denials are not exercised by CI (`docs/architecture/orchestration.md:66`). OpenCode 2.5.1 has no CLI permission evaluator (`SESSION_LOG.md:343`), and token/cost usage is not metered (`SESSION_LOG.md:119,157`). |

Consequence: **no denial observed in this document is a V21 runtime denial.** They are
historical denials under earlier rule sets; their mapping to current rules is structural
comparison, not a live re-test.

### Tool errors in runtime-events (case B, not denials)

| Tool | `status:error` count |
|---|---|
| shell | 16 |
| edit | 12 |
| read | 10 |
| context7_query-docs | 8 |
| github_get_file_contents | 4 |
| patch | 3 |
| chrome-devtools_navigate_page | 2 |
| github_get_commit | 2 |
| github_search_repositories | 2 |
| chrome-devtools_get_css_styles, grep, playwright_browser_navigate, playwright_browser_type, write | 1 each |
| **Total** | **64** |

The 8 repeated `context7_query-docs` errors in one session are a tool/MCP reliability signal,
not a permission denial. The 16 shell and 12 edit errors cannot be classified from this log.

## 2. Observed denials - classification

Frequency is "documented mentions in the narrative evidence", not an exact call count
(the logs are prose and the original transcripts are not committed).

| # | Agent / tool | Path or command | Frequency | Verdict | Rule that would change | Ownership rule required with any relaxation |
|---|---|---|---|---|---|---|
| D1 | specialist (`frontend`/`backend`) - `edit`/`write` | Cross-tree fixture and project paths (e.g. `fixtures/fullstack-todo/backend/...`) | ~6 (`SESSION_LOG:38,39,277`; `v20-dashboard:13-14`) | **CORRECT - keep denied** | `<owner>.md: edit "<other-tree>/*" allow` after `edit "*" deny` | One owner per writable area; cross-tree needs go through the Director to the owning agent. |
| D2 | `factory-director` - `edit`/`write` | Worker trees, `dist/...` fixtures, `app/`, `components/`, `lib/` | ~9 (`SESSION_LOG:40,89,324,328`; `v20-dashboard:27,69-70`) | **CORRECT - keep denied** | `factory-director.md: edit "*" deny` | The Director never writes; it owns integration and arbitration only. |
| D3 | `factory-director` - `shell` | Tree listing, `opencode run --help`, `python scripts/validate.py` | ~8 (`SESSION_LOG:41,52,90,249,324,328`; `v20-dashboard:16-25`) | **MIXED**: correct for `opencode run` and mutating/transitive writes; **legitimate work blocked** for `python scripts/verify.py`, which `AGENTS.md:13` instructs every agent to run | `factory-director.md: shell "*" deny` (only `git ... push*` is `ask`) | If relaxed, only a reviewed read-only verification entrypoint may be allowed; any mutating command stays denied and all writes stay with owners. |
| D4 | specialist - `shell` | `Set-Content` into other tree; `node server.mjs` | ~4 (`SESSION_LOG:67,79,97`) | **CORRECT at the time; current rule is weaker than the evidence** - specialists now have `shell "*" ask`, so an approved command can cross the edit boundary | `<owner>.md: shell "*" ask` | An approved shell command is a write: it must stay inside the owner's assigned write scope and be reported like an edit. |
| D5 | `factory-director` - `subagent` | `engineering-manager`, built-in `explore` | 2 (`SESSION_LOG:42,98`) | **CORRECT - keep denied** | `factory-director.md: subagent "*" deny` + 35 catalog allows | Only catalog subagents; no manager-to-manager recursion. |
| D6 | `factory-director` - `skill` | `tdd` | 1 (`SESSION_LOG:278`) | **CORRECT** - not in the Director's 7 granted skills | `factory-director.md: skill "*" deny` + per-agent allows | Skill grants mirror the catalog; no skill wildcard. |
| D7 | `security-officer`/Director - `read`, `edit` | `*.env` | 2 (`SESSION_LOG:106,147`) | **CORRECT - keep denied** | agent-level `read "*.env" ask` / `edit "*.env" deny` | Credentials are never read or written by agents; owners omit secrets rather than log them. |
| D8 | `factory-director` - `shell` | `git push` / `git push --dry-run` | ~3 (`SESSION_LOG:106,249`; `v20-dashboard:21`) | **CORRECT** - approval required | `factory-director.md: shell "git push*" ask`; specialists `deny` | Push/merge/deploy only with explicit user approval; never auto-accept as approval. |
| D9 | `factory-director` - `shell`/`read` | `fixtures/phase4` trees | 2 (`SESSION_LOG:276,291`) | **CORRECT ownership, costly** - work continued from a Temp copy | fixture-tree deny rules | Fixture owner runs it; the Director reads but does not execute there. |
| D10 | `factory-director` - `shell` | PowerShell installer stress command | 1 (`SESSION_LOG:207`) | **BLOCKED BY SCANNER, not a permission rule** - `Portable shell scanner cannot analyze command: invalid-structure` | portable shell scanner | Document the accepted command shape, or provide a script file the owner runs. |
| D11 | `factory-director` - `browser` | Browser call | 1 (`docs/architecture/routing.md:43-44`) | **CORRECT** - no browser grant | no browser allow | Browser tools stay with UI/QA owners. |

**Top three recurring denial patterns:** (1) shell denials (D3/D4/D8/D10, ~16 mentions);
(2) edit/write denials at ownership boundaries (D1/D2, ~15 mentions);
(3) subagent/skill allowlist denials (D5/D6, 3 mentions).
Only (1) contains a case that blocks legitimate assigned work; (2) and (3) are working as designed.

## 3. Rule-level findings from the config (structural, not yet observed live)

These come from comparing catalog `write_paths` with the generated frontmatter. Live
evaluation was not possible (case C).

| # | Finding | Evidence | Verdict | Recommendation |
|---|---|---|---|---|
| R1 | `platform-engineer` can edit the directory token `.github` but not files inside it | `config/agent-catalog.json` write_paths `.github`; `.opencode/agents/platform-engineer.md:131-133` has `edit ".github" allow`, while every other owner uses `<path>/*` (e.g. `infra/*`) | **LIKELY BLOCKS ASSIGNED WORK** - `edit "*" deny` is first, and `.github/workflows/ci.yml` does not match the exact `.github` resource | Change to `.github/*` and `*/.github/*`. Ownership: platform-engineer remains sole owner; release-reviewer reviews; the Director never edits. |
| R2 | The Director cannot run any shell command, yet `AGENTS.md:13` tells every agent to run `python scripts/verify.py` and the Director prompt says "run only coordination checks" | `factory-director.md:221-235` (`shell "*" deny`, push `ask`); `AGENTS.md:13`; `factory-director.md:318-322` | **LEGITIMATE WORK BLOCKED (policy conflict)** | Either (a) add a narrow read-only allow for a reviewed verification entrypoint, or (b) change `AGENTS.md`/the Director prompt to say verification is delegated to `qa-verifier`. Do not re-add a broad `python scripts/*` allow: `SESSION_LOG:328` records that a `python scripts/validate.py` allow was used to write `src/pages/TRANSITIVE_PROBE.txt`. Ownership: qa-verifier executes, Director integrates. |
| R3 | Approved specialist shell can write outside the edit scope | `frontend-engineer.md:98-100` `shell "*" ask`; `docs/architecture/overview.md:12` still claims "shell deny-by-default"; `SESSION_LOG:67,79` show shell writes into another tree being denied under an older rule set | **RESIDUAL BYPASS RISK** | Keep `ask` but state in every implementer prompt that an approved shell is a write confined to the assigned scope; do not let the Director approve cross-scope shell. |
| R4 | `.env` read policy is inconsistent between layers | `config/opencode.template.json:6-10` says `ask`; agent frontmatter says `ask` then `edit deny`; `SESSION_LOG:106,147` report live denials | Minor inconsistency, security not weakened | Keep the strictest rule (deny for edits, ask for reads) and document which layer wins. |
| R5 | Push policy differs between Director and specialists | `factory-director.md:224-235` push `ask`; all specialists push `deny` | Intentional but undocumented | Document: the Director may request push approval; specialists never push. |
| R6 | `edit "*..*" deny` is placed after the owner allows | every agent frontmatter (e.g. `frontend-engineer.md` tail) | Over-broad for legitimate names containing `..`; needed for traversal | Keep, but narrow to path segments (`*/../*`, `..\*`) if the glob engine supports it, and record the backslash-normalization gap. |
| R7 | Factory self-modification is `ask`, not `allow` | `factory-maintainer.md:125-130`, `skill-maintainer.md` (`config/*`, `scripts/*`, `.opencode/agents/*`, `.opencode/skills/*` = `ask`) | Correct for safety, but approval-heavy | Keep; batch approval per assigned task rather than per file where the runtime allows. |

## 4. Prioritized recommendations

- **P0 - R1 `.github/*`**: the only finding that demonstrably blocks a role's assigned work in the current rule set. Low risk: platform-engineer is the sole owner and the Director stays edit-denied.
- **P1 - R2 Director verification conflict**: decide policy (allow a reviewed read-only entrypoint vs delegate and fix `AGENTS.md`). Do not silently re-add `python scripts/*`.
- **P1 - R3 shell-as-write**: document the ownership rule; consider denying shell write verbs for agents whose edit scope is narrow.
- **P2 - R4/R5**: make env and push policies single-sourced and documented.
- **P3 - R6**: narrow the traversal deny only with a negative test.

## 5. Assumptions and limitations

- Assumed the OpenCode permission engine evaluates ordered rules with last-match-wins, as the repo documents (`docs/architecture/orchestration.md:65`); R1's conclusion depends on glob matching being full-path (exact `.github` not covering children). This was **not** verified live.
- The historical denial log spans V18-V21 configs; a denial's old rule may no longer exist.
- Runtime-events cannot prove the absence of denials (the plugin does not record them).
- No V21 session has been run, so no V21 denial is claimed or ruled out.
