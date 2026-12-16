# Research Brief — Future LLM Summarizer: Server-Side vs Client-Side

- Date: 2026-12-16 (date-only; no clock tool available in this session — see `DELEGATION_LOG.md`)
- Question: For this repo's zero-dependency Node fixture (`fixtures/fullstack-todo`), what are the trade-offs if a future LLM summarizer feature were added server-side vs client-side?
- Method: Repo evidence only. No web sources were needed, because the decision hinges on this fixture's own contract and code, not on any specific LLM provider's API. Anything not in the repo is labelled **Assumption**; anything undecided is labelled **Unknown**.
- Scope note: This is a hypothetical future feature. No summarizer exists in the repo today, and this brief changes no implementation code.

## Findings (repo evidence)

### 1. Baseline constraints of the fixture

- Runtime is contractually fixed: "Node.js (v26 available), zero external dependencies, standard library only" — `fixtures/fullstack-todo/CONTRACT.md:4`. The backend imports only `node:http`, `node:fs/promises`, `node:path`, `node:url` — `fixtures/fullstack-todo/backend/server.mjs:1-4`.
- Frontend is a single static page with "no build step, no external assets/CDNs" — `CONTRACT.md:18`; `fixtures/fullstack-todo/frontend/index.html:1-223` is one self-contained HTML file.
- Contract discipline: the frontend "Must not reference uncontracted endpoints" (`CONTRACT.md:22`), and the established endpoints are only health/todos/toggle (`CONTRACT.md:9-13`). Any summarizer endpoint (server-side) or external LLM URL (client-side) therefore requires a contract amendment first, whichever side is chosen.
- Todos are in-memory only: seeded as `[{ id: 1, title: 'Buy milk', done: false }]` at `server.mjs:9`, mutated in process; there is no persistence layer.

### 2. Server-side placement — evidence

- The server already owns the data: `GET /api/todos` returns the in-memory array (`server.mjs:117-120`), so a server-side summarizer can read todo state directly in-process, with no extra client round-trip and no need for the client to upload the list.
- Request-size discipline already exists and would bound any client-supplied summarizer input: `MAX_BODY_BYTES = 64 * 1024` (`server.mjs:20`), enforced in `readBody` (`server.mjs:22-47`) with a `413 {"error":"payload too large"}` response (`server.mjs:54-56`). A summarizer that accepts free text is thus capped at 64 KiB unless the cap policy is revisited; a summarizer over server-held todos is not subject to this cap.
- The server has **no authentication or rate limiting**: `handleRequest` (`server.mjs:81-161`) routes every request unconditionally — no credential, session, or quota check appears anywhere in the file. Exposure is limited only by binding to loopback: `server.listen(port, "127.0.0.1", ...)` (`server.mjs:182`).
- Error shape is uniform JSON without stack traces (`CONTRACT.md:14`; `server.mjs:154-160`, `163-168`, `170-175`), including a generic `500 {"error":"internal error"}` — a summarizer would need to map provider failures/timeouts into this shape rather than leaking upstream errors.
- The same server also serves the frontend page (`GET /` reads `frontend/index.html`, `server.mjs:95-110`), so a same-origin summarizer API fits the existing single-process, single-origin architecture with no CORS surface of its own.

### 3. Client-side placement — evidence

- The frontend already fetches same-origin data: `fetch("/api/todos", ...)` (`index.html:127`), toggle (`index.html:157`), and create (`index.html:194`) are all relative same-origin calls, matching the contract's preferred same-origin option (`CONTRACT.md:19`). A client-side summarizer calling an external LLM would be the first cross-origin/external call in the page, breaking the "no external assets/CDNs" posture (`CONTRACT.md:18`) unless the contract is amended.
- The page is served verbatim to any client that requests it (`server.mjs:95-101` sends the raw file). Therefore anything embedded in `index.html` — including any LLM API credential placed there for a client-side call — would be visible to every viewer of the page. This is the decisive constraint against client-side calls with a shared key.
- The client already receives the full todo list (`loadTodos`, `index.html:121-152`) and renders titles via `textContent` (`index.html:81`), so a purely local, deterministic summarizer (e.g. counting/grouping done vs open items) needs no new network call at all — but that would not be an LLM summarizer.
- Frontend error/status handling (`index.html:51-64`, `145-151`, `172-181`) could surface a summarizer loading/error state, but an LLM call's latency and failure modes (Assumption, below) are much larger than the current todos fetch it was designed for.

