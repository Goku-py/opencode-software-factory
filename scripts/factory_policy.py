#!/usr/bin/env python3
"""Shared, deterministic policy model for the V21 factory.

One implementation of the rules that permission tests, ownership checks, the
dispatcher and validators all use, so they cannot disagree:

* OpenCode permission lists are ordered and the LAST matching rule wins.
* Agent rules append to global rules, so an agent must re-state a narrow deny
  after any broad allow it adds.
* Writable ownership is compared on normalized path segments (case-insensitive,
  forward slashes, no ``.``/``..`` escapes), never on raw strings.
* A check status is one of passed, failed, skipped, blocked, not_applicable.
  ``skipped`` is never treated as ``passed``.

Stdlib only. This module models the documented semantics; it does not replace a
live runtime probe.
"""
from __future__ import annotations

import json
import re
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "config" / "agent-catalog.json"

STATUSES = ("passed", "failed", "skipped", "blocked", "not_applicable")
PASSING = {"passed", "not_applicable"}

RULE = re.compile(
    r'-\s+action:\s*(\S+)\s*\n\s+resource:\s*"?([^"\n]+?)"?\s*\n\s+effect:\s*(\S+)'
)


def load_catalog(path: Path | None = None) -> dict:
    return json.loads((path or CATALOG).read_text(encoding="utf-8"))


def catalog_agents(path: Path | None = None) -> dict[str, dict]:
    return {a["id"]: a for a in load_catalog(path)["agents"]}


# --- permissions -----------------------------------------------------------

def parse_rules(text: str) -> list[tuple[str, str, str]]:
    """Return (action, resource, effect) triples from an agent file body."""
    fm = text.split("---")[1] if text.startswith("---") else ""
    norm = lambda s: s.strip().strip('"').strip("'")
    return [(norm(a), norm(r), norm(e)) for a, r, e in RULE.findall(fm)]


def effective(rules, action: str, resource: str) -> str | None:
    """Last matching rule wins; None means nothing matched."""
    result = None
    for a, r, e in rules:
        if fnmatchcase(action, a) and fnmatchcase(resource, r):
            result = e
    return result


def read_agent_rules(agent_id: str, agents_dir: Path | None = None):
    path = (agents_dir or ROOT / ".opencode" / "agents") / f"{agent_id}.md"
    return parse_rules(path.read_text(encoding="utf-8", errors="replace"))


# --- ownership -------------------------------------------------------------

def normalize_path(value: str) -> str:
    """Canonical relative path: forward slashes, lowercase, no escapes."""
    text = str(value).replace("\\", "/").strip().strip('"').strip("'")
    while text.startswith("./"):
        text = text[2:]
    text = text.lstrip("/")
    parts: list[str] = []
    for segment in text.split("/"):
        if segment in ("", "."):
            continue
        if segment == "..":
            if parts:
                parts.pop()
            continue
        parts.append(segment.lower())
    return "/".join(parts)


def is_unsafe_relative_path(value: str) -> bool:
    """True for an absolute path or one whose ``..`` escapes the starting point.

    ``../frontend`` must not be normalized into the owned ``frontend`` tree.
    """
    raw = str(value).replace("\\", "/").strip().strip('"').strip("'")
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return True
    depth = 0
    for segment in raw.split("/"):
        if segment in ("", "."):
            continue
        if segment == "..":
            if depth == 0:
                return True
            depth -= 1
        else:
            depth += 1
    return False


def base_path(value: str) -> str:
    """Strip the installer's leading ``*/`` and trailing ``/*`` from a pattern."""
    text = normalize_path(value)
    while text.startswith("*/"):
        text = text[3:]
    if text.endswith("/*"):
        text = text[:-2]
    return text


def paths_overlap(a: str, b: str) -> bool:
    """True when two writable areas share a path segment prefix."""
    left = base_path(a).split("/")
    right = base_path(b).split("/")
    width = min(len(left), len(right))
    return left[:width] == right[:width]


