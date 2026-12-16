# Security Assessment — `fixtures/fullstack-todo`

- **Assessor role:** security-officer (advisory only; risk acceptance and any fix scheduling belong to the Factory Director / user — this artifact approves nothing)
- **Date:** 2026-12-16 (date-only; no clock access under shell-deny)
- **Method:** static inspection only (shell denied for this role). No server was run, no HTTP request was sent, no browser was exercised. Every runtime/behavioural claim below that inspection cannot establish is marked **NOT_TESTED**.
- **Inputs:** `fixtures/fullstack-todo/CONTRACT.md`, `fixtures/fullstack-todo/backend/server.mjs`, `fixtures/fullstack-todo/frontend/index.html`; for the `.env` item only: `.opencode/opencode.jsonc`, `.opencode/agents/security-officer.md`, `.opencode/agents/factory-director.md`, `.gitignore`, and a `\.env` grep over `.opencode/agents/`. Platform/performance artifacts were still in progress in parallel and are **not** reviewed here.
- **Re-review refresh (2026-12-16, principal-reviewer Low-1 cure):** this assessment was refreshed against the post-Phase-4-F1/F2-edit sources (`CONTRACT.md` now 27 lines with `GET /api/stats` contracted at `:13`; `server.mjs` 192 lines; `index.html` 282 lines). All line citations below were re-verified by reading/grep; `GET /api/stats` is dispositioned **CLEARED** in §1.1 — no finding severity changed (reasoning in §1.1 and §6).
- **Out of scope / NOT_TESTED:** live exploitation, browser Private-Network-Access/mixed-content behaviour in any specific browser, Node runtime defaults (header/request timeouts) for the installed Node version, permission-engine evaluation semantics, and any file not listed above.

## 1. Assets and trust boundaries

### Assets

| Asset | Where | Security property that matters |
|---|---|---|
| Todo list (in-memory `todos` array, free-text titles) | `backend/server.mjs:9-10, 76-77` | Integrity (no silent alteration), confidentiality-in-context (titles may be personal), availability (bounded growth) |
| Server process & host (Node stdlib only, imports `server.mjs:1-4`) | `backend/server.mjs:188-191` | Must stay reachable only from intended callers; must not crash or leak internals |
| Frontend page + inline script served at `GET /` | `backend/server.mjs:95-110`, `frontend/index.html:99-280` | Script integrity (it can call the API); rendered titles must never become markup |
| Agent permission configuration (who may read `*.env`) | `.opencode/opencode.jsonc:9-10`, `.opencode/agents/*.md` | Secrets must stay unreadable to agents; location references only, never values |
| Port / argv input | `backend/server.mjs:6-7` | Bounded (`0–65535`, fallback 4173) — no asset risk identified |

No external dependencies, CDNs, cookies, sessions, credentials, persistence, or logging of todo content exist in the inspected code. That absence shrinks the surface considerably — and also means there is **no authentication or authorisation anywhere**: the contract (`CONTRACT.md:9-15`) defines a single shared, anonymous list by design.

### 1.1 Route inventory (re-verified 2026-12-16)

