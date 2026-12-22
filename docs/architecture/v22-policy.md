# V22 policy model

Status: **implemented in the repository**. Part of the [V22 decision record](v22.md).
The V21 permission model in [V21](v21.md) is historical; this document describes the
current policy model.

## Sources of policy

| File | Owns |
|---|---|
| `config/policy/global.json` | Rules that apply to every agent |
| `config/policy/agents.json` | Per-agent grants and restrictions |
| `config/policy/paths.json` | Path ownership, sensitive paths and external-directory rules |
| `config/policy/shell.json` | Shell command classification |

Each file is authored as data and validated against a JSON Schema in
`config/schema/`. `factory_policy.py` is the **sole loader and emitter**: it reads the
four files, merges them, and emits the effective policy. No other module parses policy
JSON, and no generated text is hand-edited into a policy source.

## Rule order

- OpenCode evaluates an ordered rule list and the **last matching rule wins**
  (unchanged from V21).
- `factory_policy.py` computes the effective ordered list **once per session** from
  the authored sources, so every consumer sees the same order.
- Agent rules append to global rules, as in V21. Path and shell rules are merged at
  their defined position rather than appended arbitrarily.
- The exact V22 rule list is the output of the policy files, not a list restated in
  prose. It is exercised by the shared scenario corpus (below), so a documentation
  claim and the runtime probe use the same cases.

The V21 ordering that V22 preserves in effect is: catch-all deny,
read/glob/grep, env asks, subagent deny, skill/MCP grants, external-directory ask,
broad shell ask, narrow shell denies, edit ownership, sensitive-path denies. V22 may
regroup these rules into the four files, but the effective outcomes for existing
agents must not broaden.

## Shell classes

Every shell command is classified before execution:

| Class | Decision | Notes |
|---|---|---|
| `read_only` | allow | Non-mutating inspection commands |
| `mutating` | ask | Anything that can change files or state |
| `destructive_or_network` | deny | Deletion, publishing and network actions |

The `destructive_or_network` class is denied by default, and agent rules narrow it. Under
an owner decision, **specialists with shell may run every git command** - including
`git push`, `git config` and `git -c ...`. Git commands that delete or discard work or
history stay **ask** (`git rm`, `git clean`, `git reset --hard`, `git branch -D`,
`git tag -d`, `git stash drop`, `git checkout -- <file>`, `git restore`, `git worktree
remove`, and push `-f`/`--force`, `--mirror`, `--delete`, `--all`, `--prune`, `+` refspecs,
`:branch`). Sensitive target writes such as `git push > .env` stay denied. The **Director**
is unchanged: `git push` stays **ask** and every other shell command is denied. Reviewer
agents whose shell is denied are unchanged.

Classification rules live in `config/policy/shell.json`. A command that is not
classified as `read_only` does not inherit an allow from a broader rule: the class
decision is the last matching shell rule.

## Write enforcement

V21 assigned writable areas to owners but enforced them for the `edit` tool. V22
enforces ownership for every write:

1. **Allowed write channels.** A write happens through the `edit` tool or through a
   factory-write helper. The helper checks the target against the caller's owned
   trees before writing.
2. **Raw shell writes.** Shell verbs that write are denied outside the caller's owned
   trees. For read-only agents (reviewers, verifiers, the Director) they are denied
   entirely.
3. **Adversarial path fixtures.** The test corpus attempts writes outside an owned
   tree using path-normalization edge cases (traversal, absolute paths, separator and
   case variants). Any success is a failure.
4. **Post-execution audit.** After tool events, actual writes are compared with
   ownership. A write outside the owned tree is recorded as a violation, not only
   blocked.

Ownership is normalized before comparison (case-insensitive on Windows, forward
slashes, `.`/`..` resolved), as in V21.

## Path ownership

- Writable areas stay disjoint between owners.
- `.github` becomes `.github/*` plus `*/.github/*`, so nested GitHub configuration
  directories are covered by the same owner rule.
- Sensitive paths (credentials, environment files, private keys) are denied by
  `config/policy/paths.json`, not by prose in agent instructions.
- External directories require an explicit ask.

## Evidence ownership

- Evidence is written under `evidence/v22/<owner>/` subtrees, one subtree per owner.
- An owner writes only its own subtree; cross-owner evidence is a violation.
- `qa-verifier` remains read-only: it holds no writable path and cannot be granted a
  shell write. Its results are recorded through the approved evidence mechanism, not
  by direct file writes.
- Evidence is revision-bound: a check result names the revision it ran on, and a
  result from another revision does not count.

## Sensitive and client data

- Sensitive paths are denied by policy, not by convention.
- Evidence records are redacted: client or personal data is not copied into
  `evidence/v22/`.
- The new `privacy-reviewer` role reviews changes that handle client or personal data
  before release. Its checklist is its catalog entry.

## Delegation and deny messages

- A denied `subagent` or `skill` call explains the allowlist: the message names what
  was requested and what is allowed. Silent denies are not acceptable.
- Every specialist still denies subagents, so no recursive orchestration is
  introduced.

## AGENTS.md

The intended model is that verification is a dispatched responsibility with an owner and
evidence, not an instruction the Director executes itself. `AGENTS.md` assigns the
`python scripts/verify.py` run to the responsible worker and says the Director consumes the
evidence. The Director's own shell and Code Mode execute permissions are denied, so it cannot run
the gate directly. AGENTS.md is owned by `factory-maintainer`, not by the documentation owner.

## Shared scenario corpus

The policy scenario corpus is shared by the generator and the probe:

- The generator uses it to produce expected decisions.
- The probe uses the same cases against the effective policy.
- A case that cannot run (for example, a live denial without credentials) is
  reported **blocked**, never passed.

This is what keeps a doc claim, a generated expectation and a runtime probe from
drifting apart.
