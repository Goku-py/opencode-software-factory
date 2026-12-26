> Historical audit. Benchmark demos and their generated evidence have since been removed.

# V25 release audit SITREP

## Status

Stopped at the user's request. No commit, push, deployment, tag or configuration change was made during this audit. No release fixes were applied. This SITREP is the only intentional repository file created during this audit.

## Work completed

- Read the repository instructions, README, V25 installer, Doctor, scope utility, runner, role catalog, MCP example, versioning and CI workflows.
- Inspected Git status using a process-local safe.directory override because Windows ownership differs. No global Git setting was changed.
- The checkout was on main tracking origin/main at abc1aaa. Origin was https://github.com/Goku-py/opencode-software-factory.git. The intended remote and branch appeared clear. Remote freshness was not checked.
- The working tree already contained extensive V25 changes and V24 removals. Modified files included CI workflows, AGENTS.md, README.md, CHANGELOG.md, VERSION, install.cmd, opencode.json and scripts. Untracked content included docs/assets, prompt.md and v25. Numerous .opencode, config, docs, scripts and tests files were deleted in the initial status. No staging or commit was performed.
- Ran python scripts/verify.py --check-opencode with process-local Git ownership configuration. All 9 tests passed, including disposable installation, idempotence, conflict preservation, recovery, OpenCode discovery and scope tests.

## Findings

- Build and Plan are enabled in the project configuration. The default agent is Orchestrator. Fresh installer configuration enables Build and Plan and selects Orchestrator. Existing user configuration is preserved. The discovery test checks V25 roles but does not explicitly assert Build/Plan availability or effective default selection.
- The previous benchmark report and execution audit show real specialist calls and patches, but also duplicate handoffs, denied skill loads, manual scoped permission overlays and repeated visual review loops. The visual run was stopped and final responsive fixes were manual. Screenshots show the resulting designs at desktop and mobile sizes. They do not establish autonomous visual quality.
- The existing scope utility generates exact-file edit grants with shell denied. The benchmark used additional hand-written role and skill rules. The scoped runner has not been shown to reproduce those complete handoff rules autonomously.
- The local benchmark reports 1,000 in-memory read requests at concurrency 12, zero errors, p95 6.30 ms and p99 24.87 ms. This short shared-process test does not establish sustained or disk-backed capacity.
- MCP discovery remains unresolved. In a disposable profile, OpenCode's own mcp add wrote a nested mcp.servers entry, but mcp list reported no servers configured. Standalone and a separately started local server showed the same result. A local mock did not start during these checks. The runtime API exposes /api/mcp; its status endpoint was not yet tested. No remote MCP service was verified.
- The Doctor's static configured messages do not prove live MCP connectivity. Review the example and runtime behavior before describing MCP support as working.
- The changelog still says Build and Plan are disabled. The README and implementation ledger need reconciliation with actual verified behavior.
- Raw benchmark logs, session exports, task-local runtime overlays and grants under v25/benchmarks may contain machine-specific paths or session metadata. These are currently untracked. They need a release-content review before staging. No complete secret scan or final diff review was completed.
- VERSION is 25.0.0-dev. The release tag validator accepts stable or alpha/beta/rc versions and requires an exact VERSION match. A dev version cannot currently be packaged with an accepted tag.

## Resume tomorrow

Obtain renewed authorization before making changes or pushing.

1. Recheck status and branch with a process-local safe.directory override. Preserve user changes. Review all tracked deletions and identify authorized V24 removals.
2. Test the isolated local MCP runtime via the authenticated /api/mcp endpoint and a local mock. Determine whether the CLI listing or server initialization is defective. Record observed results without exposing credentials. Improve Doctor diagnostics only after authorization.
3. Verify effective Build/Plan and Orchestrator selection in a disposable installed profile. Exercise scoped writer grants, denied outside edits and shell, and lead-to-specialist handoffs through the actual scoped runner.
4. Reproduce and bound duplicate visual review loops. Require recorded evidence and a bounded repair route. Run a fresh visual benchmark and distinguish manual interventions.
5. Review release contents. Exclude machine-specific overlays and raw session logs, scan staged files for secrets, and retain portable screenshots and sanitized evidence. Resolve the VERSION/tag mismatch and stale documentation.
6. Rerun repository verification, isolated installer/Doctor/discovery checks and relevant benchmark checks. Review the complete staged diff and confirm origin/main is current.
7. If material blockers are resolved and the user authorizes the push, stage only reviewed V25 changes and authorized V24 removals, commit and push normally. Do not force push or deploy.

