# CI / Release Plan — Phase 4 Fixture Work (platform-ops)

- Date: 2026-12-16
- Owner surface: `infra/*`, `.github/workflows/*`, `fixtures/phase4/infra/*` (platform-ops)
- Status: PLAN ONLY. This file does not modify `.github/workflows/ci.yml`, does not deploy,
  and does not claim any untested path is ready. Untested items are labeled **NOT_TESTED**.
- Sources read first (observed baseline):
  - `.github/workflows/ci.yml` (23 lines) — name `v19-phase0-2-ci`, triggers `on: [push, pull_request]`
  - `scripts/validate.py` — stdlib-only checker; docstring (line 5-6): exit 0 = pass, 1 = fail
  - `tests/integration_test.py` — exits 1 if any check fails, never masks failures (lines 6-7, 103-106)
  - `docs/RECOVERY.md` — backup/install/rollback and partial-install procedure (lines 43-55)

## 1. Current pipeline (as observed in ci.yml)

Job `validate-and-integrate` (ci.yml:4) runs as a matrix over `ubuntu-latest` and
`windows-latest` (ci.yml:5-8), so the two OS legs run in parallel and each leg is one
self-contained runner. Steps, in order:

| # | Step (ci.yml) | Tool pinned | Purpose |
|---|---|---|---|
| 1 | `actions/checkout@v4` (line 10) | checkout v4 | Fresh source tree on ephemeral runner |
| 2 | `actions/setup-python@v5`, Python 3.12 (lines 11-13) | setup-python v5 | Runtime for validate/integration/installer dry-run |
| 3 | `actions/setup-node@v4`, Node 20 (lines 14-16) | setup-node v4 | Runtime for the fixture backend server |
| 4 | `python scripts/validate.py` (lines 17-18) | Python stdlib only | Structure + semantic permission contracts + hygiene |
| 5 | `python tests/integration_test.py` (lines 19-20) | Python + Node | Full-stack fixture integration (18 checks, see §3) |
| 6 | `python scripts/install.py --target "$RUNNER_TEMP/v19-sandbox" --dry-run` via bash (lines 21-23) | Python | Installer dry-run against a sandbox target only |

Notes on the baseline:
- There is **no deploy, publish, tag, or release step** in ci.yml. That absence is deliberate
  (see §7) and must be preserved unless a human authorizes a release path through the director.
- There is **no cache configuration** on setup-python or setup-node (lines 11-16) — **NOT_TESTED**
  as a caching path; see §4.
- `--agents-live` is **not** used in CI (ci.yml:18 runs plain `validate.py`). The live
  `opencode debug agents` sub-check (validate.py:177-190) needs an `opencode` binary that the
  stock runner does not provide — **NOT_TESTED in CI**.

## 2. Stage 1 — Validate (exact-set)

Command (from repo root):

```
python scripts/validate.py
```

- Expected exit: **0** = all checks pass; **1** = one or more FAIL lines (validate.py:192-193
  prints `ALL CHECKS PASSED` or the failed check names, then exits 1).
- What it proves (observed in validate.py):
  - Required files exist (lines 23-32), including `.github/workflows/ci.yml` itself.
  - `.opencode/opencode.jsonc` parses as JSONC (after stripping `//` comment lines), has **no
    `model` field** (user model selection preserved), `default_agent` is `factory-director`,
    and project config does not duplicate `mcp` (lines 35-43).
  - **Exact ordered permission sets** per agent, parsed as action/resource/effect triples —
    not substring matches (lines 45-60). `exact_check` requires set **and order** equality;
    an appended override or reordering fails with a `missing=/extra=/order_ok=` detail.
  - The 14 specialists in `SPECIALISTS` (lines 104-133), including platform-ops itself:
    edit trees `infra/`, `.github/workflows/`, `fixtures/phase4/infra/`; sole shell allow is
    `python scripts/validate.py *`; skills `release-checklist` and `blast-radius` (lines 120-121).
  - Roster consolidation: exactly one primary (`factory-director.md`), the 15-agent file set
    matches the manifest exactly, no `engineering-manager` agent (lines 150-164).
  - Secret hygiene: scans repo text files for secret-shaped strings, explicitly including
    redacted `backups/` copies (lines 168-175). Any hit fails the stage.
