# Security Assessment — V18→V19 Global-Config Merge Migration + Isolated Dry-Run (Phase 12)

- **Assessor role:** security-officer (subagent, advisory only; risk acceptance, migration authorization, and fix scheduling belong to the Factory Director / user — this artifact approves nothing)
- **Date:** 2026-12-17 (date-only; no clock access under shell-deny)
- **Method:** static inspection only (shell denied; no commands executed). The live global config directory (`<USERPROFILE>\.config\opencode`) and `.env` files were **not read** by this role; live-V18 facts below are taken from the director's redacted audit in the dispatch. No credential values are reproduced anywhere in this report. Runtime/behavioural claims that inspection cannot establish are marked **NOT_TESTED**.
- **Inputs inspected (repo only):** `AGENTS.md`; `.opencode/opencode.jsonc`; `.opencode/agents/factory-director.md`, `security-officer.md`; `.opencode/plugins/factory-runtime/index.js`; `scripts/install.py`, `rollback.py`, `backup-config.py`, `doctor.py`, `validate.py`, `upgrade.py`, `package_release.py`; `docs/RECOVERY.md`, `RELEASE.md`, `ORCHESTRATION.md`, `BASELINE.md`, `MCP_AUTH.md`, `MCP_PLUGIN_MANIFEST.md`, `VERIFICATION_CONTRACT.md`; `PHASE_9_REPORT.md`, `PHASE_10_REPORT.md`, `POST_RELEASE_VALIDATION_REPORT.md`; `evidence/SESSION_LOG.md`, `evidence/clean-discovery.json`; `.gitignore`.
- **Not inspected:** live `<USERPROFILE>\.config\opencode\*` (including `opencode.json`, `service.json`, `opencode.json.bak-*`), user state `%USERPROFILE%\.local\state\opencode\model.json`, `%USERPROFILE%\.local\share\opencode\opencode.db`, any `.env`, and any runtime service/log output. Those are **NOT_TESTED by direct inspection** here.

---

## 1. Assets, trust boundaries, and threat assumptions

### Assets

| Asset | Location (redacted) | Security property that matters |
|---|---|---|
| GitHub + Firecrawl `Authorization` literal header values | live global `opencode.json` `mcp` block (redacted audit; no values read) | Confidentiality; integrity; never copied into repo/logs/report; auth must keep working |
| Context7 / Stitch `{env:...}` references | live global `opencode.json` `mcp` block | Exact reference preservation; env resolution must remain unchanged |
| `service.json` env map (MCP keys) + local service password | live global config dir | Byte-level integrity + confidentiality; service auth depends on it |
| OAuth/session database (~186 MB) | `<USERPROFILE>\.local\share\opencode\opencode.db` | Confidentiality/integrity; must **not** be copied into sandbox or touched by dry-run |
| Selected model/provider | `<USERPROFILE>\.local\state\opencode\model.json` | Integrity; must remain untouched; merged config must not add `model`/`variant` |
| 15 V18 agents, 52 global skills, `AGENTS.md`, `cli.json`, `tui.jsonc`, `supermemory.json`, `opencode.json.bak-*` | live global config dir | Preservation; backups may also be secret-bearing |
| Merged global `opencode.json` semantics: `mcp.servers` (9), `plugins`, `permission`, `permissions`, `default_agent`, absence of `model` | live global `opencode.json` | No unintended auth/permission regression; exact preservation except intended edits |
| Snapshot/private byte-copy + `.factory-backup/<ts>/manifest.json` | operator-chosen locations | Confidentiality + rollback integrity |
| Repo working tree / reports / evidence | this repo | No secrets in source control, logs, or reports (`.gitignore:1-10`; `AGENTS.md:8`) |

### Trust boundaries

1. **Live profile ↔ sandbox/Temp:** copying credential-bearing files across this boundary creates a second copy of live secrets on disk. The sandbox is not a separate security principal by default (same OS user, same Temp volume, possibly scanned/backed up/EDR-indexed).
2. **Config dir ↔ user state dirs:** config discovery is separate from data/state (`opencode.db`, `model.json`, logs/cache). Isolating only the config path does not by itself isolate state.
3. **OpenCode process ↔ host/user profile:** environment overrides are process-level; a shared service, Windows Known Folder resolution, or an inherited shell environment can bypass the intended sandbox. `--standalone` is required to avoid the shared service (see `scripts/validate.py:251-253`, `docs/RELEASE.md:39`, `PHASE_9_REPORT.md:28-29`).
4. **Project cwd ↔ global plugin:** a globally installed local plugin executes in every project and writes relative to `ctx.location.directory` (`.opencode/plugins/factory-runtime/index.js:8-13`).
5. **Report/log output ↔ secrets:** hashes and PASS/FAIL lines are safe; raw config dumps, `debug config` output, verbose runtime logs, shell history, and incomplete redaction are not.
6. **Rollback backup ↔ live target:** restore source must be hash-verified and trusted; a redacted snapshot is **not** a byte-for-byte restore source (`docs/RECOVERY.md:15-17`).

### Threat assumptions

- Accidental exposure (operator error, crash-leftover sandbox, report/log copy, over-broad redaction) is the primary realistic risk; same-user local malware/other local process is secondary.
- The user's configured GitHub PAT/Firecrawl key and service password are live credentials; compromise requires rotation. `docs/MCP_AUTH.md:24` states the same.
- An untrusted project opened with a globally auto-loaded plugin is a lower-probability local-integrity threat (symlink/junction in that project) considered in F7.
- This assessment does **not** assume any runtime permission semantics beyond what repo evidence states; engine precedence and `ask` auto-approval behaviour are **NOT_TESTED** here.

---

## 2. Credential exposure risks of the sandbox dry-run (Q1)

### 2.1 Exposure paths identified

1. **Plaintext copies in Temp.** The planned dry-run copies the live config dir into a Temp sandbox, including:
   - `opencode.json` with literal GitHub/Firecrawl `Authorization` header values;
   - `service.json` with the env map + local service password;
   - `opencode.json.bak-*` (copies of the credential-bearing config; treat as secret-bearing unless individually proven otherwise);
   - possibly other user config files (`cli.json`, `tui.jsonc`, `supermemory.json`) whose contents were not audited for credentials.
   Temp copies are readable by any process running as the user and may be captured by endpoint backup/EDR/antivirus/indexers, may survive a crash or failed cleanup, and may be copied again if the sandbox is placed in a synced folder or repo. The project's own release guidance says: **“never copy tokens from the real global config into a sandbox (Phase 9 lesson)”** (`docs/RELEASE.md:40`). The proposed plan conflicts with that rule; it needs either placeholder credentials or explicit documented deviation + controls.
