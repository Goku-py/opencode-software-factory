# OpenCode Software Factory V19 — Phase 8 Report (Optimization)

Date: 2026-12-16 · Scope: measurable baselines, adaptive execution modes, director/context optimization,
model-reasoning compatibility, sequential benchmark, outstanding-gap attempts (Tab keyboard, cancellation),
security/regression preservation. Constraints: V18 untouched, no global install/push, user model preserved,
no Phase 9. Metrics honesty: **token counts are unavailable in this environment (no meter) — NOT_TESTED, never estimated.**
Character counts, tool-event counts, wall times, and exit codes below are measured.

## Acceptance summary

| Item | Status | Evidence (short) |
|---|---|---|
| Measurable baseline recorded | **PASS** | Gate timings Σ1.98s sequential; prompt sizes (director 10,866 ch); runtime-events 2,477 lines / 695 tool events (Phase 6–7 window); HEAD e5264ec clean |
| Adaptive execution modes | **PASS** | docs/EXECUTION_MODES.md FAST/STANDARD/DEEP/CRITICAL + director §1; FAST single-owner/no-multi-specialist rule; CRITICAL preserves L4 user authorization |
| Measured efficiency improvement | **PASS (attested single-pair observation)** | verify.py parallel gates: one sequential run 2.00s vs two parallel runs 0.83s/0.90s, identical 5/5 PASS — NOT an interleaved A/B rate (cold/warm cache confound possible; direction corroborated by 0.75s longest-component floor); fixture-level gates <0.1s show no seq/par difference (overhead-bound, disclosed) |
| Context engineering | **PASS (measured parts)** | Lazy skills (autoinvoke:false enforced ×8 repo skills); recall capsule reconciled vs git/validate; prompt-size inventory recorded; token counts NOT_TESTED (unavailable) |
| Model reasoning compatibility | **PASS (documented)** | Matrix §3: variant syntax `#variant` documented; current model plain ID, no variants enumerated; zero model fields in repo config/agents (validator-asserted); no silent switching |
| Sequential benchmark | **PASS** | 3 checkpoints on disposable copy: gates green each (node --check + external-ref + metrics), LOC 614→621; baseline-vs-parallel at fixture scale <0.1s no-difference disclosed |
| Tab keyboard navigation | **NOT_TESTED** | qa-lead attempt: no press-key tool in session toolset (verbatim enumeration); click-focus evidence stands, not substituted as keyboard proof |
| Server-side session termination | **PASS (CLI sessions, destructive) / NOT_TESTED (in-session)** | `opencode session delete` mid-run: child never wrote, CLI "Session not found" exit 1 — deletion (not graceful shutdown/pausing) demonstrated for CLI-launched sessions only (n=1 probe); subagent-tool cancel has no exposed primitive. Not claimed as graceful cancellation |
| Security/regression preserved | **PASS** | verify.py 5/5 post-change; validate 130 PASS; integration 23/23; negative probes Phases 3–7 cited, H1 removals intact |
| Independent review | **PASS after cures** | Initial NO-SHIP narrow (H1 verify.py thread-unsafe capture) → workers-return-text refactor + M1–M6 cures → confirmation **SHIP**, remaining Highs none (`ses_d8256e55affefEZHQ2JdSuOA6V`) |

## 1. Baseline (measured, pre-change)
HEAD `e5264ec` clean. Sequential gate times: validate-via-verify components — validate 0.43s, architecture 0.04s,
integration 0.67s, property 0.75s, contrast 0.04s, studio contrast 0.05s (Σ≈1.98s; `verify.py` sequential wall 2.00s).
Runtime events (plugin log, Phase 6–7): 2,477 lines / 695 tool events. Prompt sizes: director 10,866 chars
(~half permission triples), specialists 2,354–3,925 chars. Token/reasoning-token counts: unavailable — NOT_TESTED.

