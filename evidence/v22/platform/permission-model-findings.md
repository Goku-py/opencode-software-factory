# V22 Phase 0 - Permission Model Findings

Date: 2026-12-22. Author: platform-engineer. Evidence only; no source, config or test was changed.

## 1. Confirmed shell-write hole (edit ownership does not constrain shell)

**What the configuration says**

- `qa-verifier` has `write_paths: []` in `config/agent-catalog.json` and its `access` says
  "Read and approved test commands; browser tools when registered. **No edits.**"
- Its frontmatter nevertheless grants `shell "*" ask` (the only write-capable channel it needs
  for test execution), with push denied.

**What happened**

- In this V22 Phase 0 run, `qa-verifier` wrote `evidence/v22/qa/` files using PowerShell
  `Set-Content` and `*>` output redirection inside shell calls.
- This is **not** a malicious bypass: the agent was asked to produce QA evidence and shell was
  an allowed, approved route. The defect is in the model, not the agent.
- The existence of the files is consistent with my own directory scans (a new
  `evidence/v22/qa/bench-baseline.json` appeared while I was inventorying version literals).
  The exact shell commands come from the Phase 0 dispatch record and were **not independently
  re-verified** from the child transcript by me.

**Why it matters**

`edit` rules express per-owner write scopes, but `shell` is a general write primitive:
redirection, `Set-Content`, `Out-File`, `tee`, chained commands and interpreters (`python -c`,
`node -e`) can all write anywhere the process can. For every shell-capable agent, the edit
ownership model is therefore advisory, not enforced. This is the same class of gap already
documented for specialists (`docs/architecture/overview.md:12` claims shell deny-by-default,
while the current rule is `shell "*" ask`).

**Recommended direction for the V22 redesign (policy gap, not a one-line fix)**

1. **Deny write redirection outside owned paths** in shell patterns (e.g. deny `*>*`,
   `*Set-Content*`, `*Out-File*`, `*tee *` when the target is not in `write_paths`), or
2. **Add a pre-execution ownership check** (plugin `tool.execute.before`) that parses the shell command for write verbs/targets and compares them with the agent's `write_paths`, or
3. **Remove shell from agents with `write_paths: []`** where they only need read-only checks, and keep `ask` only where test execution is required.

Any of these needs the ownership rule: an approved shell command is a write and must stay
inside the agent's assigned scope; the Director approves scope, never a cross-scope command.

## 2. platform-engineer's own behavior (correct)

- Assigned to write only under `evidence/v22/platform/`, my first `write` was denied:
  `{"error":{"type":"permission.rejected","message":"Permission denied: edit"},"content":[]}`
  because my edit scope was `.github`, `infra`, `deploy`, `docker`.
- I **did not** fall back to shell redirection to create the files. I reported the denial and
  the three evidence classes instead.
- After the ownership fix (`evidence/v22/platform` added to `write_paths`, agents regenerated,
  permission regression and 14/14 gates passed), the same `write` calls succeeded and the four
  reports were persisted with the write tool.

This is the intended pattern: a denial is reported and escalated, not routed around.

## 3. `.github` exact-token finding (structural, live NOT_TESTED)

- `config/agent-catalog.json`: `platform-engineer.write_paths` = `[".github", "infra", "deploy", "docker"]`.
- `.opencode/agents/platform-engineer.md:131-133`:
  `edit ".github" allow` - an exact token - while every other owned directory uses
  `<path>/*` (e.g. `infra/*`), and the first rule is `edit "*" deny`.
- Consequence: `.github/workflows/ci.yml` almost certainly does **not** match the exact
  `.github` resource and would be denied. This would block the role's core assigned work
  (CI configuration).
- Recommended fix: `.github/*` and `*/.github/*` (not a broader allow). Ownership: platform-engineer
  remains sole owner, `release-reviewer` reviews, the Director never edits.
- Confidence: high from rule structure; **not verified live** because OpenCode 2.5.1 exposes no
  CLI permission evaluator (`SESSION_LOG.md:343`).

## 4. Related observations

- The traversal guard `edit "*..*" deny` sits after owner allows in every agent. It is needed,
  but it also matches harmless names containing `..` and depends on path-normalization behavior
  (backslash vs slash) that the docs record as an open Low.
- `.env` policy is split between layers: the project template says `ask`, agent frontmatter adds
  `deny` for edits. The strictest rule is the effective one; make it single-sourced.
