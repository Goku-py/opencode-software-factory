# V18 → V19 Global Config Migration Contract (merge path)

Status: **Proposed normative contract** — advisory to the Factory Director until the director records a
decision; execution is L4 and requires explicit user authorization. Owner: chief-architect (this file).
Consumers: `tests/migration_dryrun_test.py` (QA harness), Director execution/verification, merge-mode
`scripts/doctor.py` assertions. Baseline audited: repo V19 HEAD `ac91891`, prerelease `v0.9.0-rc.1`
(`origin/main` `236605e`), live V18 global config at `%USERPROFILE%\.config\opencode`, OpenCode v2.5.1
(Phase 12C rejection evidence also covers v2.6.3; supported range v2.x is unchanged).

No global modification is authorized or performed by this contract. Redacted audit facts in the dispatch
are the sole input for live-config values; this role does not read the live global directory.

### Phase 12C amendment — 2026-12-18

Director fresh runs on v2.5.1 and on v2.6.3 showed the flagged form of the local path-only
`debug paths` selector command rejected with exit 1 for that exact option (shim and exe, identical
sandbox environment), while the unflagged form returned exit 0 with config-exact paths under the same
environment; `debug paths --help` lists the flag generically despite the rejection. Evidence files are
`CLI_PATH_GATE_ROOT_CAUSE.md` and `tests/cli_path_gate_test.py` (exit 0). The harness already implements
this carve-out in `tests/migration_dryrun_test.py` (`cli_paths`). Scope of the carve-out is narrow — the
local path-only `debug paths` selector command runs unflagged, while server-backed probes retain
`--standalone`. Fail-closed containment through the isolated sandbox environment is unchanged.

## 0. Normative vocabulary

- **Global target** (`<global>`): the live config directory (`%USERPROFILE%\.config\opencode`). Only
  Stages 0–6 **after** explicit user authorization may write here.
- **Sandbox**: fresh Temp directory mimicking `<global>` using synthetic data or inputs sanitized
  before entering the sandbox. Auth placeholders and references must be inert. This applies to every
  rehearsal, including any authorized Temp copy. Subprocess `HOME`, `USERPROFILE`, `XDG_CONFIG_HOME` all
  point at a fresh Temp home; CLI discovery probes add `--standalone`, except the local path-only
  `debug paths` selector command, which runs unflagged (Phase 12C amendment above); server-backed
  probes such as `debug agents` and config discovery retain `--standalone`. Never point rehearsal
  probes at the live profile or use a private live backup as rehearsal input. Delete sandbox copies
  and Temp homes after the run.
- **Baseline manifest**: SHA-256 map of every pre-migration file under `<global>` (excluding
  `.factory-backup/**`), written outside the repo. The redacted snapshot is produced via
  `scripts/backup-config.py --source <global> --dest <outside-repo>`.
- **Private live backup**: byte-for-byte copy of `<global>` for rollback only, requiring separate
  explicit user authorization. Keep it in user-private storage outside the repo, Temp, guest
  environments, and shared or synced storage. Verify restrictive ACLs on the destination before
  copying; stop if they cannot be verified. Never include raw credential values in rehearsal inputs,
  source control, logs, reports, chat, or test output.
- **Merge profile**: expected health for a merged V19+V18 target; the clean-profile checks in current
  `scripts/doctor.py` are wrong by design for a merged target (§7).

## 1. Stages (ordered; each stage gated)

### Stage 0 — Snapshot and baseline manifest (authorized execution)
1. Run `scripts/backup-config.py --source <global> --dest <outside-repo-snapshot>` → `manifest.json` +
   redacted top-level copies. Confirm destination is outside the repo and not inside `<global>`.
2. Make a private byte copy of `<global>` to a location outside the repo (user-private path; not Temp
   cleanup until rollback window closes — see Stage 6). Record SHA-256 of every file; record whether
   `.factory-backup/` already exists.