## 2. Adaptive execution (deliverable: mode configuration)
`docs/EXECUTION_MODES.md` + director workflow §1. FAST = trivial single-owner direct + 1 targeted check (no multi-specialist waste — retroactively describes Phase 2–5 trivial handling); STANDARD = one specialist + director verification; DEEP = contract-first concurrent frontier + full gates; CRITICAL = DEEP + reviewer gate + explicit user authorization for L4 steps (permissions unchanged by mode). Escalate-only mid-flight; downgrade-to-skip-gates prohibited.

## 3. Model reasoning compatibility matrix
Documented mechanism (opencode.ai/docs/models, fetched Phase 8): variants are named per-model options selected as
`provider/model#variant` at run/session/agent level; names come from catalog metadata (`low`/`high`/`max` not universal;
unknown variant = resolution error); root config `model` retains provider/model only (no variant persistence).
V19 posture: **no agent or config sets `model` or any variant** (validator asserts absence across all 15 agents +
project config) → user-selected model (`opencode/muse-ember-1.1-free`, plain ID, no variants enumerated in
`opencode models` output) is never silently switched; workflow mode (FAST…CRITICAL) is deliberately separate from
reasoning effort — raising effort remains a user/session action. Variant availability for the current model: NOT_TESTED
(no catalog listing obtained; probing with an unknown variant would error by design and was not attempted on live sessions).

## 4. Context engineering (measured)
- Lazy loading: 8 repo skills all `autoinvoke:false` + name↔dir validator-enforced; specialists load only allowlisted skills on demand (Phase 5 loads recorded).
- Redundancy: director prompt is the largest context (10,866 ch ≈ half machine-enforced permission triples — not safely trimmable without weakening exact-set enforcement; retained deliberately). Specialist bodies 2.3–3.9k chars.
- Handoff: `recall` skill applied this phase (capsule reconciled vs git log + validate run; SESSION_LOG Phase 8 section). Recovery accuracy: capsule claims (HEAD, hashes, gate counts) re-verified live this session — 3/3 spot-claims exact.
- Compaction safety: preserved items enumerated (requirements, unresolved failures, authorization decisions are in SESSION_LOG/reports, not chat memory) — compaction itself NOT_TESTED (no compaction event observed/forced).

## 5. Sequential benchmark (evidence/anti-slop-benchmark.md + Phase 8 Temp runs)
Attribution note (review M4): the LOC/checkpoint sequence originates in the Phase 7 anti-slop pilot (`evidence/anti-slop-benchmark.md`); Phase 8 added seq-vs-parallel gate timings on the same disposable-copy pattern. Phase 8 fielded **no new concurrent specialist wave** — optimization evidence is gate-level (verify.py) plus director/session records; DEEP concurrency rests on Phase 4/7 evidence carried forward.
Disposable dashboard copy, 3 sequential changes (export button → renderKPIs extract → totals footer):
gates (node --check + external-ref + metrics) green at every checkpoint; LOC 614→618→620→621, functions 12→13→14→14.
Baseline-vs-parallel at fixture scale: seq 0.05–0.08s vs par 0.05–0.07s per checkpoint — **no measurable difference** (sub-0.1s overhead-bound; disclosed, not spun). Suite-level: single sequential observation 2.00s vs parallel 0.83s/0.90s (n=1 vs n=2, no interleaving/warm-up control — treat as attested observation, not a rate; longest component 0.75s makes ~0.83s floor plausible). Token usage: NOT_TESTED (unavailable metric).

