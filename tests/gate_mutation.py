#!/usr/bin/env python3
"""Repeatable gate-mutation audit for scripts/verify.py.

Phase 0 proved that every gate in ``scripts/verify.py`` can fail when seeded
with a targeted fault (evidence/v22/qa/gate-mutation-report.md). This test makes
that proof reproducible: for each gate it copies the repository to a scratch
directory under the approved temp root, confirms the unmutated gate passes,
seeds ONE minimal fault from the Phase 0 matrix, runs ONLY that gate in the
scratch copy, and records:

* ``DETECTED``   - the gate exited non-zero with a valid seed;
* ``UNDETECTED`` - the gate still passed: a defect, exit 1;
* ``NOT_SEEDED`` - no reliable seed could be applied (with a reason); never
  counted as passed.

The real repository is never the mutation target. Scratch directories are
removed unless ``--keep`` is given.

Usage
-----
    python tests/gate_mutation.py [--gate NAME] [--quick] [--list] [--keep]

``--list`` prints the gate keys. ``--quick`` runs only the cheap, offline,
deterministic subset. Exit 0 unless a gate is UNDETECTED with a valid seed.
"""
from __future__ import annotations

import argparse
import ast
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH_ROOT = Path(tempfile.gettempdir()) / "opencode" / "v22-gate-mutation"
IGNORE = shutil.ignore_patterns(".git", "backups", "dist", "node_modules",
                               "__pycache__", "*.pyc", ".playwright-mcp")
NODE = shutil.which("node")
PY = sys.executable
TIMEOUT = 600


class SeedError(Exception):
    """The seed could not be applied (anchor missing, prerequisite absent)."""


# --- scratch-safe file helpers ---------------------------------------------

