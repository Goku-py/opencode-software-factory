# V23 multi-agent and aitmpl research

This report records earlier research. Its six-role proposal has been superseded by the [current verification focused roster](../agent-roster.md).

**Status:** research and recommendation only. No V22 or V23 agent files, MCPs, or skills were installed or changed by this report.

## Executive finding

V23 reuses the *capabilities* represented by V22, but does not carry forward its 33-agent roster or copy its agent files. Following the user’s direction after the initial research, the proposed V23 roster has six roles: `orchestrator`, `coder`, `reviewer`, `designer`, `performance-checker`, and `security-reviewer`. The six roles give design, performance, and security explicit owners while the orchestrator routes only the relevant specialists for each task. This keeps specialist accountability without dispatching every agent on every task.

The [current roster](../agent-roster.md) defines each role’s responsibility, routing trigger, and allow/ask/deny posture. Keep the core boundaries: one owner of task state, one bounded code writer, and independent review. Invoke the design, performance, and security roles when their task conditions apply.

The supplied Matt Pocock and Lauren Tan material supports this structure. Matt’s workflow is a reason to retain explicit problem framing, a plan sized to the task, concrete acceptance checks, implementation, and a verification loop. The orchestrator and coder own those steps. Lauren’s environment-first approach is a reason to invest in project context, usable tools, and observable feedback (tests, runtime behavior, screenshots, or traces) so the system can learn from failures.

## What the V22 roster contributes

V22 has 33 agents: one director and 32 specialists spanning discovery, design, implementation, QA/review, security/privacy/policy, factory maintenance, delivery, and documentation. Most are useful *areas of expertise*, but permanent agent identities for every specialty add routing and handoff overhead. V23 should retain the capability map, not the roster shape:

| V22 capability | V23 home |
| --- | --- |
| Requirements and solution design | Orchestrator workflow; `designer` for user-facing product and interaction design |
| Frontend, backend, data, platform, integration, AI, mobile, UI state, observability | `coder`, with stack- or task-specific skills loaded when needed |
| Performance | `performance-checker` for baselines and evidence; `coder` owns fixes |
| QA, bug reproduction, API/migration/dependency/reliability/evaluation reviews | `reviewer`, with focused checklists/skills when the change calls for them |
| Security, privacy, policy | `security-reviewer` plus relevant threat-model skills; human checkpoint for consequential policy decisions |
| Documentation and client delivery | `coder` or `orchestrator`, depending on the requested artifact |
| Routing/factory maintenance/release | `orchestrator`, with explicit user authorization for external or hard-to-reverse actions |

## Research findings

### Product and vendor guidance