### 4. Trade-off comparison

| Dimension | Server-side | Client-side |
|---|---|---|
| Credential secrecy | Key can live only on the server process, never sent to browsers (fits `server.mjs` single-process design). | A shared key embedded in `index.html` is served verbatim (`server.mjs:95-101`) — effectively public. Only per-user/BYO keys avoid this. |
| Contract fit | New endpoint must be added to `CONTRACT.md` (currently lines 9–13); then frontend may call it same-origin like existing fetches (`index.html:127,157,194`). | Direct external LLM URL violates the spirit of "no external assets/CDNs" (`CONTRACT.md:18`) and the uncontracted-endpoint rule (`CONTRACT.md:22`) until amended; CORS depends on the provider (Assumption). |
| Data flow / payload cap | Reads in-memory todos directly (`server.mjs:9,117-120`); client sends little/nothing. Avoids the 64 KiB cap (`server.mjs:20`). | Client already holds the list (`index.html:127-143`); uploading it for summarization hits the 64 KiB cap (`server.mjs:20,54-56`) if routed via this server, or leaves the machine entirely if sent straight to a provider. |
| Abuse / cost control | Central place to add auth + rate limiting — but **none exists today** (`server.mjs:81-161`), so an unauthenticated expensive endpoint would be open to anyone who can reach the port; loopback bind (`server.mjs:182`) limits this to local callers today. | Each browser bears/controls its own usage only if users supply their own keys; a shared embedded key (see above) lets anyone spend the owner's quota. |
| Latency / UX | Server must wait on the provider before responding; frontend would need a new loading state (patterns exist at `index.html:126,156,193`). Long calls have no timeout handling in the current server (Assumption: provider latency). | Same provider latency, plus browser-to-provider connection; but a purely local summarizer is instant and offline-capable. |
| Zero-dependency fit | Keeps frontend zero-build/no-CDN (`CONTRACT.md:18`); backend stays stdlib-only only if the provider call can be made with built-in facilities (Assumption — see Unknowns). | A local summarizer keeps everything zero-dependency trivially; a remote LLM call from the browser needs no SDK either, but needs key + CORS handling. |
| Prompt-injection surface (both) | Todo titles are arbitrary user input, only trimmed (`server.mjs:71-76`); if titles are fed to an LLM, they are untrusted text in either placement. Server-side gives one place to frame/sanitize instructions. | Same untrusted titles (`index.html:81`); sanitization would be duplicated per client. |

### 5. Assumptions (not in repo — labelled, unverified)

- **A1.** The future "LLM summarizer" calls a hosted provider requiring a secret API key and per-call billing. No provider, SDK, or credential handling exists in the repo. (If instead it meant a local model or a non-LLM summarizer, several conclusions change — see Unknowns.)
- **A2.** Hosted LLM calls take materially longer and cost more per invocation than the current local JSON endpoints, and can fail/time out independently. No latency/cost figures are in the repo.
- **A3.** Node v26's built-in HTTP client facilities are sufficient to call a provider without external dependencies. The repo itself only uses `node:http` server APIs (`server.mjs:1`); client-side fetch availability in the server runtime was not verified in this task (no shell/runtime checks permitted).
- **A4.** A browser-direct provider call may require provider-side CORS permission for the page's origin; the repo contains no CORS configuration (the page is same-origin, `index.html:127`).
- **A5.** Todo titles should be treated as private user data; the repo has no privacy/retention policy. Sending summaries' source text to a third-party provider is a data-disclosure decision not addressed anywhere in the fixture.

### 6. Recommendation

