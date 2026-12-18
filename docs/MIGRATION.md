# V18 → V19 Global Migration Guide (merge path)

Status: **prepared, NOT executed on the live target**. Global installation, legacy `engineering-manager` retirement,
and any remote publication require explicit user authorization (L4). The director ran a manual rehearsal against a
sanitized realistic V18 Temp copy in Phase 12. A QA-authored A-M1..A-M25 harness now exists in the working tree,
but its Phase 12B runs exit 1 at the sandbox CLI path gate, before install/merge/rollback; actual merged-runtime
acceptance remains **BLOCKED**. It is not in the unchanged rc.2 payload. See `PHASE_12_REPORT.md`.

Normative contract: `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` (stages 0–6, assertions A-M1..A-M25).
OpenCode mechanisms evidence: `research/OPENCODE_MIGRATION_MECHANISMS.md`. Security controls:
`security/MIGRATION_SECURITY_ASSESSMENT.md`. Baseline facts: `docs/BASELINE.md`.

## Compatibility matrix (audited live V18 → merged V19)

Audited baseline: OpenCode **v2.5.1**; global config `%USERPROFILE%\.config\opencode`; `opencode.json` SHA-256
`8012B040…DF46A` (matches `docs/BASELINE.md`).

| Surface | V18 global state | Merged V19 state | Mechanism | Proof |
|---|---|---|---|---|
| `opencode.json` `default_agent` | `engineering-manager` | `factory-director` | `scripts/merge-config.py --apply` (Stage 3) | A-M3, A-M10 |
| `opencode.json` `permissions` | 3 entries (`external_directory * ask`, `read *.env ask`, `read *.env.* ask`) | exact 5-entry **union** (originals preserved in order; `shell git push * deny`, `shell *deploy* ask` appended) | `merge-config.py` union + conflict STOP | A-M5, A-M22 |
| `opencode.json` `permission` (singular) | `{supermemory_recall: "allow"}` | same value; file formatting may change | canonical hash asserted | A-M4 |
| `opencode.json` `mcp` | 9 servers + timeout (context7/stitch `{env:…}` refs; firecrawl/github literal `Authorization`) | canonical-JSON identical, 9 names unchanged; raw block bytes may be reformatted | canonical hash asserted | A-M6, A-M15 |
| `opencode.json` `plugins` | `["opencode-supermemory"]` | same value (no `factory-runtime` entry added — it auto-loads from `plugins/factory-runtime/`) | canonical hash asserted | A-M14 |
| `opencode.json` `$schema` | present | same value; file formatting may change | canonical hash asserted | A-M4 |
| `model` / `variant` | absent | absent from merged config (selection lives in `~/.local/state/opencode/model.json`) | config scan; live state hash equality requires an authorized pre/post baseline (**NOT_TESTED in Phase 12**) | A-M7 |
| Agents | 15 V18 `.md` (incl. `engineering-manager.md` primary, `performance-engineer.md`, `.bak-*`) | +15 V19 files; V18 `performance-engineer.md` archived to `retired/performance-engineer.v18.md` (collision); `engineering-manager.md` present non-default until separate Stage 5 | `install.py` + Stage 1 move | A-M8, A-M9, A-M11 |
| Skills | 52 global dirs | 60 (52 untouched + 8 V19 repo skills; no name collision) | `install.py` | A-M12 |
| Plugin | `opencode-supermemory` (npm, via `plugins` key) | + `plugins/factory-runtime/index.js` (local, auto-loaded) | `install.py` copy | A-M13 |
| `AGENTS.md`, `cli.json`, `service.json`, `supermemory.json`, `tui.jsonc`, `opencode.json.bak-*`, `command/`, `commands/` | present | byte-identical | untouched | A-M16 |
| Model/state/data dirs | `model.json`, `opencode.db` (~186 MB), logs | must not be copied into sandboxes or altered by migration | env isolation + compare pre/post hashes; Phase 12 observed a model.json mtime change of **unknown cause**, so unchanged bytes NOT_TESTED | A-M7, A-M24 |
| Doctor expectation | n/a | clean profile is not applicable to a merged target; use `--profile merge --phase pre-retirement\|post-retirement --baseline <manifest.json>` | `scripts/doctor.py` | A-M22 |
| Rollback | — | `rollback.py` (installer files) + restore `opencode.json` from private byte copy + restore moved V18 files | Stage 6 | A-M23 |

## Preconditions (Stage 0 gate)

Stop and escalate if any differ from the audited baseline: `opencode.json` missing/unparseable or containing
`model`/`variant`; `default_agent != "engineering-manager"`; `permissions` not the exact 3 entries; `agents/
engineering-manager.md` or `agents/performance-engineer.md` missing; `retired/performance-engineer.v18.md` already
exists with a different hash. Never adapt silently.

## Exact Windows (PowerShell) procedure — AUTHORIZED EXECUTION ONLY

Run from the repo root in a fresh shell. `<STAMP>` is a timestamp you choose (e.g. `Get-Date -Format yyyyMMdd-HHmmss`).
The snapshot and private byte copy MUST be outside the repo and outside the config dir; treat them as secret-bearing.
Never print config contents; never run `opencode debug config` (it prints merged config incl. credential values).