2. **Second copies from snapshot/backup.** The migration snapshot/private byte-copy is another secret store; inside the sandbox, `install.py` creates `.factory-backup/<ts>/` (backup of overwritten agent files) and a snippet (`scripts/install.py:134-141,148-152,162-166`). Neither is an `opencode.json` copy by design, but any operator copy/backup of the sandbox inherits secrets.
3. **OAuth/session state and model state.** `~/.local/share/opencode/opencode.db` (~186 MB, OAuth/session data) and `~/.local/state/opencode/model.json` must not be copied into the sandbox (`PHASE_9_REPORT.md:28-29` isolates fresh homes; `docs/RELEASE.md:40` warns against copying tokens). If any OpenCode invocation runs without full data/state/cache redirection or against the shared service, these real files may be opened or modified in place (see §5 / F2).
4. **Process output and logs.** Risky channels include:
   - `opencode debug config` (documented as showing merged config — `docs/ORCHESTRATION.md:10`) or verbose/debug logging, which may echo literal header values and service env entries;
   - shell commands that print files (`Get-Content`, `cat`, `jq`, `ConvertTo-Json`, `Format-List`) or environment variables;
   - agent/CLI transcripts, crash dumps, terminal scrollback, and PowerShell/PSReadLine history if secrets appear on a command line;
   - the new `factory-runtime` plugin log, which writes `evidence/runtime-events.jsonl` under the project directory (`index.js:8-16`). By inspection it logs only timestamp/kind/tool/status/sessionID (`index.js:26-31,36-41,53-59`, header comment `:1-4`), so no secret values are expected there — but the file path is cwd-relative and must stay inside the sandbox, not the repo.
5. **Report/evidence leakage.** Reproducing the config or a “redacted” copy in `security/`, `evidence/`, or any report risks exposing values. The built-in snapshot redactor has a concrete gap (F4): `scripts/backup-config.py:14-23` only matches exact quoted key names (`api_key`, `authorization`, `token`, `secret`, `password`, etc.). Env-map keys with prefixes such as `*_TOKEN`/`*_API_KEY` (e.g. a `GITHUB_TOKEN`-style JSON key) are **not** matched by either regex branch, so the “redacted” top-level copy of `service.json` can retain credential values (`backup-config.py:46-48`). The manifest also records the absolute `source` path (`backup-config.py:42`), which may expose a username/path if copied into a report.
6. **Cleanup failures.** “Delete sandbox” is necessary but not sufficient as a control: an open file handle, crash, interrupted script, or user error can leave the sandbox or private snapshot behind; ordinary deletion on SSD/Windows does not guarantee physical erasure; a failed cleanup may go unnoticed if not asserted.

### 2.2 Required controls (C1–C12)

- **C1 — Prefer no real secrets in the sandbox (strongest).** Replace literal header values in the sandbox copy with non-functional sentinel strings of similar shape (or omit credentials), and replace `service.json` secret values with sentinels, unless a test truly requires live auth. File-copy install, merge, `debug agents` discovery, and rollback do not require working MCP credentials. Use an explicit allowlist of files needed for the dry-run; exclude `*.bak-*` and any unneeded secret-bearing files. Document in the report that placeholders were used and that live-value preservation is proven separately by hash/structural comparison on the snapshot (never by printing values). If the director insists on live secrets for a faithful copy, record a deviation and apply C2–C12 without exception.
- **C2 — Dedicated, restrictive sandbox location.** Create a fresh random directory under the user's local Temp (e.g. `<TempBase>\v19-dryrun-<random>`), not under the repo, `backups/`, OneDrive/cloud sync, or a shared machine-wide folder. Verify the resolved path has no symlink/junction components; on Windows tighten with `icacls <sandbox> /inheritance:r /grant:r "%USERNAME%:(OI)(CI)F"` (run only on the sandbox; never change ACLs on the real profile). On Unix use `chmod 700`. Never reuse a pre-existing sandbox path.
- **C3 — Exclude state/OAuth/DB/model.** Do not copy `opencode.db`, `model.json`, OAuth caches, or real data/state directories into the sandbox. Redirect state/data/cache away from the real profile (§5). After the run, compare pre/post size+mtime of the real `model.json` and `opencode.db` (metadata only; do not open/print contents) and assert unchanged.
- **C4 — Output allowlist / no secret printing.** Never run or capture `opencode debug config`, `opencode mcp` verbose debug output, `Get-Content`/`cat`/`jq`/`env`/`set`/`Get-ChildItem Env:` against secret-bearing files or environment. Use a small sanitizer script that reads config, performs comparison, and prints **only** hashes, key names, counts, and boolean matches. `opencode debug agents` (IDs/modes) and `opencode debug paths` (paths, masked) are acceptable after verifying they emit no config values (NOT_TESTED for all fields — inspect before saving).
- **C5 — No repo writes.** Run the sandbox from a temp cwd outside the repo; do not write raw or redacted configs, logs, transcripts, or snapshots into the repo. Set output/telemetry locations inside the sandbox or avoid them. Before committing any security/evidence file, run a secret-pattern review and manual review; do not commit the sandbox path's raw output.
- **C6 — Shell/command hygiene.** Never place secret values on a command line or in script arguments, and never paste them into agent chat. Drive the steps from a script file (which contains no secrets) that reads files programmatically and emits only sanitized output. Avoid interactive shell history capture of value-bearing commands; clear only the sandbox-related history if any risk is suspected (do not delete unrelated user history).
- **C7 — No live MCP/network/auth actions in sandbox.** Do not run MCP discovery/connection calls, browser MCPs, OAuth (`/mcps`), agent smoke sessions, or `opencode service` commands against real credentials/config. If an agent smoke is required, use placeholder/absent credentials and a clean sandbox cwd; expect optional MCPs to fail without blocking core discovery (`docs/MCP_AUTH.md:22`).
- **C8 — Snapshot handling.** Store the private byte-copy and `backup-config.py` output **outside** the repo in an ACL-restricted location; keep only hashes/verdicts in repo evidence. Do not commit `service.json` redacted copies (F4). Treat `manifest.json` paths as private; mask them in reports. Delete/retain the snapshot per the user's explicit decision after acceptance; if a snapshot is no longer needed, dispose of it securely and record that it was removed.
- **C9 — Cleanup in `finally` + verify.** Cleanup must run on success, exception, and interruption; remove the entire sandbox root (including `.factory-backup`, snippet, sandbox home, logs, temp files), then assert the path is absent and no matching `v19-dryrun-*` entries remain. If cleanup fails or real secrets were used, treat it as a potential exposure: report it, do not commit evidence until resolved, and consider rotating the exposed credentials (`docs/MCP_AUTH.md:24`).
- **C10 — Report masking.** Use `<USERPROFILE>`, `<SANDBOX>`, and server/key **names** only; never values, never full config JSON, never raw paths with usernames, and never full hashes of low-entropy secret files in committed reports (use a digest prefix or match boolean in the report; keep full digests in private operator evidence if needed).
- **C11 — Live-target guard.** Before running anything, assert the resolved target equals `<SANDBOX>\.config\opencode` and is strictly under the sandbox root; pass an absolute path, never `~` or `%USERPROFILE%` in sandbox commands. `install.py` only refuses repo-internal/ancestor targets (`scripts/install.py:103-104`), so an env/target mistake could otherwise write the real profile. Print/verify the target path on `--dry-run` first (`install.py:128`).
- **C12 — Evidence redaction check.** Run a pattern scan over any report/evidence text before commit (the repo gate uses `scripts/validate.py:238-245`, but it scans only a suffix allowlist and fixed patterns — absence of a hit is not proof of safety). Manually inspect for config values, env-map values, usernames, and live service identifiers.

