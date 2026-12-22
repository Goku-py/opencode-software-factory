#!/usr/bin/env python3
"""Validate config/policy/*.json against config/schema/*.schema.json.

jsonschema is not installed in this environment, so this script implements the
small JSON Schema subset the schemas use (2020-12 keywords: $ref to local $defs,
type, const, enum, pattern, minLength, minItems, uniqueItems, required,
properties, additionalProperties, propertyNames, items) and then runs explicit
assertions that the policy files still match their sources.

This is a check tool, not a policy consumer: it is not imported by the factory
at runtime and must be deleted once jsonschema is available and the compiler
owns policy validation.
"""
from __future__ import annotations

import json
import re
import sys
from fnmatch import fnmatchcase
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from config_paths import GENERATED_DIR, POLICY_DIR, SCHEMA_DIR, SOURCE_DIR  # noqa: E402

POLICY = POLICY_DIR
SCHEMA = SCHEMA_DIR
FILES = ("global", "agents", "paths", "shell")


class Fail(Exception):
    pass


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def type_ok(value, name: str) -> bool:
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(name, False)


def resolve(doc, ref: str):
    if not ref.startswith("#/"):
        raise Fail(f"only local $ref is supported, got {ref!r}")
    node = doc
    for part in ref[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def validate(value, schema, doc, where: str = "$") -> list[str]:
    if "$ref" in schema:
        return validate(value, resolve(doc, schema["$ref"]), doc, where)
    errors: list[str] = []
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(type_ok(value, n) for n in names):
            return [f"{where}: expected type {names}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{where}: expected const {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{where}: shorter than {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{where}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{where}: fewer than {schema['minItems']} items")
        if schema.get("uniqueItems"):
            seen = []
            for item in value:
                if item in seen:
                    errors.append(f"{where}: duplicate item {item!r}")
                seen.append(item)
        if "items" in schema:
            for i, item in enumerate(value):
                errors += validate(item, schema["items"], doc, f"{where}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{where}: missing required property {key!r}")
        props = schema.get("properties", {})
        names = schema.get("propertyNames")
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if names is not None:
                errors += validate(key, names, doc, f"{where}: property name {key!r}")
            if key in props:
                errors += validate(item, props[key], doc, f"{where}.{key}")
            elif extra is False:
                errors.append(f"{where}: unexpected property {key!r}")
            elif isinstance(extra, dict):
                errors += validate(item, extra, doc, f"{where}.{key}")
    return errors


def check(ok: bool, label: str, detail: str = "") -> None:
    if not ok:
        raise Fail(label + (f": {detail}" if detail else ""))
    print(f"PASS  {label}")


def main() -> int:
    try:
        docs = {}
        for name in FILES:
            policy_path = POLICY / f"{name}.json"
            schema_path = SCHEMA / f"{name}.schema.json"
            check(policy_path.is_file(), f"exists: {policy_path.relative_to(ROOT)}")
            check(schema_path.is_file(), f"exists: {schema_path.relative_to(ROOT)}")
            policy, schema = load(policy_path), load(schema_path)
            errors = validate(policy, schema, schema)
            check(not errors, f"{name}.json validates against {name}.schema.json", "; ".join(errors[:5]))
            docs[name] = policy

        # --- global.json reproduces the template's global permissions --------
        template = load(GENERATED_DIR / "opencode.template.json")["permissions"]
        wanted = [(r["action"], r["resource"], r["effect"]) for r in template]
        got = [(r["action"], r["resource"], r["effect"]) for r in docs["global"]["rules"]]
        check(got == wanted, "global.json reproduces the generated template permissions in order",
              f"{got} != {wanted}")

        # --- agents.json reproduces the catalog ------------------------------
        agents = docs["agents"]
        catalog = load(SOURCE_DIR / "agent-catalog.json")["agents"]
        by_id = {a["id"]: a for a in catalog}
        ids = [a["id"] for a in agents["agents"]]
        check(len(ids) == len(set(ids)), "agents.json ids are unique")
        check(set(ids) == set(by_id), "agents.json covers every catalog id and no other",
              f"missing={sorted(set(by_id) - set(ids))} extra={sorted(set(ids) - set(by_id))}")
        mismatched = []
        for a in agents["agents"]:
            c = by_id[a["id"]]
            for field in ("mode", "profile", "write_paths", "skills", "mcp_tools"):
                if a[field] != c[field]:
                    mismatched.append(f"{a['id']}.{field}")
        check(not mismatched, "every agent matches the catalog mode/profile/write_paths/skills/mcp", ", ".join(mismatched))
        primaries = [a["id"] for a in agents["agents"] if a["mode"] == "primary"]
        check(primaries == ["factory-director"], "exactly one primary agent", repr(primaries))
        director = next(a for a in agents["agents"] if a["id"] == "factory-director")
        check(set(director["subagent_allowlist"]) == set(ids) - {"factory-director"},
              "Director subagent allowlist is every other catalog agent")
        check(all(a["subagent_allowlist"] == [] for a in agents["agents"] if a["id"] != "factory-director"),
              "specialists have an empty subagent allowlist")
        bad_write = [a["id"] for a in agents["agents"]
                     if a["write_effect"] != ("ask" if a["profile"] == "maintainer" else "allow")]
        check(not bad_write, "write_effect is ask only for maintainer profiles", ", ".join(bad_write))
        check(all(a["shell"] in agents["shell_modes"] for a in agents["agents"]),
              "every agent references a declared shell mode")
        legend = agents["deny_legend"]
        unknown = sorted({d for a in agents["agents"] for d in a["denies"]} - set(legend))
        check(not unknown, "every deny id is defined in deny_legend", ", ".join(unknown))
        check(all(v["effect"] == "deny" for v in legend.values()), "every deny_legend entry denies")

        # --- paths.json -----------------------------------------------------
        paths = docs["paths"]
        env_patterns = {p for s in paths["sensitive_paths"] for p in s["patterns"]}
        for pattern in ("*.env", "*.env.*", ".git/*", "*/.git/*", ".opencode/opencode.jsonc"):
            check(pattern in env_patterns, f"paths.json covers sensitive pattern {pattern}")
        check(paths["external_directory"]["effect"] == "ask", "external_directory is an ask")
        check(paths["normalization"]["platform"] == "win32" and paths["normalization"]["case_insensitive"],
              "normalization is case-insensitive on Windows")
        root = paths["evidence"]["root"] + "/"
        check(all(p.startswith(root) for v in paths["evidence"]["declared_owner_subtrees"].values() for p in v),
              "declared evidence subtrees live under evidence/v22")
        check("qa-verifier" in paths["evidence"]["read_only_owners"], "qa-verifier is read-only for evidence")
        qa = next(a for a in agents["agents"] if a["id"] == "qa-verifier")
        check(qa["write_paths"] == [], "qa-verifier owns no writable path")
        check(paths["ownership"]["github_rule"]["patterns"] == [".github/*", "*/.github/*"],
              ".github ownership is broadened to nested directories")

        # --- shell.json -----------------------------------------------------
        shell = docs["shell"]
        effects = {k: v["effect"] for k, v in shell["classes"].items()}
        check(effects == {"read_only": "allow", "mutating": "ask", "destructive_or_network": "deny"},
              "shell class effects are allow/ask/deny", repr(effects))
        exceptions = shell["exceptions"]
        exception_agents = {}
        for exc in exceptions:
            exception_agents.setdefault(exc["agent"], set()).add(exc["effect"])
        check(exception_agents == {"factory-director": {"ask"}},
              "shell exceptions are exactly the Director push ask", repr(exception_agents))
        denied = set(shell["classes"]["destructive_or_network"]["patterns"])
        check(all(any(fnmatchcase(pattern, broad) for broad in denied)
                  for exc in exceptions for pattern in exc["patterns"]),
              "every shell exception pattern is covered by a destructive_or_network pattern")
        check(all(exc["agent"] == "factory-director" for exc in exceptions if exc["effect"] == "ask"),
              "only the Director has a shell exception that asks")
        # The specialist git behavior lives in the ask_with_git_allow shell mode,
        # not in shell.json exceptions: every destructive git pattern (except the
        # four broad push forms, which stay allowed for a plain push) must be
        # re-asserted as ask after the ``git *`` allow so the two files cannot drift.
        git_mode = agents["shell_modes"]["ask_with_git_allow"]
        check(git_mode["exceptions"][0] == {"pattern": "git *", "effect": "allow"},
              "ask_with_git_allow starts with the git * allow")
        check(git_mode.get("git") == {"default": "allow", "ask_on_destructive": True},
              "ask_with_git_allow declares the git behavior", repr(git_mode.get("git")))
        ask_patterns = {e["pattern"] for e in git_mode["exceptions"] if e["effect"] == "ask"}
        broad_push = {"git push*", "git -C * push*", "git -c * push*", "git --* push*"}
        git_destructive = {p for p in denied if p.startswith("git ")} - broad_push
        missing = sorted(git_destructive - ask_patterns)
        check(not missing, "every destructive git pattern is re-asserted as ask in the mode",
              ", ".join(missing))
        check("ask_with_push_ask" not in agents["shell_modes"], "ask_with_push_ask is retired")
    except Fail as exc:
        print(f"FAIL  {exc}")
        return 1
    print("\nALL POLICY CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
