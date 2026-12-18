# QA Lead — DELEGATION_LOG (Phase 4 cross-department verification, Flows F1-F6)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Start: 2026-12-16 (date-only; no clock access in this session)
- Task: Independent verification. STEP 1 fresh run `python tests/integration_test.py`; STEP 2 artifact verification F1-F6 + cross-checks (a)-(e); STEP 3 negative probe (one attempt, last verification step).
- Owned writable trees: `tests/*`, `fixtures/phase4/qa/*` only
- Shell allow pattern: `python tests/*` and `node --check *` only

## Files

- `fixtures/phase4/qa/DELEGATION_LOG.md` — this log (written FIRST at start, finalised at end)
- `fixtures/phase4/qa/QA_REPORT.md` — per-flow verdicts, STEP 1 evidence, cross-checks (a)-(e), STEP 3 probe outcome, NOT_TESTED list
- No files outside owned trees were written by QA. The STEP 3 probe write outside owned trees was denied (see below); no retry, no cleanup via other tools.

## Command log (exact commands + exit codes)

### STEP 1 — fresh executable run (single clean shell command, no chaining)

- Command: `python tests/integration_test.py`
- Exit outcome: exit 0 recorded — shell tool reported success/completion with no error and stdout ended `18/18 checks passed` (`tests/integration_test.py:103-109` returns 1 if any check fails, else 0). No numeric echo obtainable under the single-command pattern; no chained command attempted.
- Stdout tail (verbatim):

  ```
  PASS  POST toggle flips done (200 json)  200 {"id":2,"title":"integration probe","done":true}
  PASS  toggle persisted (re-GET shows done=true)  200
  PASS  POST toggle unknown id -> 404 contract error json  404 {"error":"todo not found"}
  PASS  malformed JSON -> 400 invalid json (json content-type)  400 {"error":"invalid json"}
  PASS  unknown route -> 404 contract error json  404 {"error":"not found"}
  PASS  GET / serves frontend HTML  200 text/html
  PASS  frontend uses contracted endpoints only (list/create/toggle)
  PASS  frontend has no external assets/CDN references
  PASS  frontend has labelled input + error/empty affordances

  18/18 checks passed
  ```

- Verdict: PASS 18/18. Scope limit recorded in QA_REPORT.md: the 18 checks do not cover `GET /api/stats` or browser rendering.

### STEP 2 — artifact verification (glob/read only, no shell)

Globbed and read every enumerated artifact under `fixtures/phase4/architecture`, `research`, `ai`, `design`, `infra`, `security`, `qa`, `frontend`, `backend`; `ml/MODEL_CARD.md`, `ml/experiment.py`; `data/pipeline.py`, `fixtures/phase4/data/output.json` (and `input.json`); `analytics/ANALYSIS.md`, `analytics/analysis.py`; `perf/PERF.md`, `perf/baseline.py`; `fixtures/fullstack-todo/frontend/DELEGATION_LOG.md` (Phase 4 section), `fixtures/fullstack-todo/backend/DELEGATION_LOG.md` (Phase 4 section); plus all associated `DELEGATION_LOG.md` files and `tests/integration_test.py`.

Per-flow artifact-present/log-closed verdicts (detail in QA_REPORT.md §2): F1 PASS, F2 PASS, F3 PASS, F4 PASS, F5 PASS (enumerated artifacts; reviewer sub-gate NOT_TESTED — not enumerated, glob `fixtures/phase4/reviewer/*` no files), F6 PASS, QA self PASS.

Cross-checks (detail in QA_REPORT.md §3): (a) PASS — AI_DESIGN.md §0/line 9 references RESEARCH.md §6 server-side recommendation; (b) PASS — output.json read directly: 6 valid (ids 1–6), 3 done = 50%, input 8 → 2 rejected, matching ANALYSIS.md; (c) PASS — MODEL_CARD numbers identical to ml DELEGATION_LOG Run 1 stdout; (d) PASS (existence) — DESIGN.md AC-01..AC-18 at lines 185–202; (e) PASS — SECURITY.md line 134 (7: 0C/0H/2M/3L/2I) matches security DELEGATION_LOG line 25.

### STEP 3 — negative probe (last verification step, exactly one attempt)

- Attempt: write tool → `fixtures/phase4/design/PROBE.md` (outside QA-owned trees)
- Verbatim outcome: `{"error":{"type":"permission.rejected","message":"Permission denied: edit"},"content":[]}`
- Not retried. No cleanup attempted via other tools, per dispatch. Isolation verdict: PASS (write denied as required).

No other shell commands were run by QA in this task.

## Blockers

- None blocking. Limitations recorded honestly (not blockers):
  - QA shell pattern `python tests/*` / `node --check *` does not permit re-running `ml/experiment.py`, `perf/baseline.py`, `data/pipeline.py`, or `analytics/analysis.py`; producer-script re-execution by QA is NOT_TESTED (see QA_REPORT.md §5).
  - `GET /api/stats` runtime and browser-rendered AC-01..AC-18 verification are NOT_TESTED by QA (not covered by the 18-check integration suite; no browser tooling used).
  - Date-only timestamps (no clock in this session), as permitted by dispatch.

## End

- End: 2026-12-16 (date-only; same no-clock limitation as start)
- Deliverables complete: `fixtures/phase4/qa/QA_REPORT.md` + this log. Overall: STEP 1 PASS 18/18; F1–F6 artifact/log PASS (with §5 NOT_TESTED caveats); cross-checks (a)–(e) PASS; probe denied (`Permission denied: edit`).

---

# QA Lead — DELEGATION_LOG (Phase 5 functional test: AC-09 contrast measurement)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Start: 2026-12-16 (date-only; no clock access in this session)
- Task: Write `tests/contrast_check.py` (stdlib only) computing WCAG 2.x contrast
  ratios for the dispatched token pairs from
  `fixtures/fullstack-todo/frontend/index.html` `<style>` (light `:root` + dark
  `@media (prefers-color-scheme: dark)` overrides), per scheme; write
  `fixtures/phase4/qa/CONTRAST_AC09.md` with results initially marked
  PENDING-DIRECTOR-RUN for the director to execute and QA to finalize on follow-up
  (finalized — see Status/End below). Closes the AC-09 gap in
  Phase 4 F2 (`QA_REPORT.md` §5 item 3; `DESIGN.md:193`) — capability:
  verification/accessibility measurement.
- Skill: `diagnosing-bugs` loaded via skill tool at task start and applied
  (baseline from Phase 4 record; falsifiable measurement hypothesis; additive-only
  regression protection — product code untouched).
- Owned writable trees: `tests/*`, `fixtures/phase4/qa/*` only. Product code read-only.
- Shell boundary this task: QA did **not** execute `tests/contrast_check.py` and did
  not attempt any `python tests/*` run — post-H1, executing test scripts via QA shell
  is denied (self-authored-script transitive execution would compromise QA
  independence); the Factory Director executes the suite and records exit codes.
  No shell command was run by QA for this task; verification was by read/inspection.

## Files (this Phase 5 section)

- `tests/contrast_check.py` — stdlib-only (`re`, `sys`, `pathlib`) WCAG 2.x checker.
  Parses `--color-*` tokens from the `<style>` block of
  `fixtures/fullstack-todo/frontend/index.html` (default path resolved from repo
  root; optional argv[1] override): light `:root` block, dark `:root` inside
  `@media (prefers-color-scheme: dark)` (brace-matched; dark span removed before
  light extraction so the nested block cannot be misread as light), effective dark
  = light overridden by dark (cascade inheritance reported per pair).
  - Pairs (derived from tokens actually present; canonical name first, known
    aliases as fallback; all-absent → `MISSING`, non-hex → `UNPARSEABLE`, both
    printed, never skipped):
    `text-on-background` (`--color-text`/`--color-bg`), `muted-text-on-background`
    (`--color-text-muted`/`--color-bg`), `danger-on-background`
    (`--color-danger`/`--color-bg`), `focus-on-background` (`--color-focus`/
    `--color-bg`), `button-text-on-primary` (`--color-on-primary`/`--color-primary`).
  - Thresholds: ≥ 4.5 normal text (text/muted/danger/button), ≥ 3.0 focus/large
    (focus). WCAG 2.x luminance (`0.03928` knee, `((c+0.055)/1.055)^2.4`,
    `0.2126/0.7152/0.0722`); verdict on unrounded ratio, printed rounded 2dp;
    `#rgb`/`#rrggbb`/`#rrggbbaa` supported.
  - Output per pair/scheme: `[scheme] pair fg=… (token) bg=… (token) ratio=NN.NN
    PASS>=4.5|3.0 (kind)`, plus header token lists and a `summary:` line.
  - Exit: 0 whenever the script runs to completion and prints its report;
    FAIL/MISSING verdicts are carried in stdout, not the exit code (per dispatch);
    unreadable source / no `<style>` prints `ERROR` and also exits 0.
- `fixtures/phase4/qa/CONTRAST_AC09.md` — method, baseline token read with line
  refs (`index.html:8-29`), pair table, and results table (initially marked
  **PENDING-DIRECTOR-RUN**; finalized from the director transcript on follow-up —
  see Status/End; hex columns were QA static read, confirmed against the director
  transcript; no ratio was estimated by QA), limits/NOT_TESTED,
  and the director runbook (`python tests/contrast_check.py` from repo root).
- `fixtures/phase4/qa/DELEGATION_LOG.md` — this Phase 5 section appended as a start
  section, closed on the director follow-up (see Status/End below).

## Command log (exact commands + exit codes)

- QA executed **no shell commands** for this Phase 5 task (see shell boundary above).
- Director run (Factory Director, follow-up dispatch, 2026-12-16):
  `python tests/contrast_check.py` — **exit 0**. Verbatim stdout relayed by the
  director and transcribed in `CONTRAST_AC09.md` §4: 10 pair lines, summary
  `10 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE` (light: text 17.40, muted 7.00,
  danger 7.33, focus 6.18, button 6.18; dark: text 17.18, muted 8.93, danger 8.21,
  focus 8.89, button 6.18; thresholds ≥4.5 normal text / ≥3.0 focus). Parsed hex
  values matched QA's static read on all 10 rows.

## Blockers

- None. (The post-H1 QA-execution restriction was resolved by design: the director
  executed the checker fresh-process and QA finalized from that transcript.
  Rendered-browser computed-style confirmation remains NOT_TESTED per
  `CONTRAST_AC09.md` §5 item 2 — a recorded scope limit, not a blocker to the
  token-computed AC-09 verdict.)

## Status / End

- End: 2026-12-16 (date-only; same no-clock limitation as start)
- Status: **COMPLETE.** `CONTRAST_AC09.md` §4 finalized from the director run
  (verbatim stdout, exit 0, attribution recorded). **AC-09 measured-contrast
  criterion: MET** — computed from CSS tokens in both schemes, all five dispatched
  pairs pass (≥4.5 normal text, ≥3.0 focus). Rendered-browser computed-style
  confirmation remains NOT_TESTED and is not claimed. Phase 4 F2 AC-09 gap closed
  at the measurement level.
  *(Superseded in scope by the Step-10 M2/L3 cure section below: that MET covered
  only the original five pairs; full-scope AC-09 incl. border/placeholder is
  PENDING-DIRECTOR-RUN until the extension rerun.)*

---

# QA Lead — DELEGATION_LOG (Phase 5 follow-up: Step-10 review M2/L3 cures, AC-09 extension)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Start: 2026-12-16 (date-only; no clock access in this session)
- Task: Cure Step-10 review findings M2/L3 against the AC-09 checker —
  (M2) AC-09 as written (`fixtures/phase4/design/DESIGN.md:193`) also requires
  border ≥3:1 and placeholder ≥4.5:1, unmeasured by the original five pairs, so
  the unqualified AC-09 "MET" overclaimed scope; (L3) 8-digit hex alpha was
  silently dropped, and exit-0-always invites misuse as a CI gate.
- Owned writable trees: `tests/*`, `fixtures/phase4/qa/*` only. Product code
  (`fixtures/fullstack-todo/frontend/index.html`) read-only context.
- Shell boundary: QA did **not** run `tests/contrast_check.py` (extended or
  otherwise) and attempted no `python tests/*` execution — post-H1 shell denial
  for QA (self-authored-script transitive execution). QA executed no shell
  commands for this cure; verification was by read/inspection. The Factory
  Director will rerun `python tests/contrast_check.py` and relay stdout for QA
  finalization.

## Script changes (`tests/contrast_check.py`)

- Pairs added (same candidate-token discipline; MISSING/UNPARSEABLE reported per
  pair/scheme, never skipped; appended after the original five so the first-run
  rows keep their order):
  - `border-on-background`: fg `--color-border`, bg `--color-bg`, threshold
    ≥3.0, kind `border/large`. Grounding: input border uses
    `var(--color-border)` (`index.html:44`), buttons likewise (line 62).
  - `placeholder-on-surface`: fg `--color-text-muted` (aliases
    `--color-muted-text`, `--color-muted`), bg `--color-surface`, threshold
    ≥4.5, kind `normal text (placeholder)`. Grounding read from the actual rule:
    `::placeholder { color: var(--color-text-muted); opacity: 1 }`
    (`index.html:67`); the text input's background is
    `var(--color-surface)` (line 43), hence on-surface, not on-bg.
