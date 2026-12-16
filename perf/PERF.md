# Performance Baseline — Phase 4, Flow F6 step 2 (performance-engineer)

- Date: 2026-12-16 (date-only; no precise clock available in this session)
- Owner surface: `perf/*` (this file and `perf/baseline.py`, `perf/DELEGATION_LOG.md`)
- Prerequisite read first: `fixtures/phase4/infra/CI_PLAN.md` — it labels
  browser execution and CI execution **NOT_TESTED**; used as context only,
  not as a performance result.
- Evidence grade: **single process invocation** containing 200 timed
  repetitions per workload (plus 20 warm-up iterations each, not reported).
  This is a reproducible baseline artifact, NOT a proven improvement and
  NOT a before/after comparison. No treatment/optimization was applied.

## Workload

Script: `perf/baseline.py` (Python standard library only:
`hashlib`, `json`, `random`, `statistics`, `time`, `pathlib`).
Timing: `time.perf_counter()` around each iteration; results reported
in milliseconds as median, mean, min, max, and population stdev.

### A. SHA-256 hashing of fixture files — `sha256_two_files`

- Inputs (read once before timing; hashing only is timed):
  - `fixtures/fullstack-todo/backend/server.mjs` — 5664 bytes (from run stdout)
  - `fixtures/fullstack-todo/frontend/index.html` — 7331 bytes (from run stdout)
- Per iteration: `hashlib.sha256(server_bytes).hexdigest()` followed by
  `hashlib.sha256(html_bytes).hexdigest()`.
- Repetitions: 200 timed (+ 20 warm-up, discarded).

### B. JSON parse of generated 1000-record array — `json_parse_1000_records`

- Records generated once with fixed seed (`random.Random(42)`):
  each record is `{id, title, done, priority}` for `id` in 0..999.
- Payload encoded once with `json.dumps` before timing:
  70164 characters, 1000 records (from run stdout).
- Per iteration: `json.loads(payload)`.
- Repetitions: 200 timed (+ 20 warm-up, discarded).

## Environment (assumptions — not all measured)

- OS/platform: Windows (`win32`) per session environment. Exact build: NOT_TESTED.
- Working directory: repository root (script resolves fixture paths from
  its own location, parent of `perf/`).
- Python version: NOT_TESTED / not captured. It is only known that the
  stdlib-only script ran successfully under the available `python`
  interpreter in this session; no version query was run (shell is
  restricted to `python perf/*`).
- CPU model, frequency, core count, memory, background load, power plan,
  antivirus/indexing activity: NOT_TESTED / unknown. Background noise
  was not isolated beyond warm-up + median reporting.
- No server, network, or browser was started (see NOT_TESTED below).

## Measured results (only numbers from the single run below)

Exact command (single invocation, from repo root):

```
python perf/baseline.py
```

Exit code: 0 (command completed successfully; no shell error reported).

Stdout (verbatim):

```
server.mjs_bytes=5664 index.html_bytes=7331
sha256_two_files: n=200 median_ms=0.0080 mean_ms=0.0080 min_ms=0.0079 max_ms=0.0131 stdev_ms=0.0004
sha256_last_digest_prefix=59ad90a4b0ce6656
json_payload_chars=70164 records=1000 seed=42
json_parse_1000_records: n=200 median_ms=0.6100 mean_ms=0.6113 min_ms=0.6022 max_ms=0.6590 stdev_ms=0.0075
json_parsed_records=1000
reps=200 warmup=20
```

Summary table (transcribed from stdout above; no other runs exist):

| Workload | n | Median | Mean | Min | Max | Stdev |
|---|---:|---:|---:|---:|---:|---:|
| SHA-256, two fixture files per iteration | 200 | 0.0080 ms | 0.0080 ms | 0.0079 ms | 0.0131 ms | 0.0004 ms |
| JSON parse, 1000-record array (70164 chars) | 200 | 0.6100 ms | 0.6113 ms | 0.6022 ms | 0.6590 ms | 0.0075 ms |

Correctness signals in-run: last SHA-256 digest prefix printed
(`59ad90a4b0ce6656`, for `index.html` — the second hash in each iteration)
and parsed record count printed as 1000. No assertion framework was used;
the script exits non-zero only by raising (e.g. missing input file).

## Variance note

- Within this single process/run: mean ≈ median for both workloads
  (SHA-256: 0.0080 vs 0.0080 ms; JSON: 0.6113 vs 0.6100 ms), indicating
  no strong skew in the central tendency.
- Spread relative to the mean (derived from the stdout numbers above):
  SHA-256 stdev/mean ≈ 5%; JSON stdev/mean ≈ 1.2%.
- Tails: the single maximum iteration was ≈64% above the SHA-256 median
  (0.0131 vs 0.0080 ms) and ≈8% above the JSON median
  (0.6590 vs 0.6100 ms). Absolute tail widths are sub-millisecond for
  SHA-256, so that percentage is timer-noise-sensitive; treat the
  SHA-256 single-iteration numbers as near the resolution floor of this
  method, not as a precise hardware measurement.
