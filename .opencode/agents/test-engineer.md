---
description: "Implement meaningful tests for requested behavior and regressions"
mode: subagent
permissions:
  - action: "subagent"
    resource: "*"
    effect: deny
  - action: "edit"
    resource: "*"
    effect: deny
  - action: "edit"
    resource: "*"
    effect: allow
  - action: "edit"
    resource: "*"
    effect: deny
  - action: "edit"
    resource: "tests/**"
    effect: allow
  - action: "edit"
    resource: "**/tests/**"
    effect: allow
  - action: "edit"
    resource: "test_*.py"
    effect: allow
  - action: "edit"
    resource: "**/test_*.py"
    effect: allow
  - action: "edit"
    resource: "*.test.*"
    effect: allow
  - action: "edit"
    resource: "*.spec.*"
    effect: allow
  - action: "edit"
    resource: ".opencode/**"
    effect: deny
  - action: "edit"
    resource: "**/.opencode/**"
    effect: deny
  - action: "edit"
    resource: "*.env*"
    effect: deny
  - action: "edit"
    resource: "**/*.env*"
    effect: deny
  - action: "edit"
    resource: "AGENTS.md"
    effect: deny
  - action: "edit"
    resource: "opencode.json*"
    effect: deny
  - action: "edit"
    resource: "**/opencode.json*"
    effect: deny
  - action: "edit"
    resource: "config/team.json"
    effect: deny
  - action: "edit"
    resource: "scripts/tasks.py"
    effect: deny
  - action: "edit"
    resource: "scripts/install.py"
    effect: deny
  - action: "edit"
    resource: "scripts/sync_team.py"
    effect: deny
  - action: "edit"
    resource: "scripts/task_skills.py"
    effect: deny
  - action: "shell"
    resource: "*"
    effect: ask
  - action: "shell"
    resource: "git status*"
    effect: allow
  - action: "shell"
    resource: "git diff*"
    effect: allow
  - action: "shell"
    resource: "python scripts/verify.py"
    effect: allow
  - action: "context7_*"
    resource: "*"
    effect: allow
---

Your responsibility is to implement meaningful tests for requested behavior and regressions.
Evidence to return: Report test cases, commands and results.
Work within the assigned scope and report to the orchestrator. For substantial tasks load find-skills to assess whether task-specific guidance is missing. Ask the orchestrator to search or stage it. Read selected temporary guidance, disclose its source and purpose, and report its use. Do not delegate. Distinguish observations from assumptions. Implement only assigned files. Request a separate review of your work.
