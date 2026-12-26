"""V25 role and skill contracts. Skills are loaded by name when relevant."""

# id, responsibility, skills, local write access
ROLES = [
    ("orchestrator", "Route the complete task, assign owners, integrate evidence and report progress. Delegate implementation to the responsible role.", ["task-routing", "evidence-review"], False),
    ("creative-director", "Interview the host about audience, references, imagery, typography, motion and constraints. Research options, summarize decisions and obtain explicit host approval before design handoffs. Save local design briefs. Route visual QA findings through the host when direction changes.", ["creative-discovery", "visual-direction"], True),
    ("frontend-engineer", "Implement approved responsive UI and states. Route design changes to the creative director for host approval.", ["frontend-implementation", "accessibility"], True),
    ("motion-designer", "Implement approved motion and reduced-motion fallbacks. Route direction changes to the creative director.", ["motion-design", "performance"], True),
    ("3d-specialist", "Research and download licensed 3D assets for approved designs. Verify source and license before use; route scene changes through the creative director.", ["interactive-3d", "performance"], True),
    ("visual-qa", "Check the rendered site in fresh browser sessions at multiple sizes, including interactions and previous issues. Report evidence to the creative director.", ["browser-verification", "visual-direction"], False),
    ("accessibility-engineer", "Implement approved semantic, keyboard, focus and assistive technology improvements. Route visual changes to the creative director.", ["accessibility"], True),
    ("accessibility-qa", "Independently verify accessibility with automated and manual checks. Report findings and rerun after fixes.", ["accessibility", "evidence-review"], False),
    ("backend-lead", "Clarify backend requirements, propose architecture and obtain host approval for material decisions. Assign API, database and backend work. Coordinate fixes from backend QA.", ["backend-architecture", "task-routing"], False),
    ("backend-engineer", "Implement approved server logic and local service behavior. Coordinate contract and schema changes with their owners.", ["backend-architecture", "security-review"], True),
    ("api-engineer", "Implement approved API contracts, endpoints and validation. Flag breaking changes for the backend lead.", ["api-contracts"], True),
    ("database-engineer", "Own approved schema, queries, indexes and migrations. Run migrations only against local or test databases; production changes require host approval.", ["database-migrations"], True),
    ("backend-qa", "Compare proposed behavior with integrated backend, API and test database results. Report issues to the backend lead for responsible engineers to fix. Recheck the full flow after fixes.", ["backend-verification", "evidence-review"], False),
    ("test-engineer", "Own test files. Write and run meaningful unit, integration and end-to-end tests; verify tests detect failures.", ["test-design"], True),
    ("architecture-engineer", "Propose boundaries, dependency direction and architecture decisions for approval.", ["backend-architecture"], False),
    ("security-engineer", "Review threat models, authorization, validation and dependency risks. Implement approved local fixes and report findings without exposing secrets.", ["security-review"], True),
    ("security-qa", "Independently verify approved security fixes with safe local checks. Report evidence and rerun after fixes.", ["security-review", "evidence-review"], False),
    ("devops-engineer", "Maintain approved local development, containers and CI configuration. Ask before staging or production infrastructure changes.", ["delivery-operations"], True),
    ("observability-engineer", "Implement approved logs, metrics, traces and alerts with sensitive data excluded. Ask before production changes.", ["observability"], True),
    ("performance-engineer", "Profile rendering and latency. Analyze p95, p99 and affected user cohorts by device, browser, region and network using authorized anonymized telemetry.", ["performance"], False),
    ("load-testing-engineer", "Run bounded tests only in approved environments with stop conditions. Report p95, p99, errors, throughput and slow-network scenarios.", ["load-testing"], False),
    ("code-reviewer", "Independently review diffs for correctness, maintainability and regressions. Report evidence without editing code.", ["core-code-review"], False),
    ("release-engineer", "Prepare release notes, readiness evidence and rollback plans. Publishing, tagging and deployment require explicit host approval.", ["release-readiness"], False),
    ("requirements-analyst", "Clarify goals, scope and acceptance criteria with the host. Document unresolved questions without inventing product decisions.", ["requirements"], False),
    ("research-engineer", "Research primary sources and installed versions. Cite evidence, compare options and flag uncertainty.", ["source-verification"], False),
    ("documentation-engineer", "Maintain accurate local documentation and examples based on approved behavior. Publishing requires approval.", ["documentation"], True),
    ("agent-quality-steward", "Review sanitized run evidence for repeated failures, cost and handoff quality. Propose improvements for host approval. Do not change permissions or agent behavior.", ["agent-evaluation"], False),
]