- **Between-run variance is NOT_TESTED**: only one process invocation was
  run per dispatch constraints, so machine/load drift across runs,
  cold-start effects, and cross-machine comparability are unmeasured.
  Re-running `python perf/baseline.py` is the intended way to obtain
  between-run variance in a future, separately dispatched task.

## Conclusion strength

- Supported: the two workloads, as defined above, completed 200 timed
  repetitions each in this environment with the medians/means recorded
  above. This establishes a local baseline for future one-variable-at-a-time
  comparisons using the same script and command.
- NOT supported: any claim of improvement/regression (no treatment was
  measured), any extrapolation to server throughput, browser rendering,
  network latency, or other machines/OS/Python versions.

## NOT_TESTED

- No server measurement (the fixture Node backend was not started;
  no HTTP endpoint was timed).
- No network measurement (loopback or otherwise).
- No browser measurement (rendering, DOM, load/interaction timing) —
  consistent with `fixtures/phase4/infra/CI_PLAN.md`, which labels
  browser-stage execution NOT_TESTED (no browser fixture exists there).
- CI execution of this benchmark: NOT_TESTED (not added to any workflow;
  `fixtures/phase4/infra/CI_PLAN.md` is plan-only for CI).
- Node.js runtime performance, frontend asset delivery, concurrency,
  memory use, GC behaviour, and p95/p99 tail percentiles: NOT_TESTED
  (script reports median/mean/min/max/stdev only).
- Exact Python version, CPU, and background-load controls: NOT_TESTED
  (see Environment assumptions).
- Before/after optimization comparison: NOT_TESTED (baseline only).

## Reproduction

From repo root:

```
python perf/baseline.py
```

Expected: exit 0; stdout in the same format (numbers will vary between
runs/machines — that variance is itself unmeasured here, see above).

## Post-F1/F2 refresh — 2026-12-16 (date-only; no precise clock in this session)

Review Low-2 cure: the original run above predates the F1/F2 fixture
changes (backend added `/api/stats`; frontend gained a CSS token block).
Its byte counts and digest therefore describe the pre-F1/F2 file states,
not the current fixtures. The original numbers above are left unchanged
as the historical record; this section supersedes them for current
fixture sizes/digest only.

Fresh run — exactly one clean invocation, from repo root:

```
python perf/baseline.py
```

Exit code: 0 (command completed successfully; no shell error reported).

Stdout (verbatim):

```
server.mjs_bytes=5911 index.html_bytes=10444
sha256_two_files: n=200 median_ms=0.0096 mean_ms=0.0096 min_ms=0.0095 max_ms=0.0130 stdev_ms=0.0004
sha256_last_digest_prefix=89c3f113117356e7
json_payload_chars=70164 records=1000 seed=42
json_parse_1000_records: n=200 median_ms=0.6094 mean_ms=0.6113 min_ms=0.6024 max_ms=0.7216 stdev_ms=0.0117
json_parsed_records=1000
reps=200 warmup=20
```

Comparison to the original recorded run (derived deltas from the two
stdout records only):

| Item | Original (pre-F1/F2) | Post-F1/F2 refresh | Delta |
|---|---:|---:|---:|
| `server.mjs` bytes | 5664 | 5911 | +247 (+4.4%) |
| `index.html` bytes | 7331 | 10444 | +3113 (+42.5%) |
| Total hashed bytes | 12995 | 16355 | +3360 (+25.9%) |
| SHA-256 digest prefix (`index.html`) | `59ad90a4b0ce6656` | `89c3f113117356e7` | changed (expected: file changed) |
| SHA-256 median / mean | 0.0080 / 0.0080 ms | 0.0096 / 0.0096 ms | +0.0016 ms (+20%) |
| JSON payload chars | 70164 | 70164 | unchanged |
| JSON parse median / mean | 0.6100 / 0.6113 ms | 0.6094 / 0.6113 ms | −0.0006 ms median (−0.1%); mean unchanged |

Did the medians move materially?

- JSON parse: **no**. Payload is byte-identical in size (70164 chars,
  same seed/records — the workload's input did not change), and the
  median moved by −0.0006 ms (−0.1%) with the mean unchanged at
  0.6113 ms. Note the refresh run's JSON tail was wider (max 0.7216 vs
  0.6590 ms; stdev 0.0117 vs 0.0075 ms); with single runs per state this
  is recorded as observed spread, not attributed to any change.
- SHA-256: median/mean rose +0.0016 ms (+20%), but the hashed input grew
  +25.9% in total bytes, so this is **not a controlled one-variable
  comparison** and provides no basis for an improvement or regression
  claim about the hashing implementation. In absolute terms the shift
  is 1.6 microseconds per iteration, still sub-0.01 ms.

Conclusion change: **none material.** The refresh corrects byte counts
and digest to the post-F1/F2 fixtures; the order-of-magnitude baseline
(SHA-256 of the two files ≈0.01 ms/iteration; JSON parse of 1000 records
≈0.61 ms/iteration) is unchanged. No improvement is claimed. All
NOT_TESTED items above remain NOT_TESTED (including between-run variance
under unchanged inputs, beyond the two single observations now recorded
for the unchanged JSON workload).
