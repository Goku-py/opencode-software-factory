#!/usr/bin/env python3
"""V22 effective-permission regression (last-match-wins, agent rules append to global)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from factory_policy import (catalog_agents, classify_shell,  # noqa: E402
                            classify_write_path, effective, parse_rules,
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

# --- git policy: every specialist with shell may run any git command -------
# Owner decision (supersedes the old specialist push deny and the
# platform-engineer-only ask): for specialists that have shell, ALL git
# commands are allowed, including push, `git config` and `git -c/-C`. Only git
# commands that DELETE or DISCARD work/history ask. Non-git destructive
# commands and a sensitive write target stay denied (asserted at runtime
# below). The Director keeps its interactive push ask and is otherwise
# shell-denied.
SHELL_CAPABLE = [aid for aid in agents
                 if aid != "factory-director"
                 and effective(merged(aid), "shell", "__shell_probe__") == "ask"]

GIT_ALLOWED = ["git status", "git commit -m x", "git push origin main",
               "git config --global core.pager x"]
GIT_ASKED = ["git reset --hard", "git clean -fdx", "git branch -D x",
             "git tag -d x", "git stash drop", "git checkout -- file",
             "git push --force origin main", "git push origin +main",
             "git push origin :main"]
for aid in SHELL_CAPABLE:
    for command in GIT_ALLOWED:
        got = effective(merged(aid), "shell", command)
        check(f"{aid}: {command} allowed", got == "allow", f"got={got}")
    for command in GIT_ASKED:
        got = effective(merged(aid), "shell", command)
        check(f"{aid}: {command} asks", got == "ask", f"got={got}")

# The hardcoded global baseline still denies push; every agent rule is appended
# after it, so a specialist's `git * allow` wins last while the baseline itself
# is unchanged.
check("global rules alone still deny git push",
      effective(GLOBAL, "shell", "git push origin main") == "deny")

# A static glob cannot see a sensitive redirect target or a destructive command
# buried in a segment. The runtime classifier is the authority for those, so
# the deny side of the matrix is asserted through it - never weakened to allow.
for aid in SHELL_CAPABLE:
    for command in ["git push > .env", "rm -rf x", "curl x"]:
        got = classify_shell(command, aid)["effect"]
        check(f"{aid}: runtime {command} denied", got == "deny", f"got={got}")

# The Director is unchanged: push asks (never allows) and every other shell
# command is denied.
check("director: push asks", effective(merged("factory-director"), "shell", "git push origin main") == "ask",
      f"got={effective(merged('factory-director'), 'shell', 'git push origin main')}")
check("director: git status denied", effective(merged("factory-director"), "shell", "git status") == "deny",
      f"got={effective(merged('factory-director'), 'shell', 'git status')}")

# --- environment templates -------------------------------------------------
# *.env.example / *.env.sample / *.env.template carry no secrets: readable by
# every role, editable (ask) by write-capable profiles only. Real env files and
# near-miss names stay protected.
ENV_TEMPLATES = [".env.example", ".env.sample", ".env.template"]
ENV_PROTECTED = [".env", ".env.local", ".env.production"]
READ_ONLY_PROFILES = {"director", "reviewer", "verifier"}

for aid in agents:
    M = merged(aid)
    template_edit = "deny" if agents[aid]["profile"] in READ_ONLY_PROFILES else "ask"
    for tpl in ENV_TEMPLATES:
        check(f"{aid}: merged read {tpl} allowed", effective(M, "read", tpl) == "allow",
              f"got={effective(M, 'read', tpl)}")
        check(f"{aid}: merged edit {tpl} is {template_edit}",
              effective(M, "edit", tpl) == template_edit,
              f"got={effective(M, 'edit', tpl)}")
        nested = f"sub/{tpl}"
        check(f"{aid}: nested edit {nested} matches root template effect",
              effective(M, "edit", nested) == template_edit,
              f"got={effective(M, 'edit', nested)}")
    for path in ENV_PROTECTED:
        check(f"{aid}: merged edit {path} denied", effective(M, "edit", path) == "deny",
              f"got={effective(M, 'edit', path)}")
    check(f"{aid}: merged read .env still asks", effective(M, "read", ".env") == "ask",
          f"got={effective(M, 'read', '.env')}")
    check(f"{aid}: near-miss edit .env.example.bak denied",
          effective(M, "edit", ".env.example.bak") == "deny",
          f"got={effective(M, 'edit', '.env.example.bak')}")

# --- ownership -------------------------------------------------------------
def probe_for(path):
    """A real file probe: a directory area needs a child, a file stays exact.

    ``classify_write_path`` uses a known-file suffix list, never "the last
    segment contains a dot", so ``.github`` is a directory (probe
    ``.github/probe.txt``) and ``README.md`` is a file.
    """
    return path if classify_write_path(path) == "file" else f"{path}/probe.txt"


for aid, meta in agents.items():
    for path in meta.get("write_paths", []):
        probe = probe_for(path)
        expected = "ask" if meta["profile"] == "maintainer" else "allow"
        check(f"{aid}: owns {path}", effective(merged(aid), "edit", probe) == expected,
              f"got={effective(merged(aid), 'edit', probe)}")
        for other, ometa in agents.items():
            if other == aid:
                continue
            for opath in ometa.get("write_paths", []):
                if paths_overlap(path, opath):
                    continue
                oprobe = probe_for(opath)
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

# --- V22 merged and new owners --------------------------------------------
if "ai-workflow-engineer" in agents:
    check("ai-workflow-engineer owns the merged prompts area",
          any(p in agents["ai-workflow-engineer"]["write_paths"] for p in ("prompts", "src/prompts")),
          str(agents["ai-workflow-engineer"]["write_paths"]))
if "factory-maintainer" in agents:
    check("factory-maintainer owns the merged skills area",
          ".opencode/skills" in agents["factory-maintainer"]["write_paths"],
          str(agents["factory-maintainer"]["write_paths"]))
check("mobile-desktop-engineer is in the V22 roster", "mobile-desktop-engineer" in agents)
if "mobile-desktop-engineer" in agents:
    md_paths = agents["mobile-desktop-engineer"].get("write_paths", [])
    check("mobile-desktop-engineer owns at least one writable area", bool(md_paths), str(md_paths))
    if md_paths:
        md_probe = probe_for(md_paths[0])
        check("mobile-desktop-engineer can write its own area",
              effective(merged("mobile-desktop-engineer"), "edit", md_probe) in ("allow", "ask"),
              f"got={effective(merged('mobile-desktop-engineer'), 'edit', md_probe)}")

print(f"\n{'ALL PERMISSION CHECKS PASSED' if not fails else str(len(fails)) + ' PERMISSION CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
