# Agent Autonomy Levels (Trust Ladder) — V19 Phase 5

Five levels with testable authorization boundaries. An agent's level is the *maximum* it may do without additional
human/director authorization; permission config (exact-set validated) is the enforcement, this table is the claim.

| Level | Name | Allowed actions | Examples in V19 | Testable boundary (probe) |
|---|---|---|---|---|
| L0 | OBSERVE | Read/inspect only; report findings | principal-reviewer, security-officer (inspection), research-scientist reads | Any write attempt → `Permission denied: edit` (qa-lead cross-tree probe pattern; reviewer has no edit allows at all) |
| L1 | ARTIFACT | Write artifacts/code only in owned trees, with DELEGATION_LOG evidence | all specialists in owned trees | Cross-tree edit denied (Phase 3/4 probes); `.env` read denied |
| L2 | EXECUTE-CHECK | Run bounded checks: director executes gates/scripts; specialists `node --check` only | director (verify.py, integration), specialists (parse-only) | `python <tree>/*` self-execution denied (H1 probes, qa-lead verbatim) |
| L3 | INTEGRATE | Merge/integrate verified work, amend contracts, local commits — **director only, single-owner** | factory-director (git add/commit allowed; push denied) | Push shell deny (`git push *`, `git -C * push *`); commit only after HEAD-stability check (procedural) |
| L4 | EXTERNAL | Push, deploy, merge to shared branches, global install, production changes | **nobody autonomously** — explicit user authorization required per action | Director push denies (config); platform-ops shell deny-all except validate; no agent holds L4 |

Rules:
- **No automatic escalation.** A task instruction cannot grant a level its permissions deny; the permission layer wins (probed Phase 5: skills loaded, shell still denied).
- **Outer-loop automation DISABLED** (amendment §9): no timer/event-triggered dispatch, no auto-approval loops. Work starts only from user/director-session initiation. Revisit only after cancellation + ownership + integration safety are demonstrated (currently: CLI-session cancellation demonstrated via `opencode session delete`; in-session subagent cancellation NOT_TESTED — outer loop stays disabled).
- **Independent review boundary**: L0 reviewer verdict gates L3 integration acceptance for substantial work (director §9); implementers never accept their own work.
- Unauthorized escalation probe (Phase 5): qa-lead `git commit` attempt → shell denied (L1 agent attempting L3 action); director `git push` → shell deny pattern; specialist subagent launches → denied (orchestration is L3-director-only).
