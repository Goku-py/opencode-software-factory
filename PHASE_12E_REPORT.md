# Phase 12E — Model-state and isolation investigation

**Gate 1 BLOCKED.** The live model-state bytes changed between recorded baselines. The effective model selection, the writer, and historical filesystem write isolation are unverified. No later gate was started.

## Decision and scope

The ready work was read-only model-state forensics and source-only isolation review, in parallel. Runtime permission probes, delegation, harness repair, Stage 5 and full migration acceptance depend on Gate 1. Neither the full suite nor the Phase 12D prototype was launched. No runtime test was started. The isolation assessment does not treat model text, agent instructions, a path probe, or the absence of logged failures as enforcement.

## 1.1 Model-state timeline and evidence

Exact resolved file: `C:\Users\Pratik\.local\state\opencode\model.json` (the observed V18 state file, not global `opencode.json`).

| Evidence | Modified (UTC) | Bytes | SHA-256 |
|---|---|---:|---|
| Phase 12 first observation | 2026-12-16 12:44:48 (converted from the recorded +05:30 time) | 289 | Not recorded |
| Phase 12B baseline, also sampled unchanged in Phase 12C and earlier in Phase 12D | 2026-12-17 11:45:52.122291 | 289 | `bfbf58e121836180931ccb28ec03b82624e50275fc6fb9271c2993c7cec3b9ee` |
| Phase 12D closeout / 12E baseline | 2026-12-18 04:27:39.3773739 | 365 | `9e453ff55cf0b13cb64a2103bcc155f81cf2e55b009791574d9a3d6ece96c429` |

Phase 12/12B history comes from `evidence/SESSION_LOG.md` and `PHASE_12_REPORT.md`; Phase 12D closeout from `PHASE_12D_REPORT.md`. The change from the Phase 12B digest is confirmed; the earlier Phase 12 observation predates any content baseline.