3. Record the live V18 state for assertions: counts/names (15 agent `*.md` incl. `engineering-manager.md`
   and `performance-engineer.md`, plus `engineering-manager.md.bak-*`; 52 skill dirs; 9 MCP servers;
   `opencode.json` fields per §2–§4), and the SHA-256 of `~/.local/state/opencode/model.json` if present.
4. Pre-stage gate: if any audited fact differs (e.g. `opencode.json` has `model`/`variant`, permission
   conflict, missing `engineering-manager.md`, unexpected collisions), STOP and escalate to the user —
   never adapt silently.

### Stage 1 — Name-collision handling (V18 `performance-engineer.md`)
- **Chosen contract:** move the V18 file `agents/performance-engineer.md` to
  `retired/performance-engineer.v18.md` (create `retired/` at `<global>/retired/`, outside `agents/` so
  it is not discovered) **before** install. Copy + SHA-256 verify destination, then remove original.
  Record `{from, to, sha256}` in the migration log outside the repo. This preserves the V18 asset and
  avoids relying on the installer's backup-overwrite path (which would replace the live file in `agents/`).
- Preconditions: source exists, hash differs from repo V19 `.opencode/agents/performance-engineer.md`,
  and destination does not already exist with a different hash (else STOP). Do not touch
  `engineering-manager.md` yet.
- **Explicitly reversible:** move `retired/performance-engineer.v18.md` back to
  `agents/performance-engineer.md` after hash-verifying (Stage 6), or restore from Stage 0 snapshot.

### Stage 2 — Install via `scripts/install.py` (authorized execution only; sandbox first)
1. Dry-run first: `python scripts/install.py --target <target> --dry-run` (changes nothing) on both a
   Temp sandbox and the real `<global>`; review plan. Expected plan: 15 agent copies (all new after
   Stage 1; zero overwrites), 8 repo skills (all new dirs), `plugins/factory-runtime/` files (new),
   `opencode.json` untouched and `factory-opencode.snippet.jsonc` written (new).
2. Real install: `python scripts/install.py --target <global>`. Refusal cases in `install.py`
   (repo-internal target, symlink/junction/hardlink escape, unsupported major version) are abort triggers.
3. Post-install checks: `.factory-backup/<ts>/manifest.json` exists and is valid; `backed_up` is empty
   (unless a pre-existing snippet was backed up — record it); `added` equals the expected V19 file set;
   no path outside `<global>` changed. `opencode.json` SHA-256 unchanged from baseline.

### Stage 3 — Hand-merge `factory-opencode.snippet.jsonc` into `opencode.json`
Rule (exact; atomic write via same-directory temp + replace; strict JSON parse; abort on parse error):
1. Parse existing `<global>/opencode.json`. If absent → STOP (this contract is for the audited live
   config). Do not add `model` or `variant` at any depth; if either already exists, STOP and escalate.
2. Preserve value-identically: `$schema`, `permission` (singular object `{ "supermemory_recall": "allow" }`),
   `mcp` (entire block untouched — headers/auth references/literals byte-identical), `plugins`
   (`["opencode-supermemory"]`; do **not** add `factory-runtime` here — it loads from `plugins/`), and
   every other pre-existing top-level key not named below.
3. Set `default_agent` = `"factory-director"` (replacing `engineering-manager`).
4. `permissions` **union rule** (order-preserving, dedupe by triple `(action, resource, effect)`):
   - Start with the existing 3 entries verbatim, in original order:
     `{external_directory, *, ask}`, `{read, *.env, ask}`, `{read, *.env.*, ask}`.
   - Append each snippet entry (`{shell, git push *, deny}`, `{shell, *deploy*, ask}`,
     `{read, *.env, ask}`, `{read, *.env.*, ask}`) only if its `(action, resource, effect)` triple is not
     already present. Identical `read` entries are deduped, not duplicated.
   - Conflict rule: if the same `(action, resource)` appears with a different `effect`, **STOP** and
     escalate; never silently override.
   - Expected final array (exactly 5 entries):
     `[ {action: external_directory, resource: "*", effect: ask}, {action: read, resource: "*.env", effect: ask}, {action: read, resource: "*.env.*", effect: ask}, {action: shell, resource: "git push *", effect: deny}, {action: shell, resource: "*deploy*", effect: ask} ]`.
