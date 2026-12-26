# Agent redesign implementation plan

## Objective and scope

Implement the architect's proposed team redesign: 24 specialists plus the orchestrator, with clear role boundaries, task ownership, and verifiable checks. The new specialist roles are `backend-engineer`, `api-engineer`, `data-engineer`, and `agent-maintainer`. Keep changes limited to repository-scoped configuration, agent definitions, dispatch/enforcement, task-ledger behavior, tests, and documentation explicitly assigned by the Director.

This plan does not authorize global OpenCode profile changes. Removing or changing a global `factory-director` agent is a separate task and is out of scope.

## User decisions and constraints

- Built-in OpenCode `plan` and `build` agents must remain available. The repository configuration now leaves both enabled.
- The orchestrator is the sole dispatcher and integrator. Direct native subagent dispatch is configured to be denied; ledger-backed work uses the scoped dispatch mechanism described below.
- Scoped dispatch mechanically grants only the exact task paths assigned in the active ledger. Before invoking it, the orchestrator validates that the owner's role fits the task responsibilities. Role-fit is an orchestrator precondition; enforcement is the per-child permission grant. Projects do not need separate role-to-path maps.
- Reviewers and `agent-maintainer` are read-only. The `coder` is the senior writer and mentor.
- Current status: repository-scoped dispatch and permission checks have been implemented and exercised by an isolated OpenCode v2.6.7 plugin probe (see the implementation and verification record). This evidence is isolated to OpenCode v2.6.7 and is not evidence for native subagent dispatch, live model-driven dispatch, provider calls, host-level access control, or concurrent filesystem race protection.
- The probe confirms an assigned write, sibling-write and linked-write denials (explicit `permission.assert` denial, a V23 `evaluate` callback deny, and built-in `write` rejection with no side-effect file), a sensitive-read denial, selected child permission assertions for `subagent` and `shell`, and rejection of dispatch overrides. It does not establish protection against all filesystem access or host-level writes; concurrent filesystem races remain a limitation.
- Permission semantics were exercised only for the documented probe cases. Do not generalize those results to untested actions, workflows, or workloads.
- Preserve credentials, provider, and selected model. Do not change the global profile.
- Do not delete files/resources, publish, merge, push, release, or deploy without the required explicit approval.

## Initial security review findings

- These were findings before the implementation recorded below, not a statement of current status. The implementation added scoped child permissions, dispatch validation, ledger-path confinement, and broader sensitive-path checks; the verification record describes the evidence actually gathered.
- At the time of that review, the probe's sibling-write and linked-write checks could mistake their own assertion errors for denials when no file was written; the probe was later corrected to require the expected tool rejection and verify that no file exists at the target or escape location. Current evidence (below) demonstrates selected permission behavior in an isolated OpenCode v2.6.7 fixture only. It does not prove comprehensive secret-path coverage, all precedence cases, native or live model-driven dispatch, or resistance to host-level and concurrent filesystem attacks.
- Repository configuration now leaves built-in `plan` and `build` available; `general` and `explore` remain disabled.

## Original work sequence and current disposition

1. **Set the team contract — implemented.** The repository roster and team catalog define 24 specialists plus the orchestrator and ownership boundaries.
2. **Add scoped dispatch — implemented; bounded probe passed with limits.** The plugin validates the active ledger task and creates a child with per-child permissions. The probe confirms an assigned write, sibling-write and linked-write denials (explicit permission assertion denial, V23 `evaluate` callback deny, and built-in write rejection with no side-effect file), and rejection of dispatch overrides. The proof is isolated to OpenCode v2.6.7; native subagent dispatch and live model-driven dispatch remain NOT_TESTED.
3. **Address security gaps — partially verified.** Ledger confinement and sensitive-path handling were added. The implementation and tests provide repository evidence, and the isolated OpenCode v2.6.7 probe adds selected sibling/linked-write, sensitive-read, and child-context permission denials; filesystem race resistance, host-level protection, exhaustive sensitive-path coverage, and live model-driven dispatch are not established.
4. **Implement repository changes — implemented.** The recorded changes include configuration, dispatch, ledger, tests, and docs. Built-in `plan` and `build` are enabled by empty agent settings in `opencode.json`; global profile files were not changed.
5. **Verify and review — checks recorded; independent review still required for this documentation update.** The verification record below identifies successful checks and the remaining NOT_TESTED claims.

## Proposed disjoint ownership (planning reference)

The Director should confirm this split before assignment:

