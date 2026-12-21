#!/usr/bin/env python3
"""Assemble config/component-manifest.json from the authoritative inputs.

Inputs: .opencode/agents/*.md (via config/agent-routing.json), config/skills.inventory.json,
config/opencode.template.json, dependencies.json, config/versions.json.
No counts are hardcoded here; totals are computed from the inputs.

Usage: python scripts/export-manifest.py [--check]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "config/component-manifest.json"


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def main():
    routing = load("config/agent-routing.json")
    skills = load("config/skills.inventory.json")
    template = load("config/opencode.template.json")
    deps = load("dependencies.json")
    versions = load("config/versions.json")
    motion = load("config/skills.motion.json")

    agents = routing["agents"]
    mcp = {}
    for name, server in sorted(template["mcp"]["servers"].items()):
        mcp[name] = {
            "transport": server.get("type"),
            "endpoint": server.get("url") or " ".join(server.get("command", [])),
            "auth_env": sorted((server.get("headers") or {}).keys()),
        }

    doc = {
        "schema": 1,
        "generated_from": [
            "config/agent-routing.json", "config/skills.inventory.json",
            "config/opencode.template.json", "config/skills.motion.json",
            "dependencies.json", "config/versions.json",
        ],
        "configuration_version": versions.get("configuration"),
        "agents": {
            "total": len(agents),
            "primary": sorted(a for a, v in agents.items() if v["mode"] == "primary"),
            "specialists": sorted(a for a, v in agents.items() if v["mode"] == "subagent"),
            "subagent_delegation_denied": sorted(a for a, v in agents.items()
                                                if v["mode"] == "subagent" and not v["recursive_delegation"]),
        },
        "skills": {
            "reference_inventory_total": skills["reference_environment"]["total"],
            "ownership_totals": skills["primary_ownership_totals"],
            "bundled": sorted(e["id"] for e in skills["skills"] if str(e["ownership"]).startswith("CORE")),
            "manifest": "config/skills.inventory.json",
            "redistribution_rule": skills["redistribution_rule"],
        },
        "mcp": {"desired_count": len(mcp), "servers": mcp},
        "browser": {
            "native": "opencode-browse (OpenCode-native browser tool, not an MCP)",
            "verification": "Playwright MCP",
            "agent_grants": sorted(a for a, v in agents.items() if v.get("browser_grant")),
        },
        "plugins": [
            {"id": "factory-runtime", "source": "repo:.opencode/plugins/factory-runtime", "required": True},
            {"id": "opencode-supermemory", "source": "npm", "required": False,
             "observed_version": "2.3.0"},
        ],
        "profiles": {
            "CORE": {
                "agents": f"all {len(agents)} approved {versions.get('configuration')} agents",
                "skills": sorted(e["id"] for e in skills["skills"] if str(e["ownership"]).startswith("CORE")),
                "mcp_servers": sorted(mcp),
                "plugins": ["factory-runtime", "opencode-supermemory"],
                "routing": "config/agent-routing.json",
            },
            "FULL": {
                "extends": "CORE",
                "additional_skills": [s["id"] for s in motion["skills"]],
                "additional_skills_source": "config/skills.motion.json "
                                           f"({motion['source']} @ {motion['commit']}, {motion['license']['spdx']})",
                "additional_permissions": "motion/design skill grants already present in the agent files",
                "installed_by": "scripts/bootstrap.ps1 -Profile FULL (runs scripts/fetch-skills.py)",
                "excluded": {
                    "user_inherited_skills": skills["primary_ownership_totals"]["USER_INHERITED"],
                    "reason": "no verified source/license; personal global library, not redistributed",
                },
            },
        },
        "installer": {
            "entrypoint": "install.cmd",
            "bootstrap": "scripts/bootstrap.ps1",
            "payload": "scripts/install.py",
            "merge": "scripts/merge-template.py",
            "rollback": "scripts/rollback.py",
            "doctor": "scripts/doctor.py",
            "dependencies": deps["required"],
        },
        "evidence": {
            "source_registry": "docs/reference/component-sources.md",
            "routing": "config/agent-routing.json",
            "session_records": "evidence/SESSION_LOG.md",
        },
    }
    blob = json.dumps(doc, indent=2) + "\n"
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        ok = current == blob
        print(f"{'PASS' if ok else 'FAIL'} {OUT.name} {'matches' if ok else 'is stale - run python scripts/export-manifest.py'}")
        return 0 if ok else 1
    OUT.write_text(blob, encoding="utf-8")
    print(f"wrote {OUT.name}: {doc['agents']['total']} agents, {doc['mcp']['desired_count']} MCP servers, "
          f"{doc['skills']['reference_inventory_total']} skills in the reference inventory")
    return 0


if __name__ == "__main__":
    sys.exit(main())
