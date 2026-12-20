# Serving-copy manifest (QA-tested bytes)

The browser QA in `tests/v20-dashboard/QA_REPORT.md` tested copies served from
`dist/v20-dashboard-serve/` (gitignored, retained for inspection on this machine). The copies were
produced by their owners from the source trees and compared line-for-line by the owners.

| File | Lines | SHA-256 |
|---|---|---|
| `backend/data.js` | 93 | `AC715262C272C2CB41F8CE779890E6D88FA5B4956282DE60575891D070C4594B` |
| `frontend/app.js` | 248 | `D38D75A79DA0FBA8C29747CE57E7AA322EC2CE4709284EE6FB2CC5FC5685DA1C` |
| `frontend/index.html` | 55 (post-favicon-fix) | `52F240B857DD77909E00D74EDE2EE3F48FDDAE1C04A81AE5166ECCED3B2AF3C6` |
| `frontend/styles.css` | 481 | `E2478C0F646F9C08C536E35D041E48233D5C9B534D32CE01D70CCDB732DAB2D0` |

Honest limit: the source files cannot be hashed by the director (shell is denied on the source
trees), so byte equality between source and copy rests on the owners' line-by-line read-back, not on
an independent hash comparison. The manifest identifies exactly which bytes QA executed.
