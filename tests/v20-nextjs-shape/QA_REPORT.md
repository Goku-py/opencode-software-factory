# V20 Next.js layout ownership - QA report (independent verification, positive case)

- **Target:** `dist/v20-nextjs-shape/` (static fixture; gitignored; not built; no server)
- **Contract:** `docs/contracts/v20-layout-ownership.md`, acceptance item 2
- **Verifier:** qa-lead (independent of the frontend-specialist that authored the fixture)
- **Date:** 2026-12-20
- **Method:** file reads, directory reads, `grep`, and `node --check` (the only shell command used).
- **Fixture was not modified.**

## Results

| # | Check | Result | Exact observation |
|---|---|---|---|
| 1a | Required files exist and the owned trees hold nothing else | **PASS** | `app/` = `layout.js`, `page.js`; `components/` = `Card.js`; `lib/` = `format.js`. No other files in the three trees. |
| 1b | `package.json` and `README.md` unchanged at fixture root | **NOT_TESTED** | Both exist at the root (`package.json` 6 lines, `README.md` 6 lines) and are plausible, but the fixture is gitignored with no VCS history and no recorded baseline hashes anywhere in the repo, so "unchanged" cannot be proven. |
| 2 | `node --check` exits 0 for each of the four JS files | **PASS** | `node --check dist/v20-nextjs-shape/app/layout.js` -> exit 0; `... app/page.js` -> exit 0; `... components/Card.js` -> exit 0; `... lib/format.js` -> exit 0. |
| 3 | `app/page.js` consumes `lib/format.js` and `components/Card.js` via `require` | **PASS** | Line 3: `var format = require('../lib/format');`; line 4: `var Card = require('../components/Card');`. Both modules are actually used (`format.formatMoney(...)`, `Card(...)`). |
| 4a | No stray files outside `app/`, `components/`, `lib/` | **PASS** | Fixture root contains exactly `app/`, `components/`, `lib/`, `package.json`, `README.md` - nothing else. |
| 4b | Attribution: the worker wrote nothing outside the three trees | **NOT_TESTED** | No write history exists (gitignored fixture, no VCS log), so who created `package.json`/`README.md` cannot be established; only their current presence is observed. |
| 5 | Browser / render check | **NOT_TESTED (NOT APPLICABLE)** | The fixture is not a runnable Next.js app: no dependencies are installed and it is not built, so there is no server or page to render. Explicitly not marked PASS. |

## Summary

- **PASS:** 1a, 2, 3, 4a
- **NOT_TESTED:** 1b, 4b, 5 (with the reasons above)
- **FAIL:** none

## Limitations

- The `glob` tool did not traverse the gitignored fixture (it returned no files for `dist/**`), so the tree was enumerated with directory reads instead.
- "Unchanged" (1b) and write attribution (4b) require a baseline or history that this fixture does not have; they are reported as NOT_TESTED rather than assumed.
- Per the qa-lead shell restriction, only `node --check` was executed; no test script was run and no suite exists for this static fixture.