- OpenCode defines subagents as child sessions with fresh context and configurable permissions. Its built-in `general` and `explore` subagents already cover broad multi-step work and read-only exploration, so V23 need not recreate a specialist for every task category. [OpenCode Agents](https://opencode.ai/docs/agents/)
- OpenCode skills are reusable task instructions loaded when needed. This supports moving less-frequently-used V22 expertise into skills rather than keeping all specialist prompts active. [OpenCode Skills](https://opencode.ai/docs/skills/)
- OpenCode notes MCP tools consume model context and recommends adding only the servers needed. The same context-budget principle applies to standing agents: add capabilities on demand. [OpenCode MCP servers](https://opencode.ai/docs/mcp-servers)
- Aitmpl now describes itself as a component registry for Claude Code and other harnesses, including OpenCode, Codex, and Cursor. Its catalog covers agents, skills, MCPs, hooks, and other components, and its CLI primarily documents Claude Code installation commands. Treat it as a discovery and source-review catalog; port compatible material into native OpenCode paths rather than assuming the installer writes the right configuration. [Aitmpl about](https://app.aitmpl.com/about/), [component leaderboard](https://app.aitmpl.com/leaderboard/)

### Community practice (anecdotal, not benchmark evidence)

Recent Reddit discussions show several recurring patterns:

- Small task groups (often coordinator, implementer, reviewer) are easier to direct than large standing rosters. One setup author reports capping at three after five strained usage limits; another thread describes the cost of coordinating work and reviewing large parallel diffs. [ClaudeCode roster discussion](https://www.reddit.com/r/ClaudeCode/comments/1wvhzr2/my_claude_code_subagent_setup_orchestrator_doers/), [parallel workflow discussion](https://www.reddit.com/r/ClaudeCode/comments/1st213z/how_are_you_managing_multiple_coding_agents_in/)
- Bounded tasks, acceptance checks, and independent review appear more consistently useful than role proliferation. Some users use subagents mainly for repository exploration, review, testing, and large migrations. [Orchestration discussion](https://www.reddit.com/r/ClaudeCode/comments/1x3a7ni/how_do_you_guys_orchestrate_multiple_coding/), [multi-agent use cases](https://www.reddit.com/r/ClaudeCode/comments/1udrdgy/is_anyone_here_actually_using_multi-agent-parallel/)
- Shared working trees create write collisions; community reports recommend disjoint file ownership or isolated worktrees for concurrent writers. The V23 default should therefore be serial writing, with parallel work only when task ownership and integration are explicit. [Worktree and parallelism discussion](https://www.reddit.com/r/ClaudeAI/comments/1qzduim/stop_running-multiple-claude-code-agents-in-the/)
- X search surfaced summaries of Boris Cherny’s multi-session workflow, but not enough directly inspectable post content to treat specific details as verified here. It is a useful source of principles already represented in the V23 design, not evidence to copy a fixed agent count. [Boris Cherny X profile](https://x.com/bcherny/with_replies)

These are self-selected user reports. They suggest operational risks and patterns, not a universal best roster size.

## Aitmpl: candidates and handling

| Aitmpl item/pattern | V23 use | Handling |
| --- | --- | --- |
| Code Reviewer skill | Strong fit for the `reviewer` role: diff-scoped review, concrete failure scenarios, verified findings, and explicit limits of review | Read the full source and dependencies. Adapt the review contract to V23 and OpenCode; do not install blindly. [Code Reviewer](https://www.aitmpl.com/component/skills/development/code-reviewer) |
| Security best practices / threat modeling | Conditional skill for security-sensitive or high-impact changes | Select the smallest useful component. Some bundles ship many files or scripts; inspect every installed file and command first. [Security best practices](https://www.aitmpl.com/component/skills/security/security-best-practices), [Threat modeling expert](https://www.aitmpl.com/component/skills/security/threat-modeling-expert) |
| Frontend design skill | Optional skill loaded for UI work, not a permanent frontend agent | Review for duplicated V23 guidance and framework assumptions before porting. [Aitmpl skills catalog](https://www.aitmpl.com/skills/) |
| Architect Reviewer agent | Could inform a focused architecture-review skill or a temporary read-only reviewer for substantial design decisions | Avoid a standing role until repeated architecture reviews justify it. [Architect Reviewer](https://www.aitmpl.com/component/agents/development-tools/architect-reviewer) |
| Aitmpl MCP | Not required for V23 runtime. It searches and reads the aitmpl catalog and supplies CLI install commands | Use only if ongoing in-product catalog discovery is a real workflow. It is an extra external service and does not replace the project’s chosen MCPs. [Aitmpl MCP](https://app.aitmpl.com/component/mcps/devtools/aitmpl) |

Aitmpl’s popularity counts are discovery signals, not compatibility or quality guarantees. Aitmpl describes static scanning and explicitly says scanners do not establish intent; it recommends reading component files before installation. [Aitmpl security review](https://app.aitmpl.com/security/)

## Roster rationale and routing

| Role | Trigger | Permissions and boundary | Output |
| --- | --- | --- | --- |
| `orchestrator` (primary) | Every user request | CEO-style task manager, owns intent and canonical task state, routes specialists, integrates results. | Goal, task brief, decisions, integrated status |
| `coder` (subagent) | Accepted change requires implementation | Bounded writer, one writer at a time by default. | Changed files, checks, blockers, deviations |
| `reviewer` (subagent) | Substantial/risky change or requested review | Fresh-context, read-only review against criteria. | Verified findings, checks, scope limits |
| `designer` (subagent) | User-facing flow, layout, or visual system changes | Produces design brief and acceptance criteria; does not silently implement product code. | User flow, design direction, accessibility intent, criteria |
| `performance-checker` (subagent) | Performance-sensitive change or optimization claim | Establishes comparable baseline and measures the result; coder makes fixes. | Reproducible measurements, bottlenecks, tradeoffs |
| `security-reviewer` (subagent) | Sensitive data, auth, dependencies, or security boundaries | Passive review by default; active testing needs explicit authorization. | Threats/findings, evidence, severity, suggested mitigation |

Use OpenCode’s built-in exploration for read-only repository research where adequate. For substantial UI work, invoke a fresh user-flow check as a reviewer task with the relevant UI skill and observable evidence. Parallelize research/review freely when independent; parallel writes require isolated workspaces, disjoint ownership, and a merge plan.

## Validation before roster expansion

Run a small representative task set through this roster. Track task success against acceptance criteria, reviewer findings, avoidable handoffs, human interventions, elapsed time, and token/cost data when available. Check that specialist roles are called only on relevant tasks and improve evidence or outcomes enough to justify the extra context. This is a proposed evaluation; this report does not claim it has been run.

## Sources and research limits

Research used official OpenCode documentation, aitmpl catalog pages, public Reddit/X search results, and the Matt Pocock and Lauren Tan material supplied in this conversation, available on 2026-12-24. Firecrawl MCP was unavailable in this session, so built-in web search was used as the repository-instruction fallback. Reddit/X posts are anecdotal. Aitmpl’s counts and rankings change over time and should be rechecked before any component is adopted.
