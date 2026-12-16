#!/usr/bin/env python3
"""Duplicate-issue grouping by normalized root cause (Trust Ladder Step A).

Stdlib only. Reads a JSON list of issues ``[{"id", "title", "root_cause"}, ...]``
from argv[1] (default: ``fixtures/phase4/qa/issues.sample.json``, resolved from
this script's repo root so cwd does not matter), groups entries whose
``root_cause`` normalizes identically, and prints each group with its member
ids and count in deterministic sorted order.

Normalization is lexical only: lowercase, then every run of non-alphanumeric
characters (whitespace and punctuation alike) collapses to a single space,
with leading/trailing space stripped.  Token order is preserved, so distinct
root causes do NOT merge -- in particular word reordering or synonym wording
will not group (a conservative false-negative, by design: see
``fixtures/phase4/qa/DEDUPE.md`` limits).

Exit codes: 0 when a grouping report is printed (entries that are not objects
or lack a usable ``id``/``root_cause`` are reported as INVALID lines and
counted in the summary, never silently dropped or grouped); 2 when the input
cannot be read, is not valid JSON, or is not a JSON list.

Director run (from repo root):

    python tests/issue_dedupe.py
    python tests/issue_dedupe.py <path-to-issues.json>
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "fixtures" / "phase4" / "qa" / "issues.sample.json"


def normalize_root_cause(text):
    """Lowercase; collapse every whitespace/punctuation run to one space; strip."""
    lowered = text.lower()
    spaced = "".join(ch if ch.isalnum() else " " for ch in lowered)
    return " ".join(spaced.split())


def main(argv):
    source = Path(argv[1]).resolve() if len(argv) > 1 else DEFAULT_SOURCE
    try:
        raw = source.read_text(encoding="utf-8")
    except OSError as exc:
        print("ERROR could not read source %s: %s" % (source, exc))
        return 2
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print("ERROR invalid JSON in %s: %s" % (source, exc))
        return 2
    if not isinstance(data, list):
        print("ERROR top-level JSON in %s is not a list (got %s)"
              % (source, type(data).__name__))
        return 2

    groups = {}  # normalized root_cause -> list of (id, original root_cause)
    invalid = []
    for index, entry in enumerate(data):
        if not isinstance(entry, dict):
            invalid.append("index=%d not an object: %r" % (index, entry))
            continue
        issue_id = entry.get("id")
        root_cause = entry.get("root_cause")
        if not isinstance(issue_id, str) or not issue_id.strip():
            invalid.append("index=%d missing/invalid id: %r" % (index, entry))
            continue
        if not isinstance(root_cause, str) or not normalize_root_cause(root_cause):
            invalid.append("id=%s missing/invalid root_cause: %r"
                           % (issue_id.strip(), entry))
            continue
        key = normalize_root_cause(root_cause)
        groups.setdefault(key, []).append((issue_id.strip(), root_cause.strip()))

    # Deterministic order: groups by descending size, then normalized cause;
    # member ids sorted lexicographically within each group.
    ordered = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))

    print("source=%s" % source)
    print("issues=%d groups=%d invalid=%d" % (len(data), len(ordered), len(invalid)))
    for number, (key, members) in enumerate(ordered, start=1):
        members_sorted = sorted(members, key=lambda m: m[0])
        ids = [m[0] for m in members_sorted]
        representative = members_sorted[0][1]
        print("group %d: count=%d ids=%s root_cause=%r normalized=%r"
              % (number, len(ids), ",".join(ids), representative, key))
    for line in invalid:
        print("INVALID %s" % line)
    print("summary: %d issues in %d groups (%s), %d invalid"
          % (len(data) - len(invalid), len(ordered),
             ", ".join("group %d=%d" % (i, len(m))
                       for i, (_, m) in enumerate(ordered, start=1)) or "none",
             len(invalid)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