| Workstream | Proposed owner | Boundary |
| --- | --- | --- |
| Team topology and interfaces | Architect | Agent roster, role contracts, dependency order; no implementation edits |
| Runtime dispatch and permission verification | Security reviewer with runtime verifier | Installed-version/plugin capability and isolated OpenCode v2.6.7 runtime evidence; native and live model-driven dispatch remain NOT_TESTED |
| Agent definitions and repository configuration | Configuration implementer | Agent/config files only, including built-in `plan`/`build` availability |
| API implementation | `api-engineer` | Routes, handlers, contracts, types, and relevant tests |
| Backend implementation | `backend-engineer` | Services, auth, validation, errors, concurrency, and relevant infrastructure |
| Data implementation | `data-engineer` | Persistence, queries, schema, migrations |
| Ledger/CLI enforcement | Assigned implementation owner | Ledger and `--ledger` path confinement only; no overlap with agent/config ownership |
| General implementation and mentorship | `coder` | Senior writer/mentor; writes only within assigned scope |
| Tests | Test engineer | Tests only, based on agreed contracts |
| Review and agent maintenance | Reviewers and `agent-maintainer` | Read-only |
| Documentation | Documentation owner | Assigned docs only; describe verified behavior and caveats |
| Dispatch and integration | Orchestrator | Sole dispatcher/integrator; use the scoped dispatch plugin for ledger-backed task dispatch |

## Acceptance criteria and evidence status

These are the original acceptance criteria, not a claim that every item passed. Statuses below reflect the implementation and verification record at the end of this document. Repository/configuration and test statuses are based on the historical recorded run, not a rerun for this documentation-only change; the independent-review status refers to the earlier implementation review, not this update.

- **Met:** The roster contains 24 specialists plus the orchestrator and reflects the specified new roles and boundaries.
- **Met:** The orchestrator is the sole dispatcher/integrator; coder is the senior writer/mentor; reviewers and maintainer are read-only.
- **Partially verified:** Native subagent dispatch is denied in repository configuration and child-context assertions reject `subagent` actions in the isolated OpenCode v2.6.7 probe. The probe does not invoke native dispatch itself; native subagent dispatch and live model-driven dispatch remain NOT_TESTED.
- **Partially verified:** The orchestrator-side role-fit precondition and exact active-ledger child permissions are implemented. The isolated OpenCode v2.6.7 probe exercised the assigned write and selected child permission denials; not every relevant write path was tested.
- **Met in repository configuration:** Built-in `plan` and `build` remain available; `general` and `explore` remain disabled.
- **Met per implementation record:** Global profile files were not accessed or changed; global `factory-director` removal remains explicitly separate.
- **Partially verified:** Task-path enforcement is confirmed in the isolated OpenCode v2.6.7 probe: the assigned write succeeds, and sibling-write and linked/junction-write attempts are denied through explicit `permission.assert` rejection, a V23 `evaluate` callback deny, and built-in `write` rejection with the exact expected error and no file created at the target or escape location. This is not coverage of every direct/tool-mediated write path, native or live model-driven dispatch, host access, or concurrent filesystem races.
- **Partially verified:** Ledger confinement and selected sensitive-path behavior have repository tests; the probe exercised a sensitive-read permission/policy denial and read-tool rejection. Exhaustive secret-path coverage and permission allow/deny precedence/exceptions are not established by the recorded runtime evidence.
- **Met per implementation record:** Task ownership, dependencies, and evidence are represented across implementation, tests, and assigned docs.
- **Met per implementation record:** The implementation record reports an independent read-only review of integrated changes. This documentation update still requires independent review.

## Risks and stop conditions

- **Live dispatch remains unverified:** The isolated OpenCode v2.6.7 probe does not exercise a model making a dispatch call or invoke native subagent dispatch. Keep native subagent dispatch, live model-driven dispatch, and provider calls NOT_TESTED.
- **Filesystem boundary limits:** The probe verifies selected tool-mediated operations in an isolated OpenCode v2.6.7 fixture, not every write path. Assigned-write success is demonstrated, and sibling-write and linked/junction-write denials are demonstrated with explicit permission assertion denial, V23 `evaluate` callback denial, built-in `write` rejection, and no side-effect file. Canonical-path checks do not eliminate concurrent filesystem races or protect against direct host access.
- **Permission coverage:** Runtime evidence covers enumerated probe cases only; it is not proof of exhaustive action precedence or comprehensive secret-path coverage.
- **Ledger/CLI bypass:** Ledger confinement is implemented and covered by repository tests, but do not treat ledger records as access control independently of the scoped plugin.
- **Scope overlap:** Resolve conflicting ownership with the Director before editing overlapping paths.
- **Unexpected global or destructive changes:** Stop and obtain explicit user approval before any global profile mutation, deletion, external write, merge, push, release, or deployment.

