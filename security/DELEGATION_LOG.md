# Phase 12 Migration Security Assessment — Security Officer Log

- **Date (ISO):** 2026-12-17
- **Time:** not recorded (no clock access; shell denied for security-officer)
- **Role:** security-officer (subagent, advisory only; no orchestration authority; no execution)
- **Task:** Security assessment of the planned V18→V19 global-config merge migration and isolated sandbox dry-run. Write only `security/MIGRATION_SECURITY_ASSESSMENT.md` and this log.

## Scope inspected

Read-only static inspection of repo files only:

- `AGENTS.md`, `.gitignore`, `.opencode/opencode.jsonc`
- `.opencode/agents/factory-director.md`, `.opencode/agents/security-officer.md`
- `.opencode/plugins/factory-runtime/index.js`
- `scripts/install.py`, `scripts/rollback.py`, `scripts/backup-config.py`, `scripts/doctor.py`, `scripts/validate.py`, `scripts/upgrade.py`, `scripts/package_release.py`
- `docs/RECOVERY.md`, `docs/RELEASE.md`, `docs/ORCHESTRATION.md`, `docs/BASELINE.md`, `docs/MCP_AUTH.md`, `docs/MCP_PLUGIN_MANIFEST.md`, `docs/VERIFICATION_CONTRACT.md`
- `PHASE_9_REPORT.md`, `PHASE_10_REPORT.md`, `POST_RELEASE_VALIDATION_REPORT.md`
- `evidence/SESSION_LOG.md`, `evidence/clean-discovery.json`, `fixtures/phase4/security/SECURITY.md`, `fixtures/phase4/security/DELEGATION_LOG.md` (format reference)

Not inspected directly (live facts taken only from the director's redacted dispatch audit):

- live `<USERPROFILE>\.config\opencode\*` (`opencode.json`, `service.json`, `opencode.json.bak-*`, agents/skills/etc.)
- `<USERPROFILE>\.local\state\opencode\model.json`
- `<USERPROFILE>\.local\share\opencode\opencode.db`
- any `.env` file

No secret values were read, printed, or reproduced. No files outside `security/` were created or modified. No commands, tests, installs, rollbacks, or live-config checks were executed.

## Blockers / constraints (verbatim from dispatch)

- `do NOT read the live global config dir — external_directory denied`
- Shell deny-all is enforced for security-officer; evidence is by inspection/reads only.
- No execution, no edits outside `security/`.

## Artifact written

- `security/MIGRATION_SECURITY_ASSESSMENT.md` — threat model, credential-exposure controls, auth-preservation/hash proof plan, regression analysis, sandbox isolation requirements, rollback security review, findings table.

## Findings summary (no secret values)

Severity counts: **0 Critical, 3 High, 6 Medium, 2 Low/Low–Medium, 1 NOT_TESTED**.

- **F1 High** — Planned dry-run copies live literal API key headers, `service.json` env map + local service password, and potentially secret-bearing `opencode.json.bak-*` into Temp; contradicts `docs/RELEASE.md:40` ("never copy tokens from the real global config into a sandbox"). Required: prefer placeholder credentials/minimal copy, restrictive ACL sandbox, exclude state/DB, finally-cleanup + verification, rotate if exposed.
- **F2 High** — `HOME`/`USERPROFILE`/`XDG_CONFIG_HOME` alone are insufficient: must also redirect `XDG_DATA_HOME`/`XDG_STATE_HOME`/`XDG_CACHE_HOME` (and verify any Windows appdata paths), run `--standalone` from clean sandbox cwd, and assert via `opencode debug paths` that every path is under the sandbox before any install/merge/discovery. Otherwise real `opencode.db`/`model.json`/logs or shared service may be touched/read.
- **F3 High** — Output/log/transcript/report/shell-history leakage channels (`opencode debug config`, raw file reads, env dumps, copied logs) can expose literal headers/service password; use sanitizer-only hash/key-name output, never print values, no repo writes, mask paths, pre-commit review.
- **F4 Medium** — `scripts/backup-config.py:14-23,46-48` redaction misses prefixed env-map keys (e.g. `*_TOKEN`/`*_API_KEY`) in `service.json` redacted copies; do not store/commit those copies; owner to harden redaction.
- **F5 Medium** — Two primaries pre-retirement / legacy `engineering-manager` still selectable; doctor fails; retire by move after snapshot/verification, restore on rollback.
- **F6 Medium** — Global `default_agent=factory-director` expands blast radius to all projects (broad edit/shell/MCP allows; `ask` not containment under `--auto`); explicit authorization and preserved asks required.
- **F7 Medium** — Globally auto-loaded `factory-runtime` plugin writes `cwd/evidence/runtime-events.jsonl` without symlink/realpath containment; untrusted repo symlink/junction could redirect append; logs only names/status/session IDs by inspection. Verify plugin hash; owner to harden log path/containment.
- **F8 Medium** — `rollback.py` does not revert hand-merged `opencode.json`, `service.json`, or manual EM retirement; restore those from private byte-copy with hash verification; hardening gaps: `--backup` arbitrary directory path (`rollback.py:33-36`) and no symlink-destination refusal (`rollback.py:22-23,45-57`).
- **F9 Low–Medium** — Permission-union merge hazards (must equal old 3 ∪ snippet rules with no drop/reorder/conflict); `*deploy* ask`/`external_directory ask` weak under auto-approve; `git push *` pattern limits.
- **F10 Low** — Literal header values retained (correct preservation-first choice; do not change now); future separate `{env:}` migration + rotation recommended; doctor credential-pattern check may FAIL on preserved literals (do not strip auth to satisfy it).
- **F11 Medium** — `install.py` only refuses repo-internal/ancestor targets; no live-global-target guard. Sandbox wrapper must assert resolved target is under sandbox and pass absolute paths.
- **F12 NOT_TESTED** — Live config hashes/contents (not read by this role); OpenCode runtime honoring of env overrides; exact debug/log output fields; permission-engine precedence/`ask` auto-approve/glob semantics; actual rollback execution.

## Verification status

- Inspection only: no named command was executed (shell denied). All runtime/behavioural claims are marked **NOT_TESTED** in the artifact.
- No repo files outside owned tree touched. No secret material handled.
