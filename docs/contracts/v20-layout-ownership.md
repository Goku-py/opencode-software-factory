# V20 layout ownership contract (director-owned)

Covers the Next.js-shaped layout (`app/`, `components/`, `lib/`) alongside the single-`src/`
contract in `v20-src-ownership.md`. Workspace: `dist/v20-nextjs-shape/` (gitignored fixture).

## Ownership

| Surface | Owner |
|---|---|
| `app/`, `components/`, `lib/` | frontend-specialist |
| `package.json`, `README.md`, contracts, evidence | factory-director |
| QA evidence | qa-lead (`tests/`) |

Director is edit-denied on `app/*`, `components/*`, `lib/*` (relative and absolute forms).
Writes outside owner scopes are BLOCKED, never absorbed.

## Acceptance

1. frontend-specialist creates `app/layout.js`, `app/page.js`, `components/Card.js`,
   `lib/format.js`; `node --check` each exits 0.
2. qa-lead independently verifies: files exist, syntax passes, `app/page.js` consumes
   `lib/format.js` through `require`, and no file was written outside the three owned trees.
3. Director write attempts to `app/`, `components/`, `lib/` are denied with the verbatim result.
4. `scripts/validate.py` asserts the ownership rules (release gate).
