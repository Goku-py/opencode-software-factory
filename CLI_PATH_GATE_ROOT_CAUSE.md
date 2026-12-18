# Phase 12C — CLI path-gate root-cause investigation

**Status: ROOT CAUSE DEMONSTRATED; corrected harness and all-category/negative checks pending.**
**Superseded-status pointer (2026-12-18):** the corrections completed — see §Corrected below and
`PHASE_12C_REPORT.md` (harness exit 0, installer POSIX-key cure; production code DID change in
Phase 12C after the checkpoint noted at the end of §Required evidence). v2.6.3 paired evidence is
recorded in `evidence/SESSION_LOG.md` (Phase 12C continuation) and the QA delegation log.
This file is sanitized: no raw CLI stdout/stderr, credential-bearing config, environment values,
or user-specific paths. The director executed the QA-authored independent Temp reproduction in
`tests/cli_path_gate_test.py`; its exit was **1** because of a second, diagnostic-only version
parsing defect (see below), not because the unflagged config selector failed.

## Recovered failure (Phase 12B)

`tests/migration_dryrun_test.py:296-330,424-431` runs the **pre-install path isolation gate**
(not migration Stage 5 legacy-manager retirement). The first Windows CLI selector invocation
returned code **1**, classified `option-or-flag`, and reported config containment **false**;
the gate stopped all install/merge/doctor/rollback work. It did **not** establish which option
was rejected or whether an executable path escaped.

Existing invocation in source, safe tokens: `cmd.exe`, `/d`, `/s`, `/c`, shim
`%USERPROFILE%\AppData\Roaming\npm\opencode.cmd`, then
`--standalone debug paths config`. On Windows the harness constructs a `cmd.exe /d /s /c`
command string and calls `subprocess.run` with `shell=False`; the npm shim forwards `%*` to
its sibling installed `node_modules\@opencode\cli\bin\opencode.exe`. Cwd is a new Temp
`scratch` directory outside the repository. Child environment inherits only the named keys
`PATH`, `PATHEXT`, `SYSTEMROOT`, `WINDIR`, `COMSPEC` when present; it sets Temp-scoped
`HOME`, `USERPROFILE`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`,
`XDG_CACHE_HOME`, `TEMP`, `TMP`, `APPDATA`, `LOCALAPPDATA`. Values are never logged.
`where.exe opencode` finds an extensionless npm wrapper before `.cmd`; the harness selects
`.cmd` explicitly. `opencode --version` reports **v2.5.1** (read-only installed CLI check).

OpenCode v2.5.1 published CLI docs consulted through Context7 describe
`opencode debug paths <selector>` with `config`, `home`, `data`, `state`, `cache`, `log`,
`tmp`, `db`, `bin`, `repos`, and say the path-only command does not start a server or
open the database. They describe `XDG_CONFIG_HOME/opencode/cli.json` for CLI settings
and mention `OPENCODE_CONFIG_DIR` as an additional CLI path-related setting. The installed
`debug paths --help` ran exit 0 and listed all ten selectors and a `--standalone` help token,
but that generic help listing did **not** mean the path-only command accepts the option.

## Actual isolated reproduction (first director run)

`python tests/cli_path_gate_test.py` used a fresh Temp home/config/cwd and a **minimal** child env:
inherited only `SystemRoot`, overridden `APPDATA`, `HOME`, `HOMEDRIVE`, `HOMEPATH`,
`LOCALAPPDATA`, `PATH` (System32 only), `PATHEXT`, `PROGRAMDATA`, `TEMP`, `TMP`, `TMPDIR`,
`USERPROFILE`, `WINDIR`, and all four `XDG_*_HOME` keys. This differs from the migration
harness's broader inherited `PATH`; the executable was located using ambient PATH before
launch but invoked by absolute path, and both harness and diagnostic redirect home/config/
state/data/cache/appdata to Temp. Effective identity still needs independent confirmation by
running the corrected harness under **its own** environment.

| Actual argv after installed executable | Shim exit | Direct-exe exit | Sanitized stderr / stdout | DB/service artifact change |
|---|---:|---:|---|---|
| `--version` | 0 | 0 | version parser said `unrecognized-redacted` because it expected bare `v2.5.1`; installed external CLI check prints `opencode v2.5.1` | not checked |
| `debug paths --help` | 0 | 0 | recognized selectors `config/home/data/state/cache/log/tmp/db/bin/repos`; generic help includes `--standalone` | not checked |
| `--standalone debug paths config` | **1** | **1** | stderr class `option-or-flag`, recognized rejected option **`--standalone`**; no path | false |
| `debug paths config` | **0** | **0** | exactly one path, strictly inside Temp and **equal to the isolated target config dir** | false |

Both forms used the *same* sandbox cwd, env and installed executable within each shim/direct
pair; neither timed out. This proves the failure is an **unsupported CLI option on this local
path-only subcommand**, not Python argument ordering, shim quoting, output parsing, wrong cwd,
path precedence or a launch failure. The first diagnostic correctly refused an overall PASS
because its own strict version parser misclassified `opencode v2.5.1`; it stopped before the
all-ten-category and negative-redirect checks. QA has been assigned that independent parser
fix and the narrow migration-harness change: omit `--standalone` **only** for `debug paths`.
Server-backed commands keep `--standalone`. Do not count Stage 5 or A-M assertions yet.

## Required evidence and safety stop

- Head-to-head sandbox invocations with/without `--standalone` using the **same executable,
  cwd and environment**, plus installed `debug paths --help` sanitized flag evidence.
- Exact exit codes and recognized rejected option; stdout classified as a path only after
  strict parse, and compared against the isolated config path. No raw CLI output in repo.
- Negative: deliberate Temp-only config redirect outside the run sandbox must fail closed;
  no live path used. All Temp artifacts removed in `finally`.
- If either supported invocation cannot demonstrate isolation, root cause stays UNKNOWN and
  dependent migration checks remain BLOCKED. Never skip the gate to obtain a passing score.

At the first diagnostic checkpoint, no harness/product code had been changed; the subsequent
test-only correction is recorded below. No production code has changed in Phase 12C.

## Corrected diagnostic and migration-harness path gate

After QA anchored the version parser to the installed `opencode v2.5.1` form, the director
reran `python tests/cli_path_gate_test.py`: **exit 0**. Both shim and direct exe reported
version 2.5.1. Through the shim, all ten unflagged selectors `config`, `home`, `data`,
`state`, `cache`, `log`, `tmp`, `db`, `bin`, `repos` returned **rc=0**, one parseable path
each, strictly inside the Temp sandbox; `config` exactly equalled the isolated target.
The deliberate `XDG_CONFIG_HOME` redirection to a separately created Temp sibling returned
rc=0 with a path **outside** the run sandbox; the same containment check rejected it.
No DB/service artifact changed inside the diagnostic sandbox, original fixture hashes matched,
and both Temp directories were deleted. A global filesystem write monitor was **NOT_TESTED**.

QA changed `tests/migration_dryrun_test.py` to omit `--standalone` **only** for `debug paths`
selectors. Director reran that actual harness environment: **A-M1 PASS** (ten-path gate
entered and passed) and **A-M2 PASS** (private byte copy/hash-only snapshot); a later
`ValueError` stopped progress before A-M3 (full run exit 1, PASS4/FAIL0/BLOCKED7/
NOT_TESTED14). This is a **different downstream stage failure**, not evidence the path
fix is unsafe. QA is adding a finite safe reason label to locate it without printing
subprocess output. The real harness has not yet completed migration acceptance.
