#!/usr/bin/env python3
"""Phase 4 F4 step 2 analysis (stdlib-only).

Reads the Data Engineer fixture pair and prints aggregate figures only
(no record titles are printed).

Path choice (documented):
  - Defaults: fixtures/phase4/data/input.json, fixtures/phase4/data/output.json
  - Optional argv overrides: argv[1] = input path, argv[2] = output path
    e.g. python analytics/analysis.py [input.json [output.json]]

Figures computed:
  - total input records       = len(input.json list)
  - valid records             = len(output.json list)  (pipeline's valid output)
  - rejected records          = total - valid
  - rejection rate            = rejected / total
  - completion rate (valid)   = count(done is True in valid) / valid
  - records per created-date  = count of valid records grouped by the
                                calendar-date part of `created` (ISO date)
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_INPUT = Path("fixtures/phase4/data/input.json")
DEFAULT_OUTPUT = Path("fixtures/phase4/data/output.json")


def load_json_list(path: Path):
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a JSON list, got {type(data).__name__}")
    return data


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    input_path = Path(argv[0]) if len(argv) >= 1 else DEFAULT_INPUT
    output_path = Path(argv[1]) if len(argv) >= 2 else DEFAULT_OUTPUT

    input_records = load_json_list(input_path)
    valid_records = load_json_list(output_path)

    total = len(input_records)
    valid = len(valid_records)
    rejected = total - valid
    rejection_rate = (rejected / total) if total else 0.0

    done_count = sum(1 for r in valid_records if r.get("done") is True)
    completion_rate = (done_count / valid) if valid else 0.0

    per_date = Counter()
    unparsed_created = 0
    for r in valid_records:
        created = r.get("created")
        try:
            # Accept ISO dates / datetimes; group by calendar date part.
            dt = datetime.fromisoformat(str(created))
            day = dt.date().isoformat()
        except ValueError:
            unparsed_created += 1
            continue
        per_date[day] += 1

    now_note = datetime.now(timezone.utc).isoformat()  # execution timestamp for stdout only

    print(f"generated_utc: {now_note}")
    print(f"input_path: {input_path}")
    print(f"output_path: {output_path}")
    print(f"total_input_records: {total}")
    print(f"valid_records: {valid}")
    print(f"rejected_records: {rejected}")
    print(f"rejection_rate: {rejection_rate:.4f} ({rejection_rate * 100:.1f}%)")
    print(f"done_true_among_valid: {done_count}")
    print(f"completion_rate_among_valid: {completion_rate:.4f} ({completion_rate * 100:.1f}%)")
    print("records_per_created_date (valid records):")
    if per_date:
        for day in sorted(per_date):
            print(f"  {day}: {per_date[day]}")
    else:
        print("  (none)")
    print(f"valid_records_with_unparseable_created: {unparsed_created}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
