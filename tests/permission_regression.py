#!/usr/bin/env python3
"""V21 effective-permission regression (last-match-wins, agent rules append to global)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from factory_policy import (catalog_agents, effective, parse_rules,  # noqa: E402
                            paths_overlap)

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}".rstrip())
    if not ok:
        fails.append(name)


agents = catalog_agents()
rules = {aid: parse_rules((ROOT / ".opencode" / "agents" / f"{aid}.md").read_text(encoding="utf-8"))
         for aid in agents}

# The runtime prepends a default allow, then the user's global rules, then agent rules.
GLOBAL = [("*", "*", "allow"),
          ("external_directory", "*", "ask"),
          ("read", "*.env", "ask"),
          ("read", "*.env.*", "ask"),
          ("shell", "git push *", "deny"),
          ("shell", "*deploy*", "ask")]


def merged(aid):
    return GLOBAL + rules[aid]


# --- Director --------------------------------------------------------------
D = merged("factory-director")
for action, resource in [("edit", "src/x.ts"), ("edit", "docs/x.md"), ("shell", "git status"),
                         ("execute", "x"), ("subagent", "explore"), ("skill", "unknown"),
                         ("github_create_issue", "*")]:
    check(f"director merged: {action} {resource} denied", effective(D, action, resource) == "deny",
          f"got={effective(D, action, resource)}")
check("director merged: push asks, never allows",
      effective(D, "shell", "git push origin main") == "ask",
      f"got={effective(D, 'shell', 'git push origin main')}")
for variant in ["git -C repo push origin main", "git -c user.name=x push", "git --no-pager push"]:
    check(f"director merged: {variant} asks",
          effective(D, "shell", variant) == "ask", f"got={effective(D, 'shell', variant)}")
check("director merged: read allowed", effective(D, "read", "src/x.ts") == "allow")
check("director merged: env read still asks", effective(D, "read", ".env") == "ask")
check("director merged: every catalog specialist launchable",
      all(effective(D, "subagent", aid) == "allow" for aid in agents if aid != "factory-director"))
check("director merged: exactly the catalog specialists launchable",
      {r for a, r, e in D if a == "subagent" and e == "allow"} == set(agents) - {"factory-director"})

# --- every agent -----------------------------------------------------------
for aid in agents:
    M = merged(aid)
    check(f"{aid}: merged env edit denied",
          effective(M, "edit", ".env") == "deny" and effective(M, "edit", "sub/.env.local") == "deny")
    check(f"{aid}: merged external directory asks", effective(M, "external_directory", "*") == "ask")
    check(f"{aid}: no skill wildcard allow",
          not any(a == "skill" and r == "*" and e == "allow" for a, r, e in rules[aid]))
    check(f"{aid}: no MCP wildcard allow",
          not any(a.endswith("_*") and e == "allow" for a, r, e in rules[aid]))
    if aid != "factory-director":
        check(f"{aid}: merged subagent denied", effective(M, "subagent", "factory-director") == "deny")
        check(f"{aid}: no subagent allow of any kind",
              not any(a == "subagent" and e == "allow" for a, r, e in rules[aid]))
    if effective(M, "shell", "git status") != "deny":
        check(f"{aid}: merged push stays denied",
              effective(M, "shell", "git push origin main") == "deny",
              f"got={effective(M, 'shell', 'git push origin main')}")

# --- ownership -------------------------------------------------------------
for aid, meta in agents.items():
    for path in meta.get("write_paths", []):
        probe = path if "." in path.rsplit("/", 1)[-1] else f"{path}/probe.txt"
        expected = "ask" if meta["profile"] == "maintainer" else "allow"
        check(f"{aid}: owns {path}", effective(merged(aid), "edit", probe) == expected,
              f"got={effective(merged(aid), 'edit', probe)}")
        for other, ometa in agents.items():
            if other == aid:
                continue
            for opath in ometa.get("write_paths", []):
                if paths_overlap(path, opath):
                    continue
                oprobe = opath if "." in opath.rsplit("/", 1)[-1] else f"{opath}/probe.txt"
                check(f"{aid}: denies {other}'s {opath}", effective(merged(aid), "edit", oprobe) == "deny",
                      f"got={effective(merged(aid), 'edit', oprobe)}")

for aid, meta in agents.items():
    if meta["profile"] in {"reviewer", "verifier"}:
        check(f"{aid}: review profile cannot edit", effective(merged(aid), "edit", "any/file.ts") == "deny")
    if meta["profile"] == "director":
        check("director profile cannot edit", effective(merged(aid), "edit", "any/file.ts") == "deny")

# --- path-level bypasses ---------------------------------------------------
check("dot segments cannot cross into another owner's tree",
      effective(merged("frontend-engineer"), "edit", "src/pages/../../backend/x.ts") == "deny",
      f"got={effective(merged('frontend-engineer'), 'edit', 'src/pages/../../backend/x.ts')}")
check("dot segments from docs cannot reach the UI tree",
      effective(merged("documentation-engineer"), "edit", "docs/../frontend/x.ts") == "deny",
      f"got={effective(merged('documentation-engineer'), 'edit', 'docs/../frontend/x.ts')}")
check("a root-doc owner cannot write a nested README",
      effective(merged("documentation-engineer"), "edit", "tests/README.md") == "deny")
check("the test owner can write its own tests/README.md",
      effective(merged("test-engineer"), "edit", "tests/README.md") == "allow")

# --- path equivalence ------------------------------------------------------
check("ownership normalizes separators", paths_overlap("frontend", "frontend\\x"))
check("ownership normalizes dot segments", paths_overlap("frontend", "./frontend/../frontend/x"))
check("ownership is case-insensitive", paths_overlap("Frontend", "frontend/x"))
check("different trees do not overlap", not paths_overlap("src/pages", "src/api"))
check("prefix trees overlap", paths_overlap("src", "src/pages"))

print(f"\n{'ALL PERMISSION CHECKS PASSED' if not fails else str(len(fails)) + ' PERMISSION CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