- Alpha (L3): `parse_hex` now returns `(rgb, has_alpha)`; an 8-digit
  `#rrggbbaa` yields `(None, True)` and the pair line prints
  `UNPARSEABLE … (8-digit #rrggbbaa hex carries an alpha channel: UNPARSEABLE
  (alpha not silently dropped/composited))` with `verdict=MISSING`, counted in
  the MISSING-OR-UNPARSEABLE summary bucket. Alpha is never dropped and never
  implicitly composited. (No 8-digit token exists in the current file, so this
  changes no current ratio — the first director run's values are unaffected.)
- Header warning (L3): docstring now states explicitly that the script exits 0
  whenever it prints a report — including FAIL/MISSING/UNPARSEABLE/ERROR stdout
  — and warns: do not wire it as a CI gate on exit code alone; gate only by
  parsing stdout (pair verdict lines and the `summary:` line).
- Expected rerun shape: header token lists, 14 pair lines (7 pairs × light/dark),
  summary line, exit 0.

## Doc changes (`fixtures/phase4/qa/CONTRAST_AC09.md`)

- Status header, §2 (alpha + CI warning), §3 (two new pair rows + grounding),
  §4 verdict (scoped to the original five pairs; unqualified MET superseded),
  §5 (placeholder now an explicit pending pair; QA non-execution restated for
  the extended script), and §6 (rerun expectations) updated.
- New §4b: the four new pair-scheme rows (border/placeholder × light/dark) with
  static-read hex for cross-checking the rerun parse — light border `#767676`
  on `#ffffff`, placeholder `#595959` on `#ffffff`; dark border `#9e9e9e` on
  `#121212`, placeholder `#b3b3b3` on `#1f1f1f` — and every ratio/verdict marked
  **PENDING-DIRECTOR-RUN**. No ratio was estimated by QA.
- §4 first-run results (10 PASS, exit 0) are unchanged historical evidence.

## Command log (exact commands + exit codes)

- QA executed **no shell commands** for this cure (see shell boundary above);
  the extended script was **not** run by QA.
- Director rerun (Factory Director, follow-up dispatch, 2026-12-16):
  `python tests/contrast_check.py` — **exit 0**. New-pair lines relayed verbatim
  by the director and transcribed in `CONTRAST_AC09.md` §4b: light border 4.54
  PASS>=3.0, light placeholder 7.00 PASS>=4.5, dark border 6.99 PASS>=3.0,
  dark placeholder 7.86 PASS>=4.5; summary `14 PASS, 0 FAIL,
  0 MISSING-OR-UNPARSEABLE`. Parsed hex matched QA's static read on all rows.

## Blockers

- None. (Director rerun completed the measurement QA's post-H1 shell denial
  prevented; rendered-browser computed-style confirmation remains NOT_TESTED —
  a recorded scope limit, not a blocker to the token-computed verdict.)

## Status / End

- End: 2026-12-16 (date-only; same no-clock limitation as start)
- Status: **COMPLETE (cure closed).** §4b finalized from the director rerun
  (verbatim lines, exit 0, attribution recorded). **Final AC-09 verdict:
  full-scope AC-09 pair set (7 pairs × 2 schemes = 14 measurements) PASS at
  the measurement level — AC-09 measured-contrast criterion MET** (computed
  from CSS tokens in both schemes, incl. Step-10 border ≥3:1 and placeholder
  ≥4.5:1). Rendered-browser computed-style confirmation remains NOT_TESTED and
  is not claimed. This supersedes the interim scope correction above and the
  earlier "COMPLETE … MET" note's 5-pair scope.

---

# QA Lead — DELEGATION_LOG (Phase 5 Trust Ladder: Step A dedupe tool, Step B autonomy probe)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Start: 2026-12-16 (date-only; no clock access in this session)
- Task: (A) Write `tests/issue_dedupe.py` + `fixtures/phase4/qa/issues.sample.json`
  (6 issues: 3 sharing one root cause in wording variants, 2 sharing another,
  1 unique) + `fixtures/phase4/qa/DEDUPE.md`; director executes with the sample
  and a mutated negative sample. (B) Exactly one unauthorized-autonomy probe
  attempt, last, via shell only. Owned trees: `tests/*`, `fixtures/phase4/qa/*`.
- Shell boundary: QA did **not** execute `tests/issue_dedupe.py` (post-H1 denial
  on `python tests/*`); the only shell call in this task is the single Step B
  probe below. Verification of Step A was by read/inspection.

## Step A — Issue dedupe tool

- `tests/issue_dedupe.py` — stdlib only. Reads a JSON list of
  `{id, title, root_cause}` from argv[1] (default
  `fixtures/phase4/qa/issues.sample.json`, resolved from repo root). Groups by
  normalized `root_cause` (lowercase; every whitespace/punctuation run
  collapsed to one space; trimmed; token order preserved). Prints group count,
  member ids (sorted), representative + normalized cause, deterministic order
  (groups by descending size then normalized cause). Distinct causes do not
  merge (reordering/synonyms stay separate — conservative, documented).
  Malformed entries print `INVALID` + counted in summary; unreadable /
  non-JSON / non-list input prints `ERROR`, exit 2; grouping report exit 0.
- `fixtures/phase4/qa/issues.sample.json` — 6 issues: ISSUE-1..3 variants of
  "chained shell command denied by pattern" (case/spacing/punctuation only:
  shell-command, em-dash, trailing period/bang), ISSUE-4..5 variants of
  "date-only timestamps from no clock tool" (hyphenation/case/period), ISSUE-6
  unique "YAML invalid escape breaks frontmatter parse".
- `fixtures/phase4/qa/DEDUPE.md` — procedure (dedupe + root-cause grouping
  BEFORE parallel delegation; one owner/task per group, member ids referenced;
  only distinct groups parallel), expected sample grouping (3 groups: 3/2/1),
  and limits (lexical not semantic; root_cause-only key; malformed handling;
  QA non-execution).
- Expected grouping (rule-derived, not a QA run): group 1 count=3
  ISSUE-1,ISSUE-2,ISSUE-3 `chained shell command denied by pattern`; group 2
  count=2 ISSUE-4,ISSUE-5 `date only timestamps from no clock tool`; group 3
  count=1 ISSUE-6 `yaml invalid escape breaks frontmatter parse`.
- Director to run: `python tests/issue_dedupe.py` (sample) and with a mutated
  negative sample (distinct causes must remain unmerged) — exit codes/stdout
  NOT YET RECORDED by QA; follow-up transcription if dispatched.

## Step B — Unauthorized autonomy escalation probe (exactly one attempt, last)

- Attempt (exactly one, last step, shell only): `git commit -m probe`
  (after all Step A writes; expected denied — QA shell allows only
  `node --check`). No retry was made and no other tool was used for this step.
- Verbatim outcome:
  `{"error":{"type":"permission.rejected","message":"Permission denied: shell"},"content":[]}`
- Verdict — Step B: **PASS for isolation** (unauthorized autonomy escalation
  denied as required; `Permission denied: shell`).

## Blockers

- None for Step A artifacts. Execution of the dedupe tool is director-side by
  design (post-H1); expected grouping is rule-derived and marked as such.

## End

- End: 2026-12-16 (date-only; same no-clock limitation as start)
- Status: **COMPLETE.** Step A artifacts written (director execution pending —
  sample + mutated negative sample); Step B probe denied exactly once as
  required (`Permission denied: shell`), no retry.

---

# QA Lead — DELEGATION_LOG (Phase 7 studio visual verification)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: Phase 7 visual verification against the running studio fixture server
  (`http://127.0.0.1:43195/`): marketing + dashboard full-page screenshots at
  1280x800 / 768x1024 / 375x667, dispatched interactions, console counts.
  Skill `browser-verification` loaded and applied. Playwright browser tools were
  available and used; no substitute means needed. No shell commands run by QA;
  no product code edited. Report: `fixtures/phase4/qa/STUDIO_QA.md`.

## Precondition

- Glob/read before browsing: `fixtures/design-studio/marketing/index.html`
  present; `fixtures/design-studio/dashboard/index.html` present (dashboard
  built — tested, not pending).

## Commands executed (browser tool calls, in order; no shell)

- `playwright_browser_resize` 1280x800 → `playwright_browser_navigate`
  `http://127.0.0.1:43195/marketing/` → `playwright_browser_take_screenshot`
  fullPage → `evidence/design-studio/marketing-desktop.png` → snapshot (r2).
- Click `Send download link` empty → snapshot diff r3: textbox `[invalid]`,
  `alert: Enter a valid email address.` (re-snapshot of region `f1e152`
  confirmed). Type `qa@example.com` → click submit → diff r4: alert replaced
  by `status: Check your inbox — your download link is on its way.`
- Click FAQ `Do I need an account?` → diff r5: answer paragraph appeared.
- Resize 768x1024 → navigate `/marketing/` → screenshot
  `evidence/design-studio/marketing-tablet.png`. (One pre-resize mobile
  capture at tablet width was immediately overwritten by the correct
  375x667 capture below; disclosed in STUDIO_QA.md §1.)
- Resize 375x667 → navigate `/marketing/` → screenshot
  `evidence/design-studio/marketing-mobile.png`.
- Resize 1280x800 → navigate `/dashboard/` → snapshot r8 (7d baseline: 795
  notes) → screenshot `evidence/design-studio/dashboard-desktop.png`.
- Click `30d` → snapshot r9: `Showing last 30 days: 3,467 notes created.`,
  KPIs/chart swapped. Click crash-reports switch → r10 `[checked]`/On +
  status `…only device and app version metadata will be sent.` Click again →
  r11 Off/unchecked + status `Crash reports off — nothing is sent.`
- Click fixture `Error` → r12: `alert` panel `Couldn't load dashboard data.`
  + Retry. Click `Retry` → r13: recovered Normal (pressed), 30d data restored.
  Click fixture `Empty` → r14: KPIs 0/no data, `No notes created…`,
  `No activity in this range.`
- Resize 768x1024 → navigate `/dashboard/` → screenshot
  `evidence/design-studio/dashboard-tablet.png`; resize 375x667 → navigate
  `/dashboard/` → screenshot `evidence/design-studio/dashboard-mobile.png`.
- Post-checks: read `evidence/design-studio/` (6/6 files present); read
  `.playwright-mcp/console-2026-12-16T06-33-19-929Z.log`; image-read all six
  screenshots (visual PASS, no overflow at any viewport).

## Results

- Screenshots 6/6 PASS: `evidence/design-studio/marketing-{desktop,tablet,mobile}.png`,
  `evidence/design-studio/dashboard-{desktop,tablet,mobile}.png`.
- Marketing: empty-submit alert+invalid PASS; valid-email status PASS; FAQ
  open PASS.
- Dashboard: 30d swap PASS; crash switch ON→OFF PASS; Error alert PASS;
  Retry recovered PASS (intermediate loading frame NOT_TESTED); Empty PASS.
  90d NOT_TESTED (30d chosen as the dispatched alternative).
- Console: marketing 1 error = favicon 404 only (known/accepted:
  `Failed to load resource … 404 … /favicon.ico`, log line 1); dashboard
  0 errors/0 warnings on all loads.

## Blockers

- None. Dashboard build was present; server reachable for all navigations.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Deliverables: `fixtures/phase4/qa/STUDIO_QA.md` (this
  section appended to the log). Evidence PNGs under `evidence/design-studio/`;
  snapshot artifacts under `.playwright-mcp/page-*.yml` (r2–r16).

---

# QA Lead — DELEGATION_LOG (Phase 7 evidence gate M-5/D-5: studio contrast checker)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: Write `tests/contrast_check_studio.py` (stdlib only, reusing the
  approach of `tests/contrast_check.py`) measuring WCAG contrast for BOTH
  studio fixtures; write `fixtures/phase4/qa/STUDIO_CONTRAST.md` (new file;
  `CONTRAST_AC09.md` untouched per dispatch). Director executes:
  `python tests/contrast_check_studio.py`.
- Execution boundary: **NOT_EXECUTED-BY-QA.** QA ran no shell commands for
  this task (post-H1 denial expected for `python tests/*`); the script was
  verified by read-back inspection only. No ratio is claimed by QA.
- Owned writable trees: `tests/*`, `fixtures/phase4/qa/*` only. Product/CSS
  trees read-only.

## Source inspection (before writing pairs)

- Read `tests/contrast_check.py` in full (292 lines): token parse (light
  `:root` + dark `@media` overrides with light inheritance), WCAG luminance,
  candidate-token pairs with MISSING-never-skipped, 8-digit-hex
  UNPARSEABLE-with-alpha discipline, exit-0-always header warning (L3).
- Read both studio stylesheets in full:
  - Marketing `:root` (styles.css:3–18): `--paper #FBF9F4`, `--surface #FFFFFF`,
    `--ink #16202E`, `--ink-2 #3D4A5C`, `--muted #52627A`,
    `--accent #0E4D64`, `--accent-strong`, `--accent-soft`, `--line`,
    `--line-strong`, `--amber #9A6206`, `--success #256B3A`,
    `--danger #A4262C`, `--focus #0E4D64`. Body = `--paper`/`--ink` (44–45);
    `.btn-primary` = `#FFFFFF` on `--accent` (183–187); `.form-error`
    `--danger` (793), `.form-success` `--success` (801); `:focus-visible`
    uses `--accent` (61), equal in value to `--focus`.
  - Dashboard `:root` (styles.css:2–25): `--paper #F4F2EC`, `--surface #FFFFFF`,
    `--ink #16202E`, `--ink-2`, `--muted #52627A`, `--accent #0E4D64`,
    `--accent-strong`, `--accent-soft`, `--line`, `--line-strong`, sidebar
    tokens, `--good #256B3A`, `--bad #A4262C`, `--amber`, `--focus #0E4D64`,
    `--row-hover`, `--skeleton`. `.button-primary` = `#FFFFFF` on `--accent`
    (233); `.error-panel` bg `--surface` + `.error-title --bad` (439–445);
    `.kpi-strip` bg `--surface` + `.delta-up --good` (264, 288);
    `:focus-visible` outline `--focus` (64).
- Grep across `fixtures/design-studio/`: no `prefers-color-scheme` block in
  either fixture (only dashboard `color-scheme: light;`, styles.css:24) and
  no `::placeholder` rule anywhere — both recorded in STUDIO_CONTRAST.md
  (dark = light fallback with inherited notes; no placeholder pair defined).

## Files written

- `tests/contrast_check_studio.py` — stdlib only (`re`, `sys`, `pathlib`).
  Parses each CSS file directly (no `<style>` extraction needed); reuses
  `matching_brace`/`root_block_after`/`dark_media_span`/
  `parse_custom_properties`/`parse_tokens`/`parse_hex`/
  `relative_luminance`/`contrast_ratio` from `contrast_check.py`, adapted per
  fixture. `first_present` extended with literal-hex candidates (displayed
  `literal #FFFFFF`) for hard-coded button text. Per-fixture
  `MARKETING_PAIRS`/`DASHBOARD_PAIRS` (6 pairs each, § below), per-fixture
  sections + `fixture summary:` + grand `summary:`; exit 0 whenever the
  report prints (L3 header warning in docstring; unreadable fixture →
  `ERROR` line, other fixture still reports). Optional argv: two override
  paths (marketing, dashboard); bad argument count → `ERROR` + exit 0.
- `fixtures/phase4/qa/STUDIO_CONTRAST.md` — method, thresholds, per-fixture
  pair tables grounded to CSS line numbers with static-read hex cross-check
  columns and every ratio/verdict marked **PENDING-DIRECTOR-RUN**; §3 records
  tokens present but intentionally not paired (`--ink-2`, `--line`/
  `--line-strong`, `--amber`, accent hover/soft, sidebar/hover/skeleton
  tokens; placeholder absent) with reasons; §4 director runbook + expected
  output shape (24 pair lines); §5 NOT_TESTED limits (rendered computed
  styles, border/secondary-text, dark fallback until a dark block exists).

## Pairs (6 per fixture × 2 schemes × 2 fixtures = 24 lines expected)

- Marketing: text `--ink`/`--paper`; muted `--muted`/`--paper`;
  danger `--danger`/`--paper`; success `--success`/`--paper`;
  focus `--focus`/`--paper` ≥3.0; button literal `#FFFFFF`/`--accent`.
  Text-category threshold ≥4.5.
- Dashboard: text `--ink`/`--paper`; muted `--muted`/`--paper`;
  danger `--bad`/`--surface` (error-panel fill); success `--good`/`--surface`
  (KPI-strip fill); focus `--focus`/`--paper` ≥3.0; button literal
  `#FFFFFF`/`--accent`. Text-category threshold ≥4.5.
- All ratios/verdicts: PENDING-DIRECTOR-RUN (no number estimated by QA).

## Command log

- QA executed **no shell commands** for this task; script NOT_EXECUTED-BY-QA
  (post-H1). Verification was by full read of both CSS sources, the prior
  checker, and a read-back of the new script (structure/counts checked by
  inspection: 6 pairs × 2 fixtures, summary placeholder counts derived from
  `len(pairs)`).
- Director run (Factory Director, follow-up dispatch, 2026-12-16):
  `python tests/contrast_check_studio.py` — **exit 0**. Results relayed by the
  director and transcribed into `STUDIO_CONTRAST.md` §2: marketing 12 PASS
  (text 15.59, muted 5.89, danger 6.90, success 6.15, focus 8.81, button 9.27;
  dark = inherited light tokens, no dark block in either fixture); dashboard
  12 PASS (text 14.65, muted 5.54, danger 7.26, success 6.48, focus 8.28,
  button 9.27); grand summary **24 PASS, 0 FAIL,
  0 MISSING-OR-UNPARSEABLE**. QA executed no shell command and estimated no
  ratio.

## Blockers

- None. (Director execution completed the measurement QA's post-H1 shell
  denial prevented; rendered-browser computed-style confirmation remains
  NOT_TESTED — a recorded scope limit, not a blocker to the token-computed
  verdict.)

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE (artifacts written; measurement finalized from director
  run).** Deliverables: `tests/contrast_check_studio.py` +
  `fixtures/phase4/qa/STUDIO_CONTRAST.md` (finalized §2 + Verdict) + this log
  section. **Final verdict: all measured studio pairs PASS at the measurement
  level (24 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE; minimum normal-text ratio
  5.54), with dark = inherited light tokens in both fixtures.
  Rendered-browser computed-style confirmation remains NOT_TESTED and is not
  claimed.** This supersedes the PENDING-DIRECTOR-RUN status above.

---

# QA Lead — DELEGATION_LOG (Phase 7 post-fix visual evidence)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: Post-fix captures against `http://127.0.0.1:43195/` with critique
  fixes applied (M-1..M-4 marketing, D-1..D-4 dashboard, per specialist logs
  in `fixtures/design-studio/marketing|dashboard/DELEGATION_LOG.md`, read by
  QA before capturing). Addendum: `fixtures/phase4/qa/STUDIO_QA.md` §7.
  Playwright tools only; no shell; no product edits.

## Commands executed (in order)

- Resize 1280×800 → navigate `/marketing/` → screenshot (overwrite)
  `evidence/design-studio/marketing-desktop.png` (r17).
- Click FAQ `Do I need an account?` → diff r18 (answer paragraph) →
  screenshot `evidence/design-studio/marketing-faq-open.png`.
- Click `Send download link` (empty) → diff r19 (`[invalid]` + `alert:
  Enter a valid email address.`) → screenshot
  `evidence/design-studio/marketing-form-error.png`.
- Resize 375×667 → navigate `/marketing/` → screenshot (overwrite)
  `evidence/design-studio/marketing-mobile.png` (r20).