```powershell
$repo     = "D:\College\Me\Projects\test\opencode-software-factory"
$global   = Join-Path $env:USERPROFILE ".config\opencode"
$stamp    = Get-Date -Format "yyyyMMdd-HHmmss"
$snapshot = Join-Path $env:USERPROFILE "v19-migration-snapshot-$stamp"   # private, outside repo
New-Item -ItemType Directory -Path $snapshot -Force | Out-Null
Set-Location $repo
```

### Stage 0 — Snapshot + baseline manifest (secret-safe)

```powershell
# 0a. Private hash-only manifest (no source-file contents copied; NOT a restore source)
python scripts/backup-config.py --source $global --dest (Join-Path $snapshot "hashes")
# 0b. Private byte-for-byte copy (ONLY credential-bearing copy; never enters source control or logs)
Copy-Item -Recurse -Force $global (Join-Path $snapshot "config-bytecopy")
# 0c. Record metadata-only hashes of user state (do not copy opencode.db/model.json into any sandbox)
if (Test-Path (Join-Path $env:USERPROFILE ".local\state\opencode\model.json")) {
  Get-FileHash (Join-Path $env:USERPROFILE ".local\state\opencode\model.json") -Algorithm SHA256 | Select-Object Hash
}
# 0d. Gate: confirm audited opencode.json hash (must match docs/BASELINE.md)
(Get-FileHash (Join-Path $global "opencode.json") -Algorithm SHA256).Hash
# Expected prefix: 8012B04051AC5978...  -> STOP if it differs.
```

### Stage 1 — Name-collision handling (`performance-engineer.md`)

```powershell
$src = Join-Path $global "agents\performance-engineer.md"
$ret = Join-Path $global "retired"
$dst = Join-Path $ret "performance-engineer.v18.md"
$archiveExisted = Test-Path $dst   # also recorded by the Stage 0 private byte copy
if ((Test-Path $dst) -and ((Get-FileHash $dst).Hash -ne (Get-FileHash $src).Hash)) { throw "destination exists with different hash - STOP" }
New-Item -ItemType Directory -Path $ret -Force | Out-Null
if (-not $archiveExisted) { Copy-Item $src $dst }
if ((Get-FileHash $src).Hash -ne (Get-FileHash $dst).Hash) { throw "hash verify failed - STOP" }
Remove-Item $src
```

### Stage 2 — Install (dry-run first)

```powershell
python scripts/install.py --target $global --dry-run     # review plan: 15 agents new, 8 skills new, plugin new, opencode.json untouched
python scripts/install.py --target $global               # note the printed .factory-backup\<ts>\ manifest path -> $backupStamp
```

### Stage 3 — Merge `factory-opencode.snippet.jsonc` into `opencode.json`

```powershell
python scripts/merge-config.py --target $global --dry-run   # must show changed keys: default_agent, permissions only; mcp unchanged
python scripts/merge-config.py --target $global --apply     # atomic write; refuses baseline/conflict mismatch
```

The merge preserves `$schema`, `permission`, `mcp`, `plugins`, and every other key **value-identically** (JSON
formatting/byte regions may change); updates
`default_agent` and produces the exact 5-entry `permissions` union. It refuses to run if the baseline differs or if a
same-`(action, resource)` permission would change effect.

### Stage 4 — Verification (isolated probes only)

```powershell
# 4a. Merge-profile expected health, pre-retirement (uses the Stage 0 manifest.json)
python scripts/doctor.py --target $global --profile merge --phase pre-retirement --baseline (Join-Path $snapshot "hashes\manifest.json")
# 4b. Live discovery runs in a fresh normal-profile shell with no sandbox environment overrides.
#     Do not set HOME/USERPROFILE/XDG_* to a sandbox in this shell.
opencode --version
opencode debug agents | ConvertFrom-Json | Where-Object { $_.id -in @('factory-director','engineering-manager') } | Select-Object id, mode
python scripts/validate.py --agents-live
# 4c. MCP registrations unchanged (names only, no secrets)
opencode mcp list
```

Do not print `opencode debug config`. Do not reuse sandbox environment overrides for live verification.

### Stage 5 — Legacy `engineering-manager` retirement (SEPARATE explicit user approval)

```powershell
# Only after Stage 4 passes AND a distinct user approval is recorded.
Move-Item (Join-Path $global "agents\engineering-manager.md") (Join-Path $global "retired\engineering-manager.md")
python scripts/doctor.py --target $global --profile merge --phase post-retirement --baseline (Join-Path $snapshot "hashes\manifest.json")
```

### Stage 6 — Rollback (restores the pre-migration V18 baseline)