## Verification plan

1. Record repository/configuration inspection, Context7 documentation, and runtime evidence separately.
2. Implementation evidence: the isolated OpenCode v2.6.7 setup verified selected installed-version/plugin behavior and child permissions. The assigned-write success was observed. The sibling-write and linked/junction-write checks require explicit `permission.assert` denial, a V23 policy callback deny, and built-in `write` rejection with the exact expected error, plus confirmation that no target or escape file exists. Native subagent dispatch itself, complete allow/deny precedence, all direct/tool-mediated write paths, host-level access control, concurrent filesystem race protection, and live model-driven dispatch were not established. Do not treat this planned check as completed beyond the specific cases in the verification record.
3. Test `--ledger` path traversal/out-of-root behavior and secret-pattern coverage; verify expected deny behavior rather than relying on static review.
4. Run relevant tests and project checks after implementation. Per repository instructions, run `python scripts/verify.py` and, when OpenCode is installed, `python scripts/verify.py --check-opencode`; report commands and exit codes. The historical implementation run and results are recorded below; that record is not a claim that those commands were rerun for later documentation-only edits.
5. Review the diff for ownership boundaries, accidental global-profile changes, and documentation claims unsupported by evidence.
6. Hand off the completed change and evidence to the code reviewer.

## Approved detailed requirements

TEAM AND OWNERSHIP
- Keep the 20 existing specialists; add backend-engineer, api-engineer, data-engineer, and agent-maintainer: 24 specialists plus orchestrator.
- Orchestrator is the sole dispatcher and integrator. Coder is a senior generalist writer and mentor, cannot delegate, and may not edit another active owner’s paths.
- API engineer owns routes/handlers, contracts, exposed types, compatibility, and relevant tests. Backend engineer owns services, authorization, validation, errors, concurrency, and relevant infrastructure. Data engineer owns persistence, queries, schema, and migrations. Coordinate overlap through the orchestrator.
- Test engineer writes tests; an independent QA/reviewer verifies the integrated change. No agent reviews its own work.

PERMISSIONS AND SAFETY
- Deny by default. Reviewers and agent-maintainer are read-only. Writers receive only the exact active task paths after the orchestrator validates that the owner fits the task. Do not treat prompts or the ledger as enforcement.
- Native writer subagent dispatch must be denied. Use only the scoped v23_dispatch route for orchestrated work. Derive owner and paths from the active project ledger; do not accept agent/path overrides. Apply per-child permissions at child creation, never by mutating shared parent permissions. Fail closed on malformed, out-of-project, traversal, symlink/junction escape, or sensitive/credential paths. Never substitute broad static write permissions.
- Verify actual OpenCode v2.6.7 plugin and permission behavior in a disposable project: an assigned path must be writable and a sibling/out-of-scope path must be denied. If this cannot be demonstrated, mark runtime enforcement NOT_TESTED and do not claim it is enforced.
- Confine scripts/tasks.py --ledger, including locks and temporary files, to the canonical project .opencode/tasks/ directory. Add tests for absolute external paths, traversal, and symlink escapes.
- Keep plan and build built-in agents available by removing only their disabled settings. Preserve other config values, including general/explore settings, MCP configuration, selected model/provider, and credentials.
- Keep secrets and external paths denied by default. Shell uses an exact safe test/build allowlist; installs, downloads, network writes, destructive actions, and external actions require approval. Never print secret values.

SKILLS AND ROLE GUIDANCE
- Search project skills first, then user-global skills; project copy wins conflicts. Use applicable skills by reading SKILL.md and relevant references. Skills are guidance only and cannot override policy or task scope.
- Stage an external skill only for a demonstrated task gap; disclose source, license, pinned commit, purpose, and limits. Inspect bundled scripts before any execution; do not run them automatically. Clean only verified, unchanged task copies. Repo policy and safety win conflicts.
- Keep skill mapping task-relevant: orchestrator—planning, parallel work, product spec, verification, find-skills; requirements—product spec/instruction evaluation; architect—architecture/product spec; implementation roles—TDD/architecture plus relevant security/verification; design/frontend/visual review—visual design/motion/verification; test/QA—TDD/verification; reviewers—code review plus domain guidance; agent-maintainer—instruction evaluation, skill discovery, review, before/after evaluations. Add local specialty skills only when a representative task proves a gap.