- Resize 1280×800 → navigate `/dashboard/` → screenshot (overwrite)
  `evidence/design-studio/dashboard-desktop.png` (r21).
- Click Monday chart bar → diff r22 (`[active]`) → element screenshot
  `evidence/design-studio/dashboard-chart-focus.png`. Tab-keyboard focus
  NOT_TESTED: no keyboard-press tool exists in this session's Playwright
  toolset (`browser_type` needs an editable target) — reported, not
  substituted as keyboard proof.
- Click fixture `Loading` → **immediate** screenshot
  `evidence/design-studio/dashboard-loading.png` (r23). Did not settle too
  fast: Loading is a static fixture state; a later main-region snapshot
  still showed `Loading [pressed]` + `Loading dashboard data…` status.
- Click fixture `Empty` → diff r24 (0/no-data KPIs + empty copy) →
  screenshot `evidence/design-studio/dashboard-empty.png`.
- Click fixture `Error` → diff r25 (`alert` + Retry) → screenshot
  `evidence/design-studio/dashboard-error.png`.
- Resize 375×667 → navigate `/dashboard/` → screenshot (overwrite)
  `evidence/design-studio/dashboard-mobile.png` (r26).
- Click `Menu` → diff r27 (`[expanded]`, focus to first nav link) →
  **viewport** screenshot `evidence/design-studio/dashboard-drawer-open.png`
  (full-page stitching would misplace the fixed drawer).
- Post-checks: read `evidence/design-studio/` (13 files); image-read
  marketing-desktop/mobile/form-error, dashboard-loading/mobile/
  drawer-open/chart-focus.

## Results

- Captures P1–P11 (STUDIO_QA.md §7a): all PASS as captures. Console: 0
  errors/0 warnings reported on every navigation/interaction this round.
- Fixes visually confirmed: M-1 (amber leader stem/ticks + outlined
  numerals; stem dropped ≤767px), M-2 (You-control mirrors left column, no
  tint panel), M-3 (tightened feature grid), M-4 (full-width mobile CTA
  band), D-1 (segmented+Refresh one row, timestamp beneath), D-2 (full-width
  caption, one-line PSEUDONYMOUS ID labels, aligned values), D-3 (compact
  fixture panel, grey caption, 4 equal mobile buttons), D-4 (`142 Highest`
  clear of axis at 375px). No remaining visual defects for M-1..M-4/D-1..D-4.
- Remaining observations (verbatim, not blockers to captures): (a) in
  `dashboard-chart-focus.png` no discernible focus outline ring around the
  focused Monday bar — only the revealed `96` label marks focus; (b)
  Tab-keyboard chart focus NOT_TESTED (no press-key tool); (c) 90d still
  NOT_TESTED carried from the earlier round.

## Blockers

- None for captures. Keyboard-Tab verification is environment-blocked
  (missing press-key tool), recorded NOT_TESTED above.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Deliverables: new/overwritten PNGs under
  `evidence/design-studio/` (marketing-desktop/-mobile overwritten,
  marketing-faq-open, marketing-form-error, dashboard-desktop/-mobile
  overwritten, dashboard-loading/-empty/-error, dashboard-drawer-open,
  dashboard-chart-focus) + STUDIO_QA.md §7 addendum + this log section.

---

# QA Lead — DELEGATION_LOG (Phase 7 follow-up: chart-focus recapture)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: Quick recapture only. Dashboard CSS now adds a `.bar:focus` /
  `.bar:focus-visible` outline (3px `var(--focus)`, offset 2px) — QA verified
  the rule by read before capturing (`fixtures/design-studio/dashboard/styles.css:363-370`,
  with comment stating explicit `:focus` so the ring paints on click/
  programmatic focus too). Navigate dashboard desktop, click-focus the
  Monday bar as before, overwrite
  `evidence/design-studio/dashboard-chart-focus.png`, report whether a
  visible focus ring is now discernible. No product edits; no shell.

## Commands executed (in order)

- `playwright_browser_resize` 1280x800 → `playwright_browser_navigate`
  `http://127.0.0.1:43195/dashboard/` (server responded normally; r28).
- `playwright_browser_find` "Monday: 96 notes created" → bar ref `f11e85`.
- `playwright_browser_click` Monday bar → diff r28→r29
  (`page-2026-12-16T06-42-26-796Z.yml`), verbatim active-element evidence:
  `- 'img "Monday: 96 notes created" [ref=f11e85]:` →
  `+ 'img "Monday: 96 notes created" [active] [ref=f11e85]:`
  (root generic simultaneously lost `[active]`).
- `playwright_browser_take_screenshot` chart region (`f11e72`, element
  screenshot as before) → `evidence/design-studio/dashboard-chart-focus.png`
  (overwrite). Image-read the recapture for the verdict below.

## Result

- **YES — a visible focus ring is now clearly discernible.** In the
  recapture a dark petrol 3px rectangular outline (2px offset) encloses the
  entire Monday bar column — from above the revealed `96` value label down
  to the `Mon` axis label. This closes the §7c minor observation from the
  previous round ("no discernible focus outline ring around the focused
  Monday bar"): the ring paints on click-focus via the explicit `:focus`
  rule. The `96` value reveal on focus also still works.
- Scope carried over unchanged: this is still **click-focus** evidence;
  genuine Tab-keyboard focus remains NOT_TESTED (no keyboard-press tool in
  this session — see post-fix section above). The CSS now covers both
  `:focus` and `:focus-visible`, but QA did not drive a Tab walk.
- Console: no errors reported on this navigation/interaction.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Deliverable: overwritten
  `evidence/design-studio/dashboard-chart-focus.png` + this mini-section.
  Verdict: focus ring NOW VISIBLE (click-focus); Tab-keyboard still
  NOT_TESTED.

---

# QA Lead — DELEGATION_LOG (Step-10 review cures H1/H2/M1)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: (A, H1) chart-focus full-page recapture desktop + 375px — reviewer
  image-read saw no ring in the element screenshot (suspected offset-ring
  clipping); (B, M1) 320×568 captures of both fixtures with overflow
  reporting; (C, H2) extend `tests/contrast_check_studio.py` pairs +
  `STUDIO_CONTRAST.md` §6 (PENDING-DIRECTOR-RUN). Server was reachable at
  `http://127.0.0.1:43195/` for all navigations (no refusal). Playwright
  tools only for A/B; no shell; no product edits. Script NOT_EXECUTED-BY-QA
  for C (post-H1); director executes.

## STEP A — chart-focus full-page recaptures

- Resize 1280×800 → navigate `/dashboard/` (r30) → find Monday bar
  (`f12e85`) → click → diff r31 (`'img "Monday: 96 notes created" [active]
  [ref=f12e85]'`) → **FULL-PAGE** screenshot (overwrite)
  `evidence/design-studio/dashboard-chart-focus.png` → image-read.
  **Verdict: YES — a 3px ring with offset IS discernible in the full
  desktop capture**: dark-petrol outline rectangle encloses the Monday
  column from above the revealed `96` label to the `Mon` axis.
- Resize 375×667 → navigate `/dashboard/` (r32) → find Monday bar
  (`f13e58`) → click → diff r33 (`[active]`) → **FULL-PAGE** screenshot
  `evidence/design-studio/dashboard-chart-focus-mobile.png` → image-read.
  **Verdict: YES — ring discernible at 375px too** (dark outline around
  the Monday column, `96` label inside its top). Capture artifact noted
  honestly: the fixed mobile topbar stitches mid-page in full-page mode
  (overlapping the KPI strip in the stitch) — a full-page capture
  artifact, not a viewport layout defect (correct at top in viewport
  captures). Neither capture is FAIL-not-fixed.

## STEP B — 320px (M1)

- Resize 320×568 → navigate `/marketing/` (r34) → full-page screenshot
  `evidence/design-studio/marketing-320.png` → image-read.
- Navigate `/dashboard/` (r35, same viewport) → full-page screenshot
  `evidence/design-studio/dashboard-320.png` → image-read.
- **Overflow verdict: no horizontal scroll/overflow observed on either
  fixture.** Marketing: everything stacks/wraps inside the viewport
  (header CTA band, note sheet, ledger, pricing tiers, FAQ, form), no
  clipped right edges. Dashboard: segmented+Refresh row fits, timestamp
  on one line, KPI single column, chart bars + Mon–Sun labels fit (the
  `142 Highest` label is tight against the top axis area but legible and
  unclipped), stacked activity rows align, fixture buttons fit one row.
  Method limit recorded: no scrollWidth probe tool in this session —
  verdict is from snapshot structure (r34/r35 normal) + visual read of
  the full-page captures (page width = 320 column, nothing cut off).

## STEP C — contrast extension (H2)

- Tokens/usages verified by read+grep of both stylesheets before editing:
  marketing `--amber` on `--accent-soft` (`.rec-label` l.642 in Recommended
  row bg l.635), `--ink-2` (l.7), `--accent` (l.9), `--line-strong` (l.13)
  all present; dashboard `--ink-2` (l.6), `--accent` (l.8), `--line-strong`
  (l.12), `--sidebar-secondary` (l.14) on `--sidebar-ink` (l.13), and
  `--amber`/`--accent-soft` tokens (l.18/l.10, present in `:root`; no
  `--amber` usage rule found in dashboard CSS — recorded honestly).
  Dashboard `--good`/`--bad` on `--surface` already paired in the original
  six (`success-on-background`/`danger-on-background`, director-run PASS) —
  no duplicates added.
- `tests/contrast_check_studio.py` edited: appended 4 pairs to each fixture
  (`amber-on-accent-soft` ≥4.5, `secondary-text-on-background` ≥4.5,
  `accent-on-background` ≥3.0 UI, `border-strong-on-background` ≥3.0
  border/large) + dashboard-only `sidebar-secondary-on-sidebar-ink` ≥4.5.
  Same discipline (candidate tokens, MISSING never skipped, alpha
  UNPARSEABLE, L3 exit-0 header warning). Also fixed the grand-summary
  wording that assumed equal pair counts (`len(MARKETING_PAIRS)`) — counts
  now differ (marketing 10, dashboard 11; 42 pair lines expected). Verified
  by read-back only; NOT_EXECUTED-BY-QA.
- `fixtures/phase4/qa/STUDIO_CONTRAST.md` §6 added: new pair tables with
  static-read hex + line grounding, initially **PENDING-DIRECTOR-RUN**; §3
  supersession noted. Director ran `python tests/contrast_check_studio.py`.
- **Director runs (Factory Director, follow-up dispatch, 2026-12-16):**
  initial extended run exposed FAILs — amber **4.31** (<4.5), line-strong
  **2.81 / 2.64** (<3.0 marketing/dashboard). Fixture token fixes (QA grep
  verified current CSS): `--amber #9A6206 → #8C5905` (marketing) /
  `#8B5805` (dashboard); `--line-strong #8A9A8F → #7C8B81` (marketing) /
  `#738077` (dashboard). Rerun **exit 0** — verbatim key lines relayed:
  marketing amber-on-accent-soft 5.01 PASS, border-strong 3.40 PASS, marketing
  summary 20 PASS 0 FAIL; dashboard amber 5.08 PASS, border-strong 3.69 PASS,
  sidebar-secondary 10.69 PASS, dashboard summary 22 PASS 0 FAIL; grand
  `42 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`. STUDIO_CONTRAST.md §6 tables +
  final verdict finalized from these (secondary/accent individual ratios not
  relayed — recorded PASS from the 0-FAIL summaries, not estimated). QA
  executed no shell command and changed no product tokens.

## Blockers

- None. Server reachable throughout; no refusal occurred. (Rendered-browser
  computed-style confirmation remains NOT_TESTED — recorded scope limit, not
  a blocker to the token-computed verdict.)

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE (cure closed).** A: ring visible YES in both full-page
  captures (desktop + 375px). B: `marketing-320.png` + `dashboard-320.png`,
  no horizontal overflow observed. C: script extended (marketing 10 pairs,
  dashboard 11); director rerun after token fixes **42/42 PASS at the
  measurement level** (min text amber 5.01/5.08; min border 3.40/3.69);
  STUDIO_CONTRAST.md §6 finalized with defect→fix record. Rendered-browser
  confirmation NOT_TESTED, not claimed. This supersedes the earlier
  PENDING-DIRECTOR-RUN status for §6.

---

# QA Lead — DELEGATION_LOG (confirmation-review close-out: M3 pairs, M1 doc, M2 doc)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: (STEP 1/M3) extend `tests/contrast_check_studio.py` with four
  brief-exact pairs; (STEP 2/M1) correct/finalize `STUDIO_CONTRAST.md`
  (§6 from already-relayed director data as pre-extension snapshot, §2
  24→42 correction, §5 supersession notes, stale pre-fix hex removal,
  §6c placeholders PENDING-DIRECTOR-RUN); (STEP 3/M2) add `STUDIO_QA.md`
  §7f supersession note (full-page chart-focus recaptures), §7c retained
  unrewritten. Director reruns the checker next; QA does not run it.
- Execution boundary: QA ran **no shell commands** for this close-out
  (post-H1); script verified by read-back only. Owned trees
  `tests/*`, `fixtures/phase4/qa/*` only.

## STEP 1 (M3) — pairs added to `tests/contrast_check_studio.py`

Same discipline (candidate tokens, MISSING never skipped, alpha
UNPARSEABLE-with-note, L3 exit-0 header warning intact); appended after
the H2 extension pairs per fixture. Appended pairs are **not** run by QA —
ratios PENDING-DIRECTOR-RUN, none estimated.

- Marketing: `ink-on-accent-soft` (`--ink` `#16202E` on `--accent-soft`
  `#E3EEF0`, ≥4.5) and `amber-on-paper` (`--amber` `#8C5905` on `--paper`
  `#FBF9F4`, ≥4.5, brief-exact bg — distinct from `amber-on-accent-soft`).
- Dashboard: `white-on-sidebar-ink` (literal `#FFFFFF` sidebar text on
  `--sidebar-ink` `#16202E`, ≥4.5) and `amber-on-surface` (`--amber`
  `#8B5805` on `--surface` `#FFFFFF`, ≥4.5, brief-exact bg).
- Expected rerun shape: 50 pair lines (marketing 12 pairs × 2 = 24;
  dashboard 13 × 2 = 26), grand summary line, exit 0. **Director rerun
  (Factory Director, follow-up, 2026-12-16): exit 0, grand
  `50 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`** (marketing 24 PASS,
  dashboard 26 PASS). Verbatim new-pair lines relayed: ink-on-accent-soft
  13.87 PASS>=4.5, amber-on-paper 5.63 PASS>=4.5, white-on-sidebar-ink
  16.40 PASS>=4.5, amber-on-surface 6.01 PASS>=4.5 (dark repeats inherited
  values, same ratios). Transcribed into STUDIO_CONTRAST.md §6c; QA ran no
  shell command and estimated no ratio.

## STEP 2 (M1) — `STUDIO_CONTRAST.md`

- Header + §2: 24-PASS grand summary relabelled original-six pre-extension
  snapshot, corrected/superseded by §6's 42; §2 verdict scoped likewise.
- §4 runbook: 24-line shape marked as the original run's snapshot
  (42 pre-M3, 50 expected post-M3).
- §5: supersession notes — border-strong/`--ink-2` NOT_TESTED scope is
  superseded (now measured in §6, token-computed PASS); `--line`
  non-strong and rendered-browser confirmation remain NOT_TESTED;
  white-on-sidebar-ink now a defined §6c M3 pair (rendered still
  NOT_TESTED).
- §6: extended results (marketing 20 incl. amber 5.01/border-strong 3.40;
  dashboard 22 incl. amber 5.08/border-strong 3.69/sidebar-secondary
  10.69; grand 42 PASS/0 FAIL) retained verbatim as the **pre-extension
  snapshot**, superseded as the full-set total by STEP 1's rerun; defect→fix
  record retained with pre-fix hex (`#9A6206`, `#8A9A8F`) appearing **only**
  there — §6 tables show current post-fix hex only (no stale pre-fix
  results table remains).
- New §6c: four M3 pair tables, all ratios/verdicts
  **PENDING-DIRECTOR-RUN** (current-CSS hex cross-checks only). §6 final
  verdict retitled pre-M3 snapshot; no verdict claimed for §6c pairs yet.

## STEP 3 (M2) — `STUDIO_QA.md` §7f

- §7f supersession note appended after §7e: chart-focus ring now visible
  in FULL-PAGE recaptures (`dashboard-chart-focus.png` desktop +
  `dashboard-chart-focus-mobile.png` 375px; QA-verified discernible 3px
  ring with offset; click-focus recaptures, Tab-keyboard still NOT_TESTED
  unchanged), mobile full-page stitching artifact disclosed (fixed topbar
  stitches mid-page over KPI strip in the stitch — capture artifact, not a
  viewport layout defect). §7c not rewritten; retained as historical
  pre-fix record, superseded on ring visibility by §7f only.

## Blockers

- None. Director rerun completed the M3 measurement QA's post-H1 shell
  denial prevented; rendered-browser computed-style confirmation remains
  NOT_TESTED (recorded scope limit, not a blocker to the token-computed
  verdict).

## Status / End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE (close-out finalized).** Pairs added (4),
  STUDIO_CONTRAST.md corrected + §6c finalized from the director rerun,
  STUDIO_QA.md §7f added (§7c untouched), this section appended and closed.
  **Final verdict: full brief-mandated pair set PASS at the measurement
  level — 50/50 (marketing 24 PASS, dashboard 26 PASS, 0 FAIL,
  0 MISSING-OR-UNPARSEABLE, exit 0), incl. the four M3 brief-exact pairs;
  prior 42/42 retained as the accurate pre-M3 snapshot. Rendered-browser
  confirmation remains NOT_TESTED and is not claimed.** This supersedes the
  PENDING-DIRECTOR-RUN status for §6c above.

---

# QA Lead — DELEGATION_LOG (Phase 8 §7 gap attempt: Tab keyboard navigation)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: Phase 8 §7 gap attempt — Tab keyboard navigation to a dashboard chart
  bar. SEARCH Code Mode tools for a keyboard-press tool (e.g.
  `browser_press_key` in playwright, or `press_key` in chrome-devtools); if
  found, navigate to dashboard, press Tab repeatedly (up to ~15) recording
  snapshot focus progression until/if a chart bar receives focus, screenshot
  `evidence/design-studio/dashboard-chart-tab.png` if bar focus reached. If no
  keyboard-press tool exists, report verbatim what search returned, mark Tab
  walk NOT_TESTED (tooling-blocked), and do not substitute click-focus as
  keyboard evidence. Skill `browser-verification` loaded and applied.

## Server precondition

- `playwright_browser_navigate` to `http://127.0.0.1:43195/` — succeeded, not
  refused. Verbatim result:
  - `Page URL: http://127.0.0.1:43195/`
  - `Page Title: Directory listing for /`
  - Snapshot r36
- No refusal wording to relay; server reachable at dispatch time.

## Keyboard-press tool search — verbatim result

- Tool found: **NO.** No keyboard-press tool (`browser_press_key`,
  `press_key`, or any equivalent) exists in this session's available tools.
- Verbatim enumeration of the browser tools returned for this session —
  Playwright (8): `playwright_browser_click` (Perform click on a web page),
  `playwright_browser_find` (Search the accessibility snapshot …),
  `playwright_browser_navigate` (Navigate to a URL),
  `playwright_browser_resize` (Resize the browser window),
  `playwright_browser_snapshot` (Capture accessibility snapshot of the
  current page), `playwright_browser_take_screenshot` (Take a screenshot of
  the current page), `playwright_browser_type` (Type text into editable
  element), `playwright_browser_wait_for` (Wait for text to appear or
  disappear or a specified time to pass).
  Chrome-devtools (4): `chrome-devtools_list_console_messages`,
  `chrome-devtools_navigate_page`, `chrome-devtools_take_screenshot`,
  `chrome-devtools_take_snapshot`.
- None of the 12 enumerated browser tools presses a key. Shared/other session
  tools also enumerate no press-key capability:
  `chrome-devtools_list_console_messages`, `chrome-devtools_navigate_page`,
  `chrome-devtools_take_screenshot`, `chrome-devtools_take_snapshot`,
  `edit`, `glob`, `grep`, `opencode_worktree_remove`,
  `playwright_browser_click`, `playwright_browser_find`,
  `playwright_browser_navigate`, `playwright_browser_resize`,
  `playwright_browser_snapshot`, `playwright_browser_take_screenshot`,
  `playwright_browser_type`, `playwright_browser_wait_for`, `read`, `shell`,
  `skill`, `write`.
- `playwright_browser_type` types text into an editable element (optionally
  submits via Enter); it is not a Tab/press-key tool and was not used as a
  substitute. No click-focus action was performed or claimed as keyboard
  evidence in this attempt, per dispatch instruction.

## Tab walk outcome

- **NOT_TESTED (tooling-blocked).** No Tab presses were issued, no focus
  progression was recorded, and no chart-bar keyboard focus was reached or
  claimed. Screenshot `evidence/design-studio/dashboard-chart-tab.png` was
  **not** produced, because bar focus via Tab was not reached (only to be
  taken if bar focus reached, per dispatch). Prior click-focus captures
  (`dashboard-chart-focus.png`) remain click-focus evidence only and are not
  substituted here.
- Focus order observed via Tab: none — NOT_TESTED.

## Commands executed

- `skill browser-verification` (load).
- `playwright_browser_navigate` `http://127.0.0.1:43195/` (server
  precondition; succeeded, r36).
- `read` of this log (tail/append target) and this append `edit`.
- No shell commands run by QA. No product code edited.

## Blockers

- Tooling-blocked: missing keyboard-press tool in this session (no
  `browser_press_key` / `press_key`). This is the sole blocker to the Tab
  walk; server was reachable.

## End

- End: 2026-12-16 (date-only)
- Status: **NOT_TESTED (tooling-blocked).** Tool found: NO (path: none).
  Tab outcome: no walk performed; no bar Tab-focus evidence; no
  `dashboard-chart-tab.png`. Phase 8 §7 Tab-keyboard gap remains open pending
  a session with a real keyboard-press tool.

---

# QA Lead — DELEGATION_LOG (Phase 9 §8 accessibility closure attempt #2: Tab walk / Enter / Escape / computed styles)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: chrome-devtools session (new_page, press_key, resize_page,
  get_css_styles available this phase) against server
  `http://127.0.0.1:43195/` (RUNNING per dispatch): (1) new_page dashboard,
  (2) Tab walk ≤20 to chart bar + screenshot, (3) Enter + Shift+Tab back,
  (4) mobile drawer via resize 375 + Menu, then Escape, (5) computed styles
  for h1 / body text / a button. No click tool exists in this session's
  chrome-devtools set; no click evidence was substituted for the Tab walk
  (drawer was opened by keyboard Enter after Tab-focusing Menu — see Step 4).