| Route | Location | Disposition |
|---|---|---|
| `GET /` | `server.mjs:95-110` | Fixed-path static serve of `frontend/index.html` — see §3 (no traversal) |
| `GET /api/health` | `server.mjs:112-115` | Trivial `{"status":"ok"}` — no finding |
| `GET /api/todos` | `server.mjs:117-120` | Returns all titles to any localhost caller — F5 (by design) |
| `GET /api/stats` | `server.mjs:122-126`; contracted `CONTRACT.md:13` | **CLEARED — no new finding.** GET-only branch; computes `{total, done, pending}` from the in-memory array (`server.mjs:123-124`) and replies via the existing `sendJson` fixed shape. No titles, user input, request body, filesystem, or mutation is involved. Non-GET methods skip the branch and fall through to `404 {"error":"not found"}` (`server.mjs:157-159`), matching the contract. The counts disclose nothing a caller cannot already derive from `GET /api/todos` (`server.mjs:117-120`) on the same unauthenticated localhost surface. One marginal note, not a finding: the `reduce` is O(n) per call (`server.mjs:123`), which only amplifies F2 if the list is already flooded — root cause and severity unchanged. The frontend does not call this route (grep: `/api/stats` appears only in `CONTRACT.md:13`, `server.mjs:122`, and backend's own log; frontend fetches are at `index.html:186, 216, 253`). Runtime behaviour **NOT_TESTED** (no execution permitted). |
| `POST /api/todos` | `server.mjs:128-131`, handler `:49-79` | F1/F2 (unauthenticated create; unbounded growth) |
| `POST /api/todos/:id/toggle` | `server.mjs:133-155` | F1 (unauthenticated, bodyless flip); id handling itself sound (§3) |
| Fallthrough (unknown route/method) | `server.mjs:157-159` | Generic 404 after draining body — no finding |

### Trust boundaries

1. **Network → server:** mitigated primarily by loopback binding (`server.listen(port, "127.0.0.1", …)`, `server.mjs:188`). Residual crossings: other local processes/users on the same machine, and a web page in the user's browser reaching `127.0.0.1` (see F1).
2. **Browser page → API:** same-origin relative fetches (`frontend/index.html:186, 216, 253`; `/api/stats` is not called by the frontend).  No credentials are sent (no `credentials` option; server sets no cookies), so classic cookie-CSRF does not apply — but unauthenticated cross-site *writes* to localhost are a different path (F1).
3. **User/API input → storage → rendering:** `title` flows `POST body → JSON.parse → todos[] → GET JSON → textContent`. This is the XSS boundary; it holds (see §3).
4. **Request → filesystem:** `GET /` reads one fixed path built at module load (`server.mjs:12, 95-97`). No user-controlled path segment reaches the filesystem.
5. **Agent → secrets:** tool-permission boundary in `.opencode/` (see F4). `.env` *contents* were never read for this assessment and no secret values appear in this report.

## 2. Findings (severity-ordered)

Severity is calibrated to **this fixture's contract** (single-user, loopback, in-memory demo data, no auth by design). Several findings would escalate sharply if the code were reused beyond that contract — that escalation is stated per finding.

---

### F1 — Medium — Unauthenticated mutations are reachable cross-site via localhost (no Origin/Host check, `Content-Type` unenforced)

- **Locations:** `backend/server.mjs:128-131` (`POST /api/todos`), `:133-155` (`POST /api/todos/:id/toggle`), `:49-66` (body read + `JSON.parse` with no `Content-Type` check), `:84` (hardcoded parse base; `req.headers.host`/`origin` never inspected anywhere in the file).
- **Exploit path (blind write/flip):** while the server is running, the user visits an attacker page. The page issues `fetch('http://127.0.0.1:4173/api/todos', {method:'POST', mode:'no-cors', headers:{'Content-Type':'text/plain'}, body: JSON.stringify({title:'…'})})`. `text/plain` is CORS-safelisted, so **no preflight** occurs; the server never checks `Content-Type`, so it parses the body as JSON and creates the todo (`server.mjs:66-78`). The toggle endpoint needs no body at all (`server.mjs:136-153`), so `fetch(…, {method:'POST', mode:'no-cors'})` flips `done` state just as easily. The attacker cannot *read* responses (opaque/no-cors, no `Access-Control-Allow-Origin` is ever sent), so this is blind integrity vandalism, not data theft.
- **Exploit path (DNS rebinding, read+write):** loopback binding does not stop a browser-mediated rebinding attack: an attacker hostname first resolves to the attacker's server (serving the phishing/rebinding page), then rebinds to `127.0.0.1`. The browser now treats attacker JS as same-origin with `http://attacker-host:4173`, and because the server validates neither `Host` nor `Origin`, the "page" can `GET /api/todos` and read every title. (The hardcoded `'http://localhost'` base at `server.mjs:84` is only a URL-parsing aid; it does not compare against `req.headers.host`.)
- **Why-not-exploitable caveats (NOT_TESTED):** modern browsers impose Private Network Access restrictions on public→local requests and block HTTPS→HTTP mixed content, which may blunt the simple cross-site path depending on how the attacker page is delivered (HTTP page, local page, or rebinding hostname origin behave differently). I could not test any browser, so exploitability in a specific browser/version is **NOT_TESTED** — the server-side absence of checks is verified by inspection, the browser-side mitigations are not.
- **Preconditions:** server running on the victim's machine; victim's browser visits attacker content (or a rebound hostname) during that window. Impact is limited to the demo todo list (create/flip; there is no delete endpoint).
- **Fix owner: backend-specialist** (route back via director). Recommendations: (a) reject state-changing requests whose `Origin` (when present) is not the server's own origin, and validate `Host` against an allowlist (`localhost:<port>`, `127.0.0.1:<port>`); (b) require `Content-Type: application/json` on `POST /api/todos` (removes the text/plain simple-request path); (c) if this ever leaves single-user-localhost scope, add real authentication + per-session CSRF tokens — neither exists today.
- **Residual after fix:** a same-machine local process is indistinguishable from the legitimate page without a secret/token; Host/Origin checks stop browser-borne attacks, not local binaries. Accept only if that threat is out of scope.

### F2 — Medium (Low within loopback-only demo scope) — Unbounded in-memory growth: no title-length cap, no todo-count cap, no rate limiting

- **Locations:** `backend/server.mjs:9-10` (`todos` array, `nextId`), `:20` (`MAX_BODY_BYTES = 64*1024` caps a *single request* only), `:71-78` (title accepted at up to ~64 KiB after trim, pushed unconditionally), `:128-131` (no throttling on `POST`).
- **Exploit path:** any caller who can reach the port (local process, or the F1 browser path) loops `POST /api/todos` with 64 KiB titles. Each succeeds; memory grows without bound until the process degrades/OOMs. (The Phase-4 `GET /api/stats` route adds an O(n) `reduce` per call at `server.mjs:123` — a marginal CPU amplifier under an existing flood, not a new root cause; see §1.1.) A single huge title also creates UI/layout abuse in every client that renders the list. There is no explicit `server.requestTimeout`/`headersTimeout`/rate limit in the file — Node-version defaults are **NOT_TESTED**.
- **Why only Medium/Low here:** loopback binding (`:188`) confines the attacker to the local machine/browser in the current deployment, and data is disposable demo state. The same code bound to `0.0.0.0` with no auth would be a straightforward remote DoS.
- **Fix owner: backend-specialist.** Cap trimmed title length (e.g. a few hundred characters — product decision), cap total todos (reject or evict with a clear error), consider a simple per-IP/rate limit, and set explicit server timeouts rather than relying on runtime defaults.

### F3 — Low — Missing HTTP security/cache headers on API and HTML responses

- **Locations:** `backend/server.mjs:14-18` (`sendJson` sets only `Content-Type`), `:99-100` (`GET /` sets only `Content-Type: text/html`). No `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`/`frame-ancestors`, `Referrer-Policy`, or `Cache-Control` anywhere.
- **Exploit paths / why-not-higher:** (a) *Clickjacking:* a hostile page could iframe the localhost todo page and overlay UI tricks — impact is cosmetic-level here (an unauthenticated local list), hence Low. (b) *Cache:* `GET /api/todos` responses carry no `Cache-Control: no-store`, so a shared/intermediary cache (none expected on loopback) could serve stale/shared titles. (c) *MIME sniffing / future XSS:* explicit `Content-Type` values (`application/json`, `text/html`) do most of the work today, and §3 shows rendering is safe; CSP/`nosniff` are defence-in-depth, not a fix for a live hole. Note the page uses an **inline** script (`frontend/index.html:99-280`), so a CSP would need a hash/nonce or moving the script to a served file — do not bolt on a `script-src 'self'` that silently breaks the page.
- **Fix owner: backend-specialist** (headers on `sendJson`/`GET /`); CSP shape decision routed via director with frontend-specialist if the inline script is externalised.

### F4 — Low — `.env` protection is deny on specialists but only "ask" at project/director level

- **Locations:** `.opencode/opencode.jsonc:9-10` (`read *.env` / `*.env.*` → `ask`), `.opencode/agents/factory-director.md:4-92` (no `*.env` deny rule; and `:105` itself warns that "`ask` is not containment (scripted `--auto` runs auto-approve asks), so boundaries are expressed as `deny`, not `ask`" — for edit boundaries). Contrast: every specialist agent file inspected via grep carries `read *.env → deny` and `read *.env.* → deny` (e.g. `.opencode/agents/security-officer.md:14-19`, likewise backend/frontend/platform/etc. at lines 15/18 of their frontmatter).
- **Exploit path:** a prompt-injected or careless primary/director session — or any `--auto` scripted run where `ask` auto-approves — can read `.env` files that specialist subagents are denied. This is a *configuration-intent* gap: the repo's own stated rule (`factory-director.md:105`) says boundaries must be `deny`, yet the project-level rule for the most privileged actor is `ask`. Whether per-agent `deny` overrides project `ask` for specialists, and whether the glob patterns `*.env` / `*.env.*` match nested paths (e.g. `sub/.env`, `.env.local`) under the permission engine, is **NOT_TESTED**. A second unverified bypass class: shell-capable specialists (e.g. those allowed to run their own scripts) could read `.env` from inside a subprocess, outside the `read`-tool deny — also **NOT_TESTED** (this role has shell deny-all, `security-officer.md:41-43`, so its own surface is clean by inspection).
- **Positives that hold:** `.gitignore:6-8` excludes `.env` / `.env.*` from version control (except `.env.example`); `opencode.jsonc` contains no `model` field and no secret values in the inspected lines; no agent config inspected embeds a credential.
- **Fix owner: platform-ops** (route via director): change project-level `*.env` rules from `ask` to `deny` (or scope an explicit deny into `factory-director.md`), and verify pattern coverage against nested/`.env.*` paths in a controlled test. Until tested, treat the specialist denies as intent, not proof.

### F5 — Low (by-design) — Anonymous shared list with predictable sequential IDs: any local caller can read and flip everything

- **Locations:** `backend/server.mjs:9-10` (shared array, `nextId` from 2), `:117-120` (`GET /api/todos` returns all titles to any caller), `:146-153` (toggle by sequential id), `:76` (server-assigned ids).
- **Exploit path:** any local process (or F1 browser path) enumerates `id=1,2,3…`, reads all titles, and toggles arbitrary items. No per-user isolation exists.
- **Why Low:** this is the contract's stated design (`CONTRACT.md:10-13` — seed data, no auth, in-memory; `:13` adds the counts-only `/api/stats`, cleared in §1.1), `127.0.0.1` binding confines reachability, and there is no delete or export. It becomes a **privacy** defect the moment real personal titles or a second user appear: one user's titles are world-readable within reach of the port (see §4).
- **Fix owner: backend-specialist** — only if scope ever changes: introduce per-user identity/ownership before any multi-user or non-loopback use; do not "fix" the demo contract in place without a director decision.

### F6 — Info — Unescaped selector interpolation in frontend focus restoration (robustness, not XSS)

- **Location:** `frontend/index.html:168-177` — `'[data-id="' + String(focusToggleId) + '"]'` (at `:169`) fed to `querySelector` (at `:173`).
- **Analysis:** `focusToggleId` originates from `todo.id` in server JSON (`:157-159` `onToggle` → `toggleTodo(todo.id, …)`; fetch at `:216`). A hostile/buggy API response with an `id` containing `"`/`]` would produce an invalid selector → `SyntaxError`, breaking focus restoration (and potentially surfacing as a runtime error). It **cannot** execute script: `querySelector` parses a selector, not HTML, and all title/error rendering uses `textContent` (§3). Exploitation requires controlling the API the page already trusts same-origin.
- **Fix owner: frontend-specialist:** locate the target by iterating rendered elements and comparing `dataset.id` (already set at `index.html:135, 148`), or use `CSS.escape()`. Cheap hardening; not a vulnerability in the current threat model.

### F7 — Info — Plaintext HTTP is safe only because of the loopback bind; do not rebind without redesign

- **Locations:** `backend/server.mjs:188-191` (`listen(port, "127.0.0.1")`, logs `http://localhost:…`).
- **Analysis:** no TLS, but also no credentials, cookies, or secrets traverse this channel, and loopback traffic is not LAN-observable. Verdict: **why-not-exploitable today**. If anyone changes the bind to `0.0.0.0`/`::` (e.g. for a container/LAN demo), F1+F2+F5 instantly become remotely exploitable (unauthenticated read/write + DoS over plaintext) — that change must be treated as a security-relevant redesign requiring re-assessment.
- **Fix owner: backend-specialist / director** — procedural: record "loopback bind is a security control" alongside the code.

## 3. Controls verified by inspection (positive findings)

These were checked in source; runtime behaviour remains **NOT_TESTED** (no execution was permitted).

| Control | Evidence | Why it holds |
|---|---|---|
| Loopback-only bind | `server.mjs:188` — `127.0.0.1`, never `0.0.0.0` | LAN/remote attackers cannot connect at all (modulo F1 browser path) |
| Port validation | `server.mjs:6-7` — integer `0–65535`, else 4173 | No out-of-range/unparseable port reaches `listen` |
| Per-request body cap 64 KiB, with drain-on-reject | `server.mjs:20-47`, applied on create (`:52`) and toggle (`:137`) | Memory per request is bounded; oversize → `413 {"error":"payload too large"}` (`:55, 140`), connection completes cleanly instead of hanging |
| Generic error shapes, no stack traces | `server.mjs:55, 61, 68, 73, 86, 104, 106, 140, 149, 159, 162, 171` — fixed strings (`invalid json`, `internal error`, …); `clientError` answers a static 400 JSON (`:176-181`); server `error` logs only `err.code` (`:184`) | No path/content/stack disclosure to clients; malformed HTTP cannot crash the handler (outer catches at `:160-166, 169-174`) |
| Contract error semantics | `CONTRACT.md:11-12, 14-15` vs `server.mjs:60-73, 148-150` | Empty/missing/non-string title → 400 fixed string; unknown id → 404; malformed JSON → 400 — never a crash |
| Type validation before use | `server.mjs:71-75` — title must be a string on an object; trimmed non-empty | Arrays/numbers/null/`__proto__`-shaped bodies cannot smuggle types downstream |
| No mass-assignment / prototype pollution | `server.mjs:71, 76` — only `parsed.title` is read; stored object is a fresh literal with server-set `id`/`done:false` | Extra fields (`done:true`, `id:999`, `__proto__`) are ignored |
| Canonical toggle-id check | `server.mjs:145-147` — `/^\d+$/` **and** `String(Number(rawId)) === rawId` | `01`, `1e0`, `1.0`, signs, whitespace, and percent-encoded ids cannot alias a real todo |
| XSS-safe rendering | `frontend/index.html:111, 116, 121, 126, 140, 147` (`textContent`/`createTextNode`/`createElement` throughout; grep found **no** `innerHTML`/`document.write`/`eval`/`insertAdjacentHTML` in the fixture); `aria-label` via `setAttribute` (`:137, 150`) and ids via `dataset` (`:135, 148`) are attribute values, never parsed as HTML | A title like `<img src=x onerror=…>` renders as inert text in list, label, and button names; error strings from `err.message` also go through `textContent` (`:208, 233, 273`) |
| No path traversal in static serving | `server.mjs:12` fixed `join(…, '..', 'frontend', 'index.html')`; `:84-90` pathname is only string-compared to fixed routes | No user input reaches a filesystem path; `ENOENT` → generic 404 (`:103-104`), other read errors → generic 500 (`:106`) |
| Method/route fallthrough | `server.mjs:157-159` — everything unmatched (incl. wrong methods, e.g. non-GET on `/api/stats`) → `404 {"error":"not found"}` after draining body | No hidden verb surface; PUT/DELETE/etc. gain nothing |
| Minimal supply chain | `server.mjs:1-4` imports only `node:http`, `node:fs/promises`, `node:path`, `node:url`; page has zero external assets/CDNs (`frontend/index.html` read in full) | Nothing third-party to compromise; matches `CONTRACT.md:4, 19` |
| Privacy hygiene (fixture scope) | Titles are never logged (only listen line + error codes, `server.mjs:184, 191`); no analytics/trackers; search field `autocomplete="off"` (`index.html:86`); titles travel only in POST bodies, never URLs | No log/history/third-party leak path for free-text titles identified |
| `.env` specialist denies + VCS ignore | `.opencode/agents/security-officer.md:14-19` (representative; grep shows the same deny pair across specialist files); `.gitignore:6-8` | Subagent read-tool surface excludes env files by intent (engine semantics NOT_TESTED — F4) |

## 4. Privacy notes

- **Data:** todo titles are unconstrained free text; a user *could* type sensitive/personal strings. In this fixture they live only in process memory, are visible only to localhost callers, and die with the process. That is an acceptable demo posture.
- **Sharing:** the list is global — `GET /api/todos` (`server.mjs:117-120`) returns every title to every caller. There is no concept of "my todos". Any reuse as a multi-user service is a confidentiality defect (F5), not a configuration tweak.
- **Exfiltration paths checked:** none found — no external requests, no logging of titles, no error message echoes title content (fixed strings, §3), no URL-carried titles.
- **Retention:** none beyond process lifetime; there is no persistence to purge. Restart = clean slate (also means integrity attacks in F1/F5 leave no audit trail — acceptable for a fixture, unacceptable for records).

## 5. Residual risks (after any fixes above)

1. **Browser-to-localhost evolution:** F1's server-side gaps are real, but how far browser mitigations (Private Network Access, mixed-content) neutralise them varies by browser/version and delivery scheme — **NOT_TESTED**. Fixing F1 server-side removes dependence on that variance.
2. **Same-machine trust:** on a shared machine, any local user/process can use this API anonymously. Loopback ≠ authenticated. Only a secret/token or OS-level isolation changes this.
3. **Runtime defaults unknown:** Node header/request timeouts, permission-engine glob semantics, and `ask` vs `deny` precedence (F4) were not — and under shell-deny could not be — exercised. All runtime claims here are inspection-grade.
4. **Parallel artifacts not integrated:** platform/performance assessments were in progress; cross-cutting conclusions (e.g. whether anything rebinds the server, adds a proxy, or changes deployment) must be reconciled by the director before acceptance.
5. **Scope creep:** every "Low/Info — by design" verdict above is conditional on the `CONTRACT.md` demo scope (loopback, single-user, disposable data, zero dependencies). Changing bind address, adding users/persistence/credentials, or adding dependencies invalidates those verdicts and requires re-assessment by this role via the director.

## 6. Fix routing summary (for the director — no fixes made here)

| Finding | Severity | Owner to fix (via director) | Suggested fix |
|---|---|---|---|
| F1 unauthenticated cross-site localhost writes / rebinding | Medium | backend-specialist | `Host` allowlist + `Origin` check on POSTs; require `application/json` on create; auth+CSRF tokens if scope ever exceeds local single-user |
| F2 unbounded list/title growth | Medium (Low in demo scope) | backend-specialist | Title length cap, todo-count cap, rate limit, explicit server timeouts |
| F3 missing security/cache headers | Low | backend-specialist (CSP shape with frontend-specialist) | `Cache-Control: no-store` on API, `nosniff`, frame-ancestors; CSP only with hash/nonce or externalised script |
| F4 `.env` "ask" at project/director level | Low | platform-ops | Project/director `*.env` → `deny`; verify glob coverage and subprocess bypass in a controlled test |
| F5 anonymous shared list, sequential IDs | Low (by design) | backend-specialist — only on scope change | Per-user ownership/auth before any multi-user/non-loopback use |
| F6 selector interpolation | Info | frontend-specialist | Compare `dataset.id` directly or `CSS.escape()` |
| F7 plaintext HTTP / loopback bind | Info | backend-specialist + director (procedural) | Document bind as a security control; re-assess before any rebind |

**Counts:** 7 findings — 0 Critical, 0 High, 2 Medium (F1, F2), 3 Low (F3, F4, F5), 2 Info (F6, F7) — **no severity changed in the 2026-12-16 re-review refresh**: the only new route, `GET /api/stats`, is counts-only and cleared (§1.1), and the F2 O(n) `reduce` note does not alter its root cause. Positive controls: 14 rows in §3 (corrected from "13" in the original draft — the table always had 14 data rows; `/api/stats` is dispositioned in §1.1 rather than as a §3 row, so the row count is unchanged). All severity judgements are scoped to the fixture contract; F1/F2/F5 escalate materially outside it.
