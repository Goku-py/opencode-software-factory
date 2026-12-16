"""Stdlib-only todo pipeline: validate fixture records and write sorted output.

Contract:
- Input: JSON list of records at argv[1] (default fixtures/phase4/data/input.json).
- Schema per record: {id: int (not bool), title: non-empty str,
  done: bool, created: str parseable by datetime.fromisoformat}.
- Output: valid records only, sorted by id, written to
  fixtures/phase4/data/output.json (or argv[2] if given), reconstructed
  field order id,title,done,created, indent=2, trailing newline.
- Summary printed to stdout: total, valid, rejected with reasons.
- Idempotent: no timestamps/randomness in output; rerun overwrites
  output.json with byte-identical content for identical input.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_INPUT = Path("fixtures/phase4/data/input.json")
DEFAULT_OUTPUT = Path("fixtures/phase4/data/output.json")
REQUIRED_FIELDS = ("id", "title", "done", "created")


def validate_record(record):
    """Return list of rejection reasons; empty list means valid."""
    if not isinstance(record, dict):
        return ["record is not a JSON object"]

    reasons = []
    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        reasons.append("missing fields: " + ", ".join(missing))
        # Further type checks only make sense for present fields; report
        # missing-field reasons alone to keep rejection output clear.
        return reasons

    rid = record["id"]
    if isinstance(rid, bool) or not isinstance(rid, int):
        reasons.append("field 'id' must be int")

    title = record["title"]
    if not isinstance(title, str) or not title.strip():
        reasons.append("field 'title' must be a non-empty string")

    if not isinstance(record["done"], bool):
        reasons.append("field 'done' must be bool")

    created = record["created"]
    if not isinstance(created, str):
        reasons.append("field 'created' must be an ISO datetime string")
    else:
        try:
            datetime.fromisoformat(created)
        except ValueError:
            reasons.append("field 'created' must be an ISO datetime string")

    return reasons


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    input_path = Path(argv[0]) if len(argv) > 0 else DEFAULT_INPUT
    output_path = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT

    with input_path.open(encoding="utf-8") as fh:
        records = json.load(fh)

    if not isinstance(records, list):
        print(f"error: input must be a JSON list: {input_path}")
        return 1

    valid = []
    rejected = []  # list of (index, id-or-None, reasons)
    for index, record in enumerate(records):
        reasons = validate_record(record)
        if reasons:
            rid = record.get("id") if isinstance(record, dict) else None
            rejected.append((index, rid, reasons))
        else:
            valid.append(
                {
                    "id": record["id"],
                    "title": record["title"],
                    "done": record["done"],
                    "created": record["created"],
                }
            )

    valid.sort(key=lambda r: r["id"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(valid, indent=2) + "\n"
    output_path.write_text(text, encoding="utf-8")

    print(f"input: {input_path}")
    print(f"output: {output_path}")
    print(f"total: {len(records)}")
    print(f"valid: {len(valid)}")
    print(f"rejected: {len(rejected)}")
    for index, rid, reasons in rejected:
        label = f"id={rid}" if rid is not None else "id=<missing>"
        print(f"rejected[{index}] {label}: {'; '.join(reasons)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