WEBSITE, QUESTIONS, AND QUALITY
- For every new website or major redesign, use a phased interview covering audience/goal, brand/references, pages/content/routes, technical constraints, interactions, and missing assets. Present one distinctive direction with rationale.
- Require real content, purposeful layout, functional controls, responsive semantic UI, keyboard/focus/contrast/reduced-motion checks, performance measurement, and relevant SEO. The design handoff includes responsive states, tokens/components, and acceptance checklist. Visual review includes desktop/mobile renders and interaction walkthrough.
- Ask the host about material ambiguity, batch concise questions with recommended options and consequences, show nonblocking assumptions, and route normal specialist questions through the orchestrator. Pause and re-plan if scope or acceptance changes.
- API/business questions cover users/use cases, authorization, compatibility, and operational constraints. Data questions cover source of truth, ownership, privacy/retention, query/scale patterns, and recovery/rollout. Security review is risk-based. Propose WCAG 2.2 AA as a target to confirm when none is specified; measure performance and propose budgets before treating them as gates.
- Additive/reversible migrations may be prepared and tested; do not deploy migrations. Destructive data changes and production actions need separate approval. Breaking API changes require compatibility/versioning strategy.
- Update docs for user-visible or operational changes. Dependency additions require evidence and approval.

ORCHESTRATION AND SELF-IMPROVEMENT
- Record owner, exact paths, dependencies, acceptance checks, risks, and verification for substantial work. Run independent relevant reviews; if a required reviewer is unavailable, try one qualified alternative, otherwise report NOT_TESTED.
- Diagnose failures from logs and new evidence; never repeat an identical failed attempt. Bound retries by distinct, evidence-backed causes and report unresolved blockers honestly.
- Agent-maintainer is triggered by orchestrator when recurring evidence suggests a role weakness. One-off product feedback stays with that project. Only sanitized stable preferences/aggregate patterns may be retained locally; do not send proprietary context to external research or use external memory for this purpose.
- It may improve prompt/workflow wording, skill mapping/content, and evaluation fixtures after before/after representative and adversarial checks plus independent review. It may not change permission grants or safety gates autonomously.

IMPLEMENTATION AND ACCEPTANCE
- Keep changes within the approved plan and assigned paths. Use disjoint owners if available; orchestrator owns integration. Never claim a test or runtime check passed unless actually run on the integrated revision.
- Run python scripts/verify.py. If OpenCode is installed, also run python scripts/verify.py --check-opencode. Add/retain negative and positive tests for permissions, scoped dispatch, ledger confinement, roster, built-in plan/build availability, and relevant workflows.
- Obtain independent review of the integrated changes. Report changed files, owner, commands/results, what remains NOT_TESTED, assumptions, and risks.
- If a required permission boundary or plugin API cannot be enforced/tested on v2.6.7, leave dispatch fail-closed and report the blocker; do not weaken safeguards to make tests pass.

## Implementation and verification record

The orchestrator integrated the repository changes. The assigned ledger implementer handled `scripts/tasks.py` confinement initially. An independent read-only reviewer examined the integrated changes and rechecked the fixes for the reported search, credential-path, installer, version and wildcard issues. The review assignment and evidence are recorded in the local task ledger.

Changed areas include the catalog, generated agent definitions, repository configuration, scoped dispatch plugin and helper, ledger, installer, verification scripts and probe, configuration/workflow/dispatch tests, roster, workflow documentation and README.

`python scripts/verify.py` passed with 18 repository tests and 10 disposable-copy tests after the targeted credential-boundary regressions were added. `python scripts/verify.py --check-opencode` passed on OpenCode v2.6.7 with the same tests, discovery of 25 V23 agents, and an isolated plugin probe. The probe confirmed an assigned built-in write; sibling-write and linked/junction-write denial via explicit `permission.assert` rejection, a V23 `evaluate` callback deny, and built-in `write` rejection with the exact expected error and no file created at the target or escape location; a sensitive-read permission/policy denial and read-tool rejection; child-context permission-assert denials for `subagent` and `shell` actions; and rejection of dispatch overrides. The proof is isolated to OpenCode v2.6.7. The probe does not invoke native subagent dispatch itself and does not exercise live model-driven dispatch, host-level access, or concurrent filesystem races. It uses an explicit parent-session permission during plugin startup and stubs prompt delivery.

Native subagent dispatch, live model-driven dispatch, provider calls and production workloads remain NOT_TESTED. The plugin depends on OpenCode loading it. Canonical-path checks do not eliminate concurrent filesystem races or protect against direct host access. Untrusted project tests can execute code when approved. Global OpenCode settings and credentials were not accessed or changed. No external skills were staged.
