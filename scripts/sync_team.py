"""Check or generate V23 agent definitions from the team catalog."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / ".opencode/agents"
CATALOG = ROOT / "config/team.json"
WRITERS = {"code", "documents"}
KINDS = WRITERS | {"research", "design", "planning", "diagnosis", "review"}


def team():
    entries = json.loads(CATALOG.read_text(encoding="utf-8"))
    ids = {entry["id"] for entry in entries}
    if len(entries) != 20 or len(ids) != 20 or "orchestrator" in ids:
        raise ValueError("Expected 20 unique specialists")
    if any(entry["kind"] not in KINDS or not entry["id"].replace("-", "").isalnum()
           for entry in entries):
        raise ValueError("Invalid team entry")
    return entries


def rule(action, resource, effect):
    return f'  - action: {json.dumps(action)}\n    resource: {json.dumps(resource)}\n    effect: {effect}\n'


def agent_file(entry):
    kind = entry["kind"]
    rules = rule("subagent", "*", "deny") + rule("edit", "*", "deny")
    if kind == "code":
        rules += rule("edit", "*", "allow")
        if entry["id"] == "test-engineer":
            rules += rule("edit", "*", "deny")
            for pattern in ("tests/**", "**/tests/**", "test_*.py", "**/test_*.py", "*.test.*", "*.spec.*"):
                rules += rule("edit", pattern, "allow")
    elif kind == "documents":
        rules += rule("edit", "*.md", "allow") + rule("edit", "*.mdx", "allow")
    for path in (".opencode/**", "**/.opencode/**", "*.env*", "**/*.env*", "AGENTS.md",
                 "opencode.json*", "**/opencode.json*", "config/team.json", "scripts/tasks.py",
                 "scripts/install.py", "scripts/sync_team.py", "scripts/task_skills.py"):
        rules += rule("edit", path, "deny")
    rules += rule("shell", "*", "ask")
    for command in ("git status*", "git diff*", "python scripts/verify.py"):
        rules += rule("shell", command, "allow")
    if kind in {"code", "research", "planning", "diagnosis", "review"}:
        rules += rule("context7_*", "*", "allow")
    if kind == "research":
        for action in ("websearch", "webfetch", "github_get_*", "github_list_*", "github_search_*",
                       "firecrawl_*search*", "firecrawl_*scrape*"):
            rules += rule(action, "*", "allow")
    return (
        f'---\ndescription: {json.dumps(entry["focus"])}\nmode: subagent\npermissions:\n'
        + rules + '---\n\n'
        + f'Your responsibility is to {entry["focus"][0].lower() + entry["focus"][1:]}.\n'
        + f'Evidence to return: {entry["evidence"]}.\n'
        + 'Work within the assigned scope and report to the orchestrator. '
        + 'For substantial tasks load find-skills to assess whether task-specific guidance is missing. '
        + 'Ask the orchestrator to search or stage it. '
        + 'Read selected temporary guidance, disclose its source and purpose, and report its use. '
        + 'Do not delegate. Distinguish observations from assumptions. '
        + ('Implement only assigned files. Request a separate review of your work.\n'
           if kind in WRITERS else
           'Do not edit implementation. Independently verify assigned findings and report limits.\n')
    )


def orchestrator_file(entries):
    rules = rule("subagent", "*", "deny")
    for entry in entries:
        rules += rule("subagent", entry["id"], "allow")
    rules += rule("edit", ".opencode/tasks/**", "allow")
    for command in ("python scripts/tasks.py *", "python3 scripts/tasks.py *"):
        rules += rule("shell", command, "allow")
    for command in ("python scripts/task_skills.py *", "python3 scripts/task_skills.py *"):
        rules += rule("shell", command, "allow")
    rules += rule("question", "*", "allow")
    for action in ("github_get_*", "github_list_*", "github_search_*", "context7_*",
                   "firecrawl_*search*", "firecrawl_*scrape*", "markitdown_*"):
        rules += rule(action, "*", "allow")
    rules += rule("supermemory_*", "*", "ask")
    return (
        '---\ndescription: Coordinates research, implementation and independent verification\n'
        'mode: primary\npermissions:\n' + rules + '---\n\n'
        'Own the request, task ledger and final integration. Use config/team.json to select specialists. '
        'For substantial tasks load find-skills and assess whether additional guidance would help. '
        'Coordinate searches and temporary '
        'staging through scripts/task_skills.py, disclose selected skills to the user before use, '
        'and clean staged copies after the task. '
        'Research uncertainties, plan the change and assign one bounded writing task at a time. '
        'Use the designer for visual direction when needed. Run independent reviews in parallel. '
        'Ask a relevant peer to verify disputed or high impact findings. Only you delegate. '
        'Send confirmed issues back to the appropriate writer, then request focused rechecks. '
        'Use scripts/tasks.py for substantial changes and record required checks. '
        'Mark high impact checks with --requires-peer and record the peer using --verifies ROLE. '
        'Review the integrated result before closing. Reassess after repeated failed fixes. '
        'Propose improvements from recurring failures for review. '
        'Never publish, merge or deploy without authorization.\n'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    entries = team()
    files = {AGENTS / (entry["id"] + ".md"): agent_file(entry) for entry in entries}
    files[AGENTS / "orchestrator.md"] = orchestrator_file(entries)
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    extra = set(AGENTS.glob("*.md")) - files.keys()
    if extra:
        parser.exit(1, "Remove obsolete agent definitions before synchronizing.\n")
    if args.write:
        AGENTS.mkdir(parents=True, exist_ok=True)
        for path in stale:
            path.write_text(files[path], encoding="utf-8")
    elif stale:
        parser.exit(1, "Agent definitions differ from catalog. Run with --write.\n")
    print(f"V23 team definitions {'updated' if args.write else 'checked'}.")


if __name__ == "__main__":
    main()
