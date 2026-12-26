"""Validate bounded review transitions from recorded task evidence."""


def next_step(area, attempt, findings, evidence, approved=False, limit=2):
    """Return a routing decision for the orchestrator to execute."""
    if area not in ("visual", "backend") or attempt < 0 or limit < 1:
        raise ValueError("Invalid review state")
    lead = "creative-director" if area == "visual" else "backend-lead"
    qa = "visual-qa" if area == "visual" else "backend-qa"
    if not evidence:
        return {"action": "blocked", "owner": lead, "reason": "Fresh evidence required"}
    if not findings:
        return {"action": "complete", "owner": qa}
    if attempt >= limit:
        return {"action": "blocked", "owner": lead, "reason": "Repair limit reached"}
    if area == "visual" and any(f.get("direction_change") for f in findings) and not approved:
        return {"action": "approval", "owner": lead}
    return {"action": "repair", "owner": lead, "next_reviewer": qa, "attempt": attempt + 1}


def review_loop(area, review, repair, snapshot, limit=2, host_approved=False, read_only=False):
    """Run independent reviews with bounded repairs and reject stale evidence."""
    previous = None
    for attempt in range(limit + 1):
        current = snapshot()
        if not current or current == previous:
            return {"action": "blocked", "reason": "Evidence missing or unchanged"}
        result = review(current)
        if not isinstance(result, dict) or result.get("snapshot") != current:
            return {"action": "blocked", "reason": "Review evidence mismatch"}
        if not result.get("findings") and result.get("approved") is not True:
            return {"action": "blocked", "reason": "Explicit QA approval required"}
        decision = next_step(area, attempt, result.get("findings", []),
                             result.get("evidence"), host_approved, limit)
        if decision["action"] != "repair":
            return decision
        if read_only:
            return {"action": "blocked", "reason": "Read-only review found issues"}
        previous = current
        if not repair(decision, result["findings"]):
            return {"action": "blocked", "reason": "Repair failed"}
    return {"action": "blocked", "reason": "Review limit reached"}