**Add the summarizer server-side, as a new contracted endpoint** (e.g. `POST /api/todos/summary` or a GET equivalent — exact shape for the contract amendment), for these repo-grounded reasons:

1. It is the only placement that keeps a provider credential out of the browser: the frontend file is served verbatim to all comers (`server.mjs:95-101`; `index.html` is the whole client), so any embedded key would be public.
2. It fits the existing architecture: the server already holds the todo state in memory (`server.mjs:9,117-120`), already enforces a uniform JSON error shape (`server.mjs:14-18,154-160`), and the client already speaks same-origin relative fetches (`index.html:127,157,194`) — no CORS, no new origin, no CDN.
3. It preserves the zero-dependency frontend (`CONTRACT.md:18`) and concentrates provider-calling, timeout, and prompt-framing logic in one stdlib-only backend.

Conditions that must be addressed *before* exposing it beyond a local demo (all gaps observed in current code):

- **Auth/rate limiting:** none exists today (`server.mjs:81-161`). An expensive endpoint cannot ship unauthenticated beyond loopback (`server.mjs:182` binds `127.0.0.1` today — keep that constraint or add auth first).
- **Contract amendment:** add the endpoint to `CONTRACT.md` before the frontend references it (`CONTRACT.md:9-13,22`).
- **Timeouts/upstream errors:** map provider failures to the existing `{"error": ...}` JSON shape with no stack traces (`CONTRACT.md:14`; `server.mjs:154-160`); the current code has no upstream-call timeout pattern to copy.
- **Payload scope:** summarize server-held todos rather than accepting arbitrary client text, so the 64 KiB body cap (`server.mjs:20`) is not a correctness limit; if client text is accepted, budget prompt size explicitly.
- **Credential handling:** keep the key server-side only (environment/secret store — no existing pattern in this repo to follow; see Unknowns).

Client-side is acceptable only in two narrower cases: (a) a purely local, deterministic summarizer over data the page already has (`index.html:127-143`) — no LLM, no key, no contract change beyond UI; or (b) an explicit bring-your-own-key demo where each user supplies their own provider credential in their browser — never a shared embedded key.

### 7. Unknowns

- Which provider/model, pricing, latency, rate limits, context limits, and data-retention terms apply (A1/A2/A5) — no web check was needed for this repo-grounded trade-off, and none was performed.
- Whether Node v26 stdlib alone suffices for the chosen provider call (streaming, retries) without breaking the zero-dependency rule (`CONTRACT.md:4`) — runtime not verified in this session (Assumption A3).
- The intended auth/user model: the fixture is single-user, in-memory, unauthenticated (`server.mjs:9,81-161,182`); multi-user summarization/privacy expectations are undefined.
- Cache/invalidation policy: summaries would stale on add/toggle (`server.mjs:76,146`) and on restart (in-memory state, `server.mjs:9`); recompute-vs-cache is undecided.
- UX contract for summaries: streaming vs single JSON response, and how the existing loading/error UI (`index.html:32-33,51-64`) should present partial/failed summaries.
- Whether "summarizer" input is only titles/done flags, or full detail — the fixture's data model has only `{id,title,done}` (`CONTRACT.md:10-12`).

### 8. Sources

1. `fixtures/fullstack-todo/CONTRACT.md` — runtime/ownership rules (lines 3–4), endpoint contract (lines 9–14), frontend constraints (lines 18–22).
2. `fixtures/fullstack-todo/backend/server.mjs` — stdlib-only imports (1–4), in-memory todos (9), body cap 64 KiB + 413 (20, 22–56), unauthenticated routing (81–161), no-stack-trace errors (154–175), loopback bind (182), verbatim frontend serving (95–101).
3. `fixtures/fullstack-todo/frontend/index.html` — single-file page (1–223), same-origin fetches (127, 157, 194), `textContent` rendering (81), loading/error UI patterns (32–33, 51–64).

No external/web sources consulted: the task states repo evidence suffices otherwise, and every provider-specific fact above is explicitly labelled Assumption/Unknown rather than cited.