- **Historical bytes:** `git log --all --pretty=format: --name-only -- '*model.json*'` returned no path. The bounded named-file search found zero candidates beyond the current file in the OpenCode state/data/config trees, repo `backups/`, and approved Temp `opencode/` tree; zero enumeration errors. No digest-matching snapshot was located. This is not a search of all filesystem versions, other storage or external backups.
- **Redacted semantics:** Phase 12B's recorded counts were `recent` 3, `favorite` 0, `variant` 2. Current in-process JSON parsing found `recent` 4, `favorite` 0, `variant` 3, no `speed` key and no explicit selection key in the checked set (`selected`, `model`, `provider`, `defaultModel`, `default_model`, `selectedModel`, `selectedProvider`). These counts establish a difference in recorded preference/history structure, not which entries changed, nor which model was active. No values from the file were printed.
- **What OpenCode may do:** [upstream current TUI source](https://github.com/anomalyco/opencode/blob/dev/packages/tui/src/model-preference.ts) describes application writes for recent and variant state; [current default-model docs](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/models.mdx) distinguish configured default and session-selected model. Context7 `/anomalyco/opencode` could not supply indexed v2.6.3 docs and returned current docs instead. A legitimate app rewrite is plausible, not established for the installed build or this event.
- **Writer evidence:** The local data log directory had no `.log` candidates with mtime at or after `2026-12-18T04:22:00Z`; the alternative state `log` directory was absent. A `Get-WinEvent` query for Security event 4663 over `04:25:39Z`–`04:29:39Z` returned `NoMatchingEventsFound`; the Sysmon Operational event 11 query returned `NoMatchingLogsFound`. No writer was identified. Those results do not prove an absence of writes or that event auditing was enabled.
- **Separate conclusions:** byte difference **CONFIRMED** since the recorded 289-byte baseline; effective selected model **UNKNOWN**; writer and legitimate application rewrite **NOT ESTABLISHED**; historical byte equality before Phase 12B and a full semantic diff **UNKNOWN**. Four sampled V18 config file hashes (`opencode.json`, `AGENTS.md`, `cli.json`, EM agent file) matched their prior baselines. That is not a whole-tree integrity claim.

## 1.2 Read-only observation window

`Get-Item` and `Get-FileHash -Algorithm SHA256` sampled the live file at `2026-12-18T04:34:36.4690107Z`, `04:36:10.8798758Z` and `04:37:27.8276696Z`. The file's 365-byte size, exact mtime and SHA-256 above matched at all three points over 171 seconds; the second and third samples bracketed each hash read with size and mtime checks. No OpenCode CLI or migration/prototype test was launched. Point samples do not prove continuous stability or reconstruct past activity. No reset, restore, timestamp edit, or model selection change was made.

## 1.3 Configuration isolation audit

Source audit: Security Officer `ses_d7891811fffebK3n7pXsyNbMKR`, repository-only, no live access, no commands or edits. Director checked the cited source and the prior run record.

| Surface | Observed source behavior | Proof limit |
|---|---|---|
| Prototype child environment | `tests/runtime_security_test.py:554–608` passes an explicit environment to subprocesses. Only `PATH`, `PATHEXT`, `SYSTEMROOT`, `WINDIR`, `COMSPEC` can be copied from the parent. `HOME`/`USERPROFILE` point to the synthetic home; `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME` point underneath it. `XDG_CACHE_HOME`, `APPDATA`, `LOCALAPPDATA`, `TEMP`, `TMP` are also redirected. Ambient `OPENCODE_*` keys are not copied or set. | This establishes construction of the direct child's environment in the inspected revision, not the environment of every prior run or descendant. |
| CLI path resolution | `tests/migration_dryrun_test.py:321–358` checks ten reported paths are under the disposable root and config equals the target, with fail-closed path rejection. Prototype passes this environment to the Windows shim and nested installer/doctor commands as applicable. | Reports paths at probe time. Cannot enforce file I/O, cover later target/descendant behavior, or prove a service boundary. |
| Actual session launch boundary | `tests/runtime_security_test.py:188–228` calls the CLI via subprocess; runtime sessions pass `--auto`, omit `--standalone` and use a test model. Prior Phase 12D review records that the direct CLI launch was denied and the Python launches did not establish an approved path. | Do not reuse that path. Environment mapping is not OS confinement, and automatic approval is not a security control for `ask` rules. No historical process-level write attribution was captured. |
| Separate regression invocations | `scripts/verify.py:18–36` enables live discovery unless `--skip-live` is supplied. That call and `scripts/validate.py:247–264` do not supply a sandbox environment. A present live `USERPROFILE` can therefore pass through outside the prototype. The current shell has `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `HOMEDRIVE`, `HOMEPATH`, `PROGRAMDATA`, `OPENCODE_SESSION_ID` and `OPENCODE_TERMINAL` present; no values recorded. | Current shell metadata is not a historical child capture. Inheritance is not proof of a live read or write. Live discovery was not rerun during Gate 1. |

**Actual unauthorized cross-boundary I/O: not demonstrated or ruled out.** The model-state hash difference is a state observation, not a leak trace. No specific leakage defect was demonstrated to patch or retest. For historical preservation, seek comparable before/after selection records for the same context or session; one selection record authenticates only its own context, and a preference snapshot alone does not establish selection. For prospective acceptance, the new digest is only a reference point. A separately approved environment with enforced filesystem boundaries and attributable file I/O could demonstrate isolation for a new run, but cannot establish the historical writer or clear historical isolation unknowns. Neither line of inquiry requires relaxing permissions or restoring the model-state file.

## Acceptance

| Gate / deliverable | Disposition |
|---|---|
| Gate 1 — model and configuration integrity | **BLOCKED** — selection UNKNOWN; no proof of write isolation. New baseline recorded. |
| Gate 2 — runtime enforcement, positive/negative controls, independent reproduction | **BLOCKED / NOT RUN** — Gate 1 prerequisite unmet. |
| Gate 3 — delegation ownership, integration, concurrency and failure handling | **BLOCKED / NOT RUN** — Gate 2 prerequisite unmet. |
| Stage-5 positive branch | **BLOCKED / NOT RUN** — no accepted positive evidence; prior fail-closed negative retained, not rerun. |
| Sandbox cleanup | **NOT_TESTED in 12E** — no test sandbox created; prior runtime cleanup failures remain open. |
| A-M1–A-M25 | **NOT RUN** — Phase 12D's 9/25 is historical, not a 12E score. |
| Rollback and regression suite | **NOT RUN** — no migration invoked; prior isolated file rollback evidence unchanged. Static `python scripts/validate.py` passed; `--agents-live` was not run. |
| Independent review | **NO-SHIP.** Principal Reviewer `ses_d788f6680ffez6UOegKaFVovC3` completed repository-only inspection: two High acceptance gaps, model preservation and write isolation; no new Critical. No independent live sampling, runtime replay or negative reproduction. A-M7 and A-M1 remain unaccepted. Report corrections incorporated above and below. |
| Global migration readiness | **BLOCKED**. |

Frozen checkpoint `4b84f61420a2d8bc7c00e9cf100f5e38e3fe63ea`; archive and manifest rechecked: 98 members in the recorded order, 272743 bytes, SHA-256 `fa58109f9074f22236ce30178b5c9f7234d0757e50c04fc4a46a70e6fe18ff0e`. Do not run, commit as an acceptance suite, or package the prototype; do not rebuild from this tree. No rebuild, commit, push, publication, installation, live retirement or permission change.