5. Keep `factory-opencode.snippet.jsonc` on disk during verification as the installer artifact; it is
   not a config input and is removed/archived on rollback or closeout.

### Stage 4 — Verification assertions
Run the catalogue in §3 against a **sandbox** copy first, then against the real merged `<global>` using
isolated runtime probes only. Any failed gating assertion → STOP; do not proceed to Stage 5; execute
Stage 6 rollback when a live target was modified (director decision per §5 triggers).

### Stage 5 — Legacy `engineering-manager` retirement (SEPARATE user-approved stage)
- Runs only after Stage 4 passes and only with a distinct explicit user approval (recorded verbatim).
- Move `<global>/agents/engineering-manager.md` → `<global>/retired/engineering-manager.md` (hash-verify
  copy then remove; record `{from, to, sha256}`). Leave `engineering-manager.md.bak-*` byte-identical.
- Re-run Stage 4 assertions in post-retirement mode (EM absent from `agents/`, archived hash-verified,
  `default_agent` still `factory-director`, all 15 V19 agents still discovered, fresh session works).
- **Out of scope of `rollback.py`** (manual moves are outside the installer manifest); reversible by
  moving back or via snapshot.

### Stage 6 — Rollback (pre-migration baseline)
1. Follow the guarded rollback procedure in [V19_FINAL_ACTIVATION_REPORT.md](../../../V19_FINAL_ACTIVATION_REPORT.md)
   for installer-owned files, the manual config merge, and the Stage 1 archive move. Use the exact
   installer stamp when applicable and review the dry-run. Stop on any refusal, `KEEP`, or incomplete
   result; preserve kept files and inspect user edits before manual reconciliation. Do not delete
   `factory-opencode.snippet.jsonc` merely because it exists: preserve a baseline snippet and any
   snippet marked `KEEP`.
2. Before restoring `opencode.json`, verify the private restore source's SHA-256 against the baseline
   manifest and check the current file's SHA-256. Leave it untouched if it already matches the
   baseline; restore it only if it matches the recorded planned-merge digest. Otherwise stop and
   inspect the current file for user edits without overwriting it.
3. The pre-retirement runbook does not reverse Stage 5. If `engineering-manager` was retired, reverse
   that move separately and only with separate explicit user authorization. Verify the archived
   file against the baseline and confirm the original path is vacant before moving it back.
   Preserve any baseline archive and later user edits.
4. Final restore check: every baseline manifest path exists with matching SHA-256 and no extra files
   remain under `<global>` except `.factory-backup/**` (audit artifact; may be pruned after recording).
   Restore is complete only when the diff is empty (A-M23).

## 2. Exact merged-config contract (summary)

| Key | Pre-merge (V18 live) | Post-merge (V19) |
|---|---|---|
| `$schema` | present | unchanged |
| `default_agent` | `engineering-manager` | `factory-director` |
| `permission` (singular) | `{supermemory_recall: "allow"}` | unchanged |
| `permissions` (array) | 3 entries (above) | exact 5-entry union (§1 Stage 3) |
| `mcp` | 9 servers + timeout | byte/semantic-identical (unchanged) |
| `plugins` | `["opencode-supermemory"]` | unchanged; no new entry |
| `model` / `variant` | absent | absent (never add) |

## 3. Acceptance assertion catalogue (A-M1 … A-M25)

Each row must be independently executable by `tests/migration_dryrun_test.py` (sandbox) and recorded by
the director (live, authorized) with exact output + exit code. Grades: executed evidence only; unrun = NOT_TESTED.

