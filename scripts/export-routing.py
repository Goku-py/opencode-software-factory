#!/usr/bin/env python3
"""Export the machine-readable agent routing manifest from the approved agent files.

Reads .opencode/agents/*.md frontmatter plus the portable MCP template and writes
config/generated/agent-routing.json. The manifest is derived, never hand-maintained: rerun after
any agent or MCP change.

Usage: python scripts/export-routing.py [--check]
--check exits 1 when the checked-in manifest differs from the derived one (CI-friendly).
"""
import json
import re
import sys
from pathlib import Path

from config_paths import generated, source

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".opencode" / "agents"
TEMPLATE = generated("opencode.template.json")
CATALOG = source("agent-catalog.json")
OUT = generated("agent-routing.json")
RULE = re.compile(r'-\s+action:\s*(\S+)\s*\n\s+resource:\s*"?([^"\n]+?)"?\s*\n\s+effect:\s*(\S+)')

# Actions that are OpenCode built-ins or agent wiring, not MCP server tools.
NON_MCP = {
    "*", "read", "edit", "glob", "grep", "shell", "subagent", "skill", "question",
    "execute", "webfetch", "websearch", "external_directory", "task", "todowrite",
    "todoread", "browser",
}


def rules(path):
    text = path.read_text(encoding="utf-8")
    fm = text.split("---")[1] if text.startswith("---") else ""
    mode = re.search(r"(?m)^mode:\s*(\S+)", fm)
    out = [(a.strip('"'), r.strip('"'), e.strip('"')) for a, r, e in RULE.findall(fm)]
    return (mode.group(1) if mode else "unknown"), out


def main():
    template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    catalog = {a["id"]: a for a in json.loads(CATALOG.read_text(encoding="utf-8"))["agents"]}
    mcp_servers = sorted((template.get("mcp") or {}).get("servers") or {})
    agents = {}
    recursive = {}
    for path in sorted(AGENTS.glob("*.md")):
        mode, rs = rules(path)
        entry = catalog.get(path.stem, {})
        skills = [r for a, r, e in rs if a == "skill" and e == "allow"]
        mcp = [f"{a}_{r}" if r != "*" else a for a, r, e in rs
               if a not in NON_MCP and e == "allow"]
        delegate = [r for a, r, e in rs if a == "subagent" and e == "allow"]
        recursive[path.stem] = not any(a == "subagent" and r == "*" and e == "deny" for a, r, e in rs)
        agents[path.stem] = {
            "title": entry.get("title", path.stem),
            "mode": mode,
            "profile": entry.get("profile", "unknown"),
            "write_paths": entry.get("write_paths", []),
            "skills": skills,
            "mcp_tools": mcp,
            "browser_grant": any(a == "browser" and e == "allow" for a, r, e in rs),
            "can_delegate_to": delegate,
            "recursive_delegation": recursive[path.stem],
        }
    doc = {
        "schema": 1,
        "generated_from": [".opencode/agents/*.md", "config/source/agent-catalog.json",
                           "config/generated/opencode.template.json"],
        "mcp_servers": mcp_servers,
        "browser_capabilities": {
            "opencode-browse": "OpenCode-native browser tool (not an MCP); availability is runtime-provided, routing is advisory",
            "playwright": "MCP server; per-agent tool grants are listed under mcp_tools",
        },
        "agents": agents,
    }
    blob = json.dumps(doc, indent=2) + "\n"
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != blob:
            print(f"FAIL {OUT.relative_to(ROOT)} is stale; run python scripts/export-routing.py")
            return 1
        print(f"PASS {OUT.relative_to(ROOT)} matches the approved agent files")
        return 0
    OUT.write_text(blob, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(agents)} agents, {len(mcp_servers)} MCP servers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