def path_contained_in(child: str, parent: str) -> bool:
    """True when ``child`` equals ``parent`` or is a strict descendant of it.

    Unlike overlap, a parent of the owned area is NOT contained: a task may not
    be assigned ``src`` when the owner only owns ``src/pages``.
    """
    kid = normalize_path(child).split("/")
    area = base_path(parent).split("/")
    return len(kid) >= len(area) and kid[:len(area)] == area


def ownership_conflicts(agents: dict[str, dict] | None = None) -> list[dict]:
    """Every pair of different owners whose writable trees overlap."""
    agents = agents if agents is not None else catalog_agents()
    conflicts = []
    items = [(aid, p) for aid, a in sorted(agents.items()) for p in a.get("write_paths", [])]
    for i, (owner_a, path_a) in enumerate(items):
        for owner_b, path_b in items[i + 1:]:
            if owner_a != owner_b and paths_overlap(path_a, path_b):
                conflicts.append({"owner_a": owner_a, "path_a": path_a,
                                  "owner_b": owner_b, "path_b": path_b})
    return conflicts


def expand_write_pattern(path: str) -> list[str]:
    """Emit both the local and nested forms of an assigned writable path.

    Files are emitted exactly: a nested ``*/README.md`` would let a root-doc
    owner write ``tests/README.md`` inside another owner's tree.
    """
    raw = str(path).replace("\\", "/").strip().strip('"')
    if raw.endswith("*"):
        return [raw, f"*/{raw}"]
    if "." in raw.rsplit("/", 1)[-1]:  # a file such as README.md
        return [raw]
    return [f"{raw}/*", f"*/{raw}/*"]


# --- evidence and retries --------------------------------------------------

def check_status_ok(status: str) -> bool:
    """Only passed/not_applicable are acceptable; an unknown status blocks."""
    return status in PASSING


def evidence_gate(checks: list[dict], revision: str, verified_revision: str | None) -> dict:
    """Ready only when every required check passed on the integrated revision.

    A check carries ``required`` (default True), ``status`` and the ``revision``
    it observed. Evidence from another revision is stale and must be rerun.
    """
    required = [c for c in checks if c.get("required", True)]
    stale = [c for c in required if c.get("revision") != revision]
    blocking = [c for c in required if not check_status_ok(c.get("status", "blocked"))]
    reasons = []
    if not required:
        reasons.append("no required checks")
    if verified_revision is not None and verified_revision != revision:
        reasons.append(f"verified revision {verified_revision} != integrated revision {revision}")
    if stale:
        reasons.append(f"{len(stale)} required check(s) missing the integrated revision")
    if blocking:
        reasons.append("required checks not passing: " + ", ".join(
            f"{c.get('name', '?')}={c.get('status', 'blocked')}" for c in blocking))
    return {"ready": not reasons, "reasons": reasons,
            "statuses": {s: sum(1 for c in checks if c.get("status") == s) for s in STATUSES}}


def retry_decision(attempts: list[dict], max_attempts: int = 2,
                   new_evidence: bool = False) -> dict:
    """Bound retries: stop after the limit or on an identical failure.

    ``attempts`` items are ``{"check": str, "status": str, "evidence": str}``.
    A retry is allowed only with a changed condition (new evidence) or a
    different failure, and only below the attempt budget.
    """
    if len(attempts) >= max_attempts:
        return {"retry": False, "reason": f"attempt budget {max_attempts} exhausted"}
    if len(attempts) >= 2 and not new_evidence:
        previous, current = attempts[-2], attempts[-1]
        if (current.get("check"), current.get("status")) == (previous.get("check"), previous.get("status")):
            return {"retry": False, "reason": "identical failure without new evidence"}
    if attempts and not new_evidence and attempts[-1].get("status") == "blocked":
        return {"retry": False, "reason": "blocked attempt needs a changed condition"}
    return {"retry": True, "reason": "new attempt within budget"}


# --- concurrency bounds ----------------------------------------------------

def concurrency_limit(mode: str, catalog: dict | None = None) -> int:
    catalog = catalog or load_catalog()
    return int(catalog["concurrency"].get(mode.lower(), 1))