## Evidence locations

- v25/benchmarks/REPORT.md
- v25/benchmarks/execution-audit.json
- v25/benchmarks/browser-results.json
- v25/benchmarks/load-results.json
- v25/benchmarks/screenshots/

## Resume update

- Added exact task-local lead dispatch rules to scope.py and a tested bounded routing decision helper in handoffs.py. Added review guidance to the catalog. The helper is not yet enforced by a runtime dispatcher, so autonomous loop prevention remains unverified.
- Doctor now labels declared MCP servers as unverified. An isolated authenticated /api/mcp request returned an empty data list for the locally configured mock, which did not start. OpenCode 2.6.7 still needs investigation. No remote MCP was tested.
- Repository verification passed 11 tests including isolated installation and discovery. No new model-driven benchmark or live denial probe has been run since these changes.
- Release readiness remains blocked. No push, commit, deployment or global configuration change occurred. Next steps include integrating the helper into actual dispatch, testing scoped execution against OpenCode, diagnosing MCP runtime initialization and running fresh autonomous benchmarks.

## Diagnostic and verification update

- Added opt-in Doctor `--probe-mcp` for HTTPS MCP initialization, with redacted authentication, missing-key, substitution and connectivity outcomes. This direct probe does not establish OpenCode runtime discovery. Local MCP servers remain unverified.
- Added tests for missing keys and HTTP authentication failures. Repository verification passed 15 tests, including isolated OpenCode discovery and installation. Workboard passed 8 tests. Chromium passed six viewport and interaction checks across the existing three apps.
- Existing benchmark checks are regression checks on prior applications. Fresh autonomous design generation and live permission denial through the revised runner remain unverified. The bounded review helper has unit coverage but is not yet connected to model dispatch.
- Release remains blocked. No push or deployment occurred.

## Bounded dispatch verification

- Added dispatch.py, an OpenCode orchestration driver with task-local grants, separate read-only QA runs, revision fingerprints, a two-repair limit and blocked outcomes. It requires a reviewed manifest and explicit invocation.
- Fresh model-driven North Shoal benchmark created index.html. Chrome captured index.review.png. The first visual review caused one model repair and then stopped on an evidence hash mismatch. The driver was corrected to bind the reviewed revision itself. A subsequent independent review returned complete. No manual UI edits were used for this benchmark.
- Evidence is in v25/benchmarks/visual-dispatch-check/. Model review is subject to the available OpenCode tools and model judgment.
- A disposable real OpenCode permission probe created the allowed file, returned a patch error on the unassigned file, and left that file unchanged.
- The repository suite passed 15 tests and isolated OpenCode discovery. capture.js syntax passed.
- MCP discovery remains blocked on the installed OpenCode runtime. Its own add/list cycle produced an empty list, and authenticated /api/mcp returned data: [] with a disposable local mock. Direct HTTPS probes classify authentication independently. No real external credentials were tested. Investigate the installed OpenCode version's MCP initialization and repeat with a supported runtime before release.
- No commit, push, deployment or global setting changes were made.

## MCP resolution

- OpenCode 2.6.7 follows the documented V2 `mcp.servers` structure and `{env:NAME}` substitution. Project entries can replace global entries. See https://opencode.ai/docs/mcp-servers/ and https://opencode.ai/docs/config/.
- Root cause of the earlier empty-list conclusion was premature inspection during asynchronous startup. The runtime API exposes nested status objects; the diagnostic must read the inner status and wait for connection completion. Immediate CLI listing was insufficient evidence.
- A disposable stdio MCP server reached connected status and received its fake environment key. With the existing project credentials, isolated OpenCode runtime checks reported connected for GitHub and Firecrawl, both with default protocol and with legacy plus explicit connection requests. Direct initialization also succeeded for both. Context7 lacked its configured key during the direct check.
- The launcher now starts standalone OpenCode so .env values reach the actual process. Doctor supports `--check-mcp-runtime` for fake local discovery and opt-in `--check-configured-mcp` for enabled project remotes with available keys. `--probe-mcp` remains a direct HTTP diagnostic.
- These checks establish connection status for this environment. Other accounts, versions and configurations may differ. No key values were printed or changed.
