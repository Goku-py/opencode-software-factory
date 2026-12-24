---
name: code-review
description: Independently review a diff against the request and acceptance criteria.
---

# Code Review

1. Read the task brief, diff and surrounding code. Inspect callers, boundaries and tests.
2. For each suspected defect, identify a concrete input or state and resulting wrong behavior.
3. Verify findings against existing guards. Report severity, location, evidence and suggested correction.
4. State checks performed and areas not reviewed. For a disputed or high impact finding, give the orchestrator the evidence needed for a peer to check it independently.
5. Report the result to the orchestrator. Do not edit the reviewed code or delegate.