- Optional live variant (local/director machine only, **NOT_TESTED in CI**):

```
python scripts/validate.py --agents-live
```

  Expected exit **0** also requires `opencode debug agents` to exit 0 and discover at least
  `factory-director`, `frontend-specialist`, `backend-specialist` (validate.py:185-188).
  If the binary is absent or errors, that check FAILs and the command exits **1** — that is
  a correct signal, not a CI configuration to silently skip.

Failure behavior: any FAIL → exit 1 → the GitHub Actions step fails → subsequent steps in
that leg are skipped by default and the leg is red. **No auto-retry, no continue-on-error**:
masking a validate failure would defeat the exact-set contract. Fix the agent/config files,
re-run locally, then push via the authorized path (never by the agent — see §7).

## 3. Stage 2 — Integration (18 checks)

Command (from repo root):

```
python tests/integration_test.py
```

- Expected exit: **0** with `18/18 checks passed`; **1** if any check fails
  (integration_test.py:103-109). Requires Python 3.12 and a `node` binary on PATH
  (or `NODE` env pointing at one); Node missing → the backend-start check fails → exit 1.
- The test starts its own backend on a free loopback port unless `TODO_API_BASE` is set
  (lines 24-25, 38-56), waits up to 15s for `/api/health`, and **rejects a foreign server**
  (it breaks out if its own process died, lines 47-48 — `EADDRINUSE` by a stray process is a
  failure, not a pass against someone else's server).
- The 18 checks (counted from the source): backend server exists; backend starts and answers
  `/api/health`; GET health shape+content-type; GET todos shape+content-type; POST creates
  (201); four POST validation cases → 400 contract error (whitespace/empty/missing/non-string
  title); toggle flips done; toggle persisted on re-GET; toggle unknown id → 404; malformed
  JSON → 400; unknown route → 404; GET `/` serves frontend HTML; frontend uses contracted
  endpoints only; frontend has no external assets/CDN references; frontend has labelled
  input + error/empty affordances.
- Cleanup: the spawned server is terminated in a `finally` block (terminate, wait 5s, kill)
  at lines 96-100, so a failed run does not leak a process on the runner.
- Env knobs (optional, loopback only): `TODO_TEST_PORT` to pin a port, `TODO_API_BASE` to
  target an already-running server, `NODE` to select the node binary. None of these may point
  CI at a non-localhost service without explicit authorization (see §7).

Failure behavior: exit 1 fails the leg. Because stage 1 already gates stage 2 in the same
leg, a red integration run on a green validate means the fixture contract broke — route to
frontend-specialist/backend-specialist (owners of `fixtures/fullstack-todo/`), not to infra.

### Stage 2b — Browser checks (conditional, NOT_TESTED)

- Observed baseline: **no browser test fixture exists today** — no browser files under
  `tests/` and no browser fixture under `fixtures/phase4/` was found by glob/grep during this
  task. Browser verification is referenced only as a *skill* for frontend-specialist and
  qa-lead (validate.py:107, 115). Therefore browser checks are **NOT_TESTED and NOT runnable**
  in the current pipeline. Do not claim browser coverage from the 18 integration checks —
  they are HTTP/static assertions, not a real browser.
- If/when qa-lead or frontend-specialist lands a browser fixture, it enters CI only as an
  explicit, separately-named step **after** stage 2, with: a pinned headless browser install
  step, loopback-only target, exit 0 = pass / non-zero = fail semantics stated in that
  fixture's own header, and screenshots/traces uploaded as workflow artifacts on failure.
  Installing browsers or external test services in CI is a deliberate, reviewed change to
  ci.yml — platform-ops proposes, director routes, human authorizes. Until then: **NOT_TESTED**.

## 4. Stage 3 — Installer dry-run (sandbox)

Command exactly as in ci.yml (bash shell, `$RUNNER_TEMP` is runner-local scratch):

```
python scripts/install.py --target "$RUNNER_TEMP/v19-sandbox" --dry-run
```

- Expected exit: **0** (dry-run previews without writing to any real config).
- This stage proves the installer can plan an install into an empty sandbox target. It is
  **NOT** a real install and must never be pointed at `~/.config/opencode` in CI or locally
  during development (RECOVERY.md rule zero, lines 3-7: sandbox targets only; live-config
  install is a separate, explicitly authorized decision).
- A non-zero exit here fails the leg even if stages 1-2 are green — installer regressions
  are release-blocking because the installer is the delivery mechanism (see §6 rollback).

## 5. Concrete command catalogue (expected exit codes)

Run from repo root. "Expected" assumes a clean checkout, Python 3.12, Node 20.

| Command | Expected | Meaning if not |
|---|---|---|
| `python scripts/validate.py` | exit 0, `ALL CHECKS PASSED` | exit 1 = named FAIL lines; fix files, do not weaken checks |
| `python scripts/validate.py --agents-live` | exit 0 (local only) | exit 1 = a check failed incl. possible missing `opencode` binary; **NOT_TESTED in CI** |
| `python tests/integration_test.py` | exit 0, `18/18 checks passed` | exit 1 = contract regression; server auto-terminated |
| `python scripts/install.py --target "$RUNNER_TEMP/v19-sandbox" --dry-run` | exit 0 | install planning regressed; investigate before any real install |
| `python scripts/rollback.py --target <sandbox-dir>` | exit 0, prints `rollback verified` | only after a crashed/partial sandbox install; see §6. **NOT_TESTED by platform-ops in this task** (no shell beyond validate was run) |

Environment errors (Python/Node not found) surface as runner step failures, not as exit 0/1
from the scripts — treat them as pipeline misconfiguration, not passing checks.

## 6. Caching and parallelism notes

Parallelism (observed, current):
- The OS matrix (`ubuntu-latest`, `windows-latest`) runs legs in parallel — this is the main
  wall-clock win and also the main portability signal (path separators, `.cmd`/`.bat` shims,
  bash-on-Windows for the dry-run step are all exercised).
- Within a leg, stages are **sequential by design**: validate gates integration, and both
  gate the installer dry-run. Splitting stages into separate jobs (`needs:`) could overlap
  validate with setup, but gains little at this scale and risks a green check on a tree that
  was never fully validated. Recommendation: keep sequential unless runtimes grow materially.
- Matrix `fail-fast` is not set in ci.yml, so GitHub's default applies (first failing leg may
  cancel the sibling). That is acceptable for a fixture repo; if cross-OS evidence is ever
  required for a release gate, set `fail-fast: false` explicitly — a reviewed ci.yml change,
  **NOT_TESTED** here.