```powershell
# 6a. Installer-created files (pass the exact recorded stamp; review KEEP lines)
python scripts/rollback.py --target $global --backup <backupStamp>
# 6b. Restore opencode.json from the private byte copy; verify SHA-256 equals baseline
Copy-Item (Join-Path $snapshot "config-bytecopy\opencode.json") (Join-Path $global "opencode.json") -Force
(Get-FileHash (Join-Path $global "opencode.json") -Algorithm SHA256).Hash   # must equal 8012B04051AC5978...
# 6c. Restore moved V18 files (hash-verify each)
if (Test-Path (Join-Path $global "retired\performance-engineer.v18.md")) {
  $archived = Join-Path $global "retired\performance-engineer.v18.md"
  $originalArchive = Join-Path $snapshot "config-bytecopy\retired\performance-engineer.v18.md"
  if (Test-Path $originalArchive) {
    Copy-Item $archived (Join-Path $global "agents\performance-engineer.md") # preserve baseline archive
  } else {
    Move-Item $archived (Join-Path $global "agents\performance-engineer.md")
  }
}
if (Test-Path (Join-Path $global "retired\engineering-manager.md")) {
  Move-Item (Join-Path $global "retired\engineering-manager.md") (Join-Path $global "agents\engineering-manager.md")
}
# 6d. Remove retired/ only if it did not exist at baseline and is now empty
if ((Test-Path (Join-Path $global "retired")) -and -not (Get-ChildItem (Join-Path $global "retired") -Force)) {
  Remove-Item (Join-Path $global "retired")
}
# 6e. Keep a pre-existing user snippet restored by rollback.py; remove only an install-added snippet.
$baselineFiles = (Get-Content (Join-Path $snapshot "hashes\manifest.json") -Raw | ConvertFrom-Json).files
$snippet = Join-Path $global "factory-opencode.snippet.jsonc"
if ($baselineFiles.PSObject.Properties.Name -contains 'factory-opencode.snippet.jsonc') {
  if (-not (Test-Path $snippet)) { throw "Baseline snippet missing after rollback — STOP" }
} elseif (Test-Path $snippet) {
  Remove-Item $snippet
}
# Verify all baseline paths/hash values match manifest.json, and no V19-added files remain.
# 6f. rollback.py removes added files but can leave now-empty V19-created directories; prune them if empty
foreach ($d in 'database-engineering','database-migration-safety','factory-delegation','feature-map-statechart','git-worktree-isolation','recall','reliability-engineering','system-design') {
  $p = Join-Path $global "skills\$d"
  if ((Test-Path $p) -and -not (Get-ChildItem $p -Force)) { Remove-Item $p }
}
foreach ($p in @((Join-Path $global "plugins\factory-runtime"), (Join-Path $global "plugins"))) {
  if ((Test-Path $p) -and -not (Get-ChildItem $p -Force)) { Remove-Item $p }
}
```

Rollback is complete only when every path in the Stage 0 manifest matches its SHA-256 and no V19-added files remain
except `.factory-backup/**` (audit artifact). `rollback.py` does **not** revert the hand-merged `opencode.json` or
manual retirement moves — steps 6b/6c are required.

## Isolated rehearsal (dry-run) rules

- Use a fresh Temp home with `HOME`, `USERPROFILE`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`,
  `XDG_CACHE_HOME` all under the sandbox; run every `opencode` probe with `--standalone` and a clean cwd; assert
  `opencode debug paths` redirects every path into the sandbox before anything else.
- Do **not** copy live credential values into a sandbox (security control C1): use a structure-identical sanitized
  copy (placeholder literals) or a synthetic V18 baseline. Never copy `opencode.db` or `state/model.json`.
- The A-M1..A-M25 harness now exists (`tests/migration_dryrun_test.py`), but its executed Phase 12B runs
  **BLOCK at the CLI path-isolation gate** (exit 1; A-M17..A-M21 NOT_TESTED). Do not treat the earlier
  zero-exit/no-output partial script or the new blocked harness as a passing check. The separate manual
  sandbox rehearsal covers named file/config restoration only; it does not prove delegation, permission
  negatives, or all 25 assertions.
- Delete the sandbox in a `finally` path and assert absence. Record only hashes/counts/booleans in evidence.

## Known limitations

- Post-merge until Stage 5, legacy `engineering-manager` is still discovered (visible/selectable) but not default;
  do not select it. V19 sessions started before the merge keep their session agent; start fresh sessions after.
- Global `default_agent` becomes `factory-director` for every project; `ask` rules (`external_directory`,
  `*deploy*`) are not containment under scripted auto-approve runs — do not run unattended `--auto` sessions against
  untrusted projects.
- Literal MCP header values in the existing global config are preserved as-is (preservation first); migrating them to
  `{env:…}` and rotating them is a separate, user-authorized follow-up (`docs/MCP_AUTH.md`).
- `factory-runtime` auto-loads globally and writes `<cwd>\evidence\runtime-events.jsonl` (metadata only); avoid
  repositories with symlinked `evidence` paths until the plugin adds containment.
- Rollback hardening gaps (arbitrary `--backup` path accepted; symlinked destinations not refused) are documented in
  the security assessment; pass the recorded stamp and run on a trusted target.
- Unix/macOS migration path is NOT_TESTED (CI-defined; not executed locally).