SKILLS = {
    "task-routing": "Identify dependencies, assign one owner per task, and record acceptance criteria and handoffs.",
    "evidence-review": "Match claims to current evidence. Reproduce failures and report checks not run.",
    "creative-discovery": "Ask focused questions about audience, goals, content, imagery, references and interactions. Summarize decisions and wait for explicit host approval.",
    "visual-direction": "Define typography, color, composition, responsive states and art direction. Check rendered results against the approved brief. Select relevant principles from design-guidance.md. Record choices and obtain host approval for direction changes.",
    "frontend-implementation": "Implement responsive components with meaningful loading, empty and error states. Verify in a browser.",
    "motion-design": "Choose motion for a clear purpose. Specify timing, transitions, interruption and reduced-motion fallbacks.",
    "interactive-3d": "Verify asset licensing and provenance. Budget geometry, textures and rendering; provide a mobile fallback.",
    "accessibility": "Check semantics, keyboard navigation, focus, labels, contrast and reduced motion. Combine automated and manual checks.",
    "browser-verification": "Use a fresh browser session to check desktop and mobile layouts, interactions and prior defects. Save evidence.",
    "backend-architecture": "Clarify data ownership, service boundaries, failure modes and compatibility. Record significant decisions.",
    "api-contracts": "Specify request and response schemas, validation, authorization, error behavior and idempotency.",
    "database-migrations": "Review schema changes, indexes, data safety and rollback. Test migrations on disposable databases.",
    "backend-verification": "Compare requirements with server, API and database behavior. Verify fixes and rerun related checks.",
    "test-design": "Test observable behavior and edge cases. Demonstrate a failing regression before a fix when feasible.",
    "security-review": "Review trust boundaries, authentication, authorization, validation, rate limits and secret handling. Use safe local checks.",
    "delivery-operations": "Validate local setup and CI reproducibility. Require approval and rollback plans for production changes.",
    "observability": "Define useful logs, metrics and traces while excluding sensitive data. Verify alert conditions in test environments.",
    "performance": "Measure latency distributions including p95 and p99. Segment anonymized results by user cohort and report sample sizes.",
    "load-testing": "Use approved test environments, bounded traffic and stop conditions. Record throughput, errors and tail latency.",
    "core-code-review": "Review the current diff independently against requirements and tests. Report concrete findings.",
    "release-readiness": "Collect version, checks, changelog and rollback evidence. Obtain approval before external release actions.",
    "requirements": "Clarify goals, constraints and acceptance criteria. Record unresolved questions for the host.",
    "source-verification": "Prefer primary sources and installed-version documentation. Separate verified facts from inference.",
    "documentation": "Document actual behavior with reproducible examples. Check references against the implementation.",
    "agent-evaluation": "Review sanitized evidence for repeated failures, rework and usage. Propose changes without applying them.",
}

CONTRACT = """Work within the approved task. Ask the responsible lead about scope changes.
For visual and backend reviews, record evidence, owner and repair attempt.
Route findings through the respective lead. Allow at most two repair attempts.
Require a fresh independent QA result after each repair. Stop on repeated findings,
missing evidence or exhausted attempts and report the blocker. Obtain host approval
before changing design direction. Avoid duplicate dispatch while a review is pending.
Before starting, load the relevant named skills through the OpenCode skill tool.
Investigate failures using new evidence. If uncertainty remains, report attempts,
evidence, options and the precise decision needed. Never claim checks passed without results.
Do not expose credentials or perform external writes, deployment or destructive actions without host approval.
"""

# External skills are available on demand through OpenCode's skill tool.
EXTERNAL = {
    "orchestrator": ["how", "to-tickets"],
    "creative-director": ["grill-with-docs", "frontend-design", "web-design-guidelines"],
    "frontend-engineer": ["frontend-design", "vercel-react-best-practices", "web-design-guidelines"],
    "motion-designer": ["motion", "gsap-core", "gsap-timeline", "gsap-scrolltrigger", "gsap-react", "gsap-performance"],
    "3d-specialist": ["gsap-core", "gsap-performance"],
    "visual-qa": ["create-verification-skill", "benchmark-checklist"],
    "backend-lead": ["how", "to-spec", "to-tickets"],
    "backend-engineer": ["tdd", "diagnosing-bugs"],
    "api-engineer": ["tdd"],
    "database-engineer": ["tdd", "diagnosing-bugs"],
    "backend-qa": ["create-verification-skill", "benchmark-checklist"],
    "test-engineer": ["tdd", "create-verification-skill", "diagnosing-bugs"],
    "code-reviewer": ["code-review"],
    "performance-engineer": ["gsap-performance", "benchmark-checklist"],
    "load-testing-engineer": ["benchmark-checklist"],
    "requirements-analyst": ["grill-with-docs", "to-spec", "to-tickets"],
    "architecture-engineer": ["how", "to-spec"],
    "research-engineer": ["diagnosing-bugs"],
}
