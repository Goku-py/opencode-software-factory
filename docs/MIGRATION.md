# V18 → V19 Global Migration Guide (merge path)

Status: **prepared, NOT executed on the live target**. Global installation, legacy `engineering-manager` retirement,
and remote publication require separate explicit user authorization. Use `V19_FINAL_ACTIVATION_REPORT.md` for
current readiness; this is a procedure, not authorization. The corrected conservative core harness exists in
the frozen RC2 payload; the later unaccepted runtime prototype is not an installation prerequisite or a test to run.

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
| `model` / `variant` | absent | absent from merged config; this does not determine the effective session selection | config scan and fresh pre/post state hash (not proof of effective model) | A-M7 |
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

Use the pre-retirement runbook in `V19_FINAL_ACTIVATION_REPORT.md` for exact current commands.
Below is historical stage context, not an independent runnable sequence. Before creating any byte copy,
verify resolved paths, private access rules and a non-synced destination outside the repo and profile config.
Never copy live credentials into a rehearsal, print config contents, or run live `opencode debug config`.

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

### Stage 6 — Rollback

For a pre-retirement merge, use the exact rollback commands in `V19_FINAL_ACTIVATION_REPORT.md`.
Use the exact installer stamp, preview every operation, and stop on any refusal, unexpected change or
`KEEP` line. Do not delete a file the rollback tool kept, including an edited snippet. Never overwrite
an independently edited `opencode.json`. Use only the hash-verified private byte copy for config
restoration; the manifest does not contain file contents. `rollback.py` does **not** restore the
manually merged config or reverse manual archive moves.

If a separately authorized retirement was performed, reconcile the archived manager separately:
verify the archive against the original manifest and confirm the original path is vacant before
moving it back. Preserve any baseline archive and any later user edits. Rollback is complete only
when the baseline file inventory and hashes match with no unexpected files outside the installer
audit directory. Reconcile new empty directories separately; do not remove baseline directories.

## Isolated rehearsal (dry-run) rules

- Use a fresh disposable home with all profile and XDG paths redirected. Run path-only `opencode debug paths`
  selectors without `--standalone`, and server-backed probes with `--standalone` from a clean cwd. Check
  all reported paths before probes. Path redirection is not OS-enforced isolation.
- Do **not** copy live credential values into a sandbox (security control C1): use a structure-identical sanitized
  copy (placeholder literals) or a synthetic V18 baseline. Never copy `opencode.db` or `state/model.json`.
- `tests/migration_dryrun_test.py` passed its corrected 15-row core on the frozen candidate; the full
  contract was not met. It does not prove merged-runtime permission enforcement or delegation.
- Delete the sandbox in a `finally` path and assert absence. Record only hashes/counts/booleans in evidence.

## Known limitations

- Post-merge until Stage 5, legacy `engineering-manager` is still discovered (visible/selectable) but not default;
  do not select it. V19 sessions started before the merge keep their session agent; start fresh sessions after.
- Global `default_agent` becomes `factory-director` for every project; `ask` rules (`external_directory`,
  `*deploy*`) are not containment under scripted auto-approve runs — do not run unattended `--auto` sessions against
  untrusted projects.
- Literal MCP header values in the existing global config are preserved as-is (preservation first); migrating them to
  `{env:…}` and rotating them is a separate, user-authorized follow-up (`docs/MCP_AUTH.md`).
- `factory-runtime` auto-loads globally and appends metadata-only events to `<XDG_STATE_HOME or ~/.local/state>\opencode\factory-runtime\<project-hash>\runtime-events.jsonl` (local post-RC2 tree; the frozen rc.2 payload still contains the older project-relative logger). It refuses linked/junction log components and pins one append descriptor, so no project file is written. The base comes from the launch environment: do not treat an untrusted `XDG_STATE_HOME` as isolation.
- Use the recorded installer stamp, not an external directory. Frozen RC2 predates the local rollback
  link and stamp checks; use the reviewed local revision for activation. Stop all writers; do not treat
  path checks as protection against concurrent changes to the target.
- Unix/macOS migration path is NOT_TESTED (CI-defined; not executed locally).
