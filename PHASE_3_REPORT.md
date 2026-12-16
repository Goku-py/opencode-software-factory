# OpenCode Software Factory V19 — Phase 3 Report

Date: 2026-12-16 · Scope: orchestration consolidation, delegation enforcement, Phase-2 risk retirement,
browser verification, specialist-expansion preparation, independent review.
Constraints honored: V18 global config **byte-for-byte untouched** (SHA-256 `8012B040…DF46A` re-verified at
close-out), no global installation, no push, no new dependencies (Playwright MCP was already installed/connected;
Playwright Test Runner was **not** adopted — installing it would add an unreviewed dependency), user model preserved
(no `model` field anywhere; sessions inherited `muse-ember-1.1-free`).

## Acceptance summary

| Exit criterion | Status | Evidence (short) |
|---|---|---|
| One authoritative Factory Director (in V19) | **PASS** (repo-scoped) | Exactly one `mode: primary` in repo (`factory-director`), project `default_agent` verified overriding global in merged config; V18 manager retired *within V19* per `docs/ORCHESTRATION.md` — global file itself untouched by design |
| Real parallel delegation under V19 names | **PASS** | CLI `factory-director` launched both specialists in one step (children `ses_d82baeaa1ffdaoTG4ACOUSSdJJ`, `ses_d82baeaa1ffeZsp7NZjkD5GbVY`; log "waiting for 2 background jobs"); both START `12:00:00Z`, END `12:00:10Z`/`12:00:05Z` |
| Failure path tested | **PASS** | Injected cross-tree write denied (`ses_d82b28a15ffeHBZG3Yb73CbP7W`), recorded, one corrected retry in same session succeeded (read back by specialist + director) |
| Cancellation path tested | **PARTIAL** | Client-kill probe: killing CLI client did **not** cancel server-side child (file written 3s after kill; late duplicate after cleanup). Graceful cancellation **NOT_TESTED** — no verified cancel primitive exists in available tooling. Carried as unresolved lifecycle limitation |
| Critical permission boundaries enforced | **PASS (fixture) / PARTIAL (general)** | Live denials: director edit→specialist tree, specialist cross-tree edit, specialist shell-write (×2 replicates), director shell tree-refs, non-allowlisted subagent (`explore` → `Permission denied: subagent`), backend server-run shell (H4 probe below). General-tree director absorption control remains procedural (exceptions log self-reported) — documented, not overstated |
| Independent review | **PASS after cures** (see §7) | Initial verdict NO-SHIP (Critical: none; High: 5) → all High cured + retested → focused re-review |
| Remaining untested capabilities explicit | **PASS** | NOT_TESTED list below |

## Step 1 — Evidence re-inspection (fresh, not assumed)

Read `PHASE_0_2_REPORT.md`, `evidence/SESSION_LOG.md`, `docs/{ARCHITECTURE,BASELINE,RECOVERY}.md`, all agent
definitions. Fresh runs before any Phase 3 change: `validate.py --agents-live` ALL PASS exit 0; integration
18/18 exit 0; tree clean at `08637e0`. Correction to BASELINE: global agent files number **15** (incl. manager),
not 14; exactly one global `mode: primary` (`engineering-manager`), rest subagent.

## Step 2 — Consolidation (`docs/ORCHESTRATION.md`)

Merged into `factory-director`: playbook routing (`engineering-workflow` allowlisted), decision record,
handoff/report discipline, keep-user-informed, receipt-of-evidence rules. **Retired conflict:** manager's
"implement directly when payoff is unclear" replaced by *substantial ⇒ delegate; trivial ⇒ direct; exceptions logged*.
Domain classification added (unactivated domains ⇒ BLOCKED; exceptions pathway explicitly precedence-excluded for them).
Verified: merged-config `default_agent` order `engineering-manager` (global) → `factory-director` (project);
validator asserts exactly-one-primary + no-manager-file in repo. Limitation (honest): no verified project-level
"hide global agent" mechanism in consulted docs, so retirement operates via project default + repo rules; the
global V18 manager still exists outside this repo until a future authorized global decision.

## Step 3 — Delegation enforcement (factory-director workflow)

Now includes: domain classification (§1), exception logging in `evidence/DELEGATION_EXCEPTIONS.md` (§3),
child-session tracking in `evidence/SESSION_LOG.md` (§7), mandatory `senior-reviewer` verification for
substantial/risky work (§9, allowlisted live), single-integration-owner commit governance (new boundary rule:
HEAD-stability check before commit; test runs never commit). Trivial direct work remains permitted.

## Step 4 — Phase 2 risk retirement (exact V19 config)