Caching (**NOT_TESTED** — current ci.yml sets no cache):
- Setup-python/setup-node caching would only help if dependency installs existed. validate.py
  is stdlib-only (line 3) and the fixture backend uses no install step in ci.yml, so there is
  currently almost nothing to cache; adding cache keys today would be unproven complexity.
- If dependencies are ever added: cache key must hash the lock/manifest files, restore keys
  must be prefix-scoped per OS, and the cache must **never** contain credentials, `.env`
  material, `backups/`, or `.factory-backup/` trees. Cache poisoning = supply-chain risk;
  on any doubt, disable cache rather than widen keys.
- Runner scratch (`$RUNNER_TEMP/v19-sandbox`) is ephemeral by design — never cache or
  artifact-upload it as if it were a release artifact.

## 7. Failure and rollback behavior

CI failure (the common case): a red leg changes nothing outside the ephemeral runner.
There is no deployment to roll back. Recovery = fix the cause on a branch, get a green leg,
and only then land the change through the normal authorized route. Never re-run a red leg
hoping for green without a change — tests are deterministic (fixed contract assertions,
own-process server, free-port allocation).

Installer failure / partial install (local or sandbox): follow the tested procedure in
`docs/RECOVERY.md`, "Rollback after a partial (crashed) installation" (lines 43-55):

