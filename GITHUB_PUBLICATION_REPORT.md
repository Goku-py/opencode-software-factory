# GitHub Publication Report — OpenCode Software Factory V19

Date: 2026-12-16 · Version: **0.9.0-rc.1** (release candidate, not stable)

## Repository & history reconciliation
- Local: branch `main`, clean tree at publication. Remote: https://github.com/Goku-py/opencode-software-factory (public, owner Goku-py verified via authenticated `get_me`).
- Histories were **unrelated** (remote: single initial commit `fa3e27da224c23473741c82203e063248b89ef9d` with placeholder README; local: 13 V19 commits `5e24729..fc1593a`, no merge base — verified by fetch + merge-base empty).
- Method (user-approved Plan A): local merge `--allow-unrelated-histories` preserving both histories → merge commit `516fcd5` (tree identical to `fc1593a`; README conflict resolved keeping V19 README) → fast-forward push main (fa3e27d..516fcd5, **no force**). Follow-up CI-fix commit `1b56d3a` pushed same way. Final tagged commit includes this report + regenerated RELEASE_MANIFEST (see below); its full SHA is the tag target recorded in the GitHub release.

## Pre-publication security audit (local, director-executed)
- Artifact checksum: local tarball SHA-256 matched `RELEASE_MANIFEST.md` exactly (`02861ca2…` for the pre-tag build; final tagged build SHA recorded in RELEASE_MANIFEST.md).
- Tracked files: 159; suspicious paths (env/backups/credentials/tokens): NONE; symlink index entries: NONE; files >1MB: NONE.
- Full-history secret-pattern scan (`git log --all -p`, sk-/ghp_/AKIA/private-key/Bearer patterns): **NONE** found.
- Tree was clean; `dist/` tarball and `backups/` are gitignored and were not published via git (tarball attached to the prerelease instead).

## Hosted CI (actual GitHub Actions results)
- Run #1 (`49746870427`, commit 516fcd5): **FAILURE — workflow file invalid** (YAML syntax error line 29: unquoted `summary: 14 PASS…` colon in plain scalar). No gates executed.
- Fix commit `1b56d3a`: quoted both grep patterns.
- Run #2 (`49746994374`, commit 1b56d3a): **SUCCESS (32s)** — gates job (ubuntu-latest + windows-latest) PASS, package job PASS, run artifact `opencode-software-factory-rc` produced (181 KB, digest in run). Annotations: Node-20 deprecation warnings on actions (upstream), and clean-discovery step warning `opencode not installed in runner; clean discovery NOT_TESTED in CI` on both OS legs — i.e. hosted discovery specifically did **not** execute (guarded step), everything else did.
- Run URLs: https://github.com/Goku-py/opencode-software-factory/actions/runs/49746870427 (failed, invalid workflow) · https://github.com/Goku-py/opencode-software-factory/actions/runs/49746994374 (success)

## Release tag & prerelease
- Tag: `v0.9.0-rc.1` (annotated, on the final publication commit) — URL: https://github.com/Goku-py/opencode-software-factory/releases/tag/v0.9.0-rc.1
- Prerelease: GitHub Release marked **Pre-release** (not Latest/stable), body from `CHANGELOG.md` 0.9.0-rc.1 section; asset = deterministic tarball built from the tagged tree (SHA-256 in `RELEASE_MANIFEST.md` + release asset digest on GitHub).
- Final tagged commit also triggers hosted CI run #3 — its result is reported in the release/PR follow-up, not retroactively edited into this file (payload freeze: this report is inside the tarball it describes; hash recorded externally in RELEASE_MANIFEST.md).

## External installation test (from published repo, §8)
Fresh clone of the published repo into Temp (not the dev directory): `verify.py` 5/5 PASS in clone; install from clone scripts into fresh isolated HOME exit 0 (plugin copied); discovery 22 agents, **engineering-manager absent**; CLI director delegation smoke in clean env: frontend+backend marker files created in parallel and read back ✓; Factory Runtime plugin logged 18 events under the clean session; rollback from clone scripts exit 0 (agents removed). Clone/home deleted after recording.

## Security findings
No credential material in git history or tree (scans above). Known residuals carried from prior phases (documented in PHASE_9/10 reports): text-pattern gate bypasses require deliberate obfuscation in trusted source; graceful in-session cancellation NOT_TESTED; director general-tree trust procedural. No **new** Critical/High introduced by publication (independent release review `ses_d824093eaffefwerNmRhTlWQ2Z` + confirmation `ses_d823a6afeffeQVrs7dC6ZysTdZ` on the RC content; CI-fix commit reviewed by hosted CI itself).

## Recommended installation commands (Windows 11, from a fresh clone or release download)
```powershell
git clone https://github.com/Goku-py/opencode-software-factory.git
cd opencode-software-factory
python scripts/verify.py --sequential        # full local gates (~2s)
python scripts/install.py --target "$env:USERPROFILE\.config\opencode" --dry-run   # review plan first
python scripts/install.py --target "$env:USERPROFILE\.config\opencode"             # installs (backs up first)
python scripts/doctor.py --target "$env:USERPROFILE\.config\opencode"              # diagnose installed target
# then merge factory-opencode.snippet.jsonc into your opencode.json by hand (sets default_agent)
# rollback anytime: python scripts/rollback.py --target "$env:USERPROFILE\.config\opencode"
```
Full guide: `docs/RELEASE.md` + `docs/MCP_AUTH.md`. Never overwrite an existing `opencode.json` via script — the snippet merge is manual by design.

## Remaining blockers / next steps (require separate authorization)
1. Run #3 hosted CI on the tagged commit — observe and fix if needed (no failures expected; same tree as run #2 + docs/report).
2. Unix/macOS installer execution (CI-defined; local proof is Windows-only).
3. Any `Latest` (stable) promotion — requires separate explicit approval after RC soak.
4. Global installation into the live V18 configuration — NOT performed; migration steps documented in `docs/ORCHESTRATION.md`.
