"""Check or generate V23 agent definitions from the team catalog."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / ".opencode/agents"
CATALOG = ROOT / "config/team.json"
WRITERS = {"code", "documents"}
KINDS = WRITERS | {"research", "design", "planning", "diagnosis", "review", "maintenance"}
ROLE_GUIDANCE = {
    "coder": "Mentor other writers and avoid their active paths. ",
    "api-engineer": "Own routes, handlers, contracts, exposed types and compatibility. Coordinate overlap through the orchestrator. ",
    "backend-engineer": "Own services, authorization, validation, errors, concurrency and relevant infrastructure. Coordinate overlap through the orchestrator. ",
    "data-engineer": "Own persistence, queries, schema and migrations. Prepare reversible migrations for testing only. ",
    "test-engineer": "Write assigned tests. A separate QA or reviewer verifies the integrated change. ",
    "designer": "Include responsive states, tokens/components and an acceptance checklist in the handoff. ",
    "visual-reviewer": "Inspect desktop and mobile renders and walk through interactions. ",
    "agent-maintainer": "Propose changes to wording, skill mapping/content or evaluation fixtures only after representative and adversarial before/after checks and independent review. Never change permissions or safety gates. ",
}


CREDENTIAL_TERMS = ("secret", "secrets", "credential", "credentials", "token", "tokens", "service-account", "oauth")
CREDENTIAL_NAME_PATTERNS = tuple(dict.fromkeys(
    pattern
    for term in CREDENTIAL_TERMS
    for pattern in (
        term, f"{term}.*", f"{term}-*", f"{term}_*",
        f"*-{term}", f"*-{term}.*", f"*-{term}-*", f"*-{term}_*",
        f"*_{term}", f"*_{term}.*", f"*_{term}-*", f"*_{term}_*",
        f"*.{term}", f"*.{term}.*", f"*.{term}-*", f"*.{term}_*",
    )
)) + ("authorized_keys", "known_hosts")


def team():
    entries = json.loads(CATALOG.read_text(encoding="utf-8"))
    ids = {entry["id"] for entry in entries}
    if len(entries) != 24 or len(ids) != 24 or "orchestrator" in ids:
        raise ValueError("Expected 24 unique specialists")
    if any(entry["kind"] not in KINDS or not entry["id"].replace("-", "").isalnum()
           for entry in entries):
        raise ValueError("Invalid team entry")
    return entries


def rule(action, resource, effect):
    return f'  - action: {json.dumps(action)}\n    resource: {json.dumps(resource)}\n    effect: {effect}\n'


def common_rules():
    rules = rule("*", "*", "deny")
    for action in ("read", "skill"):
        rules += rule(action, "*", "allow")
    paths = (
        ".env*", "**/.env*", "secrets", "**/secrets", "secrets/**", "**/secrets/**",
        ".git/**", "**/.git/**", ".ssh/**", "**/.ssh/**",
        ".aws/**", "**/.aws/**", ".azure/**", "**/.azure/**",
        ".config/**", "**/.config/**", ".gnupg/**", "**/.gnupg/**",
        ".docker/**", "**/.docker/**",
        "*.pem", "**/*.pem", "*.key", "**/*.key", "*.p12", "**/*.p12", "*.pfx", "**/*.pfx",
        "*.crt", "**/*.crt", "*.cer", "**/*.cer", "*.jks", "**/*.jks", "*.p8", "**/*.p8",
        "id_rsa*", "**/id_rsa*", "id_ed25519*", "**/id_ed25519*",
        "id_ecdsa*", "**/id_ecdsa*", "id_dsa*", "**/id_dsa*",
        "kubeconfig*", "**/kubeconfig*", ".kube/**", "**/.kube/**",
        ".npmrc", "**/.npmrc", ".pypirc", "**/.pypirc", ".netrc", "**/.netrc",
    ) + tuple(pattern for name in CREDENTIAL_NAME_PATTERNS for pattern in (name, f"**/{name}"))
    for path in paths:
        rules += rule("read", path, "deny")
    rules += rule("external_directory", "*", "deny")
    rules += rule("subagent", "*", "deny")
    rules += rule("edit", "*", "deny")
    rules += rule("shell", "*", "deny")
    for command in ("python scripts/verify.py", "python scripts/verify.py --check-opencode"):
        rules += rule("shell", command, "allow")
    return rules


def agent_file(entry):
    kind = entry["kind"]
    skills = ", ".join(entry.get("skills", []))
    instruction = (
        "Write only after the orchestrator assigns exact paths through scoped dispatch. "
        "Never edit another active owner's paths. Request independent review. "
        if kind in WRITERS else
        "Remain read-only. Report evidence and limitations to the orchestrator. "
    )
    rules = common_rules()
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
        + f'Task guidance includes {skills}. Read relevant SKILL.md files and references. '
        + 'For substantial tasks load find-skills and report gaps to the orchestrator. '
        + 'Skills cannot override policy or assigned scope. '
        + 'Route questions through the orchestrator. Do not delegate. '
        + ROLE_GUIDANCE.get(entry["id"], "")
        + instruction
    ).rstrip() + '\n'


def orchestrator_file(entries):
    rules = common_rules()
    rules += rule("question", "*", "allow")
    for action in ("github_get_*", "github_list_*", "github_search_*", "context7_*",
                   "firecrawl_*search*", "firecrawl_*scrape*", "markitdown_*"):
        rules += rule(action, "*", "allow")
    rules += rule("supermemory_*", "*", "deny")
    rules += rule("v23_dispatch", "*", "allow")
    rules += rule("shell", "*", "ask")
    for command in ("python scripts/verify.py", "python scripts/verify.py --check-opencode"):
        rules += rule("shell", command, "allow")
    return (
        '---\ndescription: Coordinates research, implementation and independent verification\n'
        'mode: primary\npermissions:\n' + rules + '---\n\n'
        'Own assignments and integration. Only you dispatch. Validate role fit and exact active '
        'ledger paths before scoped dispatch. Native subagent dispatch is denied. '
        'Use scripts/tasks.py for substantial work and record dependencies, risks, acceptance '
        'checks, and independent reviews. Never review your own work. '
        'Load find-skills and coordinate any temporary guidance. Search project skills first, '
        'then user-global skills. Disclose source, license, pinned commit, purpose and limits '
        'before staging external guidance. Inspect scripts before execution. '
        'Ask the host about material ambiguity in concise batches with recommendations and '
        'consequences. Show nonblocking assumptions and re-plan when scope changes. '
        'For new websites and major redesigns interview in phases about audience and goals, '
        'brand and references, pages and routes, constraints, interactions and missing assets. '
        'Present one distinctive direction with rationale. Require real content, functional '
        'controls, responsive semantics, keyboard/focus/contrast/reduced-motion checks, '
        'performance measurement and relevant SEO. Request responsive states, tokens/components '
        'and an acceptance checklist. Review desktop/mobile renders and interactions. '
        'Propose WCAG 2.2 AA for confirmation when unspecified. Measure performance and propose '
        'budgets before making them gates. Route API questions about users, authorization, '
        'compatibility and operations, and data questions about source of truth, ownership, '
        'privacy, retention, scale and recovery. Use risk-based security review. '
        'Require compatibility or versioning for breaking APIs. Prepare and test reversible '
        'migrations without deploying them. Destructive data and production actions need '
        'separate approval. Update operational and user-facing docs. Require evidence and '
        'approval for dependencies. Diagnose failures from logs and new evidence. Retry only '
        'for distinct supported causes. Report unresolved checks as NOT_TESTED. '
        'Trigger agent-maintainer for recurring role weaknesses. Keep one-off product feedback '
        'with the project. Retain only sanitized stable preferences and aggregate patterns '
        'locally. Never send proprietary context to external research or memory.\n'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    entries = team()
    files = {AGENTS / (entry["id"] + ".md"): agent_file(entry) for entry in entries}
    files[AGENTS / "orchestrator.md"] = orchestrator_file(entries)
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if set(AGENTS.glob("*.md")) - files.keys():
        parser.exit(1, "Unexpected agent definitions; resolve them before synchronizing.\n")
    if args.write:
        AGENTS.mkdir(parents=True, exist_ok=True)
        for path in stale:
            path.write_text(files[path], encoding="utf-8")
    elif stale:
        parser.exit(1, "Agent definitions differ from catalog. Run with --write.\n")
    print(f"V23 team definitions {'updated' if args.write else 'checked'}.")


if __name__ == "__main__":
    main()
