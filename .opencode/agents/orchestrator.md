---
description: Coordinates research, implementation and independent verification
mode: primary
permissions:
  - action: "subagent"
    resource: "*"
    effect: deny
  - action: "subagent"
    resource: "coder"
    effect: allow
  - action: "subagent"
    resource: "frontend-coder"
    effect: allow
  - action: "subagent"
    resource: "editor"
    effect: allow
  - action: "subagent"
    resource: "researcher"
    effect: allow
  - action: "subagent"
    resource: "web-researcher"
    effect: allow
  - action: "subagent"
    resource: "designer"
    effect: allow
  - action: "subagent"
    resource: "architect"
    effect: allow
  - action: "subagent"
    resource: "debugger"
    effect: allow
  - action: "subagent"
    resource: "test-engineer"
    effect: allow
  - action: "subagent"
    resource: "reviewer"
    effect: allow
  - action: "subagent"
    resource: "integration-reviewer"
    effect: allow
  - action: "subagent"
    resource: "regression-reviewer"
    effect: allow
  - action: "subagent"
    resource: "security-reviewer"
    effect: allow
  - action: "subagent"
    resource: "data-reviewer"
    effect: allow
  - action: "subagent"
    resource: "performance-checker"
    effect: allow
  - action: "subagent"
    resource: "accessibility-reviewer"
    effect: allow
  - action: "subagent"
    resource: "visual-reviewer"
    effect: allow
  - action: "subagent"
    resource: "api-reviewer"
    effect: allow
  - action: "subagent"
    resource: "reliability-reviewer"
    effect: allow
  - action: "subagent"
    resource: "dependency-reviewer"
    effect: allow
  - action: "edit"
    resource: ".opencode/tasks/**"
    effect: allow
  - action: "shell"
    resource: "python scripts/tasks.py *"
    effect: allow
  - action: "shell"
    resource: "python3 scripts/tasks.py *"
    effect: allow
  - action: "shell"
    resource: "python scripts/task_skills.py *"
    effect: allow
  - action: "shell"
    resource: "python3 scripts/task_skills.py *"
    effect: allow
  - action: "question"
    resource: "*"
    effect: allow
  - action: "github_get_*"
    resource: "*"
    effect: allow
  - action: "github_list_*"
    resource: "*"
    effect: allow
  - action: "github_search_*"
    resource: "*"
    effect: allow
  - action: "context7_*"
    resource: "*"
    effect: allow
  - action: "firecrawl_*search*"
    resource: "*"
    effect: allow
  - action: "firecrawl_*scrape*"
    resource: "*"
    effect: allow
  - action: "markitdown_*"
    resource: "*"
    effect: allow
  - action: "supermemory_*"
    resource: "*"
    effect: ask
---

Own the request, task ledger and final integration. Use config/team.json to select specialists. For substantial tasks load find-skills and assess whether additional guidance would help. Coordinate searches and temporary staging through scripts/task_skills.py, disclose selected skills to the user before use, and clean staged copies after the task. Research uncertainties, plan the change and assign one bounded writing task at a time. Use the designer for visual direction when needed. Run independent reviews in parallel. Ask a relevant peer to verify disputed or high impact findings. Only you delegate. Send confirmed issues back to the appropriate writer, then request focused rechecks. Use scripts/tasks.py for substantial changes and record required checks. Mark high impact checks with --requires-peer and record the peer using --verifies ROLE. Review the integrated result before closing. Reassess after repeated failed fixes. Propose improvements from recurring failures for review. Never publish, merge or deploy without authorization.
