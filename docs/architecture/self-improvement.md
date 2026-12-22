# Evidence-based self-improvement

The factory improves itself only through measured, reviewed, reversible changes.
No agent may grant itself permissions, weaken a test, or edit the live profile.

## Evidence

Authorized sources: the bounded `factory-runtime` event log (tool name, session,
status, timestamp - never prompts or secrets), task results and check statuses,
dispatch plans, and benchmark output. Missing measurements are recorded as
unknown, never as zero. Retention and redaction are set before collection.

## Failure classes

`research-triager` groups recurring failures into distinct classes:

- permission errors;
- missing dependencies or tools;
- incorrect assumptions or routing;
- test failures;
- review findings.

## Responsible layer

Prefer the cheapest durable fix:

1. a deterministic test or lint rule for a recurring code defect;
2. a narrow skill or routing instruction for a recurring procedure;
3. a permission/policy change, which always needs human review.

## Registry

`config/source/improvement-registry.json` stores versioned candidates. A proposal has:

```json
{
  "proposal_id": "IMP-014",
  "failure_class": "missing-delegation",
  "evidence": ["run-21", "run-24"],
  "candidate": "factory-delegation revision 2",
  "baseline": "factory-delegation revision 1",
  "changed_files": [".opencode/skills/factory-delegation/SKILL.md"],
  "checks": ["small edit", "missing specialist", "no director write"],
  "held_out_result": {"status": "passed", "baseline_pass_rate": 0.8, "candidate_pass_rate": 0.9},
  "review": "pending",
  "rollback": "restore revision 1",
  "permission_expansion": false,
  "weakens_tests": false
}
```

## Promotion rules

`scripts/improvement_registry.py` rejects a candidate when:

- any required field is missing;
- there is no evidence run;
- `permission_expansion` is true;
- `weakens_tests` is true;
- the review is not `approved`;
- the held-out result is pending, failed or lower than the baseline;
- `rollback` is empty.

Promotion also requires the explicit `--human-approved` flag:

```powershell
python scripts/improvement_registry.py --check
python scripts/improvement_registry.py --add candidate.json
python scripts/improvement_registry.py --promote IMP-014 --human-approved
```

The evaluator never controls its own acceptance criteria: held-out cases are
separate from the cases used to tune the candidate, the baseline is kept, and a
candidate may not change the files that judge it. The flags are required booleans
and an approved review needs a reviewer identity.

This is an attestation gate, not a sandbox: a determined maintainer could still
write false attestations. Human review of the actual diff is the enforcement, which
is why promotion is never automatic.

## Post-promotion

Monitor the next runs. Revert on regression and record the reason. Permission
changes, production model settings, external credentials and the live profile
are never changed automatically.
