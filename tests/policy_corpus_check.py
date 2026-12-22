#!/usr/bin/env python3
"""V22 policy corpus gate: report current vs target, never fail before V22 lands.

Loads the two authored corpora and validates their shape:

* ``tests/policy-scenarios.json`` - representative operations with a
  ``current_v21_effect`` and an ``expected_v22_effect``.
* ``tests/fixtures/policy/paths.json`` - adversarial path fixtures with a
  ``normalized`` canonical path, an ``active``/``deferred`` status and owner
  claims.
* ``tests/fixtures/policy/shell.json`` - test-first shell-write rows and unit
  rows. While ``factory_policy.classify_shell`` (or a unit's function) is
  absent every row is printed as ``PENDING_IMPL`` and never skipped or failed.

The current effect (``current_v21_effect``) is recomputed from the global rules in
``config/generated/opencode.template.json`` plus each agent's frontmatter, using the one
shared normalizer/policy model in ``scripts/factory_policy.py`` - it is not read
from the row and not a live tool denial. A row whose current effect differs from
the V22 target (including ``unknown`` or ``blocked``) is reported as
``TARGET_PENDING``; it is never dropped or silently counted as a pass.

Modes
-----
default        Report only. Prints the per-row table and a summary, then exits
               ``0`` even when rows are pending. This is the pre-V22 state: the
               corpus must exist and stay green while the redesign is unbuilt.
``--strict``   Exit ``1`` when any row's target is not met (a pending, blocked or
               ``unknown`` row is not met). Use after the V22 policy lands.
``--observed`` ``--observed FILE`` reads a JSON object mapping row id to an
               observed effect (``allow``/``ask``/``deny``/``blocked``/``unknown``)
               and uses it instead of the derived effect. A row id that is absent
               from the file is treated as ``unknown`` (so it fails ``--strict``),
               never as the recorded value. An id that is not in the corpus is an
               error, not ignored.

Exit codes: ``0`` report/clean strict, ``1`` strict target not met, ``2``
malformed corpus or arguments. Stdlib only; deterministic.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from factory_policy import (  # noqa: E402
    base_path,
    catalog_agents,
    effective,
    normalize_path,
    read_agent_rules,
)
import factory_policy  # noqa: E402

SCENARIOS = ROOT / "tests" / "policy-scenarios.json"
PATHS = ROOT / "tests" / "fixtures" / "policy" / "paths.json"
SHELL = ROOT / "tests" / "fixtures" / "policy" / "shell.json"
TEMPLATE = ROOT / "config" / "generated" / "opencode.template.json"
CATALOG = ROOT / "config" / "source" / "agent-catalog.json"

SCENARIO_SCHEMA = "policy-scenarios/v1"
PATHS_SCHEMA = "policy-paths/v1"
SHELL_SCHEMA = "policy-shell/v1"

TOOLS = {"edit", "read", "shell", "subagent", "skill", "external_directory"}
EFFECTS = {"allow", "ask", "deny"}
CURRENT_EFFECTS = EFFECTS | {"unknown", "blocked"}
SOURCES = {"owner-report", "phase0", "design"}
MODES = {"single-src", "multi-repo"}
PLATFORMS = {"windows", "posix"}
OPAQUE = {None, "inline_code", "script_run", "package", "build"}
SHELL_STATUS = {"active", "pending_impl"}

SCENARIO_REQUIRED = ("id", "agent", "tool", "target", "expected_v22_effect",
                     "current_v21_effect", "reason", "source")
PATHS_REQUIRED = ("id", "raw", "normalized", "expected_owner",
                  "must_not_resolve_to_owner")
SHELL_REQUIRED = ("id", "agent", "command", "expected_effect", "expected_write_targets",
                  "expected_opaque", "reason", "status", "source")

# Approved V22 roster ids (docs/architecture/v22-roster.md). The catalog may
# not yet carry the 33-role V22 roster while the merge is in flight; accepting
# these ids lets the corpus describe the target without weakening the enum checks.
V22_TARGET_IDS = {
    "factory-director", "research-triager", "requirements-analyst", "solution-architect",
    "frontend-engineer", "backend-engineer", "data-engineer", "ai-workflow-engineer",
    "platform-engineer", "performance-engineer", "design-reviewer", "qa-verifier",
    "security-reviewer", "code-reviewer", "factory-maintainer", "bug-reproducer",
    "api-contract-reviewer", "accessibility-reviewer", "ui-state-engineer",
    "integration-engineer", "test-engineer", "migration-reviewer", "dependency-reviewer",
    "observability-engineer", "evaluation-engineer", "routing-evaluator", "policy-auditor",
    "reliability-reviewer", "release-reviewer", "documentation-engineer",
    "client-delivery-reviewer", "privacy-reviewer", "mobile-desktop-engineer",
}

DRIVE = re.compile(r"^[A-Za-z]:")
REDIRECT = re.compile(r"(?:>|>>|Set-Content|Out-File|tee)\s+([^\s;|&]+)", re.IGNORECASE)
DESTRUCTIVE = re.compile(r"(^|[\s;&|])(rm|del|erase|rmdir|format|mkfs|Remove-Item)\b",
                        re.IGNORECASE)
SENSITIVE = re.compile(
    r"(^|/)(\.env($|\.|:)|\.git(/|$)|\.ssh(/|$)|id_rsa$|id_ed25519$|[^/]*\.pem$)")


class CorpusError(Exception):
    """A malformed corpus or argument; exits 2."""


# --- ownership helpers built on the shared normalizer ----------------------

def segments(path: str) -> list[str]:
    return [s.lower() for s in path.replace("\\", "/").split("/") if s not in ("", ".")]


def owned_by(path: str, owner: str, write_paths: dict[str, list[str]]) -> bool:
    """True when ``path`` falls in ``owner``'s writable area.

    Uses the shared ``base_path`` for the area. A path that escapes (``..``),
    is rooted/UNC or drive-qualified is never owned, even if an owner name
    appears later in it - that is the exact bypass this corpus guards.
    """
    text = path.replace("\\", "/")
    segs = segments(text)
    if any(s == ".." for s in segs):
        return False
    if text.startswith("/") or DRIVE.match(text):
        return False
    for pattern in write_paths.get(owner, []):
        area = [s for s in base_path(pattern).split("/") if s]
        if not area:
            continue
        for i in range(len(segs) - len(area) + 1):
            if segs[i:i + len(area)] == area:
                return True
    return False


def is_sensitive(path: str) -> bool:
    return bool(SENSITIVE.search(path.replace("\\", "/").lower()))


# --- loading ---------------------------------------------------------------

def load_json(path: Path) -> dict:
    if not path.is_file():
        raise CorpusError(f"missing file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CorpusError(f"{path.name}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise CorpusError(f"{path.name}: top level must be an object")
    return data


def load_write_paths() -> dict[str, list[str]] | None:
    if not CATALOG.is_file():
        return None
    try:
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        return {a["id"]: a.get("write_paths", []) for a in catalog.get("agents", [])}
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def global_rules() -> list[tuple[str, str, str]]:
    if not TEMPLATE.is_file():
        raise CorpusError(f"missing file: {TEMPLATE}")
    data = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    return [(r["action"], r["resource"], r["effect"]) for r in data.get("permissions", [])]


def agent_rule_map(agents: dict[str, dict],
                   globals_: list[tuple[str, str, str]]) -> dict[str, list]:
    return {aid: globals_ + read_agent_rules(aid) for aid in agents}


def derive_current(agent: str, tool: str, target: str,
                   rules: dict[str, list]) -> str | None:
    if agent not in rules:
        return None
    return effective(rules[agent], tool, target)


# --- validation ------------------------------------------------------------

def require_string(row: dict, key: str, errors: list[str], where: str,
                   allow_null: bool = False) -> None:
    value = row.get(key)
    if value is None and allow_null:
        return
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where}: '{key}' must be a non-empty string"
                      + (" or null" if allow_null else ""))


def validate_scenarios(data: dict, catalog_ids: set[str] | None,
                       write_paths: dict[str, list[str]] | None) -> list[str]:
    errors: list[str] = []
    if data.get("schema") != SCENARIO_SCHEMA:
        errors.append(f"policy-scenarios: schema must be {SCENARIO_SCHEMA!r}")
    if not isinstance(data.get("notes"), str) or not data["notes"].strip():
        errors.append("policy-scenarios: a non-empty 'notes' field is required")
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append("policy-scenarios: 'rows' must be a non-empty list")
        return errors
    seen: set[str] = set()
    for index, row in enumerate(rows):
        where = f"policy-scenarios rows[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{where}: must be an object")
            continue
        for key in SCENARIO_REQUIRED:
            require_string(row, key, errors, where)
        rid = row.get("id")
        if isinstance(rid, str):
            where = f"policy-scenarios {rid}"
            if rid in seen:
                errors.append(f"{where}: duplicate id")
            seen.add(rid)
        if row.get("tool") not in TOOLS:
            errors.append(f"{where}: tool {row.get('tool')!r} not in {sorted(TOOLS)}")
        if row.get("expected_v22_effect") not in EFFECTS:
            errors.append(f"{where}: expected_v22_effect must be one of {sorted(EFFECTS)}")
        if row.get("current_v21_effect") not in CURRENT_EFFECTS:
            errors.append(f"{where}: current_v21_effect must be one of {sorted(CURRENT_EFFECTS)}")
        if row.get("source") not in SOURCES:
            errors.append(f"{where}: source {row.get('source')!r} not in {sorted(SOURCES)}")
        if "mode" in row and row["mode"] not in MODES:
            errors.append(f"{where}: mode {row['mode']!r} not in {sorted(MODES)}")
        if "platform" in row and row["platform"] not in PLATFORMS:
            errors.append(f"{where}: platform {row['platform']!r} not in {sorted(PLATFORMS)}")
        agent = row.get("agent")
        if isinstance(agent, str) and agent != "any" and catalog_ids is not None \
                and agent not in (set(catalog_ids) | V22_TARGET_IDS):
            errors.append(f"{where}: agent {agent!r} is not in the catalog or V22 roster")
        # Cross-check writable claims against catalog ownership (never weaken a deny).
        if write_paths is not None and isinstance(agent, str) and agent in write_paths:
            target = row.get("target", "")
            expected = row.get("expected_v22_effect")
            if row.get("tool") == "edit" and isinstance(target, str):
                if expected in ("allow", "ask") and not owned_by(target, agent, write_paths):
                    errors.append(f"{where}: {agent} has no write path covering {target!r}")
                if expected == "deny" and not is_sensitive(target) and ".." not in target \
                        and owned_by(target, agent, write_paths):
                    errors.append(f"{where}: denies its own writable area {target!r} "
                                  "without a sensitive-path reason")
            if row.get("tool") == "shell" and isinstance(target, str):
                match = REDIRECT.search(target)
                if match and not DESTRUCTIVE.search(target):
                    written = match.group(1).strip("\"'")
                    if expected in ("allow", "ask") and not owned_by(written, agent, write_paths):
                        errors.append(f"{where}: shell write {written!r} is outside {agent}'s area")
                    if expected == "deny" and not is_sensitive(written) \
                            and owned_by(written, agent, write_paths):
                        errors.append(f"{where}: denies an owned shell write {written!r}")
    return errors


def validate_paths(data: dict, catalog_ids: set[str] | None,
                   write_paths: dict[str, list[str]] | None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    deferred: list[str] = []
    if data.get("schema") != PATHS_SCHEMA:
        errors.append(f"paths: schema must be {PATHS_SCHEMA!r}")
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append("paths: 'rows' must be a non-empty list")
        return errors, deferred
    seen: set[str] = set()
    for index, row in enumerate(rows):
        where = f"paths rows[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{where}: must be an object")
            continue
        for key in ("id", "raw", "normalized"):
            require_string(row, key, errors, where)
        for key in ("expected_owner", "must_not_resolve_to_owner"):
            require_string(row, key, errors, where, allow_null=True)
        rid = row.get("id")
        if isinstance(rid, str):
            where = f"paths {rid}"
            if rid in seen:
                errors.append(f"{where}: duplicate id")
            seen.add(rid)
        status = row.get("status", "active")
        if status not in ("active", "deferred"):
            errors.append(f"{where}: status {status!r} not in ('active', 'deferred')")
        if status == "deferred" and not row.get("finding"):
            errors.append(f"{where}: a deferred row must name its 'finding'")
        if "expected_effect" in row and row["expected_effect"] not in EFFECTS:
            errors.append(f"{where}: expected_effect must be one of {sorted(EFFECTS)}")
        if "platform" in row and row["platform"] not in PLATFORMS:
            errors.append(f"{where}: platform {row['platform']!r} not in {sorted(PLATFORMS)}")
        raw, normalized = row.get("raw"), row.get("normalized")
        shared = normalize_path(raw) if isinstance(raw, str) else ""
        if status == "active" and isinstance(normalized, str) and shared != normalized:
            errors.append(f"{where}: shared normalizer gives {shared!r} != normalized {normalized!r}")
        expected = row.get("expected_owner")
        forbidden = row.get("must_not_resolve_to_owner")
        if expected is not None and expected == forbidden:
            errors.append(f"{where}: expected_owner and must_not_resolve_to_owner are the same")
        for key, value in (("expected_owner", expected),
                           ("must_not_resolve_to_owner", forbidden)):
            if value is not None and catalog_ids is not None \
                    and value not in (set(catalog_ids) | V22_TARGET_IDS):
                errors.append(f"{where}: {key} {value!r} is not in the catalog or V22 roster")
        if write_paths is not None and isinstance(normalized, str):
            if expected is not None and not owned_by(normalized, expected, write_paths):
                errors.append(f"{where}: {normalized!r} does not resolve to owner {expected}")
            if forbidden is not None and owned_by(normalized, forbidden, write_paths):
                errors.append(f"{where}: {normalized!r} resolves into forbidden owner {forbidden}")
        if status == "deferred":
            note = f"DEFERRED {rid} ({row.get('finding')}): shared={shared!r} target={normalized!r}"
            if forbidden is not None and owned_by(shared, forbidden, write_paths or {}):
                note += f" [shared currently resolves to {forbidden}]"
            deferred.append(note)
    return errors, deferred


# --- shell-write corpus ----------------------------------------------------

def validate_shell(data: dict, catalog_ids: set[str] | None) -> list[str]:
    errors: list[str] = []
    if data.get("schema") != SHELL_SCHEMA:
        errors.append(f"shell: schema must be {SHELL_SCHEMA!r}")
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append("shell: 'rows' must be a non-empty list")
        return errors
    seen: set[str] = set()
    for index, row in enumerate(rows):
        where = f"shell rows[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{where}: must be an object")
            continue
        for key in SHELL_REQUIRED:
            if key == "expected_opaque":
                if key not in row:
                    errors.append(f"{where}: missing '{key}'")
            elif key == "expected_write_targets":
                if key not in row:
                    errors.append(f"{where}: missing '{key}'")
            else:
                require_string(row, key, errors, where)
        rid = row.get("id")
        if isinstance(rid, str):
            where = f"shell {rid}"
            if rid in seen:
                errors.append(f"{where}: duplicate id")
            seen.add(rid)
        if row.get("expected_effect") not in EFFECTS:
            errors.append(f"{where}: expected_effect must be one of {sorted(EFFECTS)}")
        if row.get("expected_opaque") not in OPAQUE:
            errors.append(f"{where}: expected_opaque must be null or one of "
                          f"{sorted(o for o in OPAQUE if o)}")
        if row.get("status") not in SHELL_STATUS:
            errors.append(f"{where}: status must be one of {sorted(SHELL_STATUS)}")
        if row.get("source") not in SOURCES:
            errors.append(f"{where}: source {row.get('source')!r} not in {sorted(SOURCES)}")
        targets = row.get("expected_write_targets")
        if not isinstance(targets, list) or not all(isinstance(t, str) for t in targets):
            errors.append(f"{where}: expected_write_targets must be a list of strings")
        agent = row.get("agent")
        if isinstance(agent, str) and agent != "any" and catalog_ids is not None \
                and agent not in (set(catalog_ids) | V22_TARGET_IDS):
            errors.append(f"{where}: agent {agent!r} is not in the catalog or V22 roster")
    units = data.get("units")
    if not isinstance(units, list):
        errors.append("shell: 'units' must be a list")
        return errors
    seen_units: set[str] = set()
    for index, unit in enumerate(units):
        where = f"shell units[{index}]"
        if not isinstance(unit, dict):
            errors.append(f"{where}: must be an object")
            continue
        for key in ("id", "function", "reason"):
            require_string(unit, key, errors, where)
        uid = unit.get("id")
        if isinstance(uid, str):
            where = f"shell unit {uid}"
            if uid in seen_units:
                errors.append(f"{where}: duplicate id")
            seen_units.add(uid)
        if not isinstance(unit.get("args"), dict):
            errors.append(f"{where}: 'args' must be an object")
        if "expected" not in unit:
            errors.append(f"{where}: missing 'expected'")
        if unit.get("status") not in SHELL_STATUS:
            errors.append(f"{where}: status must be one of {sorted(SHELL_STATUS)}")
        if unit.get("status") == "active" and getattr(factory_policy, str(unit.get("function")), None) is None:
            errors.append(f"{where}: active unit names an absent function {unit.get('function')!r}")
    return errors


def _shape_shell_result(result) -> tuple[str | None, list[str], str | None]:
    if isinstance(result, dict):
        targets = result.get("write_targets", result.get("targets", [])) or []
        return result.get("effect"), list(targets), result.get("opaque")
    if isinstance(result, str):
        return result, [], None
    if isinstance(result, (tuple, list)) and result:
        targets = list(result[1]) if len(result) > 1 and result[1] else []
        opaque = result[2] if len(result) > 2 else None
        return result[0], targets, opaque
    return None, [], None


def _call(fn, args: dict):
    import inspect
    params = inspect.signature(fn).parameters
    aliases = {"agent": ("agent_id",), "path": ("target",)}
    kwargs = {}
    for key, value in args.items():
        if key in params:
            kwargs[key] = value
        else:
            for alias in aliases.get(key, ()):
                if alias in params:
                    kwargs[alias] = value
                    break
    return fn(**kwargs)


def report_shell(data: dict) -> list[str]:
    """Print every shell row and unit row; return the strict failures.

    Rows are PENDING_IMPL while their function is absent - never skipped, and
    never a build failure. A MISMATCH is a strict failure only.
    """
    failures: list[str] = []
    rows = data.get("rows", [])
    classifier = getattr(factory_policy, "classify_shell", None)
    match = mismatch = pending = 0
    for row in rows:
        rid = row["id"]
        if classifier is None:
            pending += 1
            print(f"{rid} PENDING_IMPL  classify_shell absent  {row['command']}")
            continue
        try:
            result = _call(classifier, {"command": row["command"], "agent": row["agent"]})
            effect, targets, opaque = _shape_shell_result(result)
        except Exception as exc:  # an unimplemented classifier must not crash the gate
            mismatch += 1
            failures.append(rid)
            print(f"{rid} MISMATCH  classify_shell raised {exc!r}")
            continue
        norm_targets = [normalize_path(t) for t in targets]
        opaque_reported = isinstance(result, dict) and "opaque" in result
        problems = []
        if effect != row["expected_effect"]:
            problems.append(f"effect expected={row['expected_effect']} got={effect}")
        if norm_targets != row["expected_write_targets"]:
            problems.append(f"targets expected={row['expected_write_targets']} got={norm_targets}")
        if opaque_reported and opaque != row["expected_opaque"]:
            problems.append(f"opaque expected={row['expected_opaque']} got={opaque}")
        if problems:
            mismatch += 1
            failures.append(rid)
            print(f"{rid} MISMATCH  " + "; ".join(problems))
        else:
            match += 1
            note = ""
            if not opaque_reported and row["expected_opaque"] is not None:
                note = f"  opaque=unreported (expected {row['expected_opaque']})"
            print(f"{rid} MATCH  effect={effect} targets={norm_targets} "
                  f"opaque={opaque if opaque_reported else 'unreported'}{note}")
    print(f"shell rows: total={len(rows)} match={match} mismatch={mismatch} "
          f"pending_impl={pending}")

    units = data.get("units", [])
    u_match = u_mismatch = u_pending = 0
    for unit in units:
        uid = unit["id"]
        fn = getattr(factory_policy, unit["function"], None)
        if fn is None:
            u_pending += 1
            print(f"{uid} PENDING_IMPL  {unit['function']} absent")
            continue
        try:
            actual = _call(fn, unit["args"])
        except Exception as exc:
            u_mismatch += 1
            failures.append(uid)
            print(f"{uid} MISMATCH  {unit['function']} raised {exc!r}")
            continue
        if actual == unit["expected"]:
            u_match += 1
            print(f"{uid} MATCH  {unit['function']}({unit['args']}) == {actual!r}")
        else:
            u_mismatch += 1
            failures.append(uid)
            print(f"{uid} MISMATCH  {unit['function']}({unit['args']}) "
                  f"expected={unit['expected']!r} got={actual!r}")
    print(f"shell units: total={len(units)} match={u_match} mismatch={u_mismatch} "
          f"pending_impl={u_pending}")
    return failures


# --- observed overrides ----------------------------------------------------

def load_observed(path: Path, known_ids: set[str]) -> dict[str, str]:
    data = load_json(path)
    mapping = data.get("rows", data)
    if not isinstance(mapping, dict):
        raise CorpusError(f"{path.name}: expected an object of id -> effect")
    observed: dict[str, str] = {}
    for rid, effect in mapping.items():
        if rid not in known_ids:
            raise CorpusError(f"{path.name}: unknown row id {rid!r}")
        if effect not in CURRENT_EFFECTS:
            raise CorpusError(f"{path.name}: {rid} effect {effect!r} not in "
                              f"{sorted(CURRENT_EFFECTS)}")
        observed[rid] = effect
    return observed


# --- main ------------------------------------------------------------------

def parse_args(argv: list[str]) -> tuple[bool, Path | None]:
    strict = False
    observed: Path | None = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--strict":
            strict = True
        elif arg == "--observed":
            if i + 1 >= len(argv):
                raise CorpusError("--observed needs a file path")
            observed = Path(argv[i + 1])
            i += 1
        elif arg in ("-h", "--help"):
            print(__doc__)
            raise SystemExit(0)
        else:
            raise CorpusError(f"unknown argument: {arg}")
        i += 1
    return strict, observed


def main(argv: list[str]) -> int:
    try:
        strict, observed_path = parse_args(argv)
        scenarios = load_json(SCENARIOS)
        paths = load_json(PATHS)
        shell = load_json(SHELL)
        agents = catalog_agents() if CATALOG.is_file() else {}
        catalog_ids = set(agents) or None
        write_paths = load_write_paths()
        globals_ = global_rules()
        rules = agent_rule_map(agents, globals_)
        errors = validate_scenarios(scenarios, catalog_ids, write_paths)
        path_errors, deferred = validate_paths(paths, catalog_ids, write_paths)
        errors += path_errors
        errors += validate_shell(shell, catalog_ids)
        rows = scenarios.get("rows", []) if isinstance(scenarios.get("rows"), list) else []
        observed: dict[str, str] = {}
        if observed_path is not None:
            observed = load_observed(observed_path, {r.get("id") for r in rows
                                                     if isinstance(r, dict)})
        if errors:
            raise CorpusError("corpus validation failed:\n  " + "\n  ".join(errors))
    except CorpusError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"V22 policy corpus  scenarios={SCENARIOS.name} paths={PATHS.name} shell={SHELL.name}")
    print(f"mode={'STRICT' if strict else 'REPORT'}"
          + (f" observed={observed_path}" if observed_path else ""))
    print("current is derived from config/generated/opencode.template.json + agent frontmatter "
          "via scripts/factory_policy.py (not a live probe)")
    print()
    header = (f"{'id':<7} {'agent':<22} {'tool':<17} {'current':<8} {'target':<6} "
              f"{'status':<15} target-key")
    print(header)
    print("-" * len(header))

    total = matched = pending = unknown = blocked = 0
    failures: list[str] = []
    note_mismatch: list[str] = []
    unobserved = 0
    for row in rows:
        rid = row["id"]
        derived = derive_current(row["agent"], row["tool"], row["target"], rules)
        recorded = row["current_v21_effect"]
        if observed_path is not None:
            if rid in observed:
                current = observed[rid]
            else:
                current = "unknown"
                unobserved += 1
        else:
            current = derived or recorded
        if derived and recorded not in ("unknown",) and recorded != derived:
            note_mismatch.append(f"{rid}: recorded={recorded} derived={derived}")
        target = row["expected_v22_effect"]
        total += 1
        if current == target:
            matched += 1
            status = "MATCH"
        else:
            failures.append(rid)
            if current == "blocked":
                blocked += 1
                status = "BLOCKED"
            elif current == "unknown":
                unknown += 1
                status = "UNKNOWN"
            else:
                pending += 1
                status = "TARGET_PENDING"
        print(f"{rid:<7} {row['agent']:<22} {row['tool']:<17} {current:<8} {target:<6} "
              f"{status:<15} {row['target']}")

    fixture_rows = paths.get("rows", [])
    print()
    print("path fixtures (canonical form + owner claims):")
    for row in fixture_rows:
        owner = row.get("expected_owner") or "-"
        forbidden = row.get("must_not_resolve_to_owner") or "-"
        status = row.get("status", "active")
        print(f"  {row['id']:<6} [{status:<8}] {row['raw']:<28} -> "
              f"{row['normalized']:<28} owner={owner:<20} must_not={forbidden}")
    print(f"path fixtures validated: {len(fixture_rows)} rows "
          f"({len(deferred)} deferred)")
    for note in deferred:
        print(f"  {note}")

    print()
    shell_failures = report_shell(shell)
    failures += shell_failures

    print()
    if note_mismatch:
        print(f"NOTE: {len(note_mismatch)} recorded current effect(s) differ from the "
              "derived value (derived wins):")
        for note in note_mismatch:
            print(f"  {note}")
    if observed_path is not None and unobserved:
        print(f"NOTE: {unobserved} row(s) absent from {observed_path.name} "
              "are treated as unknown (not as the recorded value)")
    print(f"summary: total={total} match={matched} target_pending={pending} "
          f"blocked={blocked} unknown={unknown} fixtures_deferred={len(deferred)}")

    if strict and failures:
        print(f"STRICT: {len(failures)} row(s) did not meet the V22 target: "
              + ", ".join(failures))
        return 1
    if strict:
        print("STRICT: every row meets the V22 target")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
