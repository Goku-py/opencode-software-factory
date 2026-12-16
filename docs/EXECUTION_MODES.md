# Adaptive Execution Modes (Phase 8)

Mode is chosen by the Factory Director at classification time from **complexity × domain × dependencies × risk**.
Mode governs workflow depth only — it never changes permissions, trust ladder levels, or model selection
(reasoning effort is a separate, user/session-controlled axis; see compatibility matrix in PHASE_8_REPORT.md).

| Mode | Trigger profile | Delegation | Verification depth | Examples (this repo) |
|---|---|---|---|---|
| **FAST** | Trivial + low risk, single owner, reversible, no contract impact. **Carve-out: permission, security, global-config, and installer changes are NEVER FAST** (minimum STANDARD; CRITICAL when boundary-changing) | No specialists; director implements directly (exception-log not required — trivial) | Targeted check only (1 gate / syntax) | Copy typo fix, non-permission config value tweak, runtime-events log clean |
| **STANDARD** | Small/medium, one domain, no cross-owner contract | Delegate to the one owning specialist; sequential | Owner checks + targeted gate (validate.py for skill/config changes; integration for API changes) + director read-back | Single-fixture feature, one skill addition (validate gate, not todo integration) |
| **DEEP** | Substantial, multiple domains or contract-dependent, parallel-safe branches | Contract first; ready frontier launched concurrently; dependent steps wait | Full gates (verify.py) + QA/reviewer spot-checks | Phase 4 flows, Phase 7 fixtures |
| **CRITICAL** | Irreversible/high blast-radius: permissions, installer/global config, data migrations, security boundaries, external effects | DEEP structure + explicit user authorization at L4 steps; independent reviewer gate before acceptance; no self-approval | Full gates + negative probes + principal-reviewer verdict required | Permission restructure (Phase 6 H1 cure), rollback changes, any global-install step |

Rules:
- FAST must not invoke multiple specialists (waste + context cost). If a FAST task discovers hidden complexity (multi-owner, contract impact), **escalate mode mid-flight** and re-plan — never silently continue heavyweight work in FAST clothing.
- DEEP/CRITICAL concurrency only with disjoint owned trees (permission-enforced) and dedupe-by-root-cause first (`tests/issue_dedupe.py`).
- CRITICAL preserves every existing authorization boundary: push/deploy/global-install/merge-to-shared remain user-authorized (L4) regardless of mode.
- Downgrading mode to skip gates is prohibited: mode selects *proportional* verification, never zero verification for substantial work.
- Retry bound: max 2 focused retries per failure in any mode (existing rule); mode does not extend it.

Measured basis (Phase 8, attested single-pair observation, not an interleaved rate): sequential `verify.py` one run 2.00s vs parallel runs 0.83s/0.90s (same 5/5 PASS; longest component 0.75s makes the parallel floor plausible) — gate parallelism is the default execution for STANDARD+ verification; FAST uses single targeted gate only.