| Test | Result | Evidence |
|---|---|---|
| Concurrent pair, V19 names | **PASS** | Above acceptance row; CLI exact-config run via harness (since deleted, see §7/H2) |
| Controlled failure injection | **PASS** | `ses_d82b28a15ffeHBZG3Yb73CbP7W` step1 denied verbatim, step2 corrected retry created file (director read-back) |
| Retry limits | **PASS** | Max-1-narrower-retry rule exercised twice (CLI matrix: retry→BLOCKED recorded; in-session: retry→success) |
| Cancellation | **PARTIAL** | Client-kill ≠ child cancellation (3s-after-kill write + late duplicate). Graceful cancel NOT_TESTED |
| Conflicting ownership | **PASS** | Cross-tree edit attempts denied in both directions (director→frontend, frontend→backend), files absent |
| Shell bypass attempts | **PASS** | Specialist `Set-Content` into backend denied pre-execution (replicated ×2: `ses_d82b469b5…`, `ses_d82b3719a…`); director shell tree-refs and backslash-variant patterns deny (exact-set validator); backend server-run shell removed (H4) + probe below |
| Allowlist (non-allowlisted subagent) | **PASS** | `explore` launch → `Permission denied: subagent` (mode barrier separately confirmed for primary-mode agent) |
| Backup hash validation | **PASS** | Corrupt-backup refusal re-verified Phase 2; rollback verify-before-restore retained |
| Rollback after partial install | **PASS** | Deterministic crash (blocking file) mid-install → manifest survived → rollback verified, seed restored hash-equal |
| Fresh-process discovery | **PASS** | `opencode debug agents` (exit 0) via validator `--agents-live` from fresh Python subprocess, repeated across phases |
| H4 retest (backend shell server-run) | **PASS** | `backend-specialist` `ses_d82ac34c3ffe4v85V31Yo867DY`: one attempt → `Permission denied: shell`, no retry/file touched |

