# Canonical engineering workflow

Configuration **V22**. Consistent with [execution modes](execution-modes.md). Mode selects
proportional depth; it never changes permissions, trust levels or model selection.

## Mode table

| | FAST | STANDARD | DEEP | CRITICAL |
|---|---|---|---|---|
| **Entry conditions** | Trivial, low risk, one owner, reversible, no contract impact. Never for permission/security/global-config/installer changes | Small/medium, one domain, no cross-owner contract | Substantial, multi-domain or contract-dependent, parallel-safe branches | Irreversible or high blast radius: permissions, installer/global config, migrations, security boundaries, external effects |
| **Specialists** | None - Director does it | The one owning specialist | Contract owner first, then the ready frontier concurrently | DEEP roster + independent reviewer gate |
| **Skills** | None needed (or one directly relevant) | Owner's domain skill(s) from the routing manifest | factory-delegation, domain skills per owner, project-verification | factory-delegation, project-verification, recall, security/review skills, release-reviewer |
| **Verification** | One targeted check | Owner checks + targeted gate (`validate.py` for config/skills; integration for API) + Director read-back | Full gates (`verify.py`) + QA/reviewer spot-check | Full gates + negative probes + reviewer verdict + explicit user authorization at L4 |
| **Independent review** | No | Optional for risky changes | For substantial/risky results | Required before acceptance |
| **Parallelism** | No | No (sequential) | Yes, disjoint write scopes only | Yes, disjoint scopes only; integration single-owner |
| **Unnecessary extras** | Planning ceremony, multiple agents, full benchmarks | Parallel fan-out, reviewer | Re-running old benchmarks, duplicate docs | Skipping gates, self-approval |

## Stage sequence (all modes)

1. **Intent** (ambiguous or substantial only): outcome, constraints, unchanged behavior,
   observable acceptance criteria. Internal; never an approval gate.
2. **Classify**: complexity, risk, domain, mode.
3. **Contract first** when owners must agree (DEEP/CRITICAL).
4. **DAG plan**: tasks, one owner per surface, dependencies, acceptance checks.
5. **Execute** the ready frontier (FAST/STANDARD sequential; DEEP/CRITICAL concurrent).
6. **Collect and verify** actual files, outputs and exit codes.
7. **Independent review** where the mode requires it; fix or explicitly accept Critical/High.
8. **Report**: PASS/FAIL/BLOCKED/NOT_TESTED per item, with exact checks.

## Recurring-error rule

When a defect recurs, fix the class in this order: architecture/state ownership → types/schemas →
lint/static analysis → executable tests → runtime checks → documentation. Prove a new check fails
on a defective fixture before relying on it. Do not create a new skill for each recurrence.

## Guidance by task shape

- Typo/doc wording: FAST.
- One skill or agent permission edit: STANDARD + `validate.py`; escalate if boundary-changing.
- New API with frontend+backend: DEEP, contract first, two disjoint owners.
- Installer, global config, permission model, rollback: CRITICAL.
- Audit/research with no code change: FAST/STANDARD read-only; no specialists unless a domain
  deliverable is requested.

## Anti-patterns this workflow rejects

- Launching agents to look busy.
- Running the full gate suite for a one-line doc fix.
- Accepting "connected" as "functional".
- Claiming a skill is effective because it was loaded.
- Downgrading a mode to skip evidence.