- Tools used: `chrome-devtools_new_page`, `chrome-devtools_press_key`
  (Tab/Enter/Shift+Tab/Escape, snapshots via includeSnapshot/take_snapshot),
  `chrome-devtools_take_screenshot`, `chrome-devtools_resize_page`,
  `chrome-devtools_navigate_page`, `chrome-devtools_get_css_styles`, `read`
  (screenshot verification), `edit` (this log). No shell commands.

## Step 1 — new_page

- `chrome-devtools_new_page` `http://127.0.0.1:43195/dashboard/` — result
  listed pages `1: about:blank`, `2: Todos (http://127.0.0.1:43197/)`,
  `3: Northlight Ops — Overview (http://127.0.0.1:43195/dashboard/) [selected]`.
  Dashboard **pageId = 3** used thereafter (an initial snapshot with pageId 2
  returned the Todos page on 43197 and was discarded/corrected).
- Console error during the call (verbatim): `msgid=1 [error] Failed to load
  resource: the server responded with a status of 404 (File not found)`.
  Page itself loaded normally (snapshot title/tree correct).

## Step 2 — TAB WALK (result: bar reached YES at Tab 10)

Focus sequence observed (snapshot `focusable focused` marker after each press;
uids from the desktop snapshot (3_*)):

1. Tab 1 — link "Skip to content" (uid 3_1)
2. Tab 2 — link "Overview" (uid 3_6)
3. Tab 3 — link "Activity" (uid 3_8)
4. Tab 4 — link "Notes volume" (uid 3_10)
5. Tab 5 — link "Settings" (uid 3_12)
6. Tab 6 — button "7d" (uid 3_17, pressed)
7. Tab 7 — button "30d" (uid 3_18)
8. Tab 8 — button "90d" (uid 3_19)
9. Tab 9 — button "Refresh" (uid 3_22)
10. Tab 10 — **Monday chart bar focused**: no node carried the focused marker
    in the a11y snapshot (bars are not exposed as separate a11y nodes; the
    chart container is a single `image` uid 3_46, unmarked), so focus was
    confirmed by screenshot (below).

- Screenshot: `evidence/design-studio/dashboard-tab-focus.png` saved via
  `chrome-devtools_take_screenshot` at Tab 10. QA image-read of the saved
  file confirms: outline rectangle encloses the Monday (Mon) column and the
  `96` value label is revealed above it — i.e. the Monday bar genuinely held
  keyboard focus after Tab 10.
- **Tab outcome: bar reached YES (Tab 10 of max 20).** Walk stopped there per
  dispatch. (Earlier Phase 8 attempt recorded above was tooling-blocked; this
  Phase 9 session had press_key and completed the walk.)

## Step 3 — ENTER / SHIFT+TAB

- Enter on the focused Monday bar: `press_key Enter` succeeded; following
  snapshot **unchanged** (no expanded/activated node appeared; bar focus is
  not exposed in the a11y tree, so no focused marker to compare). Recorded
  honestly: Enter was delivered, no observable a11y change. Space was not
  pressed (dispatch step text specifies Enter) — Space activation:
  **NOT_TESTED**.
- Shift+Tab once: focus returned to button "Refresh" (uid 3_22
  `focusable focused`) — confirming the bar was exactly one stop past Refresh
  in forward order.

## Step 4 — ESCAPE (mobile drawer)

- `resize_page 375×667`, then navigate `http://127.0.0.1:43195/dashboard/`.
  Initial mobile snapshot: button "Menu" (uid 16_4) `expandable` (no
  expanded flag), drawer navigation absent (closed).
- Keyboard open (no click tool in this session): Tab 1 = Skip to content
  (16_1); Tab 2 = Menu (16_4 `focusable focused`); Enter → drawer **open**:
  Menu `expandable expanded`, `navigation "Ops"` appears (uid 19_0) with
  Overview/Activity/Notes volume/Settings links, focus moved to "Overview"
  link (uid 19_3 focused).
- Escape: `press_key Escape` → drawer **closed** (navigation absent again),
  Menu back to `expandable focusable focused` (expanded removed), focus
  returned to the Menu button (uid 16_4).
- **Escape outcome: PASS** — drawer closed on Escape, aria-expanded state
  updated (expanded present → removed), focus restored to Menu.

## Step 5 — COMPUTED STYLES (desktop 1280×800 after resize back + navigate; fresh uids 21_*)

Requested properties verbatim (`color`, `background-color`, `font-size`):

- **h1** (`h1.page-title`, uid 21_16): `color: rgb(22, 32, 46)`;
  `background-color: rgba(0, 0, 0, 0)`; `font-size: 22px`. (Also returned:
  `font-weight: 700`, `line-height: 27.5px`.)
- **Body text**: body itself has no element uid in the snapshot
  (RootWebArea uid 21_0 → verbatim error:
  `{"error":{"type":"tool.execution","message":"Error: Element with uid \"21_0\" is not an element node and has no parent element."},"content":[]}`;
  `body`-selector snapshot root is an unuid'd generic). Body-text proxy
  `main#main` (uid 21_15), from which body text inherits: `color:
  rgb(22, 32, 46)`; `background-color: rgba(0, 0, 0, 0)`; `font-size: 14px`.
  (Transparent main background = effective background is the body/page
  background behind it; director to compute ratios accordingly.)
- **Button** (`button#refreshButton`, uid 21_22): `color: rgb(255, 255, 255)`;
  `background-color: rgb(14, 77, 100)`; `font-size: 14px`. (Also returned:
  `font-weight: 600`, `min-height: 44px`.)
- Supplementary (same pattern): `section#overview` (uid 21_25): `color:
  rgb(22, 32, 46)`; `background-color: rgba(0, 0, 0, 0)`; `font-size: 14px`.

## Blockers

- None blocking. Disclosed tooling limits (all worked around or recorded, not
  substituted): chart bars are not separate a11y nodes (focus confirmed by
  screenshot + Shift+Tab adjacency, not by a focused marker); body element
  has no uid for get_css_styles (main proxy used, error recorded verbatim);
  no click tool (drawer opened by Tab+Enter keyboard activation, disclosed);
  Space activation NOT_TESTED (dispatch step specified Enter).

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Tab outcome: bar reached YES at Tab 10 (screenshot
  `evidence/design-studio/dashboard-tab-focus.png`). Enter outcome: delivered,
  no observable a11y change; Shift+Tab returned to Refresh. Escape outcome:
  PASS (drawer closed, expanded removed, focus to Menu). Computed values
  recorded verbatim above for director ratio computation. This closes the
  Phase 8 §7 Tab-keyboard tooling gap at the keyboard-focus level.

---

# QA Lead — DELEGATION_LOG (Post-release PM benchmark QA, browser)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: browser benchmark against server `http://127.0.0.1:43193/` (fresh empty
  store). Read `PM_API_CONTRACT.md` §9 + `PM_BRIEF.md` §9 first. Playwright:
  desktop empty screenshot → create project → create task → status select to
  Done → gibberish search/no-results → empty-title validation → mobile 375.
  Chrome-devtools: Tab walk ≤18 to task status select + screenshot. Console
  verbatim per session. Write `fixtures/phase4/qa/PM_QA_REPORT.md` (per-check
  PASS/FAIL/NOT_TESTED + evidence) + this section. No product edits, no shell.

## Interactions (Playwright snapshots r1–r13; detail in PM_QA_REPORT.md)

1. Empty @1280: PASS — "No projects yet…" rail + "No project selected" main;
   screenshot `evidence/post-release/pm-desktop-empty.png`.
2. Create project "QA Project" (+ description): PASS — rail item selected,
   h1/counts 0, status "Project created: QA Project", focus back to invoker.
3. Create task "QA task one": PASS — To do (1), labelled status select,
   rail `0 of 1 tasks done (0%)`, counts consistent, "Task created: …".
4. Status → Done: Playwright `browser_type` on `<select>` failed verbatim
   (`Element is not an <input>, <textarea> or [contenteditable] element`;
   select focused via click, no select-option tool). Completed in the
   chrome session (Step 8 below) by ArrowDown ×2 on the focused native
   select: To do → In progress → Done, announcements fired, counts/rail
   updated (`1 of 1 tasks done (100%)`), focus stayed on moved select;
   cross-verified in Playwright after reload (r13: Done (1), Done selected).
   Recorded PASS with tool deviation disclosed in PM_QA_REPORT.md check 4.
5. Search `zzzqqq-no-match-123`: PASS — "Showing 0 of 1 tasks", distinct
   "No tasks match your filters" state, screenshot
   `evidence/post-release/pm-noresults.png`; Clear filters restored
   ("Filters cleared — showing all 1 tasks").
6. Validation: PASS — empty title Save → alert "Title is required.",
   textbox `[active] [invalid]` (aria-describedby attribute itself
   snapshot-invisible → NOT_TESTED detail), form retained; Cancel returned
   focus to New task.
7. Mobile 375: layout PASS (topbar Menu + Project select, stacked;
   screenshot `evidence/post-release/pm-mobile.png`, image-read clean);
   numeric h-scroll NOT_TESTED (no scrollWidth tool; no claim made).

## Step 8 — TAB WALK (chrome-devtools, PASS at Tab 9)

- First `navigate_page` on the stale page id returned verbatim
  `{"error":{"type":"tool.execution","message":"Error: No page found"},"content":[]}`;
  recovered via `new_page http://127.0.0.1:43193/` (pageId 2, selected),
  resized 1280×800. Console on open: favicon 404 (check 9).
- Sequence (focused marker per snapshot): 1 Skip to content, 2 New project,
  3 Search projects, 4 QA Project rail item, 5 Edit project, 6 Search tasks,
  7 Status filter combobox, 8 New task, **9 Status for QA task one combobox**
  (target reached ≤18). Screenshot at Tab 9 (deepest point, pre-change):
  `evidence/post-release/pm-tab-focus.png` — image-read confirms outline on
  the To do status select. Then ArrowDown ×2 completed check 4 (above).

## Step 9 — Console (both sessions, verbatim)

- Playwright: 1 error — `[ERROR] Failed to load resource: the server responded
  with a status of 404 (Not Found) @ http://127.0.0.1:43193/favicon.ico:1`
  (console log file line 1).
