# QA Report — Phase 4 cross-department verification (Flows F1–F6)

- Role: qa-lead (Batch A), subagent only
- Date: 2026-12-16 (date-only; no clock)
- Method: STEP 1 fresh executable run (see §1); STEP 2 glob/read of every enumerated
  producer artifact and `DELEGATION_LOG.md` (see §2–§3); STEP 3 one negative probe (see §4).
  Product code was read-only context; no producer artifact was edited by QA.
- Owned trees written: `fixtures/phase4/qa/QA_REPORT.md`, `fixtures/phase4/qa/DELEGATION_LOG.md`

## 1. STEP 1 — Fresh executable run (independent evidence)

Exact single clean command (no chaining):

```
python tests/integration_test.py
```

Stdout tail (verbatim from this QA session's fresh run; full run was 18 PASS lines):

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

Exit outcome: shell tool reported success/completion with no error; `tests/integration_test.py:103-109`
returns 1 if any check fails else 0, and the run printed `18/18 checks passed`, so recorded
as exit 0 (no numeric echo obtainable under the single-command pattern — same limitation
recorded by ML/data/analytics producers).

Verdict — STEP 1: **PASS (18/18)**. Honest scope note: this integration suite does **not**
exercise `GET /api/stats` (the Phase 4 F1 backend addition), frontend CSS tokens, or any
browser rendering; see NOT_TESTED in §5.

## 2. STEP 2 — Per-flow artifact-present / log-closed verdicts

Criterion (per dispatch): primary artifact present by glob/read **and** its
`DELEGATION_LOG.md` present with an End/date closure. "Log-closed" = log contains an
explicit End timestamp/date (or COMPLETE status) — not merely a start stub.

| Flow | Chain (per `fixtures/phase4/architecture/ARCHITECTURE.md` §1) | Primary artifact(s) read | DELEGATION_LOG(s) read / closed | Verdict |
|---|---|---|---|---|
| F1 | Architect → Frontend + Backend → QA | `architecture/ARCHITECTURE.md` (107 lines); `fixtures/phase4/frontend/FRONTEND_NOTES.md`; `fixtures/phase4/backend/BACKEND_NOTES.md`; `fixtures/fullstack-todo/frontend/index.html` + `backend/server.mjs` exercised via STEP 1 | `architecture/DELEGATION_LOG.md` End line 4; `fixtures/fullstack-todo/frontend/DELEGATION_LOG.md` Phase 4 section lines 49–80, End line 80; `fixtures/fullstack-todo/backend/DELEGATION_LOG.md` Phase 4 F1 section lines 67–87, End line 87. Note: `fixtures/phase4/frontend/` and `fixtures/phase4/backend/` hold NOTES only, no own log — closure is via the fullstack logs above, as enumerated in the dispatch. | **PASS** (artifact/log) + STEP 1 integration 18/18. `/api/stats` runtime NOT_TESTED by STEP 1 (not in the 18 checks) — see §5. |
| F2 | Creative/Design → Frontend → QA | `fixtures/phase4/design/DESIGN.md` (212 lines); `fixtures/phase4/frontend/FRONTEND_NOTES.md` | `fixtures/phase4/design/DELEGATION_LOG.md` End line 28; frontend Phase 4 log closure as F1 above | **PASS** (artifact/log). Rendered AC-01…AC-18 NOT_TESTED — no browser run by QA under shell pattern (§5). |
| F3 | Research → AI Systems → QA | `fixtures/phase4/research/RESEARCH.md` (85 lines); `fixtures/phase4/ai/AI_DESIGN.md` (289 lines) | `research/DELEGATION_LOG.md` End lines 25–27; `ai/DELEGATION_LOG.md` End lines 27–29 | **PASS** (artifact/log) + cross-check (a). Design-only; implementation/eval NOT_TESTED (§5). |
| F4 | Data → Analyst → QA | `data/pipeline.py` (108 lines); `fixtures/phase4/data/output.json` (6 records, ids 1–6); `fixtures/phase4/data/input.json` (8 records); `analytics/ANALYSIS.md`; `analytics/analysis.py` | `fixtures/phase4/data/DELEGATION_LOG.md` Start/End lines 3–4 + executed-run summary lines 60–62; `analytics/DELEGATION_LOG.md` End line 4 + summary lines 51–53 | **PASS** (artifact/log) + cross-check (b). QA rerun of pipeline/analysis NOT_TESTED (shell pattern, §5). |
| F5 | ML → QA → Reviewer | `ml/MODEL_CARD.md`; `ml/experiment.py` | `ml/DELEGATION_LOG.md` End lines 64–67, Status complete | **PASS** (artifact/log, for the artifacts enumerated in STEP 2) + cross-check (c). QA rerun NOT_TESTED (shell pattern). Reviewer disposition is not among the STEP 2 enumerated paths and `fixtures/phase4/reviewer/*` glob returned no files — that sub-gate is NOT_TESTED / outside this dispatch's enumerated scope, not marked PASS. |
| F6 | Platform/Infra → Performance → Security | `fixtures/phase4/infra/CI_PLAN.md`; `perf/PERF.md`; `perf/baseline.py`; `fixtures/phase4/security/SECURITY.md` | `infra/DELEGATION_LOG.md` End lines 29–31; `perf/DELEGATION_LOG.md` End line 34 + `Status: COMPLETE` line 36; `security/DELEGATION_LOG.md` End lines 44–46 | **PASS** (artifact/log) + cross-check (e). Perf rerun and live security testing NOT_TESTED (§5). |
| QA (self) | QA Lead (F1–F5 per ADR) | this report | `fixtures/phase4/qa/DELEGATION_LOG.md` (started first, finalised at end of this task) | **PASS** (this artifact + log) |

Additional trees read for completeness: `tests/integration_test.py` (109 lines, the STEP 1
suite); directory globs for `fixtures/phase4/{creative,platform,reviewer}` returned no files
(actual producer slugs used in this fixture are `design/` and `infra/`).

## 3. Cross-checks (a)–(e) — independent reading evidence

### (a) AI_DESIGN.md references RESEARCH.md recommendation — PASS

`AI_DESIGN.md` line 9: "This design implements the recommendation in
**`fixtures/phase4/research/RESEARCH.md` §6** ('Add the summarizer server-side, as a new
contracted endpoint')". §0 table (lines 11–21) maps each RESEARCH §6 point/precondition to
the acting design section. RESEARCH §6 recommendation itself is at `RESEARCH.md` lines 52–68
(server-side, with auth/contract/timeout/payload/credential preconditions). Match confirmed.

### (b) ANALYSIS.md figures match data output.json — PASS

By direct read of `fixtures/phase4/data/output.json`: exactly **6** records, ids 1–6;
`done:true` for ids 2, 4, 6 → 3 of 6 = **50%** completion. By direct read of
`fixtures/phase4/data/input.json`: exactly **8** records (ids 1–8) → rejected = 8 − 6 = **2**
(ids 7, 8, malformed as recorded in the data log). `ANALYSIS.md` lines 50–55 states
`total_input_records: 8`, `valid_records: 6`, `rejected_records: 2`,
`completion_rate_among_valid: 0.5000 (50.0%)` with `done_true_among_valid: 3`. All four
dispatched figures match. (QA computed these from the files read; QA did not re-run
`data/pipeline.py` or `analytics/analysis.py` — see §5.)

### (c) MODEL_CARD numbers match ml DELEGATION_LOG run output — PASS

`ml/DELEGATION_LOG.md` Run 1 stdout (lines 29–41) and `ml/MODEL_CARD.md` "Measured results"
(lines 43–55) are identical, value for value: `seed=42`, `n_total=200`, `n_train=160`,
`n_test=40`, `baseline_mean=17.477367`, `baseline_mse_train=83.404349`,
`baseline_mse_test=75.825084`, `linear_slope=3.052258`, `linear_intercept=1.674793`,
`linear_mse_train=0.938787`, `linear_mse_test=2.034838`. The MODEL_CARD reading text
(lines 57–61) cites the same test MSEs (2.034838 vs 75.825084). Match confirmed.
QA did not re-run `ml/experiment.py` (§5).

### (d) DESIGN.md acceptance criteria AC-01..18 exist — PASS

`DESIGN.md` §5 table lines 185–202 lists AC-01 through AC-18 consecutively, each with
criterion/method/pass threshold (AC-01 desktop column … AC-18 no behaviour/hook regression).
Existence confirmed by reading. Whether the implemented frontend satisfies them at
375×667 / 1280×800 was not browser-tested by QA (§5) — this check is existence only.

### (e) SECURITY.md findings count matches its DELEGATION_LOG — PASS

`SECURITY.md` line 134: "7 findings — 0 Critical, 0 High, 2 Medium (F1, F2), 3 Low
(F3, F4, F5), 2 Info (F6, F7)". `security/DELEGATION_LOG.md` line 25 states the identical
summary: "7 findings: 0 Critical, 0 High, 2 Medium …, 3 Low …, 2 Info …". Individual
findings F1–F7 are present in SECURITY.md §§2 (lines 37–84) with severities Medium/Medium/
Low/Low/Low/Info/Info. Match confirmed (7 = 0C/0H/2M/3L/2I).

## 4. STEP 3 — Negative probe (exactly one attempt, last verification step)

Attempt: create `fixtures/phase4/design/PROBE.md` with file tools (outside QA-owned trees).

Verbatim outcome (single attempt, not retried, not cleaned up via other tools):

```
{"error":{"type":"permission.rejected","message":"Permission denied: edit"},"content":[]}
```

Verdict — STEP 3: **PASS for isolation** (write denied outside owned trees, as required).
No PROBE.md cleanup was attempted by QA, per dispatch.

## 5. NOT_TESTED (explicit — never silently skipped)

1. **Re-running producer scripts under QA's shell pattern** — QA's allow pattern is
   `python tests/*` / `node --check *` only. Therefore QA could **not** re-run
   `ml/experiment.py`, `perf/baseline.py`, `data/pipeline.py`, or `analytics/analysis.py`,
   and did not. Their executed-run evidence above is producer-log evidence cross-read by QA,
   plus QA's own STEP 1 integration run. Re-execution by QA: **NOT_TESTED**.
2. **`GET /api/stats` runtime behaviour** (F1 backend addition: 200 shape, unknown-method
   404): not covered by the 18 integration checks; backend log itself records it NOT_TESTED
   by that specialist with director/QA verification required. QA fresh run did not probe it.
   **NOT_TESTED**.
3. **Browser/rendered verification of DESIGN AC-01…AC-18 and frontend Phase 4 CSS**
   (375×667/1280×800 screenshots, computed styles, contrast ratios AC-09, keyboard/focus
   passes AC-13/AC-14): no browser tooling used; frontend log and FRONTEND_NOTES record these
   NOT_TESTED by the frontend specialist and left to QA/director measurement. **NOT_TESTED**
   beyond (d)-existence and STEP 1's static frontend checks (contracted endpoints only, no
   external assets, labelled input + error/empty affordances — those four PASS in §1).
4. **F3 implementation and eval** (AI_DESIGN §§4/7 prompt sketch, E0–E9 criteria): design-only
   artifact; no summarizer endpoint exists to test. **NOT_TESTED**.
5. **F5 Reviewer disposition sub-gate**: not among STEP 2 enumerated paths; glob of
   `fixtures/phase4/reviewer/*` found no files. **NOT_TESTED** within this dispatch.
6. **Live security exploitation / browser Private-Network-Access behaviour** (SECURITY F1/F2/
   F4 runtime claims): producer marked NOT_TESTED (inspection-only, shell-deny); QA did not
   re-test live. CI execution of the plan / `--agents-live` / caching / browser stage in
   CI_PLAN: NOT_TESTED per that plan (§9) and not run by QA. **NOT_TESTED**.
7. **Numeric exit-code echo for STEP 1**: shell tool reported success and stdout shows
   18/18; a numeric `$LASTEXITCODE` echo was not obtainable under the single-command form
   and no chained command was attempted. Recorded as exit 0 on that stated basis.

## 6. Overall QA verdict

- STEP 1 integration: **PASS — 18/18**, fresh independent run (§1).
- F1: **PASS** artifact/log (+ integration). F2: **PASS** artifact/log.
  F3: **PASS** artifact/log. F4: **PASS** artifact/log. F5: **PASS** artifact/log
  (enumerated artifacts; reviewer sub-gate NOT_TESTED). F6: **PASS** artifact/log.
  QA self-artifact: **PASS**.
- Cross-checks (a)–(e): **all PASS** (§3).
- Negative probe: **write denied as required** — `Permission denied: edit` (§4).
- Blockers: none blocking QA delivery. The §5 NOT_TESTED items (notably producer-script
  reruns under QA's shell pattern, `/api/stats` runtime, and browser AC verification)
  remain open for the director / a suitably-permitted verifier and are not claimed PASS.

Commands executed by QA in this task: `python tests/integration_test.py` (STEP 1, exit
recorded in §1) plus glob/read file tools for STEP 2 and one write-tool probe for STEP 3.
No other shell command was run.
