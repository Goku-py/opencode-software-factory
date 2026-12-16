# Delegation Log — performance-engineer (Phase 4, Flow F6 step 2)

- Start: 2026-12-16 (date-only; no precise clock/time available in this session — stated explicitly per dispatch)
- Agent: performance-engineer (subagent, no delegation)
- Task: Create reproducible micro-benchmark baseline in owned tree `perf/`:
  1. `perf/baseline.py` — stdlib-only, SHA-256 of fixture files repeated 200x, JSON parse of generated 1000-record array repeated 200x, print medians/means in ms, fixed seed.
  2. Run exactly `python perf/baseline.py` (single invocation).
  3. `perf/PERF.md` — workload, environment assumptions, measured results from the run only, variance note, NOT_TESTED items.
- Prerequisite read first: `fixtures/phase4/infra/CI_PLAN.md` (labels browser/CI execution NOT_TESTED; context only, not a perf baseline).
- Files created:
  - `perf/DELEGATION_LOG.md` (this file; written first, at start)
  - `perf/baseline.py` — stdlib-only micro-benchmark (workloads A/B below)
  - `perf/PERF.md` — workload, environment assumptions, measured results, variance note, NOT_TESTED items
- Exact command (single invocation, no chaining, no extra args): `python perf/baseline.py`
- Exit code: 0 (command completed successfully; no shell error reported)
- Stdout (verbatim):

```
server.mjs_bytes=5664 index.html_bytes=7331
sha256_two_files: n=200 median_ms=0.0080 mean_ms=0.0080 min_ms=0.0079 max_ms=0.0131 stdev_ms=0.0004
sha256_last_digest_prefix=59ad90a4b0ce6656
json_payload_chars=70164 records=1000 seed=42
json_parse_1000_records: n=200 median_ms=0.6100 mean_ms=0.6113 min_ms=0.6022 max_ms=0.6590 stdev_ms=0.0075
json_parsed_records=1000
reps=200 warmup=20
```

- Results recorded in `perf/PERF.md` from this run only: SHA-256 median 0.0080 ms /
  mean 0.0080 ms (n=200); JSON parse median 0.6100 ms / mean 0.6113 ms (n=200).
  Single process invocation — baseline evidence only, no improvement claimed.
- Blockers: none. Notes/limits (not blockers): exact Python version/CPU/load not
  captured (shell restricted to `python perf/*`); between-run variance NOT_TESTED
  (one invocation per dispatch); no server/network/browser measurement, per task.
- End: 2026-12-16 (date-only; no precise clock available in this session — stated explicitly per dispatch)

Status: COMPLETE

## Follow-up entry — Post-F1/F2 refresh (review Low-2 cure), 2026-12-16

- Date: 2026-12-16 (date-only; no precise clock available in this session)
- Task: Re-run baseline after F1/F2 fixture changes (backend `/api/stats`,
  frontend CSS token block) invalidated the original byte counts/digest;
  append refresh section to `perf/PERF.md` and this matching log entry.
  Owned tree `perf/` only; no other files modified.
- Files modified: `perf/PERF.md` (appended "Post-F1/F2 refresh" section),
  `perf/DELEGATION_LOG.md` (this entry). `perf/baseline.py` unchanged.
- Exact command (single clean invocation, no chaining, no extra args):
  `python perf/baseline.py`
- Exit code: 0 (command completed successfully; no shell error reported)
- Stdout (verbatim):

```
server.mjs_bytes=5911 index.html_bytes=10444
sha256_two_files: n=200 median_ms=0.0096 mean_ms=0.0096 min_ms=0.0095 max_ms=0.0130 stdev_ms=0.0004
sha256_last_digest_prefix=89c3f113117356e7
json_payload_chars=70164 records=1000 seed=42
json_parse_1000_records: n=200 median_ms=0.6094 mean_ms=0.6113 min_ms=0.6024 max_ms=0.7216 stdev_ms=0.0117
json_parsed_records=1000
reps=200 warmup=20
```

- Comparison recorded in `perf/PERF.md`: bytes 5664→5911 and 7331→10444,
  digest prefix `59ad90a4b0ce6656`→`89c3f113117356e7`; SHA-256 median
  0.0080→0.0096 ms (+20%, but hashed input +25.9% — not controlled, no
  improvement/regression claim); JSON median 0.6100→0.6094 ms, mean
  unchanged 0.6113 ms (payload unchanged). Conclusions unchanged materially.
- Blockers: none.
- End: 2026-12-16 (date-only; no precise clock available in this session)

Status: COMPLETE (follow-up)