1. Do not delete `.factory-backup/<ts>/` — the installer writes its manifest before the
   first copy and rewrites it after each file, so even a mid-install crash leaves a usable
   recovery source (RECOVERY.md:45-49).
2. Fix the cause of the crash (permissions, disk, blocking path) before retrying anything.
3. Roll back with `python scripts/rollback.py --target <dir>` — verify-before-restore: a
   corrupt backup is refused, never copied over good data (RECOVERY.md:54).
4. Re-hash pre-existing target files against the backup manifest hashes before re-running
   any install (RECOVERY.md:55). Successful rollback prints `rollback verified`, exit 0.

This procedure was sandbox-tested in Phase 3 (deterministic, 2026-12-16, per RECOVERY.md:46-49)
but is labeled **NOT_TESTED in this task**: platform-ops ran no install/rollback commands here.

Blast radius of pipeline changes themselves: `.github/workflows/ci.yml` is the gate for every
PR on every OS leg. A bad edit (weakened step, `continue-on-error`, dropped matrix leg) does
not break production — there is none — but it silently removes the evidence the director and
reviewers rely on. Smallest safe change unit: one step at a time, validated by a local
`python scripts/validate.py` (exit 0) plus a full green CI leg before any further change.
Rollback of a workflow change = revert that commit; runners are stateless, so no data
migration or state repair is involved. Reversible: yes. One-way door: none in CI itself.

Release gate (when a human ever authorizes a release): exact commit identified, working tree
clean, validate exit 0, integration 18/18 on both OS legs, installer dry-run exit 0, changelog/
version reviewed, rollback path above re-confirmed, explicit human approval recorded.
No tag/publish/deploy/merge without that approval.

## 8. What must NEVER run in CI (or by agents) without authorization

These require explicit user authorization routed through the Factory Director — never a
platform-ops decision, never a workflow default:

- `git push` in any form (including `git -C ... push`), and any merge to a protected branch.
- Publish/release/deploy steps: package publishing, artifact promotion to production,
  `python scripts/install.py` **without** `--dry-run` against any non-sandbox target —
  above all never against the live global config (`~/.config/opencode`).
- Reading or issuing secrets: no `.env` reads (agent permission contracts deny
  `read *.env` / `*.env.*`, validate.py:86-87), no secret-shaped strings in any repo file
  (validate.py:175 scan fails the pipeline), no inline credentials in workflow YAML.
  Credentials, if a future authorized step needs them, come from CI secret stores referenced
  by name, scoped minimally, and never echoed to logs.
- Network egress to non-localhost services from tests, and installing unpinned tools/browsers
  in CI (supply-chain and determinism risk) without a reviewed, pinned step.
- `opencode run` by indirection to circumvent delegation controls (see the quarantined
  `scripts/cli_harness.py` history, RECOVERY.md:57-60 — recreation needs explicit user
  decision plus guards/tests).

Note the distinction: the workflow *trigger* `on: [push, ...]` (ci.yml:2) is GitHub reacting
to a human-authorized push; it is not an agent pushing. Agents never push.

## 9. Evidence recorded for this plan

- Read first: `.github/workflows/ci.yml`, `scripts/validate.py`, plus `docs/RECOVERY.md` and
  `tests/integration_test.py` as needed to state exit codes accurately.
- Shell evidence: one allowed-pattern attempt was made in this session —
  `python scripts/validate.py --agents-live; echo "EXIT_CODE=$LASTEXITCODE"` — and was
  **denied** by the permission layer (`Permission denied: shell`). Recorded honestly in
  `fixtures/phase4/infra/DELEGATION_LOG.md`; no other shell forms were retried, per dispatch.
  Consequence: nothing in this plan is claimed from a live local run by platform-ops.
- Labels: browser stage **NOT_TESTED** (no fixture exists); caching **NOT_TESTED** (unset in
  ci.yml); `--agents-live` in CI **NOT_TESTED**; install/rollback execution **NOT_TESTED**
  in this task; deployment has no path in ci.yml and is **NOT_TESTED / NOT AUTHORIZED**.
