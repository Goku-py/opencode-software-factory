# Evidence Log — Phase 0–2 runtime records (director-recorded, 2026-12-16)

Purpose: make session-based claims verifiable from repo deliverables (independent review M3).
Session transcripts themselves are not committed (they contain prompts/tool payloads);
`opencode session list` / `opencode session export <id>` on this machine reproduce them.

## Sessions

| Session | Role | Window (UTC) | Outcome |
|---|---|---|---|
| `ses_d82e906a9ffe13OWgfsPJ3xSzx` | Bootstrap session (this work, engineering-manager acting as Factory Director) | from 2026-12-16 09:56 local | — |
| `ses_d82e7c42affe13N492z2AlKmqx` | Frontend specialist (V18 name `frontend-engineer` under V19 contract) | 2026-12-16T04:24:34Z → 04:25:11Z | completed; `frontend/index.html`, `frontend/DELEGATION_LOG.md` |
| `ses_d82e7c429ffe1kClXIIKC72H0a` | Backend specialist (V18 name `backend-engineer` under V19 contract) | 2026-12-16T04:24:34Z → 04:25:08Z | completed; `backend/server.mjs`, `backend/DELEGATION_LOG.md` |
| `ses_d82e69158ffe1c8l7oGQHFLoOw` | CLI `opencode run --agent factory-director --auto --title v19-cli-delegation-check` | 2026-12-16T04:26:04Z (file timestamp) | PASS exit 0 |
| `ses_d82e66fa1ffeKnjG1f2lIrDucV` | CLI child: new-name `frontend-specialist` | during above | created `frontend/CLI_DELEGATION_CHECK.md` = `2026-12-16T04:26:04Z CLI-DELEGATION-OK` (file removed after recording; director read it back) |
| `ses_d82e5c51affeGvyVZfKPX1U0Rz` | Independent review (`senior-reviewer`, read-only) | after initial commit `5e24729` | NO-SHIP for global install; findings H1–H4, M1–M6, L1–L4 → addressed in fix round (see report addendum) |

## Commands + results (abridged, exact exits in report)

- `opencode --version` → v2.5.1 · `opencode mcp list` → 9 connected · `opencode debug agents` → 3 new agents discovered · `opencode debug config` → project config merged
- `python tests/integration_test.py` → 11/11 PASS exit 0 (initial); strengthened version → 18/18 PASS exit 0; dead-base negative run → exit 1
- `python scripts/validate.py --agents-live` → 37/37 PASS exit 0 (initial, substring version); after review fixes → semantic version ALL PASS (see addendum for count)
- Sandbox install/rollback (seeded fake target) → install ✓ config hash unchanged ✓ rollback hash-verified ✓; hardened re-test → corrupt backup REFUSED, target untouched ✓ snippet pre-existing content backed up ✓
- `python scripts/backup-config.py --source ~/.config/opencode --dest backups/baseline-20261216-095507` → 336 files hashed, redacted copies
- Live global config SHA-256 before == after: opencode.json `8012B040…DF46A`, AGENTS.md `B3949D11…A60`, cli.json `94376C84…B31`

## Specialist fix round (post-review)

Same two specialist sessions received follow-ups (backend: body cap + strict toggle IDs; frontend: toggle-error persistence).
Results appended to each tree's `DELEGATION_LOG.md` ("Fix round" sections) and re-verified by the director integration test.
