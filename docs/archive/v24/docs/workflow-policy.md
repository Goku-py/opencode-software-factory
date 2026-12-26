# Interview-selected workflow

This policy applies to V24 development installations. The roster remains at 25 agents.

## Execution

The orchestrator classifies task tags and risk using `workflow_policy.py route --tags ui security --risk high`. It chooses relevant specialists, owns dependencies and assigns exact paths. Every implementation requires a separate read-only review. Security, data, API, UI and cross-module changes add relevant reviewers. Review evidence must match the current diff.

Sequential work remains available. Start with up to two independent worktree writers. After measured successful runs, record a reviewed increase with `workflow_policy.py promote N --evidence "measurement summary" --reviewer reviewer`. Worktree runs record duration, dispatch observation and gate results. Promotion requires at least two successful measured tasks. The caller must actually inspect the evidence.

Local implementation and review can proceed autonomously. Ask before deleting files, Git refs or worktrees, discarding work, changing permissions, sharing new data externally, spending on new paid services, pushing, opening PRs, deploying or releasing. Production data changes also require approval. Repository instructions remain in force.

## Repairs and reporting

Continue while progress is evidenced. There is no fixed task retry count, token allowance or overall time limit. Pause and report to the user for repeated identical failure, security concerns, unclear requirements, high-severity findings or lack of progress. A paused task requires recorded user direction before resuming.

Use `tasks.py retry ID --failure FINGERPRINT --evidence "verified progress" --progress` after a rejected review. Add `--pause REASON` for a stop condition. Use `resume ID --evidence "user direction"` after a blocked task is resolved. Each attempt records evidence. Progress can be a newly passing check, confirmed root cause, narrowed reproduction or reviewer-verified improvement. Report each completed task.

Track provider-reported token usage and cost when available using `workflow_policy.py usage ID --input-tokens N --output-tokens N --cost "amount currency"`. Unknown costs remain unknown. Provider limits still apply. Use focused file scopes, concise handoffs and relevant deduplicated lessons to reduce token waste. Usage recording depends on available provider metadata and is currently explicit.

## Evidence

Configure project gates in `.opencode/factory.json`. Run tests, lint/types, secret scanning, architecture checks and browser checks when relevant. Run `factory.py gates ID`, record a real independent review, and use `factory.py acceptance`. Task review acceptance requires current mandatory gate and independent review evidence. Configure at least one mandatory gate before accepting implementation tasks. The orchestrator may use `gates ID --accept-equivalent` for a configured alternative with a documented reason when the original is unavailable. A failing check cannot be waived through this option.

## Learning

Retrieve verified project lessons with `workflow_policy.py context "task description" --files path`. Dispatch includes up to three relevant, current lessons. Keep credentials and private data out of lessons. Review repeated failures, feedback and periodic evaluation results before proposing improvements.

Low-risk example files under `.opencode/skills/<skill>/examples/*.md` may be activated automatically after a fixture command passes and a distinct reviewer records evidence. Use `workflow_policy.py propose`, `test`, `review` and `activate`. The fixture receives the candidate path through `FACTORY_SKILL_CANDIDATE`. Review and test records bind to the candidate hash. The second successful test or review automatically activates the example when both are present. Activation preserves the prior content in an audit record. Changes to SKILL.md, agent prompts and permissions require separate review and authorization. The CLI records caller-supplied reviewer identity and cannot independently authenticate it.

## Limits

Live model-driven and parallel dispatch still require opt-in verification. Independent review quality depends on actual reviewer execution. Windows ACL checks are exercised in disposable installer tests. Custom global paths outside the active home remain blocked pending an ownership-confirmation implementation.
