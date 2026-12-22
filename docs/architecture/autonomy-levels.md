# Agent autonomy levels (trust ladder)

Configuration **V22**. Five levels with testable authorization boundaries. An agent's level
is the *maximum* it may do without additional human/Director authorization. The permission
policy (`config/policy/*.json`, loaded by `factory_policy.py`) is the enforcement; this table
is the claim.

| Level | Name | Allowed actions | V22 examples | Testable boundary |
|---|---|---|---|---|
| L0 | OBSERVE | Read/inspect only; report findings | `qa-verifier`, `code-reviewer`, `security-reviewer`, `policy-auditor`, `requirements-analyst`, `release-reviewer`, `privacy-reviewer` | A write attempt is denied: these agents have empty `write_paths` and static read-only write denies |
| L1 | ARTIFACT | Write only in owned trees, with evidence | implementation owners: `frontend-engineer`, `backend-engineer`, `data-engineer`, `test-engineer`, ... | Cross-tree edit denied; ownership checked after path normalization |
| L2 | EXECUTE-CHECK | Run bounded checks; shell is classified per command | specialists with shell `ask`; every git command runs, and deleting/discarding git commands ask | `destructive_or_network` commands denied except git commands, where only the deleting/discarding forms ask; a write outside ownership denied |
| L3 | INTEGRATE | Integrate verified work, amend contracts, local commits - **Director, single owner** | `factory-director` | `edit`/`shell`/`execute` denied except the narrow `git push` **ask** |
| L4 | EXTERNAL | Deploy, merge to shared branches, global install, production changes | **nobody autonomously** - explicit user authorization per action | Deploy/publish patterns are denied; `git push` follows the policy (Director ask; shell-capable specialists may run it under the owner's standing decision) |

Rules:

- **No automatic escalation.** A task instruction cannot grant a level its permissions deny;
  the permission layer wins.
- **Outer-loop automation is disabled.** No timer or event-triggered dispatch, no
  auto-approval loop. Work starts from a user or Director session. In-session subagent
  cancellation is NOT_TESTED, so the outer loop stays disabled.
- **Independent review boundary.** An L0 reviewer verdict gates L3 integration acceptance for
  substantial work; implementers never accept their own work.
- **Owned writes still ask.** Ownership removes the deny, not the ask. Only a non-write
  `read_only` command inherits the agent's shell mode.
- **A push ask is not autonomy for the Director.** Its push still needs human approval.
  Auto-accept can approve the prompt implicitly, so the intended approval is an interactive
  decision, never an automatic one. For shell-capable specialists the owner has accepted
  that `git push` runs without an interactive approval (see
  [permission choices](permission-choices.md)).

## Honest limits

- The merged effective policy is probed automatically; a **live** denied tool call needs a
  model session and is reported as not tested, never passed.
- The shell guard is a runtime veto and audit, not an OS sandbox. Use OS-level isolation for
  untrusted repositories.

## History

The V19 trust ladder with its V19 agent names is superseded. See the
[history index](../history/README.md).