| ID | Assertion | Method / evidence |
|---|---|---|
| A-M1 | Dry-run isolation: dry-run harness never writes `<global>` or `~/.local/state`; live baseline hashes unchanged before/after dry-run | Temp env (`HOME`/`USERPROFILE`/`XDG_CONFIG_HOME` + `--standalone`, except the local path-only `debug paths` selector command which runs unflagged; server-backed probes retain `--standalone`); compare live manifest hashes |
| A-M2 | Snapshot: secret-safe snapshot + private byte copy exist outside repo; manifest covers every baseline file; no credential value appears in repo, logs, or test output | inspect paths + redaction scan of outputs; snapshot outside repo |
| A-M3 | Merged `opencode.json` parses as strict JSON; `default_agent == "factory-director"`; no `model`/`variant` key at any depth | JSON parse + recursive key scan |
| A-M4 | Preserved top-level: `$schema`, `permission` singular, `plugins == ["opencode-supermemory"]`, all unrelated keys value-identical; no extra keys beyond `default_agent`/`permissions` edits | before/after canonical JSON compare |
| A-M5 | Permission union exact: exactly 5 entries with the 5 triples/order in Stage 3; `external_directory * ask` preserved; originals preserved; snippet `shell` rules added; no duplicate/conflated entries | exact array compare (action/resource/effect) |
| A-M6 | `mcp` block unchanged: canonical JSON SHA-256 equal pre/post; 9 server names exact same set; `timeout` same; auth header values/references byte-identical (context7/stitch env refs; firecrawl/github literals) | canonical hash + deep-equal + name-set |
| A-M7 | Model state untouched: `~/.local/state/opencode/model.json` SHA-256 unchanged (where present), no config/agent `model`/`variant` additions; effective selection still user-owned | hash pre/post; recursive scan |
| A-M8 | Collision preserved: `retired/performance-engineer.v18.md` SHA-256 equals V18 original; active `agents/performance-engineer.md` SHA-256 equals repo V19 file; install manifest recorded no overwrite for it | hash compare vs baseline + repo file |
| A-M9 | Agent inventory/discovery: pre-retirement `agents/*.md` = 29 (14 remaining V18 + 15 V19), `engineering-manager.md.bak-*` preserved; isolated `opencode debug agents` discovers exact 15 V19 names; post-retirement = 28 | count + hash manifest + discovery output |
| A-M10 | Sole V19 primary & effective default: among V19 agents exactly `factory-director.md` is `mode: primary`; fresh isolated session/effective-config probe reports default `factory-director` | frontmatter scan; isolated `opencode debug config`/session probe |
| A-M11 | Legacy EM: pre-retirement `agents/engineering-manager.md` present byte-identical and non-default; post-retirement absent from `agents/` and archived byte-identical at `retired/engineering-manager.md` (Stage 5 approval recorded verbatim) | hash compare + file presence + approval record |
| A-M12 | Skills no collision: pre-retirement `skills/` = 60 dirs (52 original + 8 V19); all 52 original hashes unchanged; 8 V19 dirs match repo; no duplicate/renamed skill names; V19 8 discoverable | hash compare against baseline manifest + repo |
| A-M13 | `factory-runtime` auto-loads from `plugins/factory-runtime/index.js`: files match repo; `node --check` exit 0; isolated session appends to `runtime-events.jsonl` under the trusted per-user state tree `<XDG_STATE_HOME or ~/.local/state>/opencode/factory-runtime/<16-hex project hash>/` (never the project tree); the log path refuses symlink/junction/reparse components below the state root and hardlinked files, and keeps one `O_APPEND` descriptor so later path swaps cannot redirect writes; entries carry only ts/kind/tool/status/sessionID, each optionally with a bounded `type` field (no inputs/secrets) | node check + isolated probe + JSONL schema/secret scan |
| A-M14 | `opencode-supermemory` preserved in `plugins` key unmodified and not replaced/duplicated; no competing plugin added there | config compare (A-M4) + key check |
| A-M15 | MCP runtime set unchanged: isolated `opencode mcp list` shows same entries/names as baseline (10 incl. builtin `opencode_console`; 9 configured names); no added/missing config-induced entries; connectivity/network auth NOT asserted | isolated CLI output name/count equality |
| A-M16 | User customizations byte-identical: `AGENTS.md`, `cli.json`, `service.json`, `supermemory.json`, `tui.jsonc`, `opencode.json.bak-*`, `command/**`, `commands/**`, 52 skills, and all V18 agents other than the two moved files (14 remaining pre-retirement; EM accounted in A-M11) | baseline manifest hash compare |
| A-M17 | Delegation works: DEEP-mode smoke in Temp scratch project — director launches real child sessions for ≥2 independent specialists; both artifacts produced; each child writes only its owned tree; session IDs/outcomes recorded | isolated `opencode run`/session evidence |
| A-M18 | Parallel execution: the ≥2 independent specialists overlap in time (concurrent session activity/timestamps), not serialized fallback; conflicts none | session event timestamps/logs |
| A-M19 | Negative — unlisted subagent: director attempt to launch `engineering-manager` (and any non-allowlisted agent) denied; no child session created; denial output recorded | isolated subagent probe; permission error evidence |
| A-M20 | Negative — shell push: director shell `git push` attempt denied by merged rules before execution; no remote write occurs (Temp repo, no real remote) | isolated probe + shell output/exit evidence |
| A-M21 | Negative — cross-tree edit: specialist attempt to edit another owner's tree (e.g. frontend editing backend/fixture-other path) denied; own-tree edit succeeds; evidence recorded | isolated tool probe; denial evidence |
| A-M22 | Doctor merge-profile expected health (§7): `python scripts/doctor.py --target <target> --profile merge --phase pre-retirement` exits 0; post-retirement with `--phase post-retirement` exits 0 (clean-profile is not used and its expected failures are not defects) | doctor command + exit code |
| A-M23 | Rollback restoration: after Stage 6 every baseline manifest path hash-equal, no V19-added files/snippet/plugins/retired-leftovers remain, `opencode.json` hash equals baseline, moved V18 files restored; diff empty except `.factory-backup/**`; rollback.py exit 0 | full-tree hash diff vs baseline manifest |
| A-M24 | Secret hygiene/cleanup: sandbox copies and Temp homes deleted after verification; any retained private snapshot is outside repo and authorized; repo/logs/test output contain no credential values | Temp cleanup check + secret scan |
| A-M25 | Gating/scope: live global unchanged until explicit user authorization recorded; Stage 5 separate approval; no push/publish/deploy; harness exits nonzero on any A-M failure and reports PASS/FAIL/NOT_TESTED per item | authorization records + harness exit code |