---

## 3. Auth-preservation requirements and proof without printing secrets (Q2)

### 3.1 Preservation matrix

| Item | Required property | Preservation requirement / notes |
|---|---|---|
| `service.json` | **Byte-identical (whole file)** — SHA-256 equal to pre-migration | Installer and hand-merge must not touch it. It contains env map + local service password; restore only from private byte-copy, never from `backup-config.py` redacted output (`docs/RECOVERY.md:15-17`). |
| `opencode.json` → `mcp.servers` (9 servers: chrome-devtools, codegraph, context7, firecrawl, github, markitdown, playwright, stitch, supermemory) | **Block-identical** (raw text region if surgical merge; at minimum canonical-JSON hash equal) | Preserve every server, command/URL, arguments, `headers`, env refs, permissions; do not add/remove/rename; count must remain 9. |
| `mcp` auth references | **Literal stays literal; `{env:...}` stays `{env:...}`** | GitHub + Firecrawl header values are literal today; Context7 + Stitch are `{env:...}` references. Do not “normalize” either direction during this migration (`docs/MCP_AUTH.md:10-12,21` describes `{env:}` as preferred **for committed/shared** config, not a migration-time change). |
| `opencode.json` → `plugins` | Identical | Must remain `["opencode-supermemory"]`; installer adds `plugins/factory-runtime/` as a directory, not by rewriting this array (`scripts/install.py:68-71`). |
| `opencode.json` → `permission` (singular) | Identical | Preserve `{supermemory_recall: allow}` exactly; do not merge into `permissions` or drop it. |
| `opencode.json` → existing `permissions` entries (3: `external_directory` ask, read `*.env` ask, read `*.env.*` ask) | Preserved; union with snippet | Expected final set = existing 3 ∪ snippet rules (`shell git push *` deny, `shell *deploy* ask, read `*.env` ask, `*.env.*` ask) with no conflicting effect, no silent drop, and no unintended reordering (`scripts/install.py:116-118` shows snippet source `.opencode/opencode.jsonc:6-11`). Preserve exact effective order; avoid duplicate-effect surprises (dedupe only if verified harmless). |
| `opencode.json` → `$schema`, absence of `model`/`variant` | Identical / absence preserved | No `model` field in global config or added by merge; user model selection is in `model.json` and must not be touched (`AGENTS.md:7`; `docs/BASELINE.md:12`). |
| `opencode.json.bak-*`, `cli.json`, `AGENTS.md`, `tui.jsonc`, `supermemory.json`, 52 skills, 15 V18 agents | Untouched | Installer adds V19 agents/skills/plugin and backs up any overwritten file; it must **not** overwrite `opencode.json` (`scripts/install.py:9-10,162-166`). Verify untouched files hashes match snapshot; treated as potentially secret-bearing if copied. |
| `performance-engineer.md` (overwritten by installer) | Original backed up in `.factory-backup/<ts>/agents/performance-engineer.md` with manifest hash | Keep backup until rollback/acceptance decision; verify hash after rollback (`install.py:148-152`; `rollback.py:45-57`). |
| `engineering-manager.md` | Untouched until separate retirement decision | If retired, **move** out of `agents/` (e.g. retired dir), do not delete without snapshot (`docs/ORCHESTRATION.md:76`); record hash/location for rollback. |

### 3.2 Proof procedure (no secret values printed)

Use an operator-side script (outside the repo or inside the sandbox, never committed with config) that reads files but emits only `{path, key, sha256_prefix, count, match}`. Two complementary proofs:

1. **Whole-file hashes** (for unmodified files): SHA-256 of `service.json`, `opencode.json.bak-*`, untouched config files. Compare pre-snapshot vs post-install vs post-merge vs post-rollback. For `opencode.json`, the whole-file hash will intentionally change on merge, so also record:
2. **Canonical-JSON block hashes** (semantics independent of whitespace/key order): parse JSON/JSONC, serialize canonical JSON with sorted keys and compact separators, hash with SHA-256; compute for:
   - `mcp` (or `mcp.servers`) — must match pre-merge exactly;
   - `plugins`, `permission`, `$schema` — must match;
   - each original `permissions` entry / expected union — verify old entries still present and final set equals expected union;
   - per-header classification: for GitHub/Firecrawl assert value is **not** an `{env:...}` reference and equals pre-merge canonical hash; for Context7/Stitch assert value is the exact pre-merge `{env:...}` string (or hash/equality boolean). Print key names + `literal`/`env-ref` + equality only — never the value.
   - print only paths/counts/digest prefixes; keep full digests in the private operator log if needed. A full hash of a low-entropy password file can enable offline guessing, so use a prefix in committed artifacts.

Illustrative shape (not executed here; operator creates/runs with secret-safe output):

```python
# concept only: prints digests and key paths, never values
import hashlib, json
def canon(v): return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
def h(v): return hashlib.sha256(v).hexdigest()[:16]
# strip line comments only the same careful way as repo tooling, or require pure JSON for the merge;
# compare canon(before["mcp"]) == canon(after["mcp"]); emit {"mcp_equal": True, "sha_prefix": h(canon(after["mcp"]))}
# classify headers without printing: "env-ref" if str(v).startswith("{env:") else "literal"
```

**Expected diff whitelist for `opencode.json`:** only `default_agent` (`engineering-manager` → `factory-director`) and the union of permission rules from the snippet. Anything else — any byte change in `mcp`, `plugins`, `permission`, `$schema`, model-key absence, or original permission entries — is a merge failure to investigate before proceeding.

**Merge mechanics matter:** if the hand-merge rewrites/reformats the whole JSON, “byte-identical mcp region” cannot be claimed even if canonical-JSON is equal. Prefer a surgical edit that preserves original bytes/formatting of untouched blocks, or explicitly accept that only canonical-JSON equivalence of `mcp` is proven (record this honestly). Never run `opencode debug config` to obtain the before/after; use file reads directly.

**`doctor.py` caveats to interpret, not “fix” by removing auth:** `doctor.py` requires sole primary `factory-director` and legacy `engineering-manager` absent (`scripts/doctor.py:42-43`) — both will FAIL until retirement. Its credential-shaped-string check (`doctor.py:74-75`) may also FAIL on the intentionally preserved literal `Authorization` values if they match its regex (e.g. `Bearer …`, `ghp_…`, `sk-…`); a failure there is expected evidence of preservation, **not** authorization to strip credentials. Conversely, a PASS is not proof that auth was preserved. Doctor prints no matched value, only PASS/FAIL.

### 3.3 Rollback restore verification (auth-preservation lens)

- Install never overwrites `opencode.json` (`scripts/install.py:9-10,162-166`), so `rollback.py` alone **does not revert the hand-merge**. Restore `opencode.json` from the private byte-copy/snapshot, then verify whole-file SHA-256 equals the pre-migration hash (and canonical block hashes match baseline).
- Restore/verify `service.json` from the private byte-copy: SHA-256 equal to pre-migration, ACL/permissions preserved (hash does not capture ACLs). Do not restore from `backup-config.py` redacted copies (values replaced with `REDACTED` / incomplete redaction).
- Verify `performance-engineer.md` restored from `.factory-backup/<ts>` with manifest hash (`rollback.py:45-57`), and any retired `engineering-manager.md` is restored into `agents/` from its archived copy/snapshot hash.
- Verify rollback outcome: `rollback.py` exit 0, `opencode.json`/`service.json` hashes match, snippet `factory-opencode.snippet.jsonc` is absent (unless it pre-existed), V19 added files removed only when unmodified, kept-modified files investigated and reported (`rollback.py:58-72`), and fresh-process discovery shows V18 state (no factory-director default; legacy manager present/default as before) — all **NOT_TESTED** until operator executes.

---

## 4. Security regressions in the merged config (Q3)

### 4.1 Two primaries / legacy `engineering-manager` selectable pre-retirement — F5 (Medium)

- Until the separate retirement step, global `agents/engineering-manager.md` remains `mode: primary` alongside installed `factory-director.md` (`mode: primary`). OpenCode discovers both; `engineering-manager` is visible and selectable (`docs/ORCHESTRATION.md:58-68`; `POST_RELEASE_VALIDATION_REPORT.md:77`), and `doctor.py:42-43` will fail the sole-primary/legacy-absent checks pre-retirement.
- After `default_agent: factory-director` is set globally, the default resolves to factory-director, but a user/session can still manually select `engineering-manager`; V18 EM's permissions/prompt do not carry the V19 specialist delegation contract (it may implement substantive work directly; `docs/ORCHESTRATION.md:23` identifies this as the V18 failure mode), so V19's runtime delegation backstop is bypassed for that session. Existing pre-merge sessions are not retroactively migrated; start fresh sessions after the merge.
- **Controls:** verify default in a fresh process (`opencode debug agents` / config parse), explicitly do not invoke `--agent engineering-manager` or select it; retire by **moving** `agents/engineering-manager.md` out of `agents/` after snapshot and verification (`docs/ORCHESTRATION.md:76`), never delete without backup; keep retirement in rollback steps; verify `engineering-manager` absent from fresh discovery and present in archived location. Also note legacy `senior-reviewer` remains visible globally but is not in the V19 director allowlist; V19 uses `principal-reviewer`.

### 4.2 Global `default_agent` change increases blast radius — F6 (Medium)

- The merge sets global `default_agent: factory-director`, so factory-director becomes default in **every** project, not just this repo (previously only project config did). Its permission set allows broad `edit *`, `shell *`, `webfetch/websearch`, and a set of MCP read tools, with denials scoped mostly to fixture trees, `.env`, `git push`, `opencode run` (`factory-director.md:4-28,35-37,83-166`). Global `external_directory` is only `ask`, and `ask` is **not containment** under scripted auto-approve runs (`factory-director.md:234`; project config keeps asks at `.opencode/opencode.jsonc:6-10`). That is a broader default-agent privilege posture outside V19 projects than V18's EM; user acceptance is required.
- **Controls:** explicit user authorization before changing the global default; keep `external_directory` + `*.env*` asks preserved (do not downgrade to allow); do not run `--auto`/unattended sessions against untrusted projects during or after migration unless asks are converted to denies by a separate reviewed change; consider project-scoped default where global change is unnecessary; verify merged permission semantics in a fresh process. Runtime precedence/auto-approve behaviour is **NOT_TESTED**.

### 4.3 Permissions union — F9 (Low/Medium)

- Snippet permissions are `shell git push * → deny`, `shell *deploy* → ask`, `read *.env → ask`, `read *.env.* → ask` (`.opencode/opencode.jsonc:6-11`). Global already has `external_directory → ask`, `read *.env → ask`, `read *.env.* → ask` (dispatch audit). A proper union preserves all and adds only non-duplicate rules; nothing in the planned merge reduces protection.
- Residual limits (not new regressions, but should be understood):
  - `*deploy* → ask` and `external_directory → ask` are not hard blocks; with auto-approve scripted runs, asks may be approved (`factory-director.md:234`).
  - `git push *` deny is pattern-based and does not cover every equivalent invocation (e.g. `git -C <dir> push`, aliases) at global-config level; factory-director has extra `git -C * push *` deny (`factory-director.md:137-139`) but legacy/other agents may not. Pattern matching semantics are **NOT_TESTED**.
  - Append-only union without checking can create duplicate/conflicting rules or reorder deny/ask relative to precedence; merge only with deterministic expected-set verification and no drop of existing 3 entries.
- **Controls:** verify final permissions array equals old 3 ∪ snippet rules with no duplicates/conflicts introduced by accident; preserve original entries/effect; report benign duplicates if normalized; if unattended automation is used later, harden asks to deny in a separate change; do not alter current asks during preservation-first migration.

### 4.4 Plugin addition (`factory-runtime` auto-loads globally) — F7 (Medium)

- `install.py` copies `.opencode/plugins/factory-runtime/` into the global `plugins/` tree (`install.py:68-71`), and Phase 9/10 evidence shows global plugins auto-load outside this repo (`PHASE_9_REPORT.md:39`; `SESSION_LOG.md:104`). The plugin hooks tool/session events and logs to `join(ctx.location.directory, "evidence", "runtime-events.jsonl")` (`index.js:8-16`).
- **Content/privacy:** by inspection it logs only timestamp, event kind, tool name, status, session ID (`index.js:1-4,26-31,36-41,53-59`); no prompts/tool inputs/results/secrets. It still creates `evidence/runtime-events.jsonl` in **every** project directory where a session runs, and writes session IDs/tool names; unexpected repo dirtiness and session metadata are the residual privacy concern (Low).
- **Local file write via cwd:** if a user runs OpenCode in an untrusted repository that contains a symlink/junction for `evidence` or `evidence/runtime-events.jsonl` pointing outside the project, `mkdirSync`/`appendFileSync` follow it (`index.js:10-12`); the plugin could append its fixed JSON lines to an unintended file inside the user's profile (Local/Medium; untrusted-repo + symlink-checkout required). The plugin does not perform containment/symlink checks unlike `install.py:26-52`.
- **Supply-chain/integrity:** global plugin code executes with user privileges in every session; verify installed `plugins/factory-runtime/index.js` hash equals repo copy after install and include it in rollback manifest/hash checks; do not install untrusted extra plugin directories.
- **Controls:** for this migration, accept the plugin only after user authorization; verify plugin hash post-install; document the cwd log path; recommend (owner: platform-ops/plugin owner via director) writing logs under an isolated per-user state/log directory or adding `lstat`/realpath containment before `mkdirSync`/`appendFileSync`; if not changed now, avoid opening untrusted repos with symlinked `evidence` paths. Plugin failure is swallowed by design (`index.js:13-15`), so no tool-execution break from logging failure.

### 4.5 Literal-header keys retained vs future `{env:}` migration — F10 (Low/deferred risk; F1 covers immediate copy risk)

- Retaining literal GitHub/Firecrawl header values in global `opencode.json` is the correct **preservation-first** choice for this migration; changing to `{env:VAR}` during the merge would add auth-breaking risk and is explicitly **not** recommended now. The pre-existing `{env:...}` references for Context7/Stitch must remain exact.
- Residual risk: any copy/backup/log/report/snapshot of `opencode.json` (including `opencode.json.bak-*` and future backups) contains live literals; file access = credential access; rotation requires editing config. `docs/MCP_AUTH.md:21,24` recommends `{env:}` for shareable config and rotation on exposure.
- **Recommended follow-up (separate, user-authorized change after migration is verified):** move GitHub/Firecrawl header values to `{env:GITHUB_TOKEN}` / `{env:FIRECRAWL_API_KEY}` (or provider-appropriate env names) with values supplied through the user's OS environment (outside repo; still plaintext in process environment, not a full secret vault), rotate the old literals, update to remove old literal copies in backups/old `opencode.json.bak-*` per retention decision, and re-verify MCP connectivity. Do not bundle this into the migration; `ask`/permission preservation and rollback must remain intact.

---

## 5. Sandbox isolation adequacy (Q4)

### 5.1 Are `HOME`, `USERPROFILE`, `XDG_CONFIG_HOME` enough?

**No — not by themselves.** They are necessary but insufficient evidence of isolation:

- The user state locations called out in the dispatch are `~/.local/state/opencode/model.json` and `~/.local/share/opencode/opencode.db` (data/state dirs, not config). Setting only `XDG_CONFIG_HOME` plus home vars may cover home-relative resolution if the runtime uses `HOME`/`USERPROFILE` consistently, but standard XDG separation means `XDG_DATA_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME` (and any runtime logs/runtime dir) should be explicitly redirected and then **verified**. On Windows, apps may use `%APPDATA%`/`%LOCALAPPDATA%` or Known Folders instead of XDG; whether this OpenCode build honors each override is **NOT_TESTED** here and must be proven per-run.
- **Shared service hazard:** prior evidence says the shared service is cwd-insensitive and a private server is needed via `--standalone` (`scripts/validate.py:251-253`; `docs/RELEASE.md:39`; `PHASE_9_REPORT.md:28-29`). Without `--standalone`, a CLI invocation may connect to the already-running real service/profile rather than the sandbox, bypassing HOME/XDG isolation for sessions/state/logs (and potentially opening the real DB/OAuth/model state). Use `--standalone` for every sandbox `opencode` invocation (and never run `opencode service` commands against real).
- **Cwd hazard:** running `opencode` from the repo cwd merges repo `.opencode` config/agents into discovery (`PHASE_9_REPORT.md:30-34`; `validate.py:253` uses `cwd=ROOT` deliberately for repo checks) and a globally loaded plugin would write `evidence/runtime-events.jsonl` into the repo. Use a clean sandbox cwd outside the repo.
- **Env-propagated leakage:** inherited environment variables from the user shell may include credentials/proxies/telemetry settings; use a minimal explicit child environment. Do not put secret values in env for sandbox tests (use C1 placeholders).
- **Target path hazard:** `install.py` resolves `--target` and refuses only repo-internal/ancestor paths (`scripts/install.py:103-104`), so a sandbox script must assert the target is under the sandbox; a mistaken env expansion could target the real global config.

### 5.2 Required environment and preflight gate

Set in the child process only (never machine/user-global `setx`/profile edits), all rooted under the sandbox:

- `HOME=<sandbox>\home`
- `USERPROFILE=<sandbox>\home`
- `XDG_CONFIG_HOME=<sandbox>\home\.config` (so config target is `<sandbox>\home\.config\opencode`)
- `XDG_DATA_HOME=<sandbox>\home\.local\share`
- `XDG_STATE_HOME=<sandbox>\home\.local\state`
- `XDG_CACHE_HOME=<sandbox>\home\.cache`
- `XDG_RUNTIME_DIR=<sandbox>\run` (if the runtime honors it; create dir)
- Consider `APPDATA`/`LOCALAPPDATA` override **only if** `opencode debug paths` shows the runtime uses them; if overridden, verify the opencode binary/Node/Python still resolve correctly; do not assume. Any OpenCode-specific path/log/telemetry env vars supported by the installed version require checking documentation; **NOT_TESTED** which exist.
- Set `cwd` to a clean sandbox scratch directory (not repo, not `<sandbox>\.config\opencode` unless deliberately testing config-dir cwd).
- Run the **isolation gate before any state-mutating or install/merge/discovery command**: invoke `opencode debug paths` under this environment and assert every reported config/data/state/cache/log/tmp path is inside `<SANDBOX>` (compare resolved absolute paths with prefix boundary, not string contains). If any path points to the real profile, abort immediately and do not proceed. `opencode --standalone debug agents` should also be run with the sandbox cwd/env; confirm it shows V18 seed state and no real state/session activity (no secrets printed).
- Before/after the whole dry-run, record **metadata only** (size + mtime, not content) for real `<USERPROFILE>\.local\state\opencode\model.json` and `<USERPROFILE>\.local\share\opencode\opencode.db` and real config files; assert unchanged; avoid hashing/copying the 186 MB DB unless the user explicitly accepts that cost/data handling.

### 5.3 Network/MCP isolation

- Sandbox config retains 9 MCP servers; `opencode debug agents`/plugin init may load MCP definitions and spawn local servers (codegraph/uvx/npx Playwright/Chrome) or contact remote servers. For migration mechanics, avoid MCP connection tests and agent smoke runs; use placeholder credentials/no-network where possible, or at minimum understand that remote/local MCP processes may run with sandbox config. Never run live-cost Firecrawl scrapes or OAuth flows in the sandbox. Do not use `opencode mcp list` outputs with raw config; it is not needed for migration verification.

### 5.4 Cleanup verification

- Remove `<SANDBOX>` entirely in a `finally`/trap path, including hidden `.factory-backup`, sandbox home dirs, logs, snapshots placed inside, and temp files; verify `Test-Path`/`os.path.exists` is false and no `v19-dryrun-*` directory remains. Record only that cleanup passed (no user-identifying raw output). If cleanup fails after real secrets were copied, report as incident and rotate affected credentials (`docs/MCP_AUTH.md:24`).

---

## 6. Rollback correctness from a security standpoint (Q5)

### 6.1 What `rollback.py` does correctly (by inspection)

- Verifies each backup file's SHA-256 **before** copying it onto the target; corrupt/missing backup is refused and target untouched (`scripts/rollback.py:45-57`).
- Confines manifest paths to target/backup via resolved `inside()` checks; refuses escaping paths (`rollback.py:22-23,47-48,61-62`).
- Removes install-added files only if current hash matches recorded hash; edited files are kept and reported, never silently deleted (`rollback.py:58-72`).
- Prints relative paths/status only, not file contents or credential values (`rollback.py:53,70`).
- Backups/manifest are created before the first copy and atomically updated (`install.py:134-141,148-159`), so crash-mid-install recovery is possible (`docs/RECOVERY.md:43-55`).

### 6.2 Security gaps / what rollback does not cover — F8 (Medium)

1. **No restore of hand-merged `opencode.json`.** Install never overwrites it (`install.py:9-10,162-166`); rollback only handles its backup manifest (V19 agents/skills/plugin + snippet), so after hand-merge the merged global `opencode.json` (default_agent factory-director + added permissions) remains unless operator restores it from the private snapshot. Must restore and hash-verify against pre-migration hash.
2. **No restore of `service.json`** (not touched by installer; verify unchanged by hash anyway).
3. **No tracking of manual retirement** of `engineering-manager.md`; rollback will not put it back into `agents/`. Restore from archived copy/snapshot hash-verified.
4. **Snippet behavior:** if `factory-opencode.snippet.jsonc` was added by install and unmodified, rollback removes it; if it existed before or was edited, it is backed up/kept/reported (`rollback.py:58-69`). Verify snippet absent after rollback (or restored pre-existing hash equals snapshot).
5. **Backup selection / hardening:**
   - Default latest backup chosen by directory mtime (`rollback.py:38-41`); record the exact install stamp and pass `--backup <stamp>` explicitly to avoid restoring a wrong/later backup.
   - `--backup <path>` accepts a directory path directly without verifying it lives under `<target>/.factory-backup` (`rollback.py:33-36`). Restrict to a recorded stamp (or verify canonical path under `target/.factory-backup`); never point at an untrusted directory.
   - Rollback does not apply the install-time symlink/hardlink/junction component refusal (`install.py:26-52`); `inside()` resolves paths and allows resolved-inside symlink destinations, and `shutil.copy2` follows a symlinked destination. Run on a trusted target and pre-check destination paths; recommend owner hardening rollback with the same containment check (not done here).
6. **Edited added files remain:** if an installed V19 agent/plugin was edited after install, rollback keeps it (by design to avoid data loss); a security review must inspect kept files and remove them manually after backup if reverting. Do not treat `rollback verified` with kept files as fully reverted.
7. **Sandbox copies:** deleting the sandbox after rollback must also remove `.factory-backup` inside it; rollback does not remove backup dirs. Verify deletion (§5.4).

### 6.3 Required rollback sequence (security order)

1. Record install backup stamp; stop OpenCode processes using the target; do not run `opencode` during restore.
2. Run `python scripts/rollback.py --target <sandbox-or-live-config> --backup <stamp>` (dry-run first if available); inspect output for `KEEP (modified…)`/REFUSE lines and resolve before proceeding.
3. Restore `opencode.json` from the private byte-copy; verify SHA-256 equals pre-migration hash (and canonical blocks match baseline). Restore `service.json`/password-bearing service file from private byte-copy if changed; verify SHA-256 + ACL; never use redacted snapshot copy (`docs/RECOVERY.md:15-17`).
4. If retirement occurred, restore `agents/engineering-manager.md` from archived copy; verify hash. Verify `agents/performance-engineer.md` restored hash equals manifest backup (`rollback.py:45-57`).
5. Verify snippet absent (unless pre-existing restored), V19-added files absent, real state `model.json`/`opencode.db` metadata unchanged, and fresh-process discovery returns to V18 default (`engineering-manager`).
6. Confirm rollback exit 0 and hashes; then delete sandbox/private copies per user decision; if any secret was exposed, rotate (`docs/MCP_AUTH.md:24`).

---

## 7. Findings table (severity-ordered)

| ID | Severity | Finding | Evidence (file:line / dispatch) | Exploit / impact path | Required controls (owner) |
|---|---|---|---|---|---|
| F1 | **High** | Planned sandbox copies live literal credentials + `service.json` secrets + potentially secret-bearing `*.bak-*` into Temp | Dispatch plan; `docs/RELEASE.md:40` (“never copy tokens … into a sandbox”); live audit (headers, service.json env+password) | Temp duplicate readable by same-user processes/EDR/backups; crash/failed cleanup leaves plaintext keys; sandbox copied into repo/report leaks credentials | Prefer C1 placeholders + minimal copy excluding `*.bak-*`; C2 ACL'd random Temp dir; C7 no live MCP/auth; C9 cleanup assert + rotate if exposed; C5/C10/C12 (`user/operator`; `security-officer` review) |
| F2 | **High** | Isolation with only `HOME`/`USERPROFILE`/`XDG_CONFIG_HOME` is unproven and can leak/touch real state/DB/logs via shared service or data/state dirs | `PHASE_9_REPORT.md:28-34`; `scripts/validate.py:251-253` (`--standalone`, cwd caveat); `docs/RELEASE.md:39`; dispatch state paths (`opencode.db`, `model.json`) | Sandbox run without `XDG_DATA_HOME`/`XDG_STATE_HOME`/`XDG_CACHE_HOME` or `--standalone` may read/write real DB/OAuth/model/logs or talk to real shared service; repo cwd merges repo config | Full env redirection (§5.2), `--standalone`, clean cwd, preflight `opencode debug paths` assert all paths under sandbox, pre/post metadata check of real state, no state copy (`user/operator`; `platform-ops` for any script support) |
| F3 | **High** | Secret leakage through diagnostic/log/transcript/report/history channels during dry-run | `docs/ORCHESTRATION.md:10` (`debug config` shows merged config); `docs/MCP_AUTH.md:3-4,24`; `AGENTS.md:8`; `scripts/doctor.py`/`validate.py` outputs only PASS/FAIL but raw logs are not controlled | `opencode debug config`, verbose logs, `Get-Content`/`env`, agent transcript, shell history, or pasted report snippet exposes literal headers/service password; if committed/pushed, becomes Critical credential compromise | C4 allowlist + sanitizer-only output; forbid `debug config`; no raw logs/transcripts in repo; C6 no secret args/history; C8 private snapshots outside repo; C10 masking; C12 pre-commit review (`user/operator`; `security-officer` review) |
| F4 | **Medium** | `backup-config.py` redaction misses prefixed env-map keys in `service.json` and writes “redacted” top-level copies | `scripts/backup-config.py:14-23` (exact quoted key regex; `\b` fails after `_`), `:42-48` (redacted copies for top-level `.json/.jsonc/.md`; manifest includes source path) | Operator follows snapshot procedure; `service.json` redacted copy retains env-map secrets (e.g. `*_TOKEN`/`*_API_KEY` keys) and gets committed/shared; manifest exposes username path | Do not place/commit `service.json` (or any) redacted copies in repo; treat backup dir as private; owner `platform-ops` (via director): extend redaction to env-map object values/generic secret keys + add sentinel test; prefer hash-only manifest for service files; review before sharing (`platform-ops` via director) |
| F5 | **Medium** | Two primaries and legacy `engineering-manager` selectable pre-retirement; doctor fails pre-retirement | `docs/ORCHESTRATION.md:58-68`; `POST_RELEASE_VALIDATION_REPORT.md:77`; `scripts/doctor.py:42-43`; `.opencode/agents/factory-director.md:3` | User/session selects legacy EM (V18 orchestration/permissions), bypassing V19 delegation boundary; default unchanged? fresh session may retain old default; doctor failure misread | Verify default=factory-director in fresh process; do not invoke EM; complete separate retirement by moving EM out of `agents/` after snapshot; verify discovery; restore on rollback (`user/operator`; director decision) |
| F6 | **Medium** | Global default switches to `factory-director` with broad edit/shell/MCP permissions; `ask` rules not containment under auto-approve | `factory-director.md:4-28,35-37,83-166,234`; `.opencode/opencode.jsonc:6-11`; dispatch global permission audit | factory-director becomes default in all projects; `edit *`/`shell *` broad; scripted `--auto` may auto-approve `external_directory`/`*deploy*`/`.env` asks; blast radius outside repo | Explicit user authorization; preserve asks (no downgrade); no unattended `--auto` on untrusted projects; later separate deny hardening; verify permission behavior fresh (`user/director`; platform-ops for changes) |
| F7 | **Medium** | Global `factory-runtime` plugin auto-loads in every project and writes `cwd/evidence/runtime-events.jsonl` without containment checks | `index.js:1-16,23-31,53-59`; `PHASE_9_REPORT.md:39`; `SESSION_LOG.md:104`; contrast `install.py:26-52` containment | Untrusted repo with `evidence`/`runtime-events.jsonl` symlink/junction can redirect append outside project; logs session IDs/tool names into every project | Verify plugin hash post-install; prefer dedicated per-user state/log path or lstat/realpath containment; avoid untrusted repos with symlinked `evidence`; document residual metadata logging (`platform-ops`/plugin owner via director; user acceptance) |
| F8 | **Medium** | Rollback incomplete for hand-merged `opencode.json` / service / manual EM retirement; hardening gaps (`--backup` arbitrary path; symlink dest not refused) | `scripts/rollback.py:22-23,33-36,45-57,58-72`; `install.py:9-10,162-166`; `docs/RECOVERY.md:15-17` | Operator relies on `rollback.py` alone → merged default/permissions persist; redacted snapshot restore breaks auth; wrong `--backup` or symlinked target writes wrong location | Manual hash-verified restore of opencode.json/service.json from private byte-copy; restore EM if retired; record/pass exact stamp; verify hashes/snippet/discovery; owner hardening rollback containment + restrict backup root (`user/operator`; `platform-ops` via director) |
| F9 | **Low–Medium** | Permission-union merge hazards and weak `ask`/pattern controls (`*deploy* ask`, `git push *` pattern) | `.opencode/opencode.jsonc:6-11`; `factory-director.md:119-140,234`; dispatch global 3 permission entries | Accidental drop/duplicate/reorder or conflicting rule; `ask` auto-approves under `--auto`; `git -C … push` not covered globally; false assurance | Deterministic union with expected-set verification; preserve original entries/order/effects; no downgrade; no `--auto` untrusted; separate reviewed hardening for unattended runs (`platform-ops`/director) |
| F10 | **Low** | Literal header values retained (deferred); `opencode.json.bak-*` retains old credential copies; doctor secret check may FAIL on preserved literal headers | `docs/MCP_AUTH.md:10-12,21,24`; `docs/BASELINE.md:11-12`; `scripts/doctor.py:74-75`; dispatch `opencode.json.bak-*` | Literal keys remain accessible to any file reader/backups; accidental cleanup of creds to make doctor pass; old `.bak-*` copies outlive rotation | Keep literal values during migration (preservation first); do NOT strip to satisfy doctor; keep backups private; future separate `{env:}` migration + rotation; document expectation (`user/operator`; `platform-ops` for future migration) |
| F11 | **Medium** | `install.py` has no live-global-target guard; sandbox safety relies on env/target correctness | `scripts/install.py:99-104` (only repo-internal/ancestor refused), `:128` prints target; `docs/RECOVERY.md:3-7` rule zero | Mis-set `~`/target variable in sandbox run could install V19 files into real `<USERPROFILE>\.config\opencode` (overwrite only after backup; opencode.json safe but agents/skills/plugin change real config) | Wrapper asserts resolved target under sandbox and not live profile; pass absolute sandbox path; verify dry-run target line; consider owner guard requiring explicit live authorization; no `~` in sandbox scripts (`user/operator`; `platform-ops`/director for script change) |
| F12 | **NOT_TESTED** | Runtime/actual-live assertions not verifiable under shell-deny/read restrictions | Scope limits §1; `scripts/validate.py`/`doctor.py` runtime caveats; `PHASE_9_REPORT.md:28-34,82-88` | Could be wrongly assumed: OpenCode may ignore XDG vars/use APPDATA; debug commands may print config; permission precedence/ask auto-approve; plugin symlink behaviour; actual live hashes vs BASELINE; exact contents of `*.bak-*`/other config files | Operator must execute named checks (debug paths, fresh discovery, hash comparisons, cleanup assertion) and record exact output; mark unexecuted items NOT_TESTED; re-review after execution (`user/operator`; `security-officer` follow-up if requested) |

**Counts:** 3 High (F1, F2, F3), 6 Medium (F4, F5, F6, F7, F8, F11), 2 Low/Low–Medium (F9, F10), 1 NOT_TESTED (F12). **No Critical finding is establishable from the planned design alone**; the exposure paths become Critical if raw secrets are committed to the repo or pushed to a remote (credential compromise), which C4/C5/C12 must prevent.

### Positive controls verified by inspection (do not lose these)

| Control | Evidence | Why it holds |
|---|---|---|
| Installer never overwrites `opencode.json`; snippet has no MCP/auth block | `scripts/install.py:9-10,116-118,162-166`; `.opencode/opencode.jsonc:1-12` | Existing MCP/auth/model settings are not rewritten by install; hand-merge is the only change point |
| Backup-before-overwrite + atomic manifest | `install.py:134-141,148-159` | Crash mid-install leaves usable manifest; overwritten `performance-engineer.md` preserved with SHA-256 |
| Install containment checks | `install.py:26-52,119-127,142-146` | Refuses symlink/junction/hardlink/escaping destinations and repo-internal targets |
| Rollback verify-before-restore + path escape refusal | `rollback.py:45-57,47-48,61-62` | Corrupt/escaping backup cannot overwrite good data |
| Plugin logs no inputs/results/secrets; errors swallowed | `index.js:1-4,8-16,23-33,53-64` | Log content limited to names/status/session IDs; logging failure cannot break tools |
| `backup-config.py` hashes all files and refuses dest inside source | `backup-config.py:39-48` | Snapshot cannot overwrite live source; hashes support integrity checks (redaction gap F4 remains) |
| Repo secret scan / gitignore | `scripts/validate.py:238-245`; `.gitignore:1-10`; `AGENTS.md:8` | Defense-in-depth, not a substitute for C12 and never a reason to copy secrets into repo |
| Clean-env `--standalone` precedent | `validate.py:251-254`; `PHASE_9_REPORT.md:28-34`; `evidence/clean-discovery.json` | Isolation pattern already demonstrated; must be extended with full XDG/data/state/cache + `debug paths` assertion |
| MCP auth guidance | `docs/MCP_AUTH.md:3-4,10-12,21-24`; `MCP_PLUGIN_MANIFEST.md:68-69` | Credentials belong only in user global config; never repo/chat; rotate on exposure; MCP output untrusted |

---

## 8. Residual risks and NOT_TESTED items

1. **NOT_TESTED — live config contents/hashes:** this role did not read `<USERPROFILE>\.config\opencode`; baseline hashes in `docs/BASELINE.md:20-24` must be re-verified by the operator before migration, and the live `service.json`/`opencode.json` pre-migration hashes must be recorded by the operator.
2. **NOT_TESTED — runtime path resolution:** whether OpenCode v2.5.1 honors `HOME`/`USERPROFILE`/`XDG_CONFIG_HOME`/`XDG_DATA_HOME`/`XDG_STATE_HOME`/`XDG_CACHE_HOME` on this Windows host, and whether it reads `%APPDATA%`/`%LOCALAPPDATA%`/Known Folders; must be proven with `opencode debug paths` under the sandbox env before any state-changing run.
3. **NOT_TESTED — command output contents:** exact fields emitted by `opencode debug paths`, `debug agents`, plugin init, logs, or error paths may include paths/config fragments; inspect/sanitize before saving; never run `debug config` with live credentials.
4. **NOT_TESTED — permission engine semantics:** precedence/order of `permission` vs `permissions`, agent-level denies vs global asks, `ask` auto-approval under `--auto`, glob matching for `*.env`/`*.env.*`, `git push *` / `*deploy*` bypass classes, and whether plugin/MCP calls bypass agent permission routing.
5. **NOT_TESTED — rollback execution:** all rollback paths were assessed by inspection only; partial-install/crash behavior from prior phases (`docs/RECOVERY.md:43-55`, `PHASE_10_REPORT.md:62-67`) is producer-recorded evidence, not re-executed here.
6. **NOT_TESTED — plugin containment on untrusted repos:** symlink/junction redirection and git checkout behaviour on this host were not tested.
7. **Residual after controls:** same-user local process can read the original live config anyway; Temp copies cannot be made cryptographically unrecoverable on SSD/Windows by ordinary deletion; therefore the primary control is **not creating the extra copy of live secrets** (C1), with cleanup/rotation as defense-in-depth.

---

## 9. Recommendations / advisory routing (no fixes made by this role)

1. **Adopt C1**: change the dry-run to use **placeholder credentials** for GitHub/Firecrawl/service env values (or omit credentials) unless the user explicitly accepts real-secret duplication; if real secrets remain, apply C2–C12 and record the deviation. This aligns with `docs/RELEASE.md:40`.
2. **Require the sandbox preflight** (`opencode debug paths` all under sandbox; clean cwd; `--standalone`; absolute target assertion; no `debug config`; metadata-only real-state check) before any install/merge/discovery command.
3. **Preserve auth via canonical-JSON + whole-file hashes**, never by printing values; expected diff whitelist only `default_agent` + permission union; keep `mcp`/`plugins`/`permission`/original permissions untouched.
4. **Treat `doctor.py` failures** for legacy manager/sole primary and preserved literal-credential patterns as expected until retirement/separate env migration; do not remove credentials to satisfy a check.
5. **Sequence retirement and rollback explicitly**: snapshot/hash → dry-run → install → merge → discovery → optional EM retirement (move, not delete) → verify → rollback rehearsal with manual `opencode.json`/`service.json` restore + hash check. Never rely on `rollback.py` alone after hand-merge.
6. **Route fixes via director** (no product code edited by security-officer):
   - `platform-ops`/script owner: F4 redaction gap; F7 plugin log path/containment; F8 rollback `--backup`/containment hardening; F11 optional live-target guard; future F10 `{env:}` migration after this migration is accepted.
   - `user/director`: accept residual risk for F1/F2/F6/F7/F9/F10; authorize global install, retirement, and any future credential migration/rotation.
   - `security-officer`: re-review executed sandbox evidence (hash-only) and rollback verification before/after global migration if requested.

**Advisory only:** this report does not authorize the migration, retirement, credential changes, or release. Risk acceptance and any action remain with the Factory Director and user.