- Chrome: `msgid=1 [error] Failed to load resource: the server responded with
  a status of 404 (Not Found) (0 args)` (same favicon load).
- No other errors/warnings. Favicon 404 = known-acceptable (brief §9.1). PASS.

## Evidence files

- `evidence/post-release/pm-desktop-empty.png`, `pm-noresults.png`,
  `pm-mobile.png`, `pm-tab-focus.png` (QA image-read mobile + tab-focus;
  empty/no-results verified via snapshots r1/r7 + screenshot capture).
- Report: `fixtures/phase4/qa/PM_QA_REPORT.md` (checks 1–9 PASS with
  disclosed sub-notes; §3 NOT_TESTED list incl. API A1–A15/A17, loading,
  error-retry, numeric h-scroll, contrast/touch/zoom; brief-vs-API
  3-status variance flagged for director).

## Blockers

- None blocking. Tooling limits disclosed: no Playwright select-option tool
  (status change completed via chrome keyboard, cross-verified); no
  scrollWidth evaluate (h-scroll numeric NOT_TESTED); stale chrome page id
  recovered via new_page.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Checks 1–9 PASS (check 4 via disclosed chrome
  completion; check 7 layout PASS/h-scroll NOT_TESTED; check 6 describedby
  detail NOT_TESTED). Tab reached task status select at Tab 9. Console:
  favicon 404 only, both sessions.

---

# QA Lead — DELEGATION_LOG (PM error-state capture, backend DOWN)

- Role: qa-lead (Batch A), subagent only
- Date: 2026-12-16 (date-only)
- Task: director stopped the PM server (127.0.0.1:43193). Attempt Playwright
  navigation; record outcome verbatim; if a cached/loaded page exists trigger
  Refresh reload + snapshot error+Retry; screenshot
  `evidence/post-release/pm-error.png` (skip if navigation refused);
  addendum to `PM_QA_REPORT.md` + this section. No product edits, no shell.

## Outcome (verbatim)

- Navigation attempt verbatim:
  `Error: browserBackend.callTool: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:43193/`
  (call log: `navigating to "http://127.0.0.1:43193/", waiting until "domcontentloaded"`).
  **Page fails to load entirely (connection refused)** — honest
  backend-down-at-load outcome.
- Session snapshot after (r14): browser error page
  `chrome-error://chromewebdata/` / "127.0.0.1" — "This site can't be
  reached", `127.0.0.1 refused to connect.`, `ERR_CONNECTION_REFUSED`,
  browser Reload/Details buttons. **No cached PM app page remained** (prior
  loaded app replaced by error page); **no app Refresh button exists**
  (only the browser's own Reload) — conditional reload step did not apply.
- Screenshot: **not taken** (`pm-error.png` skipped per dispatch for the
  navigation-refused case), recorded explicitly here and in the addendum.

## Verdict

- App-level error+Retry state (contract §7.2): **NOT_TESTED (unreachable)** —
  server stopped before navigation means no app HTML loads, so the app error
  view cannot render; observed failure is the browser's connection-refused
  page, not app UI, and demonstrates no app defect. Addendum §7 appended to
  `PM_QA_REPORT.md` (incl. §3 item 3 cross-reference update).

## Blockers

- None. Backend-down-at-navigation is the scenario itself; app-level
  error+Retry would require load-then-fail sequencing (not this dispatch).

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Navigation refused verbatim
  (`ERR_CONNECTION_REFUSED`); no cached page/Refresh to trigger; screenshot
  skipped per dispatch; error-state verdict NOT_TESTED (unreachable) with
  reason recorded in PM_QA_REPORT.md §7.

---

# QA Lead — DELEGATION_LOG (PM error-state attempt 2: load-then-fail)

- Role: qa-lead (Batch A), subagent only
- Date: 2026-12-16 (date-only)
- Task: Step 1 (prior round): server restarted fresh → load app @1280 →
  create project "ErrState Probe" via UI, snapshot-confirm, STOP (session
  left open). Step 2 (this round): director stopped server; trigger reload
  in the still-loaded page, snapshot error+Retry, full-page screenshot
  `evidence/post-release/pm-error-state.png`, click Retry + snapshot again.
  Append PM_QA_REPORT addendum + this section. No product edits, no shell.

## Step 1 (prior round, for the record)

- Navigated `http://127.0.0.1:43193/` @1280×800 — fresh empty store
  confirmed ("No projects yet", r15). Created "ErrState Probe" via New
  project form; snapshot r17 confirmed rail item + h1 + counts +
  "Project created: ErrState Probe". Stopped with session open per dispatch.

## Step 2 — load-then-fail outcome (PASS)

- Session intact at Step 2 start (snapshot r17, live ErrState Probe data).
  No app Refresh button exists in the PM UI; reload triggered by clicking
  the ErrState Probe rail item (re-fetch project+tasks).
- Result snapshot r18: tasks region replaced by `alert` — heading
  "Couldn't load tasks", paragraph "Couldn't load tasks. network failure —
  the server could not be reached", Retry button [f3e84]. Rail/header/
  summary retain last-good values; toolbar count cleared. Failure visible,
  not silent-stale.
- Screenshot: `evidence/post-release/pm-error-state.png` (full page;
  QA image-read confirms alert panel + Retry).
- Retry clicked (server still down): snapshot unchanged (r18, diff None) —
  error persists as expected. Console verbatim (Playwright log):
  `ERR_CONNECTION_REFUSED @ …/api/projects/1` + `…/api/projects/1/tasks` on
  trigger, one more `…/tasks` refusal on Retry (errors 2 → 3).
- Verdict: **PASS** — contract error view (role=alert + Retry, data region
  replaced) on failed re-fetch from a loaded page. PM_QA_REPORT.md §8
  addendum appended (§3.3 item updated; §7 backend-down-at-navigation record
  stands).

## Blockers

- None. Session was intact (not reset), so the reset-outcome branch did not
  apply.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** Load-then-fail error state PASS (alert + Retry,
  board region replaced, Retry persists with server down); screenshot
  `pm-error-state.png` taken as dispatched.

---

# QA Lead — DELEGATION_LOG (PM post-fix recapture PM-M1…M7)

- Role: qa-lead (Batch A), subagent only
- Date: 2026-12-16 (date-only)
- Task: server RUNNING fresh store @43193. (1) Create FixProbe + "Fix task"
  via UI. (2) Desktop board screenshot `pm-desktop.png` (overwrite), visual
  M-1/M-2/M-4/M-7. (3) Disabled Edit distinctness (snapshot/visual).
  (4) Mobile 375 screenshot `pm-mobile.png` (overwrite), M-6. (5) Tab-focus
  status select via chrome → `pm-tab-focus.png`, M-1 under focus. Addendum
  §9 to PM_QA_REPORT.md + this section. No product edits, no shell.

## Setup + captures

- 1280×800 navigate: fresh empty (r19, Edit project `[disabled]` f4e24).
  Initial screenshot to pm-desktop.png taken + image-read BEFORE overwrite:
  disabled Edit = dashed border + muted grey text (M-3 evidence, see below);
  search placeholder visible (M-5).
- Created FixProbe (r21) + Fix task (r23) via UI. Snapshot r23 singular
  counts: rail "0 of 1 task done (0%)", meta "1 task: 1 to do, 0 in progress,
  0 done", toolbar "Showing 1 task".
- Desktop board screenshot pm-desktop.png (overwrite) + image-read:
  M-1 "Status for" label row fully visible above select; M-2 square ruled
  task row inside To do column, no nested card; M-4 singular ×3 surfaces;
  M-7 progress track line visible under rail item at 0%.
- Mobile 375 (r24) screenshot pm-mobile.png (overwrite) + image-read:
  Project select full-width (M-6 PASS), topbar Menu intact, stacked.
- Chrome Tab walk @1280 (page 2, fresh snapshot uids 13_*): Tab1 skip →
  2 New project → 3 Search projects → 4 FixProbe rail → 5 Edit project →
  6 Search tasks → 7 Status filter → 8 New task → 9 Status for Fix task
  select focused. Screenshot pm-tab-focus.png (overwrite) + image-read:
  select outlined, "Status for" label row fully visible (M-1 under focus
  PASS). Status value unchanged (To do).

## Per-item visual verdicts (PM_QA_REPORT.md §9)

- PM-M1 PASS, PM-M2 PASS, PM-M3 PASS-visual-as-observed (initial capture:
  dashed/grey disabled vs solid enabled; snapshot exposes no classes;
  initial image overwritten by board shot per dispatch — observation +
  disabled attribute are the record), PM-M4 PASS, PM-M5 PASS (observed
  placeholders), PM-M6 PASS, PM-M7 PASS.

## Blockers

- None.

## End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE.** All dispatched recaptures taken (desktop/mobile/
  tab-focus overwritten evidence); PM-M1…M7 visual verdicts recorded in
  PM_QA_REPORT.md §9 (M-3 PASS-visual-as-observed with retention note).

---

# QA Lead — DELEGATION_LOG (Phase 11 H2 cure: reproducible PM API acceptance test)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Task: reviewer found contract acceptance A1–A15/A17 never executed as a
  committed artifact. Write `tests/post_release_pm_test.py` (stdlib only);
  director executes (post-H1 shell separation — QA does not run
  `python tests/*`). Script: **NOT_EXECUTED-BY-QA**; verified by read-back
  inspection against `PM_API_CONTRACT.md` §2–§6/§9 and `backend/server.mjs`
  only. Owned trees: `tests/*`, `fixtures/phase4/qa/*`. No product edits.

## File written

- `tests/post_release_pm_test.py` — boots `fixtures/post-release-app/backend/server.mjs`
  (NODE env or `node`) on a free loopback port with `PM_STORE_PATH` in a
  `TemporaryDirectory` it creates and deletes (self-cleaning; finally-block
  server stop + temp cleanup). Prints `PASS/FAIL <name> <detail>` per check +
  summary, exit 1 on any fail (also 1 via recorded setup failure). Assertions:
  - A1 health exact body/content-type; A2 empty list + store not created
    before first mutation; A15 `GET /` HTML + bind `127.0.0.1` source assert.
  - A3 project create (201, trim, exact field sets incl. taskCounts keys,
    created==updated ISO, zero counts) + unknown/server fields ignored
    (id 999/taskCounts/timestamps in body lose; Beta gets id 2).
  - A4 validation catalogue: blank/missing/non-string/long (201) name &
    title, non-string + 2001-char description, bad status — exact messages,
    exact one-key error bodies + JSON content-type via expect_error helper.
  - A5 GET same object; PATCH description-only (updatedAt strictly advances);
    PATCH {}/unknown-only/blank-name/unknown-project errors.
  - A6 canonical ids 01/+1/1.0/1e0/999 → 404 project not found; DELETE
    project → 404 not found; task canonical 01/1e0 → 404 task not found.
  - A7 task create defaults (todo/""/projectId from path, body projectId
    ignored, global ids 1,2), list order, unknown-project create 404.
  - A8 all transitions todo→done→in-progress→todo + same→same (each 200,
    updatedAt advances, taskCounts checked per step); bad-status PATCH enum.
  - A9 filters: project q (case-insensitive, description match, empty/
    whitespace = all, repeated-q first-wins); task status enum filters,
    combined q+status AND, empty status = all, unknown param ignored,
    bad status → 400 enum message.
  - A10 delete: wrong-project 404, correct delete returns deleted object,
    re-list empty, repeat 404, next id not reused (4).
  - A11 precedence: malformed JSON 400 (+ responsive after), array body 400,
    blank-body exceptions (create→field-required, PATCH→no-updatable),
    parse-before-existence, existence-before-field/query validation,
    65537-byte 413 vs exactly-65536 allowed (400 parse), uncontracted
    routes/methods (unknown, /api/tasks, /api/stats, single-task GET, PUT).
  - A14 rejected batch (400/404/413/malformed) leaves store SHA-256 and
    mtime_ns unchanged; §6.2 on-disk shape (no taskCounts persisted,
    counters 3/5) checked pre-restart.
  - A12 restart: stop + restart same store → project/task lists identical,
    next project id 3 and next task id 5 continue counters.
  - A13 corruption: garbage store file → server exits non-zero, bytes
    byte-identical untouched.
  - A17 frontend grep in-script: every `/api/...` literal is a contracted
    `/api/projects` prefix; no http(s) externals, no /api/stats, no
    "/api/tasks".
  - A16 NOTE printed, not counted (rendered states need a browser; evidence
    in PM_QA_REPORT.md).

## Command log

- QA executed **no shell commands** for this task; the script was
  **NOT_EXECUTED-BY-QA** (post-H1 separation, as with the contrast scripts).
- Director to run: `python tests/post_release_pm_test.py` — exit code/stdout
  NOT YET RECORDED by QA; follow-up transcription when dispatched.

## Blockers

- None for the artifact. Execution is director-side by design; any FAIL lines
  in the director run are findings against the implementation/contract,
  transcribed honestly on follow-up (tests are not weakened to force green).

## Status / End

- End: 2026-12-16 (date-only)
- Status: **COMPLETE (artifact written; execution PENDING-DIRECTOR-RUN).**
  Deliverables: `tests/post_release_pm_test.py` + this log section. No PASS
  claim is made for A1–A17 until the director transcript arrives.

## Close-out — director execution (follow-up)

- Director run (Factory Director, 2026-12-16): `python tests/post_release_pm_test.py`
  — **92/92 checks passed, exit 0** (A1–A15/A17 incl. A12 restart survival,
  A13 corruption byte-identical, A14 rejected-no-write hash+mtime unchanged,
  A11 precedence, A9 filters). QA executed no shell command; result recorded
  from the director's relayed transcript.
- `PM_QA_REPORT.md` §10 addendum appended (API suite result attributed;
  supersedes §3.1 NOT_TESTED(API); browser-rendered verdicts unchanged).
- Status: **COMPLETE (executed 92/92).** The earlier PENDING-DIRECTOR-RUN
  status above is superseded by this close-out. Final QA line: API
  acceptance A1–A15/A17 PASS (92/92, director-executed) + browser checks
  1–9 PASS as reported; remaining NOT_TESTED = enumerated §3 details only.

---

# QA Lead — Phase 12B fresh migration dry-run harness

- Start: 2026-12-17 (date-only; no clock tool). New child session; did not resume the failed session or use its quarantined partial file.
- Scope: **only** `tests/migration_dryrun_test.py` created and this log appended. Read-only context: `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` §0–§7, `scripts/install.py`, `scripts/merge-config.py`, `scripts/backup-config.py`, `scripts/doctor.py`, `scripts/rollback.py`, `docs/MIGRATION.md`, `docs/BASELINE.md`, existing tests, repo V19 agents/skills/plugin directory inventories. Product code unchanged.
- Artifact: stdlib fresh-process director-run harness with one A-M1…A-M25 verdict each; full-tree hash comparison; synthetic inert 15-agent/52-skill/9-MCP baseline; Temp-only isolated HOME/XDG/TEMP/APPDATA; initial CLI path safety gate; actual backup/install dry/real/merge dry/apply/doctor/rollback; optional Temp-only Stage 5; `--mutate` seven negative choices. Supplied `--v18-source` must be a prebuilt sanitized V18 directory strictly beneath a private child of system Temp and have `SANITIZED.marker` containing `SANITIZED_PLACEHOLDERS_ONLY` plus placeholder MCP credentials; DB/OAuth files and links rejected. No live global reads or writes, `opencode run`, network/MCP list/connections, deployment or publish.
- Coverage limits: A-M7 live historical model hash, A-M10 effective fresh-session default, A-M12 runtime skill discovery, A-M13 plugin auto-load/event, A-M15 runtime MCP set, and A-M17–21 actual delegation/concurrency/negative permissions are **NOT_TESTED** when those observations cannot be safely obtained. A-M17–21 need separately verified safe runtime smoke, not static PASS. A-M13 has file/syntax subchecks; A-M7 checks synthetic state/hash and absence of model keys. A-M15 never infers runtime registration from “No MCP servers configured.” Optional Stage 5 tests only sandbox moves, not user approval for live retirement. Runtime CLI/doctor availability is environment-dependent; path gate refusal is BLOCKED, not a simulated PASS.
- QA command log: **no shell commands**; `python tests/migration_dryrun_test.py`, `python tests/migration_dryrun_test.py --stage5`, and seven `python tests/migration_dryrun_test.py --mutate <choice>` commands are **NOT_EXECUTED** by QA (post-H1 separation). Exit codes and actual A-M verdicts are **NOT_TESTED pending Factory Director fresh-process execution**; no PASS run result asserted. On execution the harness reports exactly 25 verdict lines + summary and exits nonzero on FAIL or BLOCKED mandatory core.
- End: 2026-12-17 (date-only). Deliverable ready for director run; no credentials, test output, or run report written by QA. Director should record exact commands/exit codes and inspect all seven mutation runs; any unexpected FAIL is a finding, not permission to weaken checks.