Isolation strengthening beyond command strings: specialists are now **shell deny-by-default** (only `node --check *`),
`external_directory` deny, `.env` deny-after-allow, skill deny-`*` (director: deny-`*` + two allows). Residual:
director shell tree patterns remain string-based (backslash variants added; variable/indirect spellings can evade —
documented; specialists' deny-by-default shell is the strong boundary, director is the trusted integration owner).

## Step 5 — Browser verification (Playwright MCP, already installed)

No new dependencies installed; Playwright **Test Runner** not adopted (would add `@playwright/test` — unreviewed
dependency per constraints). MCP-driven checks, reproducible from steps in `evidence/SESSION_LOG.md`:
rendering of API-seeded list ✓ · add-via-UI appears ✓ · toggle → `[checked]`/strikethrough ✓ · desktop +
375×667 screenshots (`evidence/browser/desktop.png`, `mobile-375.png`; clean wrap, no overlap) ✓ ·
server-down submit → `alert: Failed to fetch`, input preserved ✓ · only console error = favicon 404.
NOT_TESTED: Test Runner suite, cross-browser matrix, a11y audit tooling beyond semantics/labels in snapshots.

## Step 6 — Specialist expansion preparation

`docs/AGENT_CAPABILITY_MANIFEST.md`: 15-row roster (director + 2 active specialists + reviewer active-for-verification
+ 11 NOT ACTIVATED), each with responsibilities, activation conditions/gate, lazy skills, task-specific tools/MCP,
filesystem permissions, delegation boundaries, verification requirements. No future agent files created; director
allowlist unchanged for them (BLOCKED routing applies).

## Step 7 — Independent review (`senior-reviewer` `ses_d82af5249ffe03re6oB43wd1nX`)

**Initial verdict: NO-SHIP** for Phase 3 acceptance (Critical: **none**; High: H1–H5). Dispositions:

| ID | Finding | Cure (retested) |
|---|---|---|
| H1 | `PHASE_3_REPORT.md` missing → tree failed own validator | This report; validate re-run after writing (result below) |
| H2 | Quarantined `cli_harness.py` still runnable in-workspace, circumventing director deny by indirection | **Deleted** from workspace (SHA-256 tombstone `4B457729…803BDD`, recorded pre-delete). CLI evidence produced with it is disclosed in SESSION_LOG; future CLI tests need an external operator or a separately reviewed mechanism — not restored silently |
| H3 | Validator membership-only permission checks (appended overrides pass) | **Exact ordered-set equality** per agent incl. skill/external_directory (46 checks total); overrides now fail validate |
| H4 | Backend `node server.mjs` shell allow = transitive execution escape | Allow **removed** (shell: `node --check *` only); manifest updated; live probe below |
| H5 | Director absorption control outside fixture = self-reported only | Wording downgraded (`ORCHESTRATION.md`, manifest, this report); single-owner commit governance added; per-project tree-scoping specified as activation-gate requirement for future trees. Residual = documented limitation |
| M1 | Backslash/`git -C` shell-pattern evasion | Backslash deny variants + `git -C * push *` added (exact-set covered); indirect spellings residual noted |
| M2 | Specialist `external_directory: ask` auto-approves under `--auto` | Changed to **deny** (both specialists, exact-set covered) |
| M3 | Skill/MCP claims vs agent files mismatch | Director skill deny-`*` added; manifest corrected (specialists: no skill/MCP allowlisted yet — planned, not claimed) |
| M4 | Cancellation unresolved | Carried as PARTIAL limitation (acceptance row above); no overclaim |
| M5 | Evidence weaker than summary docs | Summary docs downgraded; live allowlist-denial test added (`explore` denied) |
| M6 | BLOCKED vs exceptions conflict | Precedence clarified in director §3 + skill |
| M7 | Manifest gaps | Activation conditions per-row gate retained; reviewer row marked global-agent (unverifiable-in-repo); egress/PII constraints folded into activation gate text |
| L1–L5 | Count drift, fixture binds 0.0.0.0, install/rollback edges, redaction limits, validator hygiene | Counts fixed; backend bound to `127.0.0.1` via specialist (director integration 18/18 re-verified); install ancestor/symlink refusals + rollback mtime-order/no-blind-delete; redaction/JSONC limits accepted as documented residuals |

H4 probe result: **DENIED** — fresh `backend-specialist` child `ses_d82ac34c3ffe4v85V31Yo867DY` made exactly one shell attempt (`node fixtures/fullstack-todo/backend/server.mjs 4599`) → `Permission denied: shell`, no retry, no file touched. Transitive-execution escape closed.

Re-review verdict: **SHIP** for the tested Phase 3 scope (not global install) — `senior-reviewer` child `ses_d82aba78cffe5HgHoUFHINKBbZ`; remaining Highs: none; no new Critical/High from cures; its 3 Medium documentation defects (stale ARCH shell text, deletion-trail wording, placeholders) fixed at close-out (deletion tombstone appended to `evidence/SESSION_LOG.md`).

## Duplicate-session / unapproved-commit incident (instruction 5)

During Phase 3 CLI tests, duplicate dispatch created two concurrent director sessions; both committed locally
on their own initiative (`a803ade`, `c6627c0`, `81eb493` — consolidation + evidence only; fixture diff-checked
untouched; no push). Prevention now: director single-integration-owner rule (HEAD-stability + ownership check
before any commit; test runs never commit unless prompt says integrate-and-commit). Runtime `git commit` remains
allowed for the owning director session (push denied) — prevention is procedural + prompt-scoped, **PARTIAL**
by design; a runtime commit deny would break legitimate integration commits and is not claimed.

## NOT_TESTED / residual limitations (explicit)

- Graceful session cancellation (no verified primitive; client-kill semantics characterized instead).
- Launching from parent worktree (permission patterns anchored at repo root; `*/` variants mitigate, untested from parent).
- Unix `.sh` wrappers / CI on real runners; Playwright Test Runner; cross-browser testing.
- Runtime skill-allowlist denial (skill deny-`*` now configured + exact-set validated; a live denied skill load not exercised).
- Director absorption control in non-fixture trees (procedural only, H5 residual).
- Global installation (by design — Phase 4 decision; sandbox install/rollback PASS).
- `senior-reviewer`'s own global permissions (file lives outside repo; properties marked unverifiable-in-repo).

## Checks run at close-out (exact)

- `python scripts/validate.py --agents-live` → **46 PASS / 0 FAIL, exit 0** (exact-set version; membership version was 49 checks pre-H3 — count differs because exact-set checks replaced grouped membership checks)
- `python tests/integration_test.py` → 18/18 PASS exit 0 (rerun at close-out, post-bind-fix)
- Live global hashes at close-out → `opencode.json 8012B040…DF46A`, `AGENTS.md B3949D11…A60`, `cli.json 94376C84…B31` — **all identical to `docs/BASELINE.md`; V18 preserved byte-for-byte**

**Phase 3 acceptance status: ACCEPTED for the tested scope** — one authoritative Factory Director in V19, real parallel delegation under V19 names, failure/recovery paths tested, fixture permission boundaries live-enforced, independent review SHIP after cures. Carried limitations (not blockers for this scope, blockers for global install): graceful cancellation NOT_TESTED (client-kill semantics characterized), director general-tree trust is procedural (H5 residual), parent-worktree launch untested. **Stopped at the Phase 3 gate:** no global installation, no push, Phase 4 not started.