def read_text(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
        return handle.read()


def write_text(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def replace_once(path: Path, old: str, new: str) -> None:
    text = read_text(path)
    if old not in text:
        raise SeedError(f"anchor not found in {path.relative_to(ROOT)}")
    write_text(path, text.replace(old, new, 1))


def edit_json(path: Path, mutate) -> None:
    data = json.loads(read_text(path))
    mutate(data)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def agent_file(scratch: Path, agent_id: str) -> Path:
    return scratch / ".opencode" / "agents" / f"{agent_id}.md"


# --- Phase 0 seeds (one per gate, documented inline) -----------------------

def seed_validate(s: Path) -> None:
    # Phase 0 #1: VERSION literal disagrees with config/source/versions.json.
    write_text(s / "VERSION", "0.0.0\n")


def seed_generate_agents(s: Path) -> None:
    # Phase 0 #2: catalog/file drift - an extra line in a generated agent file.
    path = agent_file(s, "qa-verifier")
    write_text(path, read_text(path) + "\n<!-- mutation: catalog/file drift -->\n")


def seed_roster(s: Path) -> None:
    # Phase 0 #3: a second catalog agent becomes a primary (two primaries).
    def mutate(data):
        data["agents"][1]["mode"] = "primary"
    edit_json(s / "config" / "source" / "agent-catalog.json", mutate)


def seed_permissions(s: Path) -> None:
    # Phase 0 #4: a verifier gains a broad edit allow after its denies.
    path = agent_file(s, "qa-verifier")
    text = read_text(path)
    head, front, body = text.split("---", 2)
    if not front.endswith("\n"):
        front += "\n"
    front += ('  - action: "edit"\n'
              '    resource: "*"\n'
              '    effect: allow\n')
    write_text(path, head + "---" + front + "---" + body)


def seed_dispatch(s: Path) -> None:
    # Phase 0 #5: catalog concurrency.standard 2 -> 3.
    def mutate(data):
        data["concurrency"]["standard"] = 3
    edit_json(s / "config" / "source" / "agent-catalog.json", mutate)


def seed_improvement(s: Path) -> None:
    # Phase 0 #6: permission expansion is no longer rejected.
    replace_once(s / "scripts" / "improvement_registry.py",
                 'elif proposal["permission_expansion"]:',
                 "elif False:  # mutation: never reject permission expansion")


def seed_toolkit(s: Path) -> None:
    # Phase 0 #7 (second, effective seed): the merge no longer sets default_agent.
    replace_once(s / "scripts" / "merge-template.py",
                 'cfg["default_agent"] = value',
                 'pass  # mutation: default_agent not set')


def seed_fetch_skills(s: Path) -> None:
    # Phase 0 #8: the content hash is forced to a constant.
    replace_once(s / "scripts" / "fetch-skills.py",
                 "return hashlib.sha256(data).hexdigest()",
                 'return "0" * 64  # mutation: constant hash')


def seed_cli_path(s: Path) -> None:
    # Phase 0 #9 needs an ambient opencode.cmd shim on PATH; see NOT_SEEDED below.
    raise SeedError("ambient-PATH opencode shim seed is environment-specific")


def seed_plugin_log(s: Path) -> None:
    # Phase 0 #10: trustedStateBase ignores the XDG_STATE_HOME override.
    replace_once(s / ".opencode" / "plugins" / "factory-runtime" / "index.js",
                 "const xdg = env.XDG_STATE_HOME;",
                 'const xdg = "";  // mutation: ignore XDG_STATE_HOME')


def seed_project_verify(s: Path) -> None:
    # Phase 0 #11: optional failures are treated as required.
    replace_once(s / "scripts" / "verify_project.py",
                 'required_bad = [r["name"] for r in rows if r["required"] and r["status"] in ("failed", "blocked")]',
                 'required_bad = [r["name"] for r in rows if r["status"] in ("failed", "blocked")]')


def seed_release(s: Path) -> None:
    # Phase 0 #12: a required living evidence record is dropped from the payload.
    replace_once(s / "scripts" / "package_release.py",
                 ' "evidence/DELEGATION_EXCEPTIONS.md", "evidence/SESSION_LOG.md"]',
                 ' "evidence/DELEGATION_EXCEPTIONS.md"]')


def seed_manifest(s: Path) -> None:
    # Phase 0 #13: the component manifest disagrees with the catalog by one agent.
    def mutate(data):
        data["agents"]["total"] = int(data["agents"]["total"]) - 1
    edit_json(s / "config" / "generated" / "component-manifest.json", mutate)


def seed_routing(s: Path) -> None:
    # Phase 0 #14: a routing title is mutated.
    def mutate(data):
        data["agents"]["qa-verifier"]["title"] = "QA Verifier (mutated)"
    edit_json(s / "config" / "generated" / "agent-routing.json", mutate)


def seed_docs_claims(s: Path) -> None:
    # V22 #15: an active doc states a stale agent count. check_docs_claims.py
    # compares "N agents" with the catalog, so 99 must be reported - this proves
    # the claim checker fails on a wrong claim, not merely on unreadable config.
    path = s / "README.md"
    write_text(path, read_text(path) + "\nThe roster has 99 agents.\n")


# --- gate table -----------------------------------------------------------

GATES = [
    {"key": "validate", "seed": seed_validate, "quick": False,
     "seed_doc": "VERSION 0.0.0 disagrees with config/source/versions.json",
     "argv": [PY, "scripts/validate.py"]},  # static: the live probe is not what catches this
    {"key": "generate-agents", "seed": seed_generate_agents, "quick": True,
     "seed_doc": "extra line appended to .opencode/agents/qa-verifier.md",
     "argv": [PY, "scripts/generate-agents.py", "--check"]},
    {"key": "roster", "seed": seed_roster, "quick": True,
     "seed_doc": "second catalog agent mode -> primary",
     "argv": [PY, "tests/roster_regression.py"]},
    {"key": "permissions", "seed": seed_permissions, "quick": True,
     "seed_doc": "broad edit * allow appended to qa-verifier",
     "argv": [PY, "tests/permission_regression.py"]},
    {"key": "dispatch", "seed": seed_dispatch, "quick": True,
     "seed_doc": "catalog concurrency.standard 2 -> 3",
     "argv": [PY, "tests/dispatch_regression.py"]},
    {"key": "improvement", "seed": seed_improvement, "quick": True,
     "seed_doc": "permission expansion no longer rejected",
     "argv": [PY, "tests/improvement_regression.py"]},
    {"key": "toolkit", "seed": seed_toolkit, "quick": False,
     "seed_doc": "merge-template no longer sets default_agent",
     "argv": [PY, "tests/portable_toolkit_regression.py"]},
    {"key": "fetch-skills", "seed": seed_fetch_skills, "quick": False,
     "seed_doc": "fetch-skills hash forced to a constant",
     "argv": [PY, "tests/fetch_skills_regression.py"]},
    {"key": "cli-path", "seed": seed_cli_path, "quick": False,
     "seed_doc": "ambient opencode.cmd shim on PATH",
     "argv": [PY, "tests/cli_path_gate_test.py"]},
    {"key": "plugin-log", "seed": seed_plugin_log, "quick": False,
     "seed_doc": "trustedStateBase ignores XDG_STATE_HOME",
     "argv": ["node", "tests/plugin_log_containment_test.mjs"]},
    {"key": "project-verify", "seed": seed_project_verify, "quick": False,
     "seed_doc": "optional failures counted as required",
     "argv": [PY, "tests/verify_project_regression.py"]},
    {"key": "release", "seed": seed_release, "quick": False,
     "seed_doc": "evidence/SESSION_LOG.md dropped from the payload",
     "argv": [PY, "tests/release_artifact_check.py"]},
    {"key": "manifest", "seed": seed_manifest, "quick": True,
     "seed_doc": "component-manifest agents.total decremented by one",
     "argv": [PY, "scripts/export-manifest.py", "--check"]},
    {"key": "routing", "seed": seed_routing, "quick": True,
     "seed_doc": "agent-routing qa-verifier title mutated",
     "argv": [PY, "scripts/export-routing.py", "--check"]},
    {"key": "docs-claims", "seed": seed_docs_claims, "quick": True,
     "seed_doc": "README.md states a stale agent count (99 agents)",
     "argv": [PY, "scripts/check_docs_claims.py"]},
]


# --- execution -------------------------------------------------------------

def copy_repo(dest: Path) -> None:
    if dest.exists():
        if SCRATCH_ROOT not in dest.parents:
            raise RuntimeError(f"refusing to delete outside the scratch root: {dest}")
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT, dest, ignore=IGNORE)


def run_gate(gate: dict, cwd: Path) -> tuple[int | None, str]:
    if gate["argv"][0] == "node" and NODE is None:
        return None, "node not available"
    env = dict(__import__("os").environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        proc = subprocess.run(gate["argv"], cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return None, f"timeout>{TIMEOUT}s"
    except OSError as exc:
        return None, f"could not run: {exc}"
    tail = "\n".join((proc.stdout + proc.stderr).splitlines()[-1:])
    return proc.returncode, tail


def evaluate(gate: dict, keep: bool) -> dict:
    dest = SCRATCH_ROOT / gate["key"]
    result = {"key": gate["key"], "seed": "SEEDED", "baseline": "-",
              "mutated": "-", "result": "NOT_SEEDED", "detail": ""}
    try:
        copy_repo(dest)
        baseline, baseline_tail = run_gate(gate, dest)
        result["baseline"] = "pass" if baseline == 0 else ("missing" if baseline is None else f"exit {baseline}")
        if baseline != 0:
            result["detail"] = f"baseline gate does not pass in scratch: {baseline_tail}"
            return result
        try:
            gate["seed"](dest)
        except SeedError as exc:
            result["seed"] = "NOT_SEEDED"
            result["detail"] = str(exc)
            return result
        mutated, mutated_tail = run_gate(gate, dest)
        if mutated is None:
            result["mutated"] = "missing"
            result["detail"] = mutated_tail
            return result
        result["mutated"] = str(mutated)
        if mutated != 0:
            result["result"] = "DETECTED"
        else:
            result["result"] = "UNDETECTED"
            result["detail"] = "gate passed with a valid seed"
        return result
    finally:
        if not keep and dest.exists() and SCRATCH_ROOT in dest.parents:
            shutil.rmtree(dest, ignore_errors=True)


def _script_token(argv) -> str | None:
    return next((a for a in argv if a.startswith(("scripts/", "tests/"))), None)


def verify_gate_scripts() -> list[tuple[str, str | None]]:
    """(label, script) for every gate in scripts/verify.py, parsed from source.

    Parsing the AST (not importing) keeps this working when verify.py changes:
    a gate added there shows up here and must have a mutation row.
    """
    tree = ast.parse((ROOT / "scripts" / "verify.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "gates" for t in node.targets):
            gates = []
            for tup in node.value.elts:
                label = tup.elts[0].value
                argv = tup.elts[1]
                tokens = [e.value for e in argv.elts
                          if isinstance(e, ast.Constant) and isinstance(e.value, str)] \
                    if isinstance(argv, ast.List) else []
                script = next((t for t in tokens if t.startswith(("scripts/", "tests/"))), None)
                if script is None and "validate" in label.lower():
                    script = "scripts/validate.py"
                gates.append((label, script))
            return gates
    raise RuntimeError("could not find the 'gates' table in scripts/verify.py")


def gate_coverage() -> list[str]:
    """verify.py gates that have no row in the mutation table."""
    covered = {_script_token(g["argv"]) for g in GATES}
    return [f"{label} ({script})" for label, script in verify_gate_scripts()
            if script not in covered]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Repeatable gate-mutation audit.")
    parser.add_argument("--gate", help="run one gate by key")
    parser.add_argument("--quick", action="store_true", help="cheap offline subset")
    parser.add_argument("--list", action="store_true", help="list gate keys")
    parser.add_argument("--keep", action="store_true", help="keep scratch directories")
    args = parser.parse_args(argv)

    if args.list:
        for gate in GATES:
            print(f"{gate['key']:<16} quick={str(gate['quick']):<5} {gate['seed_doc']}")
        return 0

    try:
        verify_gates = verify_gate_scripts()
        missing = gate_coverage()
    except (OSError, SyntaxError, RuntimeError) as exc:
        print(f"coverage: FAIL could not read scripts/verify.py gates: {exc}")
        return 1
    print(f"coverage: {'PASS' if not missing else 'FAIL'} "
          f"({len(verify_gates)} verify.py gates, {len(GATES)} mutation rows)"
          + (f" missing={missing}" if missing else ""))

    selected = GATES
    if args.gate:
        selected = [g for g in GATES if g["key"] == args.gate]
        if not selected:
            print(f"unknown gate: {args.gate}", file=sys.stderr)
            return 2
    elif args.quick:
        selected = [g for g in GATES if g["quick"]]

    print(f"scratch root: {SCRATCH_ROOT}")
    print(f"{'gate':<16} {'seed':<11} {'baseline':<9} {'mutated':<8} result")
    print("-" * 62)
    results = []
    for gate in selected:
        outcome = evaluate(gate, args.keep)
        results.append(outcome)
        print(f"{outcome['key']:<16} {outcome['seed']:<11} {outcome['baseline']:<9} "
              f"{outcome['mutated']:<8} {outcome['result']}")
        if outcome["detail"]:
            print(f"  {outcome['detail']}")

    detected = sum(1 for r in results if r["result"] == "DETECTED")
    undetected = [r for r in results if r["result"] == "UNDETECTED"]
    not_seeded = [r for r in results if r["result"] == "NOT_SEEDED"]
    print()
    print(f"summary: gates={len(results)} detected={detected} "
          f"undetected={len(undetected)} not_seeded={len(not_seeded)}")
    if not_seeded:
        print("not seeded (reported, never counted as passed): "
              + ", ".join(r["key"] for r in not_seeded))
    if undetected:
        print("UNDETECTED (defect): " + ", ".join(r["key"] for r in undetected))
        return 1
    if missing:
        print("COVERAGE (defect): verify.py gates without a mutation row: " + ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