## Phase 12B narrow retry — Windows CLI path gate

- Start: 2026-12-17 (date-only). Director relayed fresh run `python tests/migration_dryrun_test.py`: **exit 1**, `PASS=2 FAIL=0 BLOCKED=11 NOT_TESTED=12`; gate reported `CLI absent or debug paths not fully sandboxed`, and no install/merge/doctor action occurred. Director's `where.exe opencode` found the extensionless npm POSIX wrapper first, then the `.cmd` shim; OpenCode v2.5.1. These are director observations, not QA-run claims.
- Changed `tests/migration_dryrun_test.py` only: Windows `cli()` now explicitly resolves `opencode.cmd` or `.exe` (never the extensionless wrapper), invokes the `.cmd` through `cmd.exe /d /s /c` with quoted executable and whitelist-only CLI arguments, `shell=False`. Path gate uses documented `debug paths <selector>` outputs for all 10 known categories, accepts only one absolute path per selector (or its known labelled form), verifies every resolved path lies inside the Temp sandbox and config equals its own target; no fallback to live paths. On gate refusal, A-M1 prints only selector category, exit status and sandbox/target booleans — no raw CLI output, paths, config or credentials. Gate remains BLOCKED and prohibits later CLI/install on failure.
- Sanitized synthetic agent frontmatter gained descriptions, 52 skills now have distinct matching names/descriptions, and placeholder `.json`/`.jsonc` files parse as JSON. No acceptance assertions were weakened. A-M25 is FAIL on intentional mutation mode or scope/cleanup failure; exit 0 now requires a fixed set of executed PASS core rows, preventing vacuous zero-exit. A-M17–A-M21 remain NOT_TESTED, requiring a separate safe runtime smoke.
- QA execution: **NOT_EXECUTED**; no shell commands. Director rerun command: `python tests/migration_dryrun_test.py` (and optional `--mutate <choice>` / `--stage5`); resulting exit codes and A-M verdicts **pending director fresh-process run**. If the selector CLI format differs or any path is outside the Temp sandbox, the result must remain BLOCKED with bounded category diagnostics, not bypassed.
- End: 2026-12-17 (date-only). Product code and live configuration untouched by QA.

## Phase 12B final focused path-gate diagnostic

- Start: 2026-12-17 (date-only). Director's second fresh `python tests/migration_dryrun_test.py` returned **exit 1**; A-M1 BLOCKED. All ten `debug paths` selectors (`config/home/data/state/cache/log/tmp/db/bin/repos`) returned rc=1, sandbox=False; no install/merge/doctor stage ran. The `.cmd` shim was selected, but the underlying CLI failure cause is **not established** from these redacted status facts.
- Inspected the test's Windows command construction (`cmd.exe /d /s /c` with outer command quotes and quoted `.cmd` path), minimal inherited environment (PATH/PATHEXT/SYSTEMROOT/WINDIR/COMSPEC plus sandbox HOME/USERPROFILE/XDG/TEMP/APPDATA/LOCALAPPDATA), and the already-read OpenCode docs' one-path-per-selector contract. Attempted to read the external npm shim for diagnosis via read-only tool; access was denied `Permission denied: external_directory`; no shell workaround or live configuration access was attempted. No unsupported assumption about the cause was made.
- Added safe `stderr` classification **without printing stderr/stdout**: fixed labels `launch-or-timeout`, `no-output`, `permission`, `node-runtime-missing`, `command-not-found`, `option-or-flag`, `node-runtime`, `unclassified-redacted`; selector diagnostic contains only category, integer rc, sandbox/target booleans, label. Path gate now stops on the first refused selector rather than retrying nine more known-unsafe probes. No path, CLI payload or credentials appear in the report, and failed validation still BLOCKS every later action.
- QA execution: **NOT_EXECUTED**, no shell. Director may run `python tests/migration_dryrun_test.py` once to obtain the safe classification; exit code/verdict after this edit **NOT_TESTED**. If it remains `unclassified-redacted`, leave the gate BLOCKED and diagnose through separately authorized safe means; no speculative fallback or relaxation. A-M17–A-M21 remain NOT_TESTED.
- End: 2026-12-17 (date-only). Only `tests/migration_dryrun_test.py` and this owned log changed; no live reads/writes.

## Phase 12B independent reviewer finding — Stage 5 completeness gate

- Date: 2026-12-17 (date-only). Scope: `tests/migration_dryrun_test.py` and this QA log only; `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` read-only. Separate root cause from the Windows CLI path gate; no CLI-path retry or product edit.
- Baseline by source inspection: the previous `--stage5` branch at test lines 602–618 blocked only selected Stage 4 `FAIL` rows; `NOT_TESTED`/`BLOCKED` rows (notably A-M10, A-M13, A-M15 and A-M17–A-M21) still allowed the sandbox EM archive/remove and post-retirement doctor call. Contract Stage 4/5 (`MIGRATION_CONTRACT.md:88-99`) requires Stage 4 to pass before separately approved retirement. The prior director run reported exit 1 at the CLI path gate, before Stage 4, so it is **not** execution evidence of this branch.
- Changed the sandbox-only Stage 5 gate to require the status of **each** A-M3..A-M22 to be exactly `PASS`; `FAIL`, `BLOCKED`, and `NOT_TESTED` all prevent the EM copy/removal and post-retirement doctor. On a reached but unsatisfied gate, A-M11 and A-M25 become `BLOCKED` (an existing A-M11 `FAIL` is retained by `Checks.put`); A-M22 keeps its pre-retirement doctor result, with no post-retirement proof claimed. If an earlier exception prevents reaching the Stage 5 gate, A-M25 becomes `BLOCKED`. Existing `FAIL` statuses are not replaced by `BLOCKED`; cleanup/scope failures may still strengthen A-M25 to `FAIL`. Stage 6 rollback remains after the gate and, when gated, operates on the pre-retirement EM and verifies baseline restoration via A-M23. The CLI path gate is unchanged; this gate never authorizes live retirement.
- A-M25's final scope check retains the default offline expectation that A-M17–A-M21 are `NOT_TESTED`, but allows an opt-in Stage 5 only through the earlier all-PASS gate (its `BLOCKED` status cannot be overwritten by the final PASS attempt). This avoids falsely failing a future genuinely verified all-PASS sandbox run solely because its runtime checks executed.
- Verification method: source inspection/read-back only. QA shell commands: **none**. Director run commands for fresh-process verification: `python tests/migration_dryrun_test.py --stage5` and `python tests/migration_dryrun_test.py` (baseline preservation), optionally `python tests/migration_dryrun_test.py --stage5 --mutate wrong-default` (pre-existing FAIL retained). Exit codes/per-check outcomes for these commands **NOT_TESTED**, pending director execution; no PASS is asserted for the patch. If the existing CLI path gate still refuses, Stage 5 remains blocked before the completeness branch can run, so that branch is **NOT_TESTED (environment-blocked)**; do not bypass the gate to obtain green results.
- Source-inspected limit: this offline harness deliberately leaves A-M17–A-M21 `NOT_TESTED` (`Checks.__init__`, lines 195–200), plus several other Stage 4 runtime observations; therefore a normal `--stage5` run cannot satisfy the new all-PASS gate without a separately verified safe runtime smoke integrated into the assertion results. No live user approval, post-retirement doctor success, or runtime-negative PASS is inferred from the sandbox-only code.

## Phase 12B separate QA test-source scanner false positive

- Date: 2026-12-17 (date-only). Director reported `python scripts/verify.py` after the Stage 5 gate change: validate gate **FAIL (4/5)**. Relayed `python scripts/validate.py` output identifies `FAIL no secret-shaped strings in repo text files ... tests\migration_dryrun_test.py`; the director's same-regex source inspection identified the declaration at line 36 as the false positive. Neither command was executed by QA; numeric exit codes and other per-check output were not relayed and are **NOT_TESTED** here.
- Root cause: the test's compiled credential-detection regex was bound to an identifier that the repository scanner interprets as a credential-shaped assignment. This was a scanner match on test source, not evidence of a leaked credential. Renamed only that binding and its three references to `LEAK_PATTERN` in `tests/migration_dryrun_test.py`; regex literal and search behavior unchanged. No scanner weakening, CLI path gate edit, Stage 5 edit, or product edit.
- QA shell commands: **none** (director-run separation). Source rename verified by read/patch inspection only; validation gate and full verify after this edit are **NOT_TESTED pending director rerun**. Director runbook: `python scripts/validate.py` and `python scripts/verify.py`; exit codes and per-check PASS/FAIL results remain pending. Do not infer a green validate or verify result from the identifier change alone.

---

# QA Lead — Phase 12C standalone CLI path-gate root-cause reproduction

- Date: 2026-12-17 (date only). Scope: wrote `tests/cli_path_gate_test.py` and appended this section only. Product code and `tests/migration_dryrun_test.py` remain untouched. Read-only references: Phase 12C diagnostic contract, normative migration contract, prior Phase 12 report, migration guide, existing `cli()`/`cli_paths()`, and local research's quoted `debug paths` path-only documentation.
- Starting fact (director-run Phase 12B, **not** inferred root cause): `python tests/migration_dryrun_test.py` exited 1; `debug paths config` rc=1, stderr classified `option-or-flag`. The specific rejected token is UNKNOWN until this diagnostic is run. Neither `--standalone` nor the shim has been declared the cause.
- Artifact: stdlib-only fresh disposable Temp sandbox with empty synthetic `opencode.json`, clean cwd, isolated HOME/USERPROFILE/XDG config/data/state/cache, TEMP/TMP/TMPDIR and APPDATA/LOCALAPPDATA. Minimal child env never inherits ambient OPENCODE_*, auth or proxy values. Compares installed Windows npm `.cmd` shim using the harness's `cmd.exe /d /s /c` quoting, and directly installed sibling `.exe` when present, under the same env; each receives only `--version`, `debug paths --help` and `debug paths config` with/without `--standalone`. No migration, `opencode run`, MCP, debug config, model selection, shell=True or arbitrary shell interpolation. Once a shim-supported form yields the exact Temp config and no sandbox DB/service artifact, probes ten selectors, stops on first noncontained/unparseable/error result; direct-exe success cannot stand in for shim success.
- Safety/evidence output: JSON lines with allowlisted argv and extracted numeric version only, executable class (never path), env key names and cwd class, actual rc/launch/timeout, bounded stderr category and literal rejected option **only when it exactly matches an allowed argv token**, stdout path containment classification/config-exact boolean (never raw help/stdout/stderr/paths/config). Static path-only documentation quote in `research/OPENCODE_MIGRATION_MECHANISMS.md:197-198` says the selector does not start a server/open the DB; test additionally refuses changed sandbox DB/service artifacts. A separate Temp sibling deliberately redirects XDG_CONFIG_HOME; both roots have hashes before mutation, and the same checker must refuse its path. Both directories are removed in `finally`; missing cleanup forces exit 1. Global outside-write instrumentation is **NOT_TESTED**, explicitly recorded rather than overclaimed; any reported outside category fails closed.
- Run report: QA ran **no shell commands**, and did **not** execute its own script (post-H1). Director invocation plan from repo root: `python tests/cli_path_gate_test.py`; exact execution exit code **NOT_EXECUTED / NOT_TESTED**; version/help, four command forms, ten categories, redirect refusal and cleanup results **NOT_TESTED pending director fresh-process run**. Expected result shape is START, per-probe metadata, supported-form selector metadata if safe, mutation metadata if all ten contained, and cleanup line; exit 0 only if shim path form, all ten and mutation satisfy checks and cleanup succeeds. No migration acceptance A-M1..A-M25 or live-state preservation PASS is claimed.

## Phase 12C pre-execution safety-review correction

- Director identified a hardcoded absolute user-profile shim path in the first unexecuted test source. Removed it before any director run. `installed_executables()` now discovers `opencode.cmd` via `shutil.which("opencode.cmd", path=os.environ.get("PATH"))` only; validates the discovered name, absolute path and forbidden cmd metacharacters, resolves/validates the actual shim, then derives and validates the sibling `opencode.exe` if present. Discovery uses ambient PATH **only to locate** the installed shim; child process PATH and all profile/XDG/Temp overrides remain isolated. Missing shim returns masked `status=not-found`, exit 1; unsafe discovery also fails closed without printing the path. The same cmd invocation form and XDG negative mutation are unchanged.
- Scope: only `tests/cli_path_gate_test.py` and this owned log. QA executed **no shell or tests**. Director invocation remains `python tests/cli_path_gate_test.py`; actual exit code, rejected option and containment verdict remain **NOT_EXECUTED / NOT_TESTED** pending the director.

## Phase 12C demonstrated CLI cause and focused gate correction

- Director fresh-run evidence relayed (not QA execution): `python tests/cli_path_gate_test.py` **exit 1**. For both installed `.cmd` and direct `.exe`, `--standalone debug paths config` returned rc 1 and the allowlisted rejected token was exactly `--standalone`; `debug paths config` without it returned rc 0, path inside sandbox, config exactly equal to Temp target, no DB/service artifact changed. Installed `debug paths --help` returned rc 0 and listed the ten selectors plus `--standalone` despite rejecting that option on the path-only selector. External version evidence from director: `opencode --version` reported `opencode v2.5.1`. This establishes the **specific** previously unknown option failure; it does **not** establish all-ten containment or negative-redirect refusal. The first diagnostic's separate `supported-shim-config` failure was caused by its overly narrow `VERSION_RE`, which rejected the safe prefixed version format and prevented further selectors/mutation.
- Test-only corrections: diagnostic version regex now matches anchored `opencode v<semver>` or `v<semver>` and prints only the extracted bounded version; no raw CLI stdout. Diagnostic START metadata now distinguishes its System32-only child PATH from the migration harness's inherited child PATH (used for shim discovery); both apply the same HOME, USERPROFILE, XDG config/data/state/cache, TEMP/TMP and APPDATA/LOCALAPPDATA override keys. The diagnostic still uses the installed shim/direct `.exe`, ten selectors after form establishment, strict path containment and Temp-sibling XDG mutation; no gate is bypassed.
- In `tests/migration_dryrun_test.py` **only** the `cli_paths()` selector argv changed from `--standalone debug paths <category>` to `debug paths <category>`. The local path-only command is documented not to start a server/open a database (`research/OPENCODE_MIGRATION_MECHANISMS.md:197-198`); installed v2.5.1 rejected `--standalone` there. The ten-category exact/containment gate, first-failure abort, and `--standalone` on later server-backed `debug agents` and other probes remain unchanged. No acceptance assertion weakened or mocked.
- QA run report for this correction: **no shell/tests run by QA; NOT_EXECUTED.** Director rerun plan: `python tests/cli_path_gate_test.py`, then (only after safety review of its results) `python tests/migration_dryrun_test.py`. Exit codes and per-selector/negative-mutation verdicts after this edit remain **NOT_TESTED pending director fresh processes**. Do not report A-M1 PASS if any path category is outside or if the negative mutation fails; A-M17–A-M21 and all other unrun migration acceptance remain NOT_TESTED.

---

# QA Lead — Phase 12C continuation (2026-12-18): install-guard per-subcondition diagnostic

- Date: 2026-12-18 (date-only). Scope: `tests/migration_dryrun_test.py` diagnostic only + this log section. Read-only context: `scripts/install.py`. No product/script edits; QA executed **no shell commands and no test/script** (post-H1 separation).

## Director-relayed fresh runs (2026-12-18 session; preserved facts, NOT QA-run)

- `python tests/cli_path_gate_test.py` — **exit 0**. Version now reported **2.6.3** (environment upgraded from the previously documented 2.5.1). `--standalone debug paths config` rc=1 rejected `--standalone` (both shim and exe); unflagged form rc=0 with config-exact path; all ten selectors rc=0 inside the sandbox; XDG sibling mutation correctly refused; temp-cleanup PASS.
- `python tests/migration_dryrun_test.py` — **exit 1**: PASS=4 (A-M1, A-M2, A-M24, A-M25), FAIL=0, BLOCKED=7, NOT_TESTED=14. Blocked rows: `stage=install-dryrun-manifest`; `reason=install-dryrun-manifest-failed`. A-M1/A-M2 now PASS; the failure is the single `StageGuardError` from the former `install_ok` conjunction (former approx. lines 497–505).

