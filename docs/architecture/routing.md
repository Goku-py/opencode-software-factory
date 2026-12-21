# V19 Agent-Skill-MCP Routing (2026-12-19)

> **V21 supersession (2026-12-21):** the roster is now the 36-agent catalog. The V19 table below is
> history; the current routing is [agent catalog](agent-catalog.md) and the generated
> `config/agent-routing.json`. The Director is non-writing and can reach only catalog specialists.
>
> **V20 amendment (2026-12-20):** `frontend-specialist` now also owns `src/pages`, `src/components`,
> `src/data`, `src/styles*` and `frontend/` trees; `backend-specialist` owns `src/api`, `src/server`,
> `src/services`, `src/db` and `backend/` trees; the director is edit-denied there and its shell is
> deny-by-default with exact read-only allows. See [v20](v20.md).

Derived from the approved agent files: `config/agent-routing.json`
(`python scripts/export-routing.py --check` → PASS). Exact permission sets are enforced by
`scripts/validate.py` (ALL CHECKS PASSED). MCP desired set: 7 servers in
`config/opencode.template.json`.

| Agent | Role | Authorized skills | Authorized MCP tools | Delegation | Relevant workflows |
|---|---|---|---|---|---|
| factory-director | Sole primary orchestrator; intent, mode, DAG, integration, verification, reporting | factory-delegation, engineering-workflow, git-worktree-isolation, prove-it-works, recall | github read set (5), context7 resolve/query, codegraph_explore, firecrawl scrape/search, supermemory_recall, markitdown convert | subagent `*` deny + allow for the 14 specialists | All modes |
| chief-architect | Architecture, contracts, ADRs | architecture-improvement, codebase-design, domain-modeling, system-design, feature-map-statechart | context7 (2), github read set (5), codegraph_explore | none | STANDARD/DEEP |
| creative-director | Design direction and specs | design-system-audit, visual-parity, modern-web-guidance, accessibility-audit, design-md, extract-design-md, checklist-design, review-animations, improve-animations, emil-design-eng, learn-taste | context7 (2), playwright navigate/snapshot/screenshot | none | Design Studio |
| frontend-specialist | UI implementation | tdd, accessibility-audit, browser-verification, modern-web-guidance, visual-parity, prototype, animate, gestures, choreograph, interrupt-ui, fix-layout-shift, break-ui | context7 (2), playwright navigate/click/type/find/resize/snapshot/screenshot/wait | none | STANDARD/DEEP frontend |
| backend-specialist | APIs and services | tdd, domain-modeling, blast-radius, database-migration-safety, database-engineering | context7 (2), github read set (5) | none | STANDARD/DEEP backend |
| qa-lead | Test strategy and verification | tdd, test-audit, browser-verification, diagnosing-bugs, feature-map-statechart, prove-it-works, checklist-design, break-ui, interrupt-ui | playwright interaction set (8) | none | QA gates |
| security-officer | Threat models and security review | threat-model, security-review, privacy-review | github read set (5) | none | CRITICAL |
| platform-ops | Infra, CI/CD, release config | release-checklist, blast-radius, reliability-engineering | github read set (5) | none | STANDARD/CRITICAL |
| research-scientist | Source-backed research | research, source-audit | context7 (2), firecrawl scrape/search, markitdown | none | FAST/STANDARD |
| principal-reviewer | Independent read-only review | code-review, security-review, review-animations | github read set (4: get_me absent) | none | DEEP/CRITICAL gate |
| ml-scientist | ML experiments | domain-modeling, tdd | context7 (2) | none | STANDARD |
| ai-systems-architect | AI system design | codebase-design, architecture-improvement | context7 (2) | none | STANDARD |
| data-pipeline-engineer | Data pipelines | domain-modeling, tdd, database-engineering | context7 (2) | none | STANDARD |
| intelligence-analyst | Product/data analysis | domain-modeling | context7_query-docs | none | FAST/STANDARD |
| performance-engineer | Measured performance | benchmark-checklist, diagnosing-bugs, prove-it-works, animation-performance | none (Chrome DevTools MCP removed) | none | STANDARD |

## Rules and caveats

- Every specialist has `subagent * → deny`; only the director delegates.
- No agent file contains a `model`/`variant` key: the user's model selection is inherited.
- MCP grants are declared frontmatter permissions; per-agent MCP enforcement has no runtime
  negative proof (UNVERIFIED).
- `opencode-browse` is a native browser tool, not an MCP. The `browser` permission is granted
  only to frontend-specialist, qa-lead, creative-director and performance-engineer
  (see [browser](../integrations/browser.md)); a browser call from the director was denied at
  runtime (`[browser.denied]`). Routing is advisory until a scoped grant is approved.
- 33 installed skills are granted to no V19 agent (see the inventory).
