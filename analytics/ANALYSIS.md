# ANALYSIS — intelligence-analyst (Phase 4, Flow F4 step 2)

Date: 2026-12-16 (date-only in log; script stdout carried a UTC timestamp, see Figures)

## Question

For the Data Engineer's Phase 4 fixture (`fixtures/phase4/data/input.json` and
`output.json`, produced by `data/pipeline.py` — see
`fixtures/phase4/data/DELEGATION_LOG.md`):

1. How many input records were there, and how many were valid vs rejected?
2. What share of inputs was rejected (rejection rate)?
3. Among valid records, what share is complete (`done=true`)?
4. How are valid records distributed per created-date?

## Method

- Script: `analytics/analysis.py` (Python standard library only: `json`, `sys`,
  `collections.Counter`, `datetime`, `pathlib`).
- Path choice (documented in the script docstring): defaults are
  `fixtures/phase4/data/input.json` and `fixtures/phase4/data/output.json`;
  optional argv overrides are `argv[1]` = input path, `argv[2]` = output path.
  The executed run used the defaults (no argv): `python analytics/analysis.py`.
- Definitions / assumptions:
  - `total_input_records` = length of the `input.json` list.
  - `valid_records` = length of the `output.json` list (the pipeline's valid
    output). Valid/rejected are taken from the pipeline outputs as given; the
    pipeline's own validation logic was **not** re-implemented or re-audited here.
  - `rejected_records` = total − valid. `rejection_rate` = rejected / total.
  - `completion_rate_among_valid` = count of valid records with `done is True`
    divided by valid records.
  - `records_per_created_date` = valid records grouped by the calendar-date
    part of `created` (parsed with `datetime.fromisoformat`, then `.date()`),
    sorted by date. Rejected records are excluded from this grouping (id 7 has
    no `created` at all; per the pipeline log it was rejected for missing
    fields).
- Privacy/minimisation: the script prints aggregate counts, rates, and dates
  only — no record titles or other row content.
- Executed exactly once with the single allowed command form
  `python analytics/analysis.py`; all figures below are from that one run
  (stdout reproduced in `analytics/DELEGATION_LOG.md`). No other run, no
  hand-computed figures added.

## Figures (from the executed run only)

```
generated_utc: 2026-12-16T05:37:12.378726+00:00
input_path: fixtures\phase4\data\input.json
output_path: fixtures\phase4\data\output.json
total_input_records: 8
valid_records: 6
rejected_records: 2
rejection_rate: 0.2500 (25.0%)
done_true_among_valid: 3
completion_rate_among_valid: 0.5000 (50.0%)
records_per_created_date (valid records):
  2026-01-01: 1
  2026-01-02: 1
  2026-01-03: 1
  2026-01-04: 1
  2026-01-05: 1
  2026-01-06: 1
valid_records_with_unparseable_created: 0
```

Exit code: the shell tool returned the stdout above with no error and no
failure indication; `analysis.py` ends with `sys.exit(main())` and `main`
returns 0, so exit code 0 is recorded on that basis. A numeric exit-code echo
(e.g. chaining `echo`) was not obtainable under the allowed single-command
pattern, and no chained command was attempted.

## Interpretation

- Pipeline throughput on this fixture: 6 of 8 inputs passed validation;
  2 were rejected (per the upstream log: id 7 missing `done`/`created`,
  id 8 missing `title`). That is the observed rejection rate, 25.0%, on this
  fixture only.
- Completion among valid records is 3 of 6 = 50.0%.
- Valid records are spread one per day over 2026-01-01 to 2026-01-06
  (1 each day, 6 distinct dates) — a pattern built into the synthetic fixture,
  not an observed operational trend.

### Limits — tiny fixture sample (explicit)

- **This is a tiny synthetic fixture (8 inputs, 6 valid), not a production
  sample.** No figure here generalises to any real workload, user behaviour,
  or pipeline quality in operation. Treat every percentage as a description
  of these 8 invented records only.
- Sensitivity: with a denominator of 6 valid records, reclassifying a single
  record would move the completion rate by 1/6 ≈ 16.7 percentage points;
  likewise one record is 12.5% of the 8-input total. Rates at this sample
  size are therefore extremely fragile and no population inference,
  confidence interval as an *estimate*, or trend claim is justified — none
  is made.
- Dates cover six consecutive January 2026 days with exactly one valid record
  each by fixture construction; no seasonality, volume, or timeliness
  conclusion can be drawn.
- `valid`/`rejected` depend entirely on the upstream pipeline's schema and
  its output file, accepted as-is (see `fixtures/phase4/data/DELEGATION_LOG.md`:
  two pipeline runs, exit 0 both). If that classification were wrong, every
  rate here shifts accordingly.

## NOT_TESTED

- Argv path overrides (`python analytics/analysis.py <input> <output>`) —
  NOT_TESTED; only the default-path run above was executed, per the
  exactly-one-command constraint.
- Error handling (missing files, malformed JSON, non-list top level, empty
  lists / division-by-zero paths) — code guards exist but were NOT_TESTED
  by execution.
- Rerun/idempotence of `analysis.py` — NOT_TESTED (single authorised run only).
- Correctness of the upstream pipeline's validation — NOT_TESTED here; the
  upstream log's two exit-0 runs are reported evidence, not re-verified.
- Any production/representative dataset, larger sample, or statistical
  inference — NOT_TESTED and not attempted; fixture data is synthetic/invented.

## Files

- `analytics/analysis.py` — reproducible stdlib-only analysis script.
- `analytics/ANALYSIS.md` — this report.
- `analytics/DELEGATION_LOG.md` — process log with exact command, stdout, exit code, blockers.
- Inputs (read-only, not modified): `fixtures/phase4/data/input.json`,
  `fixtures/phase4/data/output.json`.
