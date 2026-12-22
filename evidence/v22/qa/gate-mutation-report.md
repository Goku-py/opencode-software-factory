# V22 Phase 0 - Gate Mutation Audit

Method: the repo working tree was copied to
`C:\Users\Pratik\AppData\Local\Temp\opencode\v22-mutation\pristine` (excluding .git, backups, dist).
For each gate a fresh copy was made, ONE targeted fault was seeded inside the copy, and only that
gate was run in the copy. Exit 0 with a seeded fault would mean the gate cannot fail (DEFECT).
The real repo was never used as the mutation target.

| # | Gate | Seeded fault | Expected | Actual exit | Detected? |
|---|------|--------------|----------|-------------|-----------|
| 1 | validate --agents-live | VERSION literal set to 0.0.0 (disagrees with config/versions.json) | fail | 1 | YES |
| 2 | generate-agents --check | appended an extra line to .opencode/agents/qa-verifier.md (catalog/file drift) | fail | 1 | YES |
| 3 | roster | second catalog agent mode changed to "primary" | fail | 1 | YES |
| 4 | permissions | appended a broad `edit * allow` to qa-verifier (verifier) frontmatter | fail | 1 | YES |
| 5 | dispatch | catalog concurrency.standard changed 2 -> 3 | fail | 1 | YES |
| 6 | improvement | `elif proposal["permission_expansion"]:` -> `elif False:` (permission expansion no longer rejected) | fail | 1 | YES |
| 7 | portable toolkit | merge-template.py no longer sets default_agent | fail | 1 | YES |
| 8 | fetch-skills | hash function in scripts/fetch-skills.py forced to a constant | fail | 1 | YES |
| 9 | CLI path gate | fake opencode.cmd shim on PATH returning an out-of-sandbox config path | fail | 1 | YES |
| 10 | plugin log containment | trustedStateBase ignores XDG_STATE_HOME override | fail | 1 | YES |
| 11 | project verifier | verify_project.py treats optional failures as required | fail | 1 | YES |
| 12 | release artifact | evidence/SESSION_LOG.md omitted from the packaged payload | fail | 1 | YES |
| 13 | manifest --check | component-manifest.json agents.total 36 -> 35 | fail | 1 | YES |
| 14 | routing --check | agent-routing.json qa-verifier title mutated | fail | 1 | YES |

Result: 14/14 gates returned a non-zero exit with a seeded fault.

## DEFECTs

None.

## Notes

- Gate 7 first seed (removing the "github" MCP server from config/opencode.template.json) was
  INEFFECTIVE: the merge target already contained a `github` server, so the merged set still had
  seven entries and the suite passed 31/31 (exit 0). This was a bad seed, not a gate defect. A
  second seed (merge-template.py no longer assigns default_agent) made the suite return exit 1.
- Gates 3/5/6 faults live in `config/agent-catalog.json` / `scripts/improvement_registry.py`, so a
  fault can also trip a neighbouring assertion; the audit only requires the gate to return non-zero.
- Gate 1 was run with `--agents-live` as defined in verify.py; the VERSION fault is caught by the
  static version-discipline check, so the live probe is not what detected it.
- Gate 9 uses an ambient-PATH shim for discovery only; this machine has no npm shim, so the fault
  proves the gate rejects an out-of-sandbox shim form.
- Method note: during the first attempt at gates 13/14 a mutation command ran in the repo root
  before changing directory. It was immediately reverted byte-for-byte from the pristine copy;
  `git status` is clean for both files and their SHA-256 equals the pristine copy. All recorded
  results above come from correctly seeded copies.