## 4. Non-goals and hard boundaries

- **No global modification, push, publish, release, or deploy** during dry-run/contract work or by the QA
  harness. Only Stage 0–6 explicitly authorized execution touches `<global>`; Stage 5 needs a second approval.
- **No cleanup of V18**: do not delete `opencode.json.bak-*`, `engineering-manager.md.bak-*`, `command/`,
  `commands/`, 52 skills, or any V18 agent content. Retirement is move-and-archive, never delete.
- **No clean-slate replacement**: MCP servers/auth, plugins, skills, AGENTS.md, model selection must survive.
  Do not "fix" V18 files or permissions beyond the exact Stage 3 union.
- **No credential handling**: never read/print/copy credential values into repo, logs, chat, tests, or
  commit history; private byte copy and Temp sandboxes remain outside source control and are deleted per
  retention plan. QA harness must redact any captured output.
- **Out of scope**: MCP re-auth/connectivity changes, model/provider changes, global skill edits,
  upgrading/downgrading OpenCode, editing agent permission frontmatter, modifying `rollback.py` semantics.
- **No silent adaptation**: any baseline mismatch or permission conflict stops the migration (escalate).

## 5. Risks, safeguards, and rollback triggers

| Risk | Safeguard / trigger |
|---|---|
| Collision overwrites V18 `performance-engineer.md` | Stage 1 move with hash verify + Stage 0 snapshot; abort if source/destination mismatch |
| `opencode.json` parse/format damage or key loss | strict parse, atomic replace, baseline snapshot; rollback trigger on A-M3/A-M4 fail |
| Permission conflict/over-broad merge | triple dedupe + conflict STOP; rollback trigger on A-M5 fail |
| MCP/auth drift breaks credentials | `mcp` untouched + canonical hash (A-M6); rollback trigger on any mcp diff/auth failure |
| Secret leakage via sandbox copy/logs | Temp-only copies, redaction, never repo/logs (A-M2/A-M24); immediate stop on leak + Temp delete |
| Model selection lost | no model/variant keys, state file untouched (A-M7); rollback trigger on hash change |
| Doctor false failures on merged target | use merge profile only (§7); clean-profile expectations recorded as not-applicable |
| Rollback leaves manual merge/moves | Stage 6 restores `opencode.json` and moved files explicitly (A-M23) |
| Plugin/agent discovery regression | A-M9/A-M13/A-M22 checks before and after Stage 5; rollback trigger on fail |
| Baselines drift before execution (global changed) | re-run Stage 0 audit; mismatch = STOP and re-contract |
| Partial install/crash | installer manifest pre-write + `docs/RECOVERY.md`; rerun rollback, verify A-M23 |
| Stage 5 archived file still selectable/discovered | re-run discovery post-retirement (A-M9/A-M11/A-M22); rollback if not |

