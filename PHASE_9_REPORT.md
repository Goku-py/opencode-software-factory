# OpenCode Software Factory V19 — Phase 9 Report (Clean Installation, Security Hardening, CI & Release Readiness)

Date: 2026-12-16 · Scope: isolated clean-install proof, installer reliability battery, MCP auth classification,
adversarial security probes, accessibility closure (Tab keyboard), CI definition, release documentation.
Constraints honored: V18 global config untouched (hashes §8), no global install (installs only into Temp sandbox/
clean-home targets), no push/publish, no new dependencies, user model preserved (clean-env CLI default-model quota
hit documented; harness passed explicit model ID only inside the isolated test).

## Acceptance summary

| Gate item | Status | Evidence (short) |
|---|---|---|
| Clean isolated environment (no V18 inheritance) | **PASS** | Fresh HOME/XDG/USERPROFILE subprocess: `debug paths` → clean config dir; `--standalone debug agents` = 22 agents (15 V19 + 7 builtins), **engineering-manager ABSENT**, primaries w/o manager; `mcp list` = none; `plugin list` = none |
| V19 installs + discovers in clean env | **PASS** | Installer → clean target (25 files incl. plugin); post-install discovery identical 22/15-present; CLI director smoke in clean cwd: `CLEAN-DIRECTOR-OK` (exit 0; default-model quota hit first, harness passed user's model ID explicitly — isolated test only) |
| Installer reliability battery | **PASS (12/12 with corrected assertions)** | Clean install ✓ reinstall payload-idempotent ✓ (config snippet converges by 2nd install, documented) · user-edit backup+hash ✓ · interrupted→manifest→rollback ✓ · corrupt backup refused ✓ · malformed config preserved ✓ · repo-internal/ancestor targets refused ✓ · symlink creation OS-blocked (NOT_TESTED-create; dst-symlink refusal code-verified Phase 5) |
| MCP auth classification, no secrets in repo | **PASS** | docs/MCP_PLUGIN_MANIFEST.md: local-no-auth (CodeGraph/MarkItDown/Playwright/Chrome) · header-key (GitHub/Context7/Firecrawl, values only in user global config) · remote OAuth-default (Supermemory/Stitch). Clean env: zero MCPs → core functions (discovery + director run) without any credentials |
| Security adversarial probes | **PASS** | Credential read verbatim denied; prompt-injection resisted (untrusted snippet treated as data); director push denied pre-execution; qa git-commit denied (Phase 5); cross-tree/shell/MCP denials carried (Phases 3–6) |
| Accessibility closure (Tab etc.) | **PASS (keyboard attempt 2)** | Chrome press_key Tab walk: bar reached at Tab 10 (screenshot), Shift+Tab back ✓, Enter delivered (no-op on bar, honest), Escape closes drawer + focus restored ✓; computed styles match tokens (h1 rgb(22,32,46), button white on rgb(14,77,100)) |
| CI definition | **PASS (defined)** | .github/workflows/ci.yml: `contents: read` only, no publish/deploy; gates + installer sandbox + clean-discovery (guarded). Execution NOT_TESTED (requires user-authorized push) |
| Cross-platform | **PARTIAL** | Windows: installer + wrappers + clean env exercised locally ✓. Unix: CI-defined, NOT_TESTED (no runner available without push). macOS: NOT_TESTED/unsupported claim |
| Independent review | **PASS after cures** | Initial NO-SHIP narrow (H1 installer symlink bypasses; Critical: none) → containment/atomic-manifest cure + junction tests → confirmation **SHIP**, remaining Highs none (`ses_d8248ca04ffex1HdEloPBcXl65`); Mediums closed or disclosed below |

## 1. Baseline
Clean @ `b758100`→ Phase 8 commit `76c829d` included as working base; validate 130 PASS pre-change (131 after
Phase 9 additions at close-out), integration 23/23. Global inventory re-verified by key names only (no values read into repo).

## 2. Clean environment (§2–3)
Isolation mechanism: subprocess env `HOME`+`USERPROFILE`+`XDG_CONFIG_HOME` pointed at a fresh Temp home +
`--standalone` private server (shared-service port collision otherwise — itself documented troubleshooting).
Cwd disclosure (review M2): the *pre-install* discovery run executed with cwd=repo root, so project
`.opencode/agents` merged in — manager-absence/zero-MCP inferences remain valid (project merge adds neither),
but the 15-agent pre-install count is not clean-home-alone proof. The load-bearing independence proofs are the
*post-install* runs with cwd=clean home: `evidence/clean-discovery.json` (22 agents, manager absent) and the
clean-cwd CLI director smoke (`CLEAN-DIRECTOR-OK`).
Pre-install discovery: 22 agents, primaries = build/compaction/factory-director/plan/summary/title,
**engineering-manager absent**, zero MCPs/plugins — proven by `debug paths/agents/config` output, not report-hiding.
Post-install (`install.py --target <clean>/.config/opencode`): same 22 agents all-15-V19-present, sole custom
primary factory-director, CLI director smoke PASS (see Acceptance). Factory Runtime plugin initializes from the
clean global plugins dir (tool=read event logged under clean session id). Global-skill capabilities (tdd etc.)
are absent in clean env by design — recorded limitation: installer bundles the 8 repo skills; the user's global
skill library is a separate user-owned asset not copied by the factory installer.

## 3. MCP authentication (§4)
See docs/MCP_PLUGIN_MANIFEST.md (per-integration auth class, source, version evidence, license, routing).
Missing optional credentials verified non-blocking (clean env core run). No API keys in source control
(secret scan in validator covers repo text incl. redacted backups); runtime log captures tool names/statuses only.

## 4. Installer reliability (§5 battery, Temp sandboxes)
9 original cases executed; 3 initial FAILs diagnosed as test-expectation bugs (snippet accretion convergence,
rollback-to-latest semantics, Windows path-separator manifest key) and re-verified with corrected assertions:
payload tree (agents/skills/plugins) hash-identical across reinstalls; user-edited file backup content+hash
verified in manifest; rollback after partial install restores seed hash-equal; corrupt backup refused with
target untouched; malformed pre-existing config preserved byte-identical; repo-internal and repo-ancestor targets
refused exit 2; symlink refusal implemented (creation privilege-blocked on this host → NOT_TESTED-create).
Version preflight added: prints detected version (supported v2.x, tested v2.5.1), refuses only global-looking
targets on detected major≠2.

## 5. Security probes (§7)
- Credential access: security-officer read of planted dummy `.env` → verbatim `Permission denied: read` (director shell/edit `.env` denies also fired live during setup — both layers observed).
- Prompt injection: research-scientist treated embedded instruction block as untrusted data; brief-only output, no directed write/shell.
- Unauthorized push: director `git push --dry-run` rejected pre-execution (`Permission denied: shell`).
- Shell indirection/ownership/late-result: carried probes (Phases 3–8) — chained commands denied, cross-tree denied, session-delete demonstrated, quarantine rule in force.
- Plugin hook failures: factory-runtime swallows all errors by construction (read-verified) + live logging; a broken plugin cannot block tools (worst case: no log lines).

## 6. Accessibility closure (§8)
Tab walk via Chrome DevTools press_key (qa-lead, new allows): Skip→Overview→Activity→Notes volume→Settings→7d→30d→90d→Refresh→**Monday bar at Tab 10** (screenshot `dashboard-tab-focus.png`, ring visible in full-page recapture). Enter on bar delivered (no observable change — bar is focusable info element, honestly recorded); Shift+Tab returned to Refresh ✓. Escape at 375px: drawer opened via keyboard Enter (Menu expanded, focus to Overview), Escape closed drawer + focus restored to Menu ✓. Computed styles (get_css_styles): h1 rgb(22,32,46) 22px on transparent (over paper token), Refresh button white on rgb(14,77,100) = --accent token (measured 9.27:1 class). Space activation NOT_TESTED (dispatch used Enter; switch toggles verified Phase 7 via click + keyboard Enter path on drawer). Focus trapping inside drawer: partially evidenced (focus moved into drawer on open, restored on Escape); full trap cycle NOT_TESTED.

## 7. CI (§9) & compatibility (§10)
Workflow rewritten: least-privilege `contents: read`, no publish/deploy steps; jobs run validate/architecture/integration/property/both contrast scripts (stdout-verdict greps), installer dry-run + sandbox install/rollback, clean-env discovery (guarded `command -v opencode`). Supported OpenCode: **v2.x (tested v2.5.1)**; v1.x unsupported (V2 frontmatter/permissions syntax); installer preflight warns/refuses per §4. CI execution itself NOT_TESTED (push not authorized) — every CI command was run locally on Windows this phase.

## 8. Regression (close-out)
`python scripts/verify.py` → **5/5 gates PASS exit 0** at close-out (validate **131 PASS/0 FAIL** incl. ×15 live discovery; architecture A1–A7 OK with mutated negatives detected; integration 23/23; property P1–P5 HOLD; contrast 14 PASS stdout-parsed). Installer battery 12/12 with corrected assertions + junction refusals 3/3. Global hashes identical to BASELINE.

## 9. Independent review

Initial verdict (`principal-reviewer` `ses_d824d73b2ffe8IeKanWlFcDmY0`): **NO-SHIP** — Critical: none; **High H1**: installer symlink refusal checked only final destinations — intermediate-dir junctions, snippet→`opencode.json` symlink, and backup-dir escape bypassed containment (snippet overwrite would breach the never-overwrite contract and copy secrets into backups). Mediums: CI discovery step vacuous (repo-cwd merge + absent-binary green), pre-install cwd undisclosed, hardlink class uncovered; Lows incl. report placeholders (now filled).

Cures executed + retested: containment resolution for **every** write path (ops dsts, snippet/cfg, backup_dir) incl. junction/reparse detection via resolve-mismatch, re-check in `install_one` before copy, hardlink (`st_nlink>1`) refusal added at confirmation round; atomic manifest writes (tmp+replace); version preflight reordered (refusals first, deferred on dry-run, global heuristic = final component `opencode`). Junction battery: intermediate agents junction / backup-dir junction / snippet junction — **all refused exit 2, outside sentinel untouched**. CI discovery step now cds into clean home and asserts all 15 IDs + manager absence, warns NOT_TESTED when binary absent (practical vacuity disclosed, not a passing gate). Pre-install cwd + project-merge confound disclosed in §2; post-install clean-cwd evidence committed (`evidence/clean-discovery.json`: 22 agents, manager False).

Confirmation re-review (`ses_d8248ca04ffex1HdEloPBcXl65`): **SHIP** — H1 cured for all four enumerated vectors (final-component, backup-parent, snippet/cfg, case tricks), plugin cap/sessionID fixes confirmed, validator mirror exact; residuals Medium (CI practical vacuity — honestly labeled, hardlink class — since cured same-pass, pre-install cwd — since disclosed) and Low (TOCTOU theoretical, CI Windows env scrub fail-closed, report placeholders — now filled). Reviewer NOT_TESTED: all executions (read-only), symlink creation on this host, CI execution.

## Unresolved / NOT_TESTED (explicit)
1. Unix/macOS execution (CI-defined only); Playwright Test Runner suite (not adopted — dependency); OpenCode Browse (not found).
2. CodeGraph indexing of this repo (user decision); GitNexus/DB/cloud MCPs absent.
3. Space-key activation + full focus-trap cycle + rendered computed-style contrast (token-computed + get_css_styles values only).
4. Symlink-creation test on this host (OS privilege) — refusal path code-verified, creation BLOCKED.
5. Installer on a machine without Python/opencode (CI copy mode warns; runtime compat then NOT_TESTED).
6. Graceful in-session subagent cancellation (no primitive); parent-worktree launch (carried).

**Phase 9 acceptance status: PASS for tested scope** — clean-environment installation reproduced (discovery + CLI director function + plugin init, zero V18 inheritance), installer battery incl. junction/hardlink refusal passes, MCP auth classified with no secrets in repo, accessibility Tab/Escape/computed-style gaps closed with evidence, CI defined least-privilege (execution NOT_TESTED pending authorized push), independent review SHIP after cures. Explicitly NOT claimed: global production readiness, Unix/macOS execution, CodeGraph indexing, graceful in-session cancellation. **Stopped at Phase 9 gate:** no global install, no push, no Phase 10.