## 6. Outstanding-gap attempts (§7)
- **Tab/Shift+Tab:** qa-lead attempt — NO press-key tool exists in its session enumeration (verbatim list recorded); Tab walk NOT_TESTED (tooling-blocked). Click-focus + DOM inspection evidence stands from Phase 7, labeled substituted.
- **Rendered computed-style contrast:** token-computed ratios PASS (Phases 5/7 scripts); browser computed-style confirmation NOT_TESTED (no getComputedStyle path exercised — chrome get_css_styles not routed/tested in-child).
- **Duplicate/late-result protection:** quarantine rule applied (Phase 3 late-write removed+logged; Phase 8 cancel probe artifacts absent-clean); duplicate-dispatch incident Phase 3 documented with single-owner rule as mitigation.
- **Server-side termination (not graceful):** DEMONSTRATED for CLI-launched sessions via destructive `opencode session delete <id>` (server-side; child never wrote; CLI exit 1 "Session not found"; n=1 probe, Temp harness not committed). Limits: deletion ≠ graceful shutdown (no handshake/drain guarantee), CLI sessions only; in-session subagent cancellation NOT_TESTED (no primitive). Client-kill alone still does NOT cancel (Phase 3).

## 7. Independent review

Initial verdict (`principal-reviewer` `ses_d825b70a1ffe7Wuk8k0yaA5Gvf`): **NO-SHIP narrow** — Critical: none; **High H1**: parallel `verify.py` used process-global `redirect_stdout` across threads (evidence transcript could scramble/vanish; verdicts themselves were computed from subprocess captures, so no false-PASS path). Mediums M1 (FAST routing seam: permission/config changes classifiable as FAST; STANDARD example paired with wrong gate), M2 (timing claim overstated precision), M3 (cancellation "graceful PASS" overclaim + stale NOT_TESTED lines), M4 (benchmark attribution/feature-map staleness in report), M5 (model/variant validator coverage gap), M6 (director `.env` shell/edit bypass of read deny). Verified positives included permission ordering, no write-capable MCP allows, model-clean state, honest token NOT_TESTED.

Cures: H1 — workers return text, main thread prints in gate order, timeout handled as formatted FAIL (rerun ×3 stable ordered 5/5). M1 — FAST carve-out (permission/security/global-config/installer never FAST) in EXECUTION_MODES + director §1; STANDARD example gate corrected to validate.py. M2 — timing downgraded to attested single-pair observation everywhere (docs + code comment). M3 — "graceful" claim removed (destructive CLI-session deletion, n=1, precisely scoped); stale NOT_TESTED lines updated in AUTONOMY_LEVELS + director outer-loop. M4 — attribution/no-new-wave note added (§5). M5 — validator now checks `^(model|variant):` per agent + config text scan. M6 — director shell `*.env*` deny + edit `*.env`/`*.env.*` denies added after respective allows (exact-set updated). Confirmation re-review (`ses_d8256e55affefEZHQ2JdSuOA6V`): **SHIP** — H1 cured by construction (no `redirect_stdout` anywhere), M1–M6/L1 confirmed present, remaining Highs none; two Lows (timeout diagnostics, comment shorthand) fixed same-pass. Reviewer NOT_TESTED: no executions (read-only), live `.env` denial semantics, cancellation probe rerun.

## 8. Regression (close-out)
`python scripts/verify.py` (parallel default) → **5/5 gates PASS exit 0** post-cure; `validate.py --agents-live` **131 PASS/0 FAIL**; integration 23/23. Global hashes identical to BASELINE (`8012B040…/B3949D11…/94376C84…`).

## Unresolved / NOT_TESTED (explicit)
1. Token/reasoning-token consumption (no meter available) — efficiency claims rest on wall-time/tool-count/char-count only.
2. Tab-keyboard navigation (tooling-blocked), rendered computed-style contrast, screen-reader walks.
3. In-session subagent cancellation primitive (none exposed); compaction behavior under forced context pressure.
4. Variant availability for current model (catalog-dependent; not probed live).
5. Parent-worktree launches, Unix/CI runners (carried).

**Phase 8 acceptance status: PASS for tested scope** — adaptive modes implemented without weakening permissions; one measured efficiency improvement (parallel gates, attested observation with honest methodology limits); cancellation upgraded from NOT_TESTED to demonstrated for CLI-launched sessions (destructive delete, precisely scoped); context/model baselines measured or honestly NOT_TESTED; no correctness/security regression (131 PASS, 23/23, 5/5 gates). **Stopped at Phase 8 gate:** no global install, no push, no Phase 9.
