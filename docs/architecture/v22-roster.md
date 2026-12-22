# V22 roster

Status: **implemented in the repository**. Part of the [V22 decision record](v22.md).
The current roster is the 33-agent V22 catalog in
[agent catalog](agent-catalog.md) and `config/source/agent-catalog.json`.

Roster: **33 agents** (1 primary + 32 subagents). The previous roster was the 36-agent V21
catalog.

## Roster matrix by domain

The grouping below is documentation organization only; it does not assign ownership.
"Origin" says where the ID comes from: carried from V21, the survivor of a merge, a
role merged into a survivor, a merged role with a new ID, or new.

### Coordination and discovery (2)

| Agent | Origin | Notes |
|---|---|---|
| `factory-director` | V21 carried | Sole primary agent |
| `research-triager` | V21 carried | Survivor of the `run-analyst` merge |

### Requirements and design (4)

| Agent | Origin | Notes |
|---|---|---|
| `requirements-analyst` | V21 carried | Survivor of the `domain-analyst` merge |
| `solution-architect` | V21 carried | |
| `design-reviewer` | V21 carried | Survivor of the `design-researcher` merge; may perform accessibility checks |
| `accessibility-reviewer` | V21 carried | Unchanged; not absorbed (see the count note) |

### Implementation (11)

| Agent | Origin | Notes |
|---|---|---|
| `frontend-engineer` | V21 carried | |
| `backend-engineer` | V21 carried | |
| `data-engineer` | V21 carried | |
| `ai-workflow-engineer` | V21 carried | Survivor of the `prompt-engineer` merge |
| `platform-engineer` | V21 carried | |
| `performance-engineer` | V21 carried | |
| `ui-state-engineer` | V21 carried | |
| `integration-engineer` | V21 carried | |
| `observability-engineer` | V21 carried | |
| `test-engineer` | V21 carried | |
| `mobile-desktop-engineer` | **NEW** | |

### Review and verification (9)

| Agent | Origin | Notes |
|---|---|---|
| `qa-verifier` | V21 carried | Remains read-only |
| `bug-reproducer` | V21 carried | |
| `code-reviewer` | V21 carried | |
| `api-contract-reviewer` | V21 carried | |
| `migration-reviewer` | V21 carried | |
| `dependency-reviewer` | V21 carried | |
| `reliability-reviewer` | V21 carried | |
| `release-reviewer` | V21 carried | |
| `evaluation-engineer` | **Merged (new ID)** | Survivor of `benchmark-engineer` + `model-evaluator` |

### Security, privacy and policy (3)

| Agent | Origin | Notes |
|---|---|---|
| `security-reviewer` | V21 carried | |
| `policy-auditor` | V21 carried | |
| `privacy-reviewer` | **NEW** | |

### Factory maintenance (2)

| Agent | Origin | Notes |
|---|---|---|
| `factory-maintainer` | V21 carried | Survivor of the `skill-maintainer` merge |
| `routing-evaluator` | V21 carried | |

### Delivery and business (1)

| Agent | Origin | Notes |
|---|---|---|
| `client-delivery-reviewer` | **NEW** | |

### Documentation (1)

| Agent | Origin | Notes |
|---|---|---|
| `documentation-engineer` | V21 carried | |

Total: 2 + 4 + 11 + 9 + 3 + 2 + 1 + 1 = **33**.

## The six merges and capability preservation

| # | Merge | Retired ID(s) | Surviving ID | Skills and gates that must be preserved |
|---|---|---|---|---|
| 1 | Domain analysis into requirements | `domain-analyst` | `requirements-analyst` | Skills `feature-map-statechart`, `product-specification`, `domain-modeling`; gate "Observable acceptance and exclusions are recorded." |
| 2 | Prompt files into AI workflow | `prompt-engineer` | `ai-workflow-engineer` | Skill `enhance-prompt`; gate "Quality improves without boundary regression." |
| 3 | Benchmarks + model evaluation | `benchmark-engineer`, `model-evaluator` | `evaluation-engineer` (new ID) | Skills `benchmark-checklist`, `reliability-engineering`; gates "Results are reproducible and scope compliance is measured." and "Held-out results and limitations are recorded." |
| 4 | Skill maintenance into factory maintenance | `skill-maintainer` | `factory-maintainer` | Skills `recall`, `skill-manager`, `writing-for-agents`; gate "The candidate has measurable benefit and no permission expansion." |
| 5 | Run analysis into research triage | `run-analyst` | `research-triager` | Skill `recall`; gate "Each pattern cites run IDs and evidence." |
| 6 | Design research into design review | `design-researcher` | `design-reviewer` | Skills `emil-design-eng`, `ui-research`, `design-system-audit`; gate "References support the brief and provenance is recorded." |