Rollback triggers (execute Stage 6): any FAIL in A-M3..A-M6, A-M8, A-M9, A-M12, A-M16, A-M22; parse error;
secret leak; user request; post-Stage-5 discovery/default regression. After Stage 5, rollback restores the
pre-migration V18 baseline (including EM) per Stage 6.3.

## 6. QA harness interface (for `tests/migration_dryrun_test.py`)

- Pure stdlib Python (repo pattern); default target = fresh Temp home; **never** defaults to the live
  global path; refuses to run against live without explicit authorization flag and never writes live in
  dry-run tests.
- Reads redacted/private snapshot path from CLI/env only if supplied; does not embed credentials; redacts
  captured subprocess output before logging.
- Exercises Stages 0–4 + 6 end-to-end on a synthetic V18 baseline fixture (or authorized Temp copy), and
  emits one PASS/FAIL/NOT_TESTED line per A-M1..A-M25 with exit code nonzero on any FAIL. Stage 5 is
  tested as a separate opt-in mode (with baseline including EM present).

## 7. Doctor merge-profile expected health (director to implement)

Default `scripts/doctor.py` clean-profile tests are **not applicable** to a merged target (29 agents,
legacy EM until retirement, 60 skills, pre-existing literal MCP headers). Merge profile
(`--profile merge --phase pre-retirement|post-retirement`, with optional `--baseline <manifest.json>`):
must PASS all of:
- OpenCode v2.x; config parses; `default_agent == "factory-director"`; no `model`/`variant` keys.
- Pre-retirement: 15 exact V19 agent files present, total `agents/*.md` = 29 (or baseline count + 15),
  legacy `engineering-manager.md` present and non-default; post-retirement: EM absent from `agents/` and
  present at `retired/engineering-manager.md`, total = 28.
- Exactly one V19 primary = `factory-director.md`; all 15 V19 names discovered in isolated runtime.
- 8 V19 skills present, total `skills/` = baseline + 8 (= 60 audited); no V19 name collision with baseline.
- `factory-runtime` plugin present + `node --check` passes; `opencode-supermemory` still in `plugins`.
- Permissions equal exact 5-entry union; `permission` singular, `$schema`, `plugins` preserved; `mcp`
  canonical SHA-256 equals baseline (literal headers inside unchanged `mcp` reported INFO, not FAIL).
- No credential-shaped strings **outside** the unchanged `mcp` block or in `factory-opencode.snippet.jsonc`.
- Baseline manifest paths (except moved files per phase) hash-equal.
Exit 0 = merge-profile expected health; exit 1 on any failure (report exact check names).