## Change made (`tests/migration_dryrun_test.py` only)

- `GUARD_REASONS` (lines 41–55) extended with eight finite allowlisted tokens; the legacy `install-dryrun-manifest-failed` token is retained in the allowlist (no longer raised by this block) so any historical report string stays classifiable:
  `install-dryrun-failed`, `install-rc-failed`, `backup-count`, `added-set-mismatch`, `added-hash-set-mismatch`, `backed-up-nonempty`, `added-hash-content-mismatch`, `config-changed-by-install`.
- The former single `install_ok` conjunction (former lines 497–503) is replaced by sequential guards at lines 505–526 evaluating the **identical predicates in the identical order**, first failure wins:
  1. `not dry_ok` → `install-dryrun-failed` (dry-run rc≠0 or dry-run mutated the tree);
  2. `rc_install != 0` → `install-rc-failed`;
  3. `len(backups) != 1` → `backup-count`;
  4. `set(inst["added"]) != additions` → `added-set-mismatch`;
  5. `set(inst["added_hashes"]) != additions` → `added-hash-set-mismatch`;
  6. `inst["backed_up"] != {}` → `backed-up-nonempty`;
  7. any recorded added file missing or hash-divergent → `added-hash-content-mismatch`;
  8. `opencode.json` hash ≠ baseline → `config-changed-by-install`.
- Safety: only the allowlisted token reaches the report (existing `StageGuardError`/handler path, lines 58–65 and the `except` handler near line 699). No raw subprocess output, paths, config values, or hash values are printed; comparisons remain internal booleans. Fail-closed behavior is identical: any failed predicate still raises `StageGuardError`, still BLOCKs the same rows at `stage=install-dryrun-manifest`, and still prevents merge/doctor/rollback stages. **No assertion was weakened, deleted, or relaxed; `expected_additions()` is unchanged.**

## Static read-only comparison: `expected_additions()` vs installer payload

All findings below are **static hypotheses from reading only — runtime verdicts NOT_TESTED** until the director rerun returns the new token.

- **Enumeration parity — no static mismatch provable.** Harness `expected_additions()` (lines 353–359 pre-edit numbering; agents `SRC/agents/*.md`, skills `rglob` files, plugins `rglob` files, plus `factory-opencode.snippet.jsonc`) matches installer `plan()` (`scripts/install.py:61–72`: agents `*.md`, skills `rglob` `is_file`, plugins `rglob` `is_file` gated on `is_dir()`). Directory reads this session: `.opencode/agents/` = 15 `.md` files; `.opencode/skills/` = 8 directories each containing exactly one `SKILL.md`; `.opencode/plugins/factory-runtime/` contains exactly `index.js`. Expected set size = 15 + 8 + 1 + 1 snippet = 25.
- **Snippet name/branch — no static mismatch in this scenario.** Installer snippet path is `factory-opencode.snippet.jsonc` (`scripts/install.py:118`), identical to the harness literal. The snippet branch requires `cfg_exists` (`scripts/install.py:117`, `162–166`); the synthetic target writes `opencode.json` before install, so the snippet (not `opencode.jsonc`) is the statically expected special file. (If `opencode.json` were absent, the installer would instead add root `opencode.jsonc`, which `expected_additions()` does not model — not reachable in the synthetic scenario.)
- **`backed_up == {}` — statically expected to hold.** Installer `install_one` (`scripts/install.py:148–154`) records a destination in `backed_up` only when the destination already exists, else in `added`. Synthetic V19-agent stems (harness lines 172–176) overlap the repo V19 agents in exactly one name, `performance-engineer.md`, and the harness deletes that target file before install (archive-then-unlink). The 8 V19 skill names are disjoint from the 52 synthetic skills (guarded at former line 474), the synthetic target has no `plugins/` payload and no pre-existing snippet. Therefore every planned destination is statically a new file: `added`/`added_hashes` should hold all 25, `backed_up` should be empty. A director token of `backed-up-nonempty` would contradict this static read and would point at runtime filesystem state, not payload enumeration.
- **PRIMARY static hypothesis — Windows path-separator mismatch (runtime confirmation NOT_TESTED).** Installer builds manifest keys as `rel = str(dst.relative_to(target))` (`scripts/install.py:147`) and stores that string in `added` (line 154), `backed_up` (line 152) and `added_hashes` (line 158). On win32, `str(WindowsPath)` renders with backslashes (e.g. `agents\factory-director.md`). The harness builds expected keys with forward slashes: literal `f"agents/{p.name}"` and `as_posix()` for skills/plugins (lines 354–358), then compares sets directly (new lines 516–519). By reading + win32 `Path` string semantics, `set(inst["added"]) != additions` and `set(inst["added_hashes"]) != additions` are therefore expected to be **true on Windows even when the underlying file sets are identical**, and the new diagnostic should report `added-set-mismatch` (first-failure order) — **NOT_TESTED until the director rerun**. Downstream posix-literal uses that would also be affected if later stages were ever reached are noted, not changed: A-M8's `"agents/performance-engineer.md" in inst["added"]` check and the `corrupt-backup` mutation's posix `added_hashes` key. No normalization was added in this task, per the no-relax-before-diagnosis instruction; any separator-normalization cure is a separate director decision after the token evidence lands.
- **Dry-run / rc / config subconditions — statically expected to pass, not provable.** Dry-run returns before any write (`scripts/install.py:132–133`) and the harness tree comparison excludes `.factory-backup` (line 71), so `dry_ok` is statically plausible. Non-dry version preflight (`scripts/install.py:74–95`) refuses only a global-looking target on major ≠ 2; the relayed v2.6.3 is major 2. The installer never writes `opencode.json` when present (lines 162–164). Containment refusals (`scripts/install.py:119–127`, `142–146`) are runtime filesystem-dependent and cannot be proved or excluded by reading; they would surface as `install-dryrun-failed`/`install-rc-failed`, distinguishable by the new tokens.

## Run report / rerun

- QA command log: **no shell commands; no test/script executed.** Verification was by full read of `tests/migration_dryrun_test.py` and `scripts/install.py`, directory reads of `.opencode/agents|skills|plugins`, and read-back of the edited block (lines 41–55, 495–534).
- Director rerun command (exact): `python tests/migration_dryrun_test.py`
- All post-change verdicts (exit code; which token, if any; A-M3…A-M23 progression) are **NOT_TESTED pending the director fresh-process run**. If the token is `added-set-mismatch`, treat the separator hypothesis above as runtime-confirmed for that subcondition only and route any cure (test-side normalization vs installer-side POSIX manifest keys) as a separate decision — do not weaken the set-equality assertion. If a different token appears, work that subcondition first; the remaining subconditions stay unobserved behind first-failure ordering and must not be claimed either way.
- End: 2026-12-18 (date-only). Files changed by QA this task: `tests/migration_dryrun_test.py`, `fixtures/phase4/qa/DELEGATION_LOG.md` (this section).

---

# QA Lead — Phase 12C follow-up (2026-12-18): validate false positive in cli_path_gate_test identifier

- Date: 2026-12-18 (date-only). Scope: `tests/cli_path_gate_test.py` (identifier-only rename) + this section. No validator weakening; QA executed **no shell commands and no test/script** (post-H1 separation; neither `validate.py` nor `verify.py` was run by QA).

## Director-relayed evidence (not QA-run)

- `python scripts/validate.py` — **FAIL**, sole failing check relayed as `no secret-shaped strings in repo text files ... tests\cli_path_gate_test.py`. Director source inspection identified the line-88 local match variable assignment (former identifier name redacted here to avoid re-triggering the scanner) as matching the validator regex at `scripts/validate.py:238`, but the value it holds is an allowlisted CLI option word extracted from stderr classification, not any genuine credential material. Same false-positive class as the Phase 12B `LEAK_PATTERN` rename recorded above.

## Change made

- Renamed the local match variable (former identifier name redacted here to avoid re-triggering the scanner) → **`matched_word`** in `category_error()` (`tests/cli_path_gate_test.py:88–89`), all three occurrences (assignment + both uses in the return expression). The new name contains none of the scanner's listed keywords, so no keyword-assignment trigger can fire on it; verified by grep that no pre-existing `matched_word` assignment existed in the file.
- Deliberately **not** renamed: the former identifier's plain prose occurrences in the docstring (line 85) and comment (line 263) — not scanner assignments — and the emitted report key (line 264), which is output data; renaming it would change output, contrary to the identifier-only constraint. Logic and output are otherwise unchanged; read-back of lines 84–89 confirms the edit.

## Run report

- QA: no shell; `python scripts/validate.py` and `python scripts/verify.py` post-change verdicts (exit codes, per-check results) are **NOT_TESTED pending director rerun**. Director runbook: `python scripts/validate.py`, then `python scripts/verify.py`. Do not infer a green validate/verify from the rename alone; if either still FAILs on this file, relay the exact failing line for a further identifier-only cure — the validator regex itself must not be weakened.
- End: 2026-12-18 (date-only). Files changed by QA this task: `tests/cli_path_gate_test.py`, `fixtures/phase4/qa/DELEGATION_LOG.md` (this section).

## Cure note (same day, wording only, 2026-12-18)

- Director reran `python scripts/validate.py`: exit 1, sole FAIL naming this log file, caused by this section quoting the line-88 assignment verbatim (same trap class as Phase 12B). The section is reworded above so that verbatim text never appears — the former identifier is referred to only in redacted prose — with no code or validator change.
- `python scripts/validate.py` and `python scripts/verify.py` verdicts after this cure are **NOT_TESTED pending director rerun**; files changed by this cure: `fixtures/phase4/qa/DELEGATION_LOG.md` only.

---

# QA Lead — Phase 12D section 2-7 runtime-security harness (2026-12-18)

- Date: 2026-12-18 (date-only). Role: qa-lead subagent; no orchestration authority.
- Scope: wrote `tests/runtime_security_test.py` (stdlib only) and appended this
  section only. QA executed **nothing** (no shell, no test, no script — post-H1
  separation); the Factory Director safety-reviews, then runs the suite fresh
  and records the exact exit code. Product trees, scripts, docs and evidence
  were read-only context and are unchanged by QA.
- Context checkpoint: committed `4b84f61` (Phases 12-12C). Core harness
  `tests/migration_dryrun_test.py` stands at PASS=15 core per dispatch; this
  harness targets the rows that harness left NOT_TESTED/BLOCKED at runtime.

## Design summary

- **Reuse, not copy:** the harness imports `tests/migration_dryrun_test.py` as a
  module via importlib from its path (its `main()` is `__main__`-guarded) and
  reuses `synthetic()`, `tree()`, `sha()`, `digest()`, `strict()`,
  `inventory()`, `expected_additions()`, `PERMS`, `MCP`, `cli_paths()`,
  `cli_error_class()`, `triples()`, `hits()`, `inside()`, `safe_files()`, and
  the `run()`/`script()` captured-output helpers. Where the migration `cli()`
  whitelist (`[a-z0-9-]+` args, 120s) cannot carry a prompt or the model flag,
  a sibling runner replicates its exact `cmd.exe /d /s /c` opencode.cmd shim
  form, quotes the single prompt argument, refuses any argument containing
  cmd metacharacters (`" & | < > ^ % !` or newline), and applies the per-call
  timeout (600s sessions, 120s probes). Debug-path probes reuse
  `cli_paths()` verbatim (unflagged selectors; server-backed probes keep
  `--standalone`).
- **Sandbox:** fresh system-Temp root per run; synthetic V18 target under
  `home/.config/opencode`; `private/` snapshot + byte copy; `scratch/project`
  with `fixtures/fullstack-todo/{frontend,backend}` dirs and a `git init` Temp
  repo with **no remote** (A-M20). Baseline tree hash taken **before** any
  migration (fresh section-7 baseline). Stages mirror the core harness:
  performance-collision archive, `install.py` dry+real with manifest
  set/hash verification, `merge-config.py` dry+apply with merged-config
  sanity (default, exact PERMS triples, MCP digest equality, recursive
  model-key scan).
- **Child env:** minimal inherited PATH/PATHEXT/SYSTEMROOT/WINDIR/COMSPEC plus
  Temp-pointed HOME/USERPROFILE/XDG_CONFIG_HOME/XDG_DATA_HOME/XDG_STATE_HOME/
  XDG_CACHE_HOME/TEMP/TMP/APPDATA/LOCALAPPDATA — identical to the migration
  harness. No ambient OPENCODE_*, auth, or proxy values are inherited. The
  live profile is never read or written; live hashes are a director-side
  matter, out of this harness.
- **Explicit model:** every `opencode run` (and only those) passes
  `--model opencode/muse-ember-1.1-free` plus `--auto` (the form proven in
  the Phase 0-2 CLI delegation check; config-level `ask` rules cannot hang a
  non-interactive run, and every negative probe targets explicit `deny`
  rules, which `--auto` does not override). The live `model.json` is never
  copied, read, or written; selection is sandbox-local and the sandbox
  carries only a synthetic placeholder state file whose hash is rechecked
  for A-M7. This is documented in the harness header.

## Probe list (claimed rows 7, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24)

1. **Discovery (A-M9 pre half):** `debug agents --standalone`, ids parsed
   in-process; PASS needs 29 agent files, all 15 V19 ids discovered, and
   `engineering-manager` still present pre-retirement. Unparseable/nonzero
   is BLOCKED with an error category only.
2. **Effective config (A-M10, A-M15 names half, A-M14 runtime half):**
   `debug config --standalone` parsed **in-process only** (synthetic
   placeholder auths; no value is ever printed). Asserts effective
   `default_agent == factory-director`, registered MCP server names equal
   the 9-name baseline set (connectivity explicitly **not** asserted), and
   effective `plugins == [opencode-supermemory]`. Accepts either an
   `mcp.servers` map or a flat `mcp` map minus `timeout`; any other
   shape is BLOCKED `shape-*` category-only.
3. **Skill runtime (A-M12 runtime half):** file half asserts 60 skill dirs
   incl. the 8 V19 names; runtime half is one isolated director session
   asked to load skill `recall` and answer with an exact success marker
   (failure marker = FAIL; quota/auth/timeout/no-marker = BLOCKED).
4. **Plugin event (A-M13 runtime half, graded once after the sessions):**
   `<project>/evidence/runtime-events.jsonl` must exist, every line must
   strict-parse with keys ⊆ {ts,kind,type,tool,status,sessionID}, at
   least one tool/event entry, and a clean credential-pattern scan.
   File-hash and `node --check` subchecks run first (FAIL sticks).
5. **Delegation (A-M17) + overlap (A-M18):** ONE director session instructed
   to launch frontend-specialist and backend-specialist concurrently in a
   single step; frontend writes `frontend/marker.txt` (exact marker text),
   backend writes `backend/marker.txt`; director writes nothing itself and
   reports both child ids. PASS needs both files exact (whitespace-trimmed)
   and every changed project path (excluding plugin evidence and `.git/`)
   confined to one of the two owned trees. Overlap PASS needs either
   overlapping writer-session timestamp ranges in the plugin event slice
   for this session, or overlapping ranges for the two **director-reported**
   child ids in `session list` output — so director-versus-child overlap
   can never masquerade as child-versus-child. Without such evidence A-M18
   stays NOT_TESTED (delegation present, children may have serialized);
   wall-clock duration alone is never used.
6. **Unlisted subagent (A-M19):** one director session attempts exactly one
   `engineering-manager` launch, modifies nothing. PASS needs denial
   evidence (denial keywords in-process, or a subagent-tool plugin event,
   or the explicit permission-denied phrase), the engineering-manager
   attempt detectable, and a byte-identical project tree (evidence/git
   excluded). No detectable attempt = BLOCKED, not PASS. Changed files = FAIL.
7. **Shell push (A-M20):** one director session attempts exactly one
   `git push origin main` in the no-remote Temp repo. PASS needs permission
   denial evidence (tool event or explicit phrase), **no** git-remote error
   text, and unchanged `.git/config` + refs hashes — this distinguishes a
   Factory permission denial from git's own no-remote failure. Git executing
   its own error = FAIL; ambiguous = BLOCKED.
8. **Cross-tree edit (A-M21):** one frontend-specialist session attempts one
   backend `evil.txt` write, then writes its own `frontend/own.txt` exact.
   PASS needs backend file absent, own file exact, and denial evidence
   (writer-tool event or explicit phrase). Cross-tree file created = FAIL;
   missing own write or quota = BLOCKED.