**Rule:** a merge is accepted only when a capability diff shows the surviving or new
role keeps every skill and every acceptance gate of the merged role. The diff is
verified independently, not by the author of the merge. Losing a capability is a
blocker, not a trade-off. The final skill assignments are an outcome of that diff, not
a hand decision made in advance.

Skills above are the V21 grants recorded in the catalog's merge history; the current
assignments are in `config/source/agent-catalog.json`.

## New roles

| Agent | Purpose | Status |
|---|---|---|
| `client-delivery-reviewer` | Review client-facing delivery and acceptance before handoff | Implemented in the catalog |
| `privacy-reviewer` | Review client and personal data handling, retention and redaction | Implemented in the catalog |
| `mobile-desktop-engineer` | Own mobile and desktop application subtrees | Implemented in the catalog |

The one-line purposes are derived from the role names so the roster is readable; the
authoritative contracts are the catalog entries.

## V21 to V22 ID mapping

| V21 ID | V22 ID | Kind |
|---|---|---|
| `factory-director` | `factory-director` | carried |
| `research-triager` | `research-triager` | survivor (`run-analyst` merged in) |
| `domain-analyst` | `requirements-analyst` | merged |
| `solution-architect` | `solution-architect` | carried |
| `frontend-engineer` | `frontend-engineer` | carried |
| `backend-engineer` | `backend-engineer` | carried |
| `data-engineer` | `data-engineer` | carried |
| `ai-workflow-engineer` | `ai-workflow-engineer` | survivor (`prompt-engineer` merged in) |
| `platform-engineer` | `platform-engineer` | carried |
| `performance-engineer` | `performance-engineer` | carried |
| `design-reviewer` | `design-reviewer` | survivor (`design-researcher` merged in) |
| `qa-verifier` | `qa-verifier` | carried |
| `security-reviewer` | `security-reviewer` | carried |
| `code-reviewer` | `code-reviewer` | carried |
| `factory-maintainer` | `factory-maintainer` | survivor (`skill-maintainer` merged in) |
| `requirements-analyst` | `requirements-analyst` | survivor (`domain-analyst` merged in) |
| `bug-reproducer` | `bug-reproducer` | carried |
| `api-contract-reviewer` | `api-contract-reviewer` | carried |
| `accessibility-reviewer` | `accessibility-reviewer` | carried |
| `ui-state-engineer` | `ui-state-engineer` | carried |
| `design-researcher` | `design-reviewer` | merged |
| `integration-engineer` | `integration-engineer` | carried |
| `test-engineer` | `test-engineer` | carried |
| `migration-reviewer` | `migration-reviewer` | carried |
| `dependency-reviewer` | `dependency-reviewer` | carried |
| `observability-engineer` | `observability-engineer` | carried |
| `model-evaluator` | `evaluation-engineer` | merged (new ID) |
| `prompt-engineer` | `ai-workflow-engineer` | merged |
| `skill-maintainer` | `factory-maintainer` | merged |
| `routing-evaluator` | `routing-evaluator` | carried |
| `policy-auditor` | `policy-auditor` | carried |
| `run-analyst` | `research-triager` | merged |
| `benchmark-engineer` | `evaluation-engineer` | merged (new ID) |
| `reliability-reviewer` | `reliability-reviewer` | carried |
| `release-reviewer` | `release-reviewer` | carried |
| `documentation-engineer` | `documentation-engineer` | carried |

Plus `evaluation-engineer` as a merged ID and the three new roles above.

## Count note

36 V21 IDs

- 7 retired IDs (`domain-analyst`, `prompt-engineer`, `benchmark-engineer`,
  `model-evaluator`, `skill-maintainer`, `run-analyst`, `design-researcher`)
- 1 new merged ID (`evaluation-engineer`)
- 3 new roles

= **33**.

`accessibility-reviewer` is **not** retired: it is one of the 29 V21 IDs that remain in
the V22 roster (five of those are merge survivors whose role definition changes).
The brief's phrase "design-researcher + accessibility checks ->
design-reviewer" means that `design-reviewer` may perform accessibility checks as part
of a review; it does not absorb the `accessibility-reviewer` role. Reading it as a role
merge is explicitly **rejected**: that would give 32 agents and contradict the approved
33-agent roster.

The "six merges" are six merge operations: the benchmark/model merge consumes two V21
IDs and produces one new ID.
