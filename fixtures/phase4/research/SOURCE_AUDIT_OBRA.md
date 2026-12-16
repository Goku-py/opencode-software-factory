# Source Audit — obra/superpowers

- Fetched: 2026-12-16 (date-only)
- Skill: `source-audit` loaded via the skill tool at task start (see `DELEGATION_LOG.md`).
- Method: primary source = the GitHub repository itself, fetched via `webfetch`. Firecrawl tools were not exposed in this subagent session, so the built-in `webfetch` fallback was used, as directed. No shell, no clone, no runtime/install test (NOT_TESTED).
- Version pin: branch `main` at fetch time. A commit SHA was **not** surfaced in the rendered page output (“Latest commit” was blank), so no SHA is claimed — treat this as a `main`-HEAD snapshot as of 2026-12-16, not a pinned-commit audit.

## Claim under verification

> “obra/superpowers (https://github.com/obra/superpowers) is MIT-licensed, has a .opencode directory, and its skills/ directory contains systematic-debugging and verification-before-completion skills.”

## Claim-by-claim verdict

| # | Element | Verdict | Evidence (URL actually fetched, 2026-12-16) |
|---|---------|---------|----------------------------------------------|
| 1 | MIT-licensed | **CONFIRMED** | Raw LICENSE at https://raw.githubusercontent.com/obra/superpowers/main/LICENSE begins “MIT License” / “Copyright (c) 2025 Jesse Vincent” with the standard MIT permission, notice, and AS-IS clauses. Corroborated on the repo page https://github.com/obra/superpowers , whose sidebar/Resources list “MIT license” and whose README License section reads “MIT License - see LICENSE file for details”. |
| 2 | Has a `.opencode` directory | **CONFIRMED** | https://github.com/obra/superpowers/tree/main/.opencode renders a directory listing containing `plugins/` and `INSTALL.md`. Also listed in the root listing at https://github.com/obra/superpowers as `.opencode`. |
| 3a | `skills/` contains `systematic-debugging` | **CONFIRMED** | Listed at https://github.com/obra/superpowers/tree/main/skills , and its own directory https://github.com/obra/superpowers/tree/main/skills/systematic-debugging contains `SKILL.md` plus `condition-based-waiting.md`, `defense-in-depth.md`, `root-cause-tracing.md`, etc. README “What’s Inside / Debugging” also lists it. |
| 3b | `skills/` contains `verification-before-completion` | **CONFIRMED** | Listed at https://github.com/obra/superpowers/tree/main/skills , and its own directory https://github.com/obra/superpowers/tree/main/skills/verification-before-completion contains `SKILL.md`. README “What’s Inside / Debugging” also lists it (“Ensure it's actually fixed”). |

## Discrepancies

- **None for the three claimed elements.** Each element was verified at the path/file level, not from README prose alone (LICENSE text, directory listings, and per-skill `SKILL.md` presence).
- **Scope note (not a discrepancy in the claim):** the `skills/` listing fetched contains 15 entries (brainstorming, diagnosing-superpowers, dispatching-parallel-agents, executing-plans, finishing-a-development-branch, receiving-code-review, requesting-code-review, subagent-driven-development, systematic-debugging, test-driven-development, using-git-worktrees, using-superpowers, verification-before-completion, writing-plans, writing-skills). The claim only asserted the presence of two of them; both are present. No completeness claim is made here.
- **Version flag:** audited against moving `main`, not a tagged release or SHA (SHA not exposed in fetched output). Results are a 2026-12-16 snapshot; upstream contents may change.

## Unknowns / unsupported

- Commit SHA / release tag corresponding to the fetched `main` HEAD: **unknown** (not in fetched output).
- Contents/correctness of the skills beyond path + `SKILL.md` presence, and behavior of `.opencode/plugins/` or `INSTALL.md`: **NOT_TESTED** (directory-level audit only, per dispatch scope).
- Transitive/dependency licensing: **not audited** (out of scope for this claim).

## Recommendation

Accept the claim as stated. If a pinned, reproducible audit is later required, re-run against an explicit commit SHA or release tag and record it; do not treat this `main`-HEAD snapshot as a version pin.
