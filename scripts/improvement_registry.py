#!/usr/bin/env python3
"""Evidence-gated, human-reviewed self-improvement registry.

A candidate change is promoted only when it has recorded evidence, a held-out
result, an approved human review and a rollback reference - and only when it
does not broaden permissions or weaken tests. The script never edits live
permissions, model settings or external credentials.

Registry: config/source/improvement-registry.json
Usage:
  python scripts/improvement_registry.py --check
  python scripts/improvement_registry.py --add candidate.json
  python scripts/improvement_registry.py --promote IMP-014 --human-approved
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from config_paths import source

REGISTRY = source("improvement-registry.json")
REQUIRED = ["proposal_id", "failure_class", "evidence", "candidate", "baseline",
            "changed_files", "checks", "held_out_result", "review", "rollback",
            "permission_expansion", "weakens_tests"]
# A candidate may never change the files that judge it.
SELF_JUDGE = {"scripts/improvement_registry.py", "tests/improvement_regression.py",
              "config/source/improvement-registry.json"}


def load(path: Path = REGISTRY) -> dict:
    if not path.is_file():
        return {"schema": 1, "proposals": []}
    return json.loads(path.read_text(encoding="utf-8"))


def errors_for(proposal: dict) -> list[str]:
    errors = [f"missing {key}" for key in REQUIRED if key not in proposal]
    if errors:
        return errors
    if not proposal.get("evidence"):
        errors.append("no evidence run IDs")
    if not proposal.get("changed_files"):
        errors.append("no changed files recorded")
    if not proposal.get("checks"):
        errors.append("no checks recorded")
    if type(proposal.get("permission_expansion")) is not bool:
        errors.append("permission_expansion must be an explicit boolean")
    elif proposal["permission_expansion"]:
        errors.append("candidate broadens permissions")
    if type(proposal.get("weakens_tests")) is not bool:
        errors.append("weakens_tests must be an explicit boolean")
    elif proposal["weakens_tests"]:
        errors.append("candidate weakens tests or hides failures")
    touched = sorted(SELF_JUDGE & set(proposal.get("changed_files") or []))
    if touched:
        errors.append("candidate changes its own evaluation: " + ", ".join(touched))
    if proposal.get("review") not in {"pending", "approved", "rejected"}:
        errors.append("review must be pending, approved or rejected")
    if not proposal.get("rollback"):
        errors.append("no rollback reference")
    return errors


def promotable(proposal: dict, human_approved: bool) -> list[str]:
    errors = errors_for(proposal)
    if proposal.get("review") != "approved":
        errors.append("human review is not approved")
    if proposal.get("review") == "approved" and not str(proposal.get("reviewed_by") or "").strip():
        errors.append("approved review has no reviewer identity")
    if not human_approved:
        errors.append("explicit human approval flag is required")
    held = proposal.get("held_out_result")
    if not isinstance(held, dict) or held.get("status") != "passed":
        errors.append("held-out result is not a recorded pass")
    elif not all(isinstance(held.get(k), (int, float))
                 for k in ("baseline_pass_rate", "candidate_pass_rate")):
        errors.append("held-out result lacks numeric baseline and candidate rates")
    elif held["candidate_pass_rate"] < held["baseline_pass_rate"]:
        errors.append("candidate pass rate regressed against baseline")
    return errors


def save(doc: dict, path: Path = REGISTRY) -> None:
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    doc = load()
    if "--check" in argv:
        problems = []
        ids = [p.get("proposal_id") for p in doc.get("proposals", [])]
        if len(ids) != len(set(ids)):
            problems.append("duplicate proposal_id")
        for proposal in doc.get("proposals", []):
            problems += [f"{proposal.get('proposal_id')}: {e}" for e in errors_for(proposal)]
        print("PASS" if not problems else "FAIL\n  - " + "\n  - ".join(problems))
        return 0 if not problems else 1
    if "--add" in argv:
        candidate = json.loads(Path(argv[argv.index("--add") + 1]).read_text(encoding="utf-8"))
        errors = errors_for(candidate)
        if errors:
            print("REJECTED\n  - " + "\n  - ".join(errors))
            return 1
        doc.setdefault("proposals", []).append(candidate)
        save(doc)
        print(f"added {candidate['proposal_id']} as pending review")
        return 0
    if "--promote" in argv:
        pid = argv[argv.index("--promote") + 1]
        found = next((p for p in doc.get("proposals", []) if p.get("proposal_id") == pid), None)
        if not found:
            print(f"unknown proposal {pid}")
            return 1
        errors = promotable(found, "--human-approved" in argv)
        if errors:
            print("BLOCKED\n  - " + "\n  - ".join(errors))
            return 1
        found["status"] = "promoted"
        save(doc)
        print(f"promoted {pid}; rollback: {found['rollback']}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
