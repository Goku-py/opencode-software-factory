# Adaptive execution modes

Configuration **V22**. Mode is chosen by the Factory Director at classification time from
**complexity × domain × dependencies × risk**. Mode governs workflow depth only - it never
changes permissions, trust ladder levels, or model selection (reasoning effort is a
separate, user/session-controlled axis).

| Mode | Trigger profile | Delegation | Verification depth | Examples |
|---|---|---|---|---|
| **FAST** | Trivial + low risk, single owner, reversible, no contract impact. **Carve-out: permission, security, global-config and installer changes are NEVER FAST** (minimum STANDARD; CRITICAL when boundary-changing) | No specialists; Director implements directly | Targeted check only (1 gate / syntax) | Copy typo fix, non-permission config value tweak |
| **STANDARD** | Small/medium, one domain, no cross-owner contract | Delegate to the one owning specialist; sequential | Owner checks + targeted gate (`validate.py` for skill/config; integration for API) + Director read-back | Single-fixture feature, one skill addition |
| **DEEP** | Substantial, multiple domains or contract-dependent, parallel-safe branches | Contract first; ready frontier launched concurrently; dependent steps wait | Full gates (`verify.py`) + QA/reviewer spot-checks | Cross-service feature, design-to-implementation flow |
| **CRITICAL** | Irreversible/high blast-radius: permissions, installer/global config, data migrations, security boundaries, external effects | DEEP structure + explicit user authorization at L4 steps; independent reviewer gate before acceptance; no self-approval | Full gates + negative probes + release-reviewer verdict | Policy restructure, rollback changes, any global-install step |

Rules:

- FAST must not invoke multiple specialists. If a FAST task discovers hidden complexity
  (multi-owner, contract impact), **escalate mid-flight** and re-plan - never continue
  heavyweight work in FAST clothing.
- DEEP/CRITICAL concurrency only with disjoint owned trees (permission-enforced) and
  dedupe-by-root-cause first (`tests/issue_dedupe.py`).
- CRITICAL preserves every existing authorization boundary: deploy/global-install/
  merge-to-shared remain user-authorized (L4) regardless of mode. `git push` follows the
  permission policy (Director ask; shell-capable specialists under the owner's standing
  decision), not the mode.
- Downgrading mode to skip gates is prohibited: mode selects *proportional* verification,
  never zero verification for substantial work.
- Retry bound: max 2 focused retries per failure in any mode; mode does not extend it.

The planner caps active workers at 1 (QUICK), 2 (STANDARD) and 4 (EXTENDED) per
`concurrency` in `config/source/agent-catalog.json`. The measured parallel-versus-sequential
timing recorded in the original phase evidence is historical and is not a current benchmark.
