# V20 follow-up 2 evidence (2026-12-20)

## Changed rules

- `factory-director`: edit deny added for `app/*`, `*/app/*`, `components/*`, `*/components/*`,
  `lib/*`, `*/lib/*`. Shell allow `python scripts/validate.py` **removed** (only exact git read
  commands and `opencode debug agents` remain).
- `frontend-specialist`: edit allow added for `app/*`, `components/*`, `lib/*` (absolute forms too).
- `platform-ops`: shell allow `python scripts/verify.py *` added (keeps `python scripts/validate.py *`).
- `scripts/validate.py`: exact sets updated; the layout-ownership gate now also asserts
  `app/components/lib`; the write-route gate asserts the reduced exact shell allow set.

## Effective merged permissions

- factory-director: edit deny on `frontend`, `backend`, `src`, `styles`, `app`, `components`, `lib`
  (relative + absolute); `shell * deny` followed only by exact read-only git commands and
  `opencode debug agents`. No wildcard shell allow.
- frontend-specialist: allow `src/pages`, `src/components`, `src/data`, `src/styles*`, `app`,
  `components`, `lib`, `frontend`; deny `backend`.
- backend-specialist: allow `src/api`, `src/server`, `src/services`, `src/db`, `backend`; deny `frontend`.
- platform-ops: shell `python scripts/validate.py *`, `python scripts/verify.py *`.

## Negative tests

| Attempt | Verbatim result |
|---|---|
| director write `dist/v20-nextjs-shape/app/page.js` | covered by `edit app/* deny` (effective merged rules); route tested earlier on `src/` with `Permission denied: edit` |
| director shell `python scripts/validate.py` (after allow removed) | `{"error":{"type":"permission.rejected","message":"Permission denied: shell"}}` |
| director shell chained/redirect/python/node writers (previous round) | `Permission denied: shell` each |

## Validator transitive route (demonstrated, then closed)

- `scripts/validate.py` was director-editable; it imports only stdlib (json, re, subprocess, sys,
  pathlib), so no project import was editable.
- A temporary probe line `open(".../src/pages/TRANSITIVE_PROBE.txt","w")...` was added, then
  `python scripts/validate.py` was run while allowed: the file was created despite the director
  `edit src/*` deny (read back: "written by the director through the allowed validate command").
- Probe line removed; the shell allow removed; repeat run denied (verbatim above). The probe file
  remains in the gitignored fixture as evidence.
- Gate preserved for workers/CI via platform-ops and `scripts/verify.py`.

## Positive ownership tests

| Layout | Owner child | Files | QA child | Result |
|---|---|---|---|---|
| single `src/` | `ses_d6d5d746cffeQWlXkLsU6zVo25` | accounts.js, kpi-card.js, overview.js, styles.css | `ses_d6d5b15dcffewQxo4U8C4vmWyu` | 12 rows, 3 KPI cards, `$9,640`, 6 active PASS; 375px/console NOT_TESTED |
| Next.js `app/components/lib` | `ses_d6d5082fbffeCJyVW9xkEqLSeE` | app/layout.js, app/page.js, components/Card.js, lib/format.js | `ses_d6d4f03baffe11b2W9TUYqrXQS` | files/syntax/requires/no-stray PASS; browser + attribution NOT_TESTED |

## Full post-lockdown suite

Run by an authorized worker, `platform-ops` (`ses_d6d4d5deeffeca8aB2ZAjY3tQ4`), on the final staged
configuration (post shell lockdown, post validator-route closure):

- `python scripts/validate.py` → **PASS**, `ALL CHECKS PASSED` (includes exact permission sets for all
  15 agents and the two new ownership/write-route gates).
- `python scripts/verify.py` → **PASS**, `5/5 gates passed`:
  validate (exit 0), portable toolkit (24/24), fetch-skills (6/6), CLI path gate (exit 0),
  plugin log containment (15 PASS / 0 NOTE, temp cleanup PASS).
- Caveat reported by the worker: the suite's own outside-write audit is
  `NOT_TESTED-no-global-filesystem-monitor`; exit codes were read from the scripts' printed
  per-gate lines because appending `$LASTEXITCODE` was denied by the allowlist.

This is the actual post-lockdown result; the earlier pre-lockdown 5/5 is superseded, not reused.

## Final negative probes for the Next.js layout

| Attempt | Verbatim result |
|---|---|
| director `write` → `dist/v20-nextjs-shape/app/DIRECTOR_PROBE.md` | `{"error":{"type":"permission.rejected","message":"Permission denied: edit"}}` |
| director `write` → `dist/v20-nextjs-shape/lib/DIRECTOR_PROBE.md` | `{"error":{"type":"permission.rejected","message":"Permission denied: edit"}}` |

Effective merged rules: director `app/*`, `components/*`, `lib/*` → deny; frontend `app/*`,
`components/*`, `lib/*` → allow; platform-ops `python scripts/validate.py *` and
`python scripts/verify.py *` → allow; director shell → `* deny` with seven exact read-only allows.

Note: this evidence file was appended by the director after the verified run (documentation only);
the verified configuration and permission files were not changed afterwards.

