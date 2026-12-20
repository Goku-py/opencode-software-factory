# V20 dashboard ownership plan (director-owned, written before launch)

Task: controlled SaaS analytics dashboard proving V20 delegation.
Contract: `docs/contracts/v20-dashboard.md`.
Mode: DEEP (multi-owner, contract-first). Risk: low (fixtures only, no data/security impact).

| # | Assignment | Owner agent | Workspace / write scope | Expected artifact | Acceptance test | Depends on | Status |
|---|---|---|---|---|---|---|---|
| T1 | Visual spec: layout, tokens, states, responsive + a11y criteria | creative-director | `design/v20-dashboard/` | `DESIGN_SPEC.md` | Director reads spec; covers loading/empty/error, 375px, focus | contract | DELIVERED `ses_d6d8ff454ffebuxxJOPAXnvNdQ` — spec read back (352 lines); contrast NOT_TESTED (qa measures) |
| T2 | Data + filter module per contract | backend-specialist | `fixtures/phase4/backend/` | `data.js` | `node --check data.js`; globals shape matches contract | contract | DELIVERED `ses_d6d8ff444ffeVUGHnci6TX4EcS` — `node --check` exit 0; runtime NOT_TESTED (browser QA) |
| T3 | Dashboard UI per contract + T1 spec | frontend-specialist | `fixtures/phase4/frontend/` | `index.html`, `app.js`, `styles.css` | `node --check app.js`; browser render | T1, T2 | DELIVERED `ses_d6d8afbbcffepFHWlBLCz9WhyF`; staged copy `ses_d6d7f8886ffexTUV6HtQ5AFuuW` (line counts match, `node --check` exit 0) |
| T4 | Browser QA replay of acceptance tests 1-9 | qa-lead | `tests/v20-dashboard/` | `QA_REPORT.md` + screenshots | Each test PASS/FAIL with evidence | T3 | DONE `ses_d6d7c9268ffewKanMKBRMHnP19`; 4 PASS, 1 FAIL (favicon), 4 NOT_TESTED (tool gaps); addendum `ses_d6d77f001ffezII74rdmYF9nWj` |
| T5 | Independent review of integrated result | principal-reviewer | read-only | verdict | No unresolved Critical/High | T3, T4 | DONE `ses_d6d749fa4ffeFaAZUSL8QdJ0Sk` → SHIP, 0 Critical/High, 8 Medium/8 Low triaged by director |
| T6 | Simpler follow-up: one CSS focus-ring fix | frontend-specialist | `fixtures/phase4/frontend/` | diff | Targeted check only; one worker | T4 | REPLACED BY QA FINDING: favicon 404 console error → one-line fix, one worker (`ses_d6d7f8886ffexTUV6HtQ5AFuuW` follow-up) |

Skipped domains (NOT INVOKED): research/context (no source documents), feedback analysis (no corpus),
performance (static page, no measurable interaction change), architecture guardian (boundary is enforced
by disjoint permission scopes, no monorepo), release gatekeeper (no merge/PR in this controlled run).

Launch order: T1 + T2 concurrently (ready frontier), then T3, then T4, then T5; T6 after T4.
