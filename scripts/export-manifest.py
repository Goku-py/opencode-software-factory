#!/usr/bin/env python3
"""Assemble config/generated/component-manifest.json from the authoritative inputs.

Inputs: .opencode/agents/*.md (via config/generated/agent-routing.json),
config/source/skills.inventory.json, config/generated/opencode.template.json,
config/source/dependencies.json, config/source/versions.json.
No counts are hardcoded here; totals are computed from the inputs.

Usage: python scripts/export-manifest.py [--check]
"""
import json
import sys
from pathlib import Path

from config_paths import generated, source
from version_info import configuration

ROOT = Path(__file__).resolve().parent.parent
OUT = generated("component-manifest.json")


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def main():
    routing = load(generated("agent-routing.json"))
    skills = load(source("skills.inventory.json"))
    template = load(generated("opencode.template.json"))
    deps = load(source("dependencies.json"))
    pinned_manifests = ["skills.motion.json", "skills.frontend-design.json",
                        "skills.interface-design.json", "skills.jakub-ui.json"]
    pinned = [(name, load(source(name))) for name in pinned_manifests if source(name).is_file()]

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
            "config/generated/agent-routing.json", "config/source/skills.inventory.json",
            "config/generated/opencode.template.json", "config/source/skills.motion.json",
            "config/source/skills.frontend-design.json", "config/source/skills.interface-design.json",
            "config/source/skills.jakub-ui.json",
            "config/source/dependencies.json", "config/source/versions.json",
        ],
        "configuration_version": configuration(),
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
            "manifest": "config/source/skills.inventory.json",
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
                "agents": f"all {len(agents)} approved {configuration()} agents",
                "skills": sorted(e["id"] for e in skills["skills"] if str(e["ownership"]).startswith("CORE")),
                "mcp_servers": sorted(mcp),
                "plugins": ["factory-runtime", "opencode-supermemory"],
                "routing": "config/generated/agent-routing.json",
            },
            "FULL": {
                "extends": "CORE",
                "additional_skills": [s["id"] for _, m in pinned for s in m["skills"]],
                "additional_skills_source": "; ".join(
                    f"config/source/{name} ({m['source']} @ {m['commit']}, {m['license']['spdx']})"
                    for name, m in pinned),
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
            "routing": "config/generated/agent-routing.json",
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