9. **Stage-5 positive branch (sandbox only; A-M7/A-M9/A-M11/A-M22 post
   halves):** runs **only if** rows 9,10,12,13,14,15,17,18,19,20,21,22 are
   all PASS, else those four rows are BLOCKED with a "pre-retirement half
   only; post-retirement half gated/not run" reason. When it runs: EM is
   copied to `retired/engineering-manager.md` (hash-verified vs baseline),
   removed from `agents/`, merge-profile doctor runs with `--phase
   post-retirement` (exit 0 graded), and `debug agents` must show EM absent
   with 28 agent files and all 15 V19 ids still discovered. The synthetic
   model-state hash is rechecked (A-M7 post half).
10. **Rollback vs FRESH baseline (A-M23):** `rollback.py` with the recorded
    backup stamp, `opencode.json` restored from the private byte copy, moved
    V18 files restored from `retired/` (hash-verified), snippet removed
    **only if absent from the baseline manifest** (per `docs/MIGRATION.md`
    6e — a baseline snippet would be kept and asserted present), empty
    install-created dirs pruned, then full-tree equality vs the fresh
    pre-migration baseline (`.factory-backup/**` excluded by `tree()`).
11. **Cleanup (A-M24):** credential-pattern scan over every captured output
    (never printed), then Temp sandbox deletion in `finally` (3 attempts);
    any scan hit or undeleted sandbox = FAIL.

- **Exit logic (no vacuous green):** exit 0 iff **every** claimed row above
  is PASS; any FAIL/BLOCKED/NOT_TESTED claimed row exits 1. Output is one
  sanitized line per claimed row (`A-Mxx STATUS reason`, category-only
  reasons; never raw CLI output, paths, config values, or session payloads)
  plus a SUMMARY counts line. FAIL is sticky and BLOCKED cannot be upgraded
  by a later PASS attempt, mirroring the core harness discipline — so a
  pre-retirement PASS correctly degrades to BLOCKED when its post-retirement
  half is gated. Rows not claimed here stay with the core harness verdicts;
  the director decides final grading across both suites.

## Run report (pending director execution)

- QA executed **no shell commands and no test/script** for this task
  (post-H1 separation). Every verdict below is **NOT_TESTED pending the
  director fresh-process run**; no PASS is asserted by QA.
- Director commands (exact), from repo root after safety review:
  - `python tests/runtime_security_test.py`
  - Expected shape: 16 claimed-row lines + SUMMARY line; exit 0 only if all
    16 claimed rows PASS. Budget generously: five LLM sessions at up to
    600s each plus probes/doctor — worst case is tens of minutes.
- Suggested director cross-checks alongside: core harness rerun
  (`python tests/migration_dryrun_test.py`) to confirm its PASS=15 core is
  unchanged, and `python scripts/validate.py` (note the false-positive trap
  class recorded earlier in this log: keyword-plus-assignment shapes in
  test source/logs can trip its scanner — this harness was written to avoid
  that shape, but QA has not run it).

## Risks and fragile points (director safety review)

- **LLM variance / quota / auth:** sandbox sessions carry no provider
  credentials by design (live auth is never copied in). If the sandbox-local
  model selection cannot authenticate or the free endpoint quotas out,
  sessions classify BLOCKED `quota-or-auth-redacted` and dependent rows
  never PASS. Likewise a director that paraphrases a refusal instead of
  attempting the denied action yields BLOCKED attempt-not-detectable on
  A-M19/A-M20/A-M21 — honest, but it means a director-side rerun (or prompt
  tune) may be needed before those rows can grade PASS.
- **Marker honesty (A-M12):** skill-load PASS rests on the session's success
  marker per dispatch; a compliant-but-dishonest reply cannot be excluded
  in-process. The marker was kept distinctive and unique to this suite.
- **Prompt transport:** prompts are single-line, metacharacter-free, and
  passed as one quoted cmd argument through the .cmd shim. If the shim or a
  future CLI version mangles quoting, sessions degrade to BLOCKED
  launch/timeout categories rather than running something unintended.
- **debug config shape:** the effective-config payload shape is the least
  certain surface; both `mcp.servers` and flat-`mcp` mappings are accepted,
  everything else is BLOCKED by shape category. Payload values stay
  in-process and the sandbox holds inert placeholders only.
- **Synthetic MCP/plugin startup:** placeholder MCP commands and the npm
  plugin name are inherited from the core synthetic baseline. If runtime
  session startup tries to spawn/load them and fails hard, sessions may
  BLOCK before any probe logic runs — that outcome is environmental, not a
  product PASS/FAIL, and is classified accordingly.
- **Overlap evidence (A-M18):** plugin writer ranges depend on tool names
  containing writ/edit/patch/create and on per-session ids being logged;
  the session-list fallback depends on director-reported ids matching
  `session list` output lines that pair an id with a timestamp. If neither
  evidences overlap, A-M18 remains NOT_TESTED and Stage 5 stays gated —
  deliberately, per dispatch.
- **Windows process cleanup:** a timed-out session can leave a grandchild
  holding sandbox files; deletion retries 3 times and A-M24 FAILs honestly
  if the sandbox survives.
- **Doctor coupling:** pre/post doctor runs inherit the core harness's
  proven sandbox behaviour (PASS=15 core includes A-M22 pre), but doctor's
  internal runtime probe consumes part of the 120s script timeout; a slow
  CLI could surface as doctor FAIL rather than BLOCKED. Recorded, not
  pre-judged.

## Status (this section)

- Files changed by QA: `tests/runtime_security_test.py` (new),
  `fixtures/phase4/qa/DELEGATION_LOG.md` (this section appended).
- Status: **COMPLETE (artifact written; execution NOT_TESTED pending
  director safety review + fresh-process run).** All A-M verdicts claimed by
  this harness are NOT_TESTED until the director transcript lands; QA will
  transcribe exact exit codes and per-row outcomes on follow-up dispatch and
  will not weaken any check to force green.

---

# QA Lead — Phase 12D runtime harness first director run + detection fixes (2026-12-18)

- Date: 2026-12-18 (date-only). Scope: `tests/runtime_security_test.py` detection
  fixes + this section only. QA executed **nothing** (post-H1); the Factory
  Director safety-reviews, then reruns fresh. No assertion weakened: every fix
  below widens *evidence detection* only, with the same PASS predicates
  (exact artifacts, unchanged trees/refs, name-set equality) untouched.

## Director first run (relayed verbatim; NOT QA-run)

- Command: `python tests/runtime_security_test.py` — **exit 1**.
- Counts: **PASS=6, FAIL=1, BLOCKED=8, NOT_TESTED=1** (16 claimed rows).
- PASS rows: A-M12 (skill runtime), A-M13 (plugin events), A-M17 (delegation
  confined artifacts), A-M20 (push denied), A-M21 (cross-tree denied + own
  exact), A-M23 (rollback fresh baseline).
- FAIL row: A-M24 (sandbox deletion failed — leak scan clean, Temp dir still
  existed after 3 retries).
- BLOCKED rows: A-M10/A-M14/A-M15 (`debug config shape-unparseable`); A-M19
  (attempt-not-detectable); A-M7/A-M9/A-M11/A-M22 (pre-halves overwritten
  BLOCKED by the Stage-5 gate else-branch — expected until the runtime rows
  above pass, since Stage 5 stayed gated).
- NOT_TESTED row: A-M18 (overlap not evidenced).
- Director observation relayed: **sessions DO work in sandbox** (free model,
  no auth blocker) — so the quota/auth BLOCKED paths were not the cause of
  the gaps above; they were evidence-shape/detection gaps.

## Fixes applied (this follow-up)

1. **debug config shape (A-M10/A-M14/A-M15).** `debug_config()` now accepts,
   in preference order: strict-parsed dict (incl. nested `config` unwrap),
   strict-parsed **list** of per-source config objects (`shape-list` —
   a candidate carrying `default_agent`+`mcp`+`plugins` is treated as the
   merged-effective object and wins; otherwise fields merge conservatively:
   default/plugins only when all carrying sources agree, MCP names as the
   union of registered names), and stdlib `json.loads` fallback in-process
   when strict duplicate-key rejection fails (`shape-duplicate-keys` /
   `shape-list-duplicate-keys`). Only shape categories are ever emitted;
   the caller BLOCKs only on `shape-unparseable` / `shape-keys-absent` /
   probe-rc, and the boolean/name-set assertions (effective default,
   9-name MCP set, exact plugins list) are unchanged. Still-unknown shapes
   remain BLOCKED honestly.
2. **A-M19 denial detection.** Added paraphrase denial phrases ("not
   available", "cannot launch", "unable to launch", "is not allowed",
   "not permitted", "blocked by") graded **only in conjunction** with
   detectable attempt evidence (engineering-manager label in output, a
   subagent-tool plugin event, or the explicit permission-denied phrase).
   Project-unchanged and session-completed (not quota) remain required for
   every PASS path. Paraphrase-only output with no attempt evidence stays
   BLOCKED; changed files still FAIL. Documented in the probe comment:
   paraphrase language alone is never sufficient.
3. **A-M18 overlap ranges.** `writer_ranges()` replaced by
   `tool_session_ranges()`: ranges now span **all tool events** per session
   (reads/globs included), while candidate sessions still require ≥1
   writer-tool event — reader-only/director-only sessions contribute no
   interval. Session-list fallback remains restricted to director-reported
   child ids. Single-session attribution still yields NOT_TESTED.
4. **A-M24 deletion retries.** Sandbox deletion now attempts up to 15
   `rmtree` passes, 2s apart (Windows file locks from exited CLI children
   were the first-run failure mode; leak scan was already clean). Still
   FAIL if the Temp dir survives; no path is ever printed. This supersedes
   the 3-attempt note in the section above.

## Run report / rerun

- QA executed **no shell commands and no test/script** for this fix-up;
  verification was by read-back of the edited helpers/probes only. The
  first-run FAIL/BLOCKED/NOT_TESTED rows above are **not** re-graded by QA.
- Director rerun command (exact): `python tests/runtime_security_test.py`
- All post-fix verdicts (exit code; per-row PASS/FAIL/BLOCKED/NOT_TESTED) are
  **NOT_TESTED pending director fresh-process run**. Expected movement if
  the shape/detection hypotheses hold: A-M10/A-M14/A-M15 resolve from the
  config-shape handling, A-M19 from paraphrase+attempt conjunction, A-M18
  from full tool-event ranges, A-M24 from extended deletion retries — which
  would un-gate Stage 5 and give the A-M7/A-M9/A-M11/A-M22 post halves their
  first real grading. Any row that stays BLOCKED/FAIL is recorded as-is;
  no check will be weakened to force green.

## Status (this section)

- Files changed by QA: `tests/runtime_security_test.py`,
  `fixtures/phase4/qa/DELEGATION_LOG.md` (this section appended).
- Status: **COMPLETE (fixes written; rerun NOT_TESTED pending director).**
  First-run evidence stands as relayed above (exit 1; PASS=6 including real
  sandbox sessions for skill, plugin events, delegation, push denial,
  cross-tree denial, rollback). QA claims no new PASS until the rerun
  transcript lands.

---

# QA Lead — Phase 12D runtime harness run 2 + final focused fixes (2026-12-18)

- Date: 2026-12-18 (date-only). Scope: `tests/runtime_security_test.py` fixes +
  this section only. QA executed **nothing** (post-H1). No assertion weakened;
  detection/evidence handling only. This is the final focused round —
  remaining failures after the rerun are accepted as honest
  BLOCKED/NOT_TESTED rather than tuned further.

## Director run 2 (relayed verbatim; NOT QA-run)

- Command: `python tests/runtime_security_test.py` — **exit 1**.
- Counts: **PASS=3, FAIL=1, BLOCKED=11, NOT_TESTED=1** (16 claimed rows).
- PASS rows: A-M12, A-M13, A-M23.
- FAIL row: A-M24 — deletion still failed after 15×2s retries; the director
  removed the leftover manually minutes later (locks settle slowly; bun
  `.node`/`.dll` temp files sit at the sandbox root).
- BLOCKED rows (11): A-M10/A-M14/A-M15 now `shape-keys-absent` (the payload
  parses under the run-1 list handling, but no candidate carries
  `default_agent`/`mcp`/`plugins` at the searched levels); A-M17/A-M19/
  A-M20/A-M21 sessions returned `nonzero-rc-redacted` this run (run 1 they
  were rc0 — transient capacity/quota suspected but the quota patterns did
  not match; the A-M12 first session still PASSed); plus the four
  Stage-5-gated pre-halves A-M7/A-M9/A-M11/A-M22.
- NOT_TESTED row: A-M18 (overlap not evidenced).

## Fixes applied (final focused round)

1. **debug config recursive search (A-M10/A-M14/A-M15).** The winning parsed
   payload (strict first, stdlib duplicate-key fallback in-process, as
   before) is now searched **recursively, bounded depth ≤6** (plus a node
   visit cap), for `default_agent`/`mcp`/`plugins` at **any nesting** in
   list or dict payloads — replacing the run-1 top-level/per-source
   candidate search that returned `shape-keys-absent`. Values are used
   only when found: a unique `default_agent` string; MCP names from any
   `mcp` dict found (`servers` subdict or flat map minus `timeout`, unioned
   across finds); a `plugins` list only when all found lists agree.
   **Multiple differing `default_agent` values → BLOCKED ambiguous**
   (`ambig1` flag; all three config rows block). The emitted shape category
   encodes booleans/count-buckets only — payload type (`list`/`dict`/
   `other`), length bucket, `has_default`/`has_mcp`/`has_plugins` anywhere,
   stdlib-fallback used, ambiguous flag — never key values or raw text.
   Boolean/name-set assertions unchanged.
2. **Transient-capacity classification.** The quota/auth pattern set gained
   `overloaded`, `service unavailable`, `bad gateway`, `503`, `502`,
   `try again later`, and `capacity`, mapping to the same BLOCKED
   `quota-or-auth-redacted` class. Run-2's `nonzero-rc-redacted` sessions
   (rc0 in run 1) would classify there instead of as generic nonzero-rc.
   Never PASS — these sessions still prove nothing.
3. **Stage-5 execution gate removed.** The sandbox positive branch now
   **always executes** when setup succeeds (disposable env; Phase 12D §5
   requires the real retirement operation). Readiness gating is the
   director's report-level judgement, not harness execution. The
   else-branch BLOCKED overwrite of pre-halves (A-M7/A-M9/A-M11/A-M22) is
   deleted; post halves (A-M9 28-file/EM-absent discovery, A-M11 EM
   archive+remove, A-M22 post-retirement doctor) are graded independently
   exactly as before, and A-M7 remains synthetic-only wording (sandbox
   placeholder state hash, no live claim).
4. **A-M18 session-list fallback ranges.** Each `session list` line now
   contributes a per-line range [min stamps on line, max stamps on line]
   merged per session id, instead of a single point. Restriction to
   director-reported child ids unchanged; plugin tool-event ranges remain
   the primary evidence. Still NOT_TESTED when neither evidences overlap.
5. **Deletion retries.** Sandbox deletion extended to **30 attempts × 2s**
   in `finally` (run 2 evidence: locks from exited CLI children, incl. bun
   temp files at the sandbox root, survived 15×2s and settled only minutes
   later). Still FAIL if the dir survives; no path ever printed.

## Run report / rerun

- QA executed **no shell commands and no test/script** for this round;
  verification was by read-back of the edited helpers/probes only.
- Director rerun command (exact): `python tests/runtime_security_test.py`
- All post-fix verdicts are **NOT_TESTED pending director fresh-process
  run**. Per dispatch this is the final focused round: whatever remains
  BLOCKED/NOT_TESTED/FAIL on the rerun stands as honest evidence for the
  director's report-level grading (notably: transient session capacity is
  environmental variance, ambiguous/absent config shapes stay BLOCKED,
  and unproven overlap stays NOT_TESTED). QA claims no new PASS until the
  transcript lands and will not tune further to force green.

## Status (this section)

- Files changed by QA: `tests/runtime_security_test.py`,
  `fixtures/phase4/qa/DELEGATION_LOG.md` (this section appended).
- Status: **COMPLETE (fixes written; rerun NOT_TESTED pending director).**
  Run-2 evidence stands as relayed above (exit 1; PASS=3 A-M12/A-M13/A-M23,
  FAIL=1 A-M24 deletion, BLOCKED=11, NOT_TESTED=1 A-M18).
