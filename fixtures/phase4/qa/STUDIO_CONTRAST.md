# QA Lead — Phase 7 Studio Contrast (STUDIO_CONTRAST, critique M-5/D-5)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only)
- Status: **FINALIZED (FULL BRIEF SET incl. M3) 2026-12-16** — Factory Director
  executed `python tests/contrast_check_studio.py` (**exit 0**) three times:
  original pair set (24 PASS, §2), Step-10 extension + token fixes
  (**42 PASS**, §6 snapshot; marketing 20, dashboard 22), and the
  confirmation-review M3 extension (**50 PASS, 0 FAIL,
  0 MISSING-OR-UNPARSEABLE**, §6c; marketing 24 PASS, dashboard 26 PASS;
  dark = inherited light tokens in both fixtures — neither fixture has a
  dark block). **The 24 and 42 counts remain accurate pre-extension snapshots
  for their pair sets; 50 is now the full-set total.** Ratios below are
  director-run values relayed to QA (QA did **not** execute the script —
  post-H1 shell denial — and estimated no ratio). **Verdict: full
  brief-mandated pair set PASS at the measurement level (50/50)** — min text
  = amber-on-accent-soft 5.01 (marketing) / 5.08 (dashboard); min
  border-strong 3.40 / 3.69. Rendered-browser computed-style confirmation
  remains **NOT_TESTED** (§5).
- Script: `tests/contrast_check_studio.py` (stdlib only: `re`, `sys`,
  `pathlib`; reuses the parse/luminance/verdict approach of
  `tests/contrast_check.py`).
- Sources (read by QA before writing pairs):
  `fixtures/design-studio/marketing/styles.css`,
  `fixtures/design-studio/dashboard/styles.css`.

## 1. Method

- Parse the light `:root { ... }` custom-property block from each stylesheet
  (brace-matched; a nested dark `@media (prefers-color-scheme: dark)` `:root`
  is excluded from the light extraction, as in `contrast_check.py`).
- Dark scheme: `@media (prefers-color-scheme: dark)` `:root` overrides if
  present, otherwise effective dark = light tokens (CSS cascade fallback),
  noted per fixture and per line (`inherited from light: ...`).
  **Neither studio stylesheet currently has a dark block** (grep for
  `prefers-color-scheme` across `fixtures/design-studio/`: no match; the only
  `color-scheme` hit is dashboard `color-scheme: light;` at styles.css:24), so
  on the director run both dark sections reported the light values as
  inherited. That is the honest shape, not a script defect.
- WCAG 2.x relative luminance (`0.03928` knee, `((c+0.055)/1.055)^2.4`,
  `0.2126/0.7152/0.0722`); verdict computed on the **unrounded** ratio,
  printed ratio rounded to 2dp.
- Thresholds: **≥ 4.5** normal text (text/muted/danger/success/button),
  **≥ 3.0** focus indicator (`focus-on-background`, kind `focus/large`).
- Pairs are derived from token names **actually present** in each file
  (candidate lists, first match wins). A pair whose tokens are all absent
  prints `MISSING` (counted in the `MISSING-OR-UNPARSEABLE` bucket) — never
  silently skipped.
- Alpha discipline (carried over, Step-10 L3): an 8-digit `#rrggbbaa` token
  prints `UNPARSEABLE ... (alpha not silently dropped/composited)` with
  `verdict=MISSING`. No 8-digit hex token exists in either studio `:root` at
  time of writing (all colour tokens read as `#RRGGBB`; verified by QA read).
- Literal hex: where the stylesheet hard-codes the colour instead of a token
  (primary-button text `#FFFFFF` on `--accent` in both fixtures), the pair
  lists the literal as first candidate and prints it as `literal #FFFFFF`.
- Exit code: **0 whenever the report prints**, including FAIL / MISSING /
  UNPARSEABLE / ERROR lines (header warning in the script, per L3). Gate only
  by parsing stdout (`summary:` lines), never by exit code alone. A fixture
  that cannot be read prints `ERROR` in its section; the other fixture still
  reports; exit remains 0.

## 2. Results — Director Run (FINALIZED 2026-12-16)

Attribution: Factory Director executed `python tests/contrast_check_studio.py`
from repo root, **exit 0**, and relayed the per-fixture results to QA; QA
transcribed them into the tables below. QA executed no shell command
(post-H1) and computed/estimated no ratio.

- Marketing: **12 PASS** — text 15.59, muted 5.89, danger 6.90, success 6.15,
  focus 8.81, button 9.27.
- Dashboard: **12 PASS** — text 14.65, muted 5.54, danger 7.26, success 6.48,
  focus 8.28, button 9.27.
- Grand summary: **24 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE** *(original-six
  snapshot; corrected/superseded as the full-set total by §6's 42
  pre-extension count, and by the §6c M3 extension finalized at 50)*.
- Dark scheme in both fixtures = **inherited light tokens** (no
  `prefers-color-scheme: dark` block exists in either fixture), so each dark
  measurement repeats its light ratio; the per-fixture 12 PASS counts are
  6 pairs × 2 schemes with that inheritance, honestly labelled, not
  independent dark-token measurements.

Hex values are QA's static read of the CSS (cross-check columns); the parsed
hex in the director run matched them (no FAIL/MISSING/UNPARSEABLE lines).

### 2a. Marketing — `fixtures/design-studio/marketing/styles.css`

Token grounding: `:root` lines 3–18; body background `--paper` / text `--ink`
(lines 44–45); `.btn-primary` background `--accent`, text `#FFFFFF`
(lines 183–187); `.form-error` colour `--danger` (line 793) and
`.form-success` colour `--success` (line 801) on the page (`--paper`)
background; `:focus-visible` outline uses `--accent` (line 61) whose value
equals the `--focus` token (line 17).

| Pair | fg (token/literal) | fg hex (static read) | bg (token) | bg hex (static read) | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| text-on-background | `--ink` | `#16202E` (l.6) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | 15.59 PASS>=4.5 |
| muted-text-on-background | `--muted` | `#52627A` (l.8) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | 5.89 PASS>=4.5 |
| danger-on-background | `--danger` | `#A4262C` (l.16) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | 6.90 PASS>=4.5 |
| success-on-background | `--success` | `#256B3A` (l.15) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | 6.15 PASS>=4.5 |
| focus-on-background | `--focus` | `#0E4D64` (l.17) | `--paper` | `#FBF9F4` (l.4) | ≥3.0 focus/large | 8.81 PASS>=3.0 |
| button-text-on-primary | literal `#FFFFFF` | `#FFFFFF` (l.185) | `--accent` | `#0E4D64` (l.9) | ≥4.5 normal text | 9.27 PASS>=4.5 |

### 2b. Dashboard — `fixtures/design-studio/dashboard/styles.css`

Token grounding: `:root` lines 2–25; body background `--paper` / text `--ink`
(lines 33–34); `.button-primary` background `--accent`, text `#FFFFFF`
(line 233); `.error-panel` background `--surface` with `.error-title` colour
`--bad` (lines 439–445) — hence danger bg is `--surface`, not `--paper`;
`.kpi-strip` background `--surface` with `.delta-up` colour `--good`
(lines 264, 288) — hence success bg is `--surface`; `:focus-visible` outline
`--focus` (line 64).

| Pair | fg (token/literal) | fg hex (static read) | bg (token) | bg hex (static read) | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| text-on-background | `--ink` | `#16202E` (l.5) | `--paper` | `#F4F2EC` (l.3) | ≥4.5 normal text | 14.65 PASS>=4.5 |
| muted-text-on-background | `--muted` | `#52627A` (l.7) | `--paper` | `#F4F2EC` (l.3) | ≥4.5 normal text | 5.54 PASS>=4.5 |
| danger-on-background | `--bad` | `#A4262C` (l.17) | `--surface` | `#FFFFFF` (l.4) | ≥4.5 normal text | 7.26 PASS>=4.5 |
| success-on-background | `--good` | `#256B3A` (l.16) | `--surface` | `#FFFFFF` (l.4) | ≥4.5 normal text | 6.48 PASS>=4.5 |
| focus-on-background | `--focus` | `#0E4D64` (l.19) | `--paper` | `#F4F2EC` (l.3) | ≥3.0 focus/large | 8.28 PASS>=3.0 |
| button-text-on-primary | literal `#FFFFFF` | `#FFFFFF` (l.233) | `--accent` | `#0E4D64` (l.8) | ≥4.5 normal text | 9.27 PASS>=4.5 |

Note the per-fixture token-name differences the candidate lists absorb:
dashboard danger/success tokens are `--bad`/`--good` (no `--danger`/`--success`
tokens exist there), and its danger/success backgrounds are `--surface`
(panel fills) rather than `--paper`.

### Verdict

**All measured studio pairs PASS at the measurement level (director run,
exit 0): 24 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE** *(original-six
pre-extension snapshot — the corrected full count after the Step-10
extension is 42 (§6 pre-M3 snapshot; full total now 50 incl. §6c))* —
marketing 12 PASS and dashboard 12 PASS, each counting light plus
dark-by-inheritance (no dark block in either fixture, so dark ratios repeat
the light values above).
The minimum normal-text ratio measured is **5.54** (dashboard muted-text),
above the ≥4.5 threshold; focus ratios (8.81 marketing, 8.28 dashboard) pass
≥3.0. Rendered-browser computed-style confirmation remains **NOT_TESTED**
(§5) and is not claimed by this verdict, which covers token-computed ratios
only. *(Scope: this §2 verdict covers the original six pairs per fixture;
the final full-set verdict after the Step-10 extension is in §6.)*

## 3. Tokens present but intentionally not paired

Read from both `:root` blocks; excluded with reasons (not silently dropped —
recorded here so the director can challenge the scope):

- `--ink-2` (both fixtures): secondary text colour. Not paired separately;
  the dispatched muted category is measured via the dedicated `--muted`
  token. (If the gate wants secondary text measured too, add
  `secondary-text-on-background` `--ink-2`/`--paper` ≥4.5 in a follow-up.)
- `--accent-strong`, `--accent-soft` (both): hover-state / soft-fill colours,
  not a dispatched text/focus/button category.
- `--line`, `--line-strong` (both): decorative dividers and functional
  borders; no border pair was in the dispatched studio set (text/muted/
  danger/focus/button). Recorded as a scope limit, not measured.
- `--amber` (both): accent/marker colour (marketing `.rec-label`, margin
  markers); not in the dispatched categories. Note dashboard defines
  `--amber` (l.18) with no obvious text usage found by QA read.
- Dashboard-only `--sidebar-ink`, `--sidebar-secondary`, `--sidebar-hover`,
  `--row-hover`, `--skeleton`: sidebar/hover/skeleton fills; sidebar text is
  literal `#FFFFFF` on `--sidebar-ink` (styles.css:91–99) — same hex pair
  shape as the button pair but not in the dispatched categories.
- Placeholder: **no `::placeholder` rule in either stylesheet** (grep:
  no matches in `fixtures/design-studio/`), so no placeholder pair is
  defined; a placeholder pair would be pure MISSING noise here, unlike the
  todo fixture where a placeholder rule exists.
- Marketing-only `--surface` is used as a card fill (note sheet, FAQ panel)
  but body text sits on `--paper`; `text-on-surface` is not paired (see
  `--ink-2` note). Dashboard `--surface` *is* paired, as the danger/success
  panel background above.

## 4. Director runbook & expected output shape

Run from repo root:

```
python tests/contrast_check_studio.py
```

Actual director run (2026-12-16, exit 0) matched this shape; results are
transcribed in §2 (QA prediction from static read, now confirmed —
**NOT_EXECUTED-BY-QA**):

- Header line, then per fixture: `=== fixture: marketing … ===` /
  `=== fixture: dashboard … ===` section, `NOTE […no @media (prefers-color-scheme: dark)…]`,
  sorted light token list, `dark @media overrides: (none)`.
- 24 pair lines total for that original run (2 fixtures × 2 schemes × 6 pairs;
  pre-extension snapshot — extended checker emitted 42 lines pre-M3 (§6)
  and 50 lines on the M3 rerun (§6c, director-confirmed)), each
  `[light|dark] <pair> fg=<hex> (<token>) bg=<hex> (<token>) ratio=<2dp> PASS>=<thr>|FAIL>=<thr> (<kind>)`;
  dark lines carry `(inherited from light: …)` since there is no dark block.
- Per-fixture `fixture summary:` lines and one grand `summary:` line.
- Exit code 0 regardless of FAIL/MISSING counts (verdicts in stdout only).

QA has **not** run the script. On the director follow-up, QA transcribed the
director-relayed ratios/verdicts into §2 (all pairs PASS — see Verdict after
the §2 tables) and closed this report (same pattern as `CONTRAST_AC09.md`
§4/§4b finalization).

## 5. Limits / NOT_TESTED

- Rendered-browser computed-style confirmation (actual painted fg/bg pairs,
  hover/focus states, sidebar white-on-`--sidebar-ink`) is NOT_TESTED by
  this script — it measures token pairs as defined in §2 + §6 + §6c only.
  *(Supersession note: the white-on-`--sidebar-ink` pair was defined in §6c
  as an M3 brief-exact pair and is now measured (director rerun PASS, §6c);
  rendered confirmation remains NOT_TESTED regardless.)*
- **Superseded:** any earlier NOT_TESTED scope for `--line-strong` border or
  `--ink-2` secondary-text contrast (§3 historical record; §5 at first
  writing) no longer applies — both **are** measured in the §6 extension
  (director rerun PASS, token-computed). `--line` (non-strong divider)
  contrast remains NOT_TESTED. Rendered confirmation of any pair remains
  NOT_TESTED.
- Dark-scheme measurement is effectively light-token fallback until/unless
  either fixture gains a `@media (prefers-color-scheme: dark)` block; the
  script will pick such a block up automatically on rerun.

## 6. Step-10 extension (H2) — FINALIZED (PRE-EXTENSION SNAPSHOT) from Director Rerun (2026-12-16)

- Date: 2026-12-16. `tests/contrast_check_studio.py` extended by QA (appended
  after the original six pairs per fixture, same candidate-token / MISSING /
  alpha / exit-0 discipline). **NOT_EXECUTED-BY-QA** — Factory Director reran
  `python tests/contrast_check_studio.py` (**exit 0**, twice: initial extended
  run exposing FAILs below, then after token fixes). Ratios/verdicts below are
  transcribed from the director-relayed rerun key lines + summaries; QA
  estimated none. This supersedes the §3 exclusions for `--ink-2`,
  `--line-strong`, `--amber`, `--accent-soft` (as bg), `--accent` (as fg),
  and `--sidebar-secondary`/`--sidebar-ink`, which are now paired below;
  §3 text remains as the historical scope record. The §2 Verdict covers the
  original six pairs only; the full-set final verdict is at the end of §6.
- Dashboard `--good`/`--bad` on `--surface`: tokens present and **already
  paired** in §2b (`success-on-background` 6.48 PASS, `danger-on-background`
  7.26 PASS from the director run) — no duplicate pairs added.
- Rerun shape confirmed (pre-M3-extension snapshot): 42 pair lines
  (marketing 10 pairs × 2 schemes = 20 PASS; dashboard 11 pairs × 2 schemes
  = 22 PASS), grand `summary: 42 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`,
  exit 0. **These 42 counts are the pre-extension snapshot** — superseded as
  the full-set total by the §6c M3 extension rerun (50 pair lines,
  marketing 12×2=24, dashboard 13×2=26; director-confirmed, §6c).
- Hex-table hygiene (confirmation-review M1): the §6a/§6b tables show
  **current post-fix** token hex only. Pre-fix hex values appear **only**
  inside the defect→fix record in this §6 preamble — there is no stale
  pre-fix results table.
- **Defect → fix record (initial extended run → token fixes → rerun PASS):**
  initial FAILs relayed by the director — amber **4.31** (FAIL vs ≥4.5) and
  line-strong **2.81 / 2.64** (FAIL vs ≥3.0, marketing/dashboard). Token fixes
  in the fixture CSS (verified by QA grep of current `:root` values):
  `--amber #9A6206 → #8C5905` (marketing, l.14) / `#8B5805` (dashboard, l.18);
  `--line-strong #8A9A8F → #7C8B81` (marketing, l.13) / `#738077`
  (dashboard, l.12). Rerun then measured amber 5.01 / 5.08 PASS and
  border-strong 3.40 / 3.69 PASS (tables below). QA changed no product tokens;
  fixes were fixture-side, measurement is this checker.

### 6a. Marketing — new pairs

Grounding: `.rec-label` colour `--amber` (styles.css:642) inside the
Recommended pricing row on `--accent-soft` (line 635); `--ink-2` secondary
text (e.g. lines 267, 321); links `--accent` (line 57); functional borders
`--line-strong` (e.g. lines 296, 756, 835).

| Pair | fg (token) | fg hex (static read) | bg (token) | bg hex (static read) | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| amber-on-accent-soft | `--amber` | `#8C5905` (l.14, fixed) | `--accent-soft` | `#E3EEF0` (l.11) | ≥4.5 normal text | 5.01 PASS>=4.5 |
| secondary-text-on-background | `--ink-2` | `#3D4A5C` (l.7) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | PASS>=4.5 (fixture summary 20 PASS/0 FAIL; individual ratio not relayed — not estimated) |
| accent-on-background | `--accent` | `#0E4D64` (l.9) | `--paper` | `#FBF9F4` (l.4) | ≥3.0 UI component | PASS>=3.0 (fixture summary 20 PASS/0 FAIL; individual ratio not relayed — not estimated) |
| border-strong-on-background | `--line-strong` | `#7C8B81` (l.13, fixed) | `--paper` | `#FBF9F4` (l.4) | ≥3.0 border/large | 3.40 PASS>=3.0 |

### 6b. Dashboard — new pairs

Grounding: `--ink-2` (e.g. styles.css:189, 206, 479); accent links/UI
(e.g. line 382); `--line-strong` borders (e.g. lines 196, 246, 265);
`--sidebar-secondary` text/border on the `--sidebar-ink` sidebar ground
(lines 114, 122, 161). `--amber`/`--accent-soft` tokens are present in the
dashboard `:root` (lines 18/10) although QA found no `--amber` usage rule
in the dashboard stylesheet — the pair measures the token pair as
dispatched and is recorded here honestly rather than dropped.

| Pair | fg (token) | fg hex (static read) | bg (token) | bg hex (static read) | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| amber-on-accent-soft | `--amber` | `#8B5805` (l.18, fixed) | `--accent-soft` | `#E3EEF0` (l.10) | ≥4.5 normal text | 5.08 PASS>=4.5 |
| secondary-text-on-background | `--ink-2` | `#3D4A5C` (l.6) | `--paper` | `#F4F2EC` (l.3) | ≥4.5 normal text | PASS>=4.5 (fixture summary 22 PASS/0 FAIL; individual ratio not relayed — not estimated) |
| accent-on-background | `--accent` | `#0E4D64` (l.8) | `--paper` | `#F4F2EC` (l.3) | ≥3.0 UI component | PASS>=3.0 (fixture summary 22 PASS/0 FAIL; individual ratio not relayed — not estimated) |
| border-strong-on-background | `--line-strong` | `#738077` (l.12, fixed) | `--paper` | `#F4F2EC` (l.3) | ≥3.0 border/large | 3.69 PASS>=3.0 |
| sidebar-secondary-on-sidebar-ink | `--sidebar-secondary` | `#C7D2DC` (l.14) | `--sidebar-ink` | `#16202E` (l.13) | ≥4.5 normal text | 10.69 PASS>=4.5 |

### 6c. Confirmation-review M3 brief-exact pairs — FINALIZED from Director Rerun (2026-12-16)

Appended by QA to `tests/contrast_check_studio.py` after the H2 extension
pairs (same candidate-token / MISSING / alpha / exit-0 discipline;
**NOT_EXECUTED-BY-QA**, post-H1). Attribution: Factory Director reran
`python tests/contrast_check_studio.py` (**exit 0**, grand summary
**50 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE**; marketing 24 PASS,
dashboard 26 PASS) and relayed the verbatim new-pair lines below; QA
transcribed them and estimated no ratio. Dark lines repeat the inherited
light values at the same ratios (director-confirmed; no dark block).

Verbatim new-pair lines as relayed by the director:

```
[light] ink-on-accent-soft fg=#16202E bg=#E3EEF0 ratio=13.87 PASS>=4.5
[light] amber-on-paper fg=#8C5905 bg=#FBF9F4 ratio=5.63 PASS>=4.5
[light] white-on-sidebar-ink fg=#FFFFFF bg=#16202E ratio=16.40 PASS>=4.5
[light] amber-on-surface fg=#8B5805 bg=#FFFFFF ratio=6.01 PASS>=4.5
```

Marketing (`fixtures/design-studio/marketing/styles.css`):

| Pair | fg (token/literal) | fg hex | bg (token) | bg hex | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| ink-on-accent-soft | `--ink` | `#16202E` (l.6) | `--accent-soft` | `#E3EEF0` (l.11) | ≥4.5 normal text | 13.87 PASS>=4.5 |
| amber-on-paper | `--amber` | `#8C5905` (l.14) | `--paper` | `#FBF9F4` (l.4) | ≥4.5 normal text | 5.63 PASS>=4.5 |

(Amber-on-paper is the brief-exact background; it is distinct from the
already-measured `amber-on-accent-soft` in §6a.)

Dashboard (`fixtures/design-studio/dashboard/styles.css`):

| Pair | fg (token/literal) | fg hex | bg (token) | bg hex | Threshold | Ratio / verdict |
|---|---|---|---|---|---|---|
| white-on-sidebar-ink | literal `#FFFFFF` | `#FFFFFF` (sidebar text, styles.css:91–99 per §3) | `--sidebar-ink` | `#16202E` (l.13) | ≥4.5 normal text | 16.40 PASS>=4.5 |
| amber-on-surface | `--amber` | `#8B5805` (l.18) | `--surface` | `#FFFFFF` (l.4) | ≥4.5 normal text | 6.01 PASS>=4.5 |

(Amber-on-surface is the brief-exact background; distinct from
`amber-on-accent-soft` in §6b. Rerun confirmed 50 pair lines — marketing
12 pairs × 2 schemes = 24 PASS, dashboard 13 pairs × 2 = 26 PASS, exit 0 —
superseding the 42 pre-extension snapshot as the full-set total; see the
final verdict below.)

### Final verdict (full brief-mandated pair set, incl. M3)

**Full brief-mandated pair set PASS at the measurement level — 50/50
(director rerun, exit 0): marketing 24 PASS / 0 FAIL, dashboard 26 PASS /
0 FAIL, grand `50 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`.** This supersedes
the 42/42 pre-M3 snapshot above as the full-set total (the 42 remains the
accurate count for the pre-M3 pair set). Coverage: the original six pairs
per fixture (§2), the Step-10 extension pairs (§6a/§6b: amber-on-accent-soft,
secondary-text, accent-on-background, border-strong-on-background, dashboard
sidebar-secondary), and the confirmation-review M3 brief-exact pairs (§6c:
marketing ink-on-accent-soft 13.87 and amber-on-paper 5.63; dashboard
white-on-sidebar-ink 16.40 and amber-on-surface 6.01) — each in light and
dark-by-inheritance (no dark block in either fixture). Minimums as relayed:
text-category minimum remains amber-on-accent-soft — **5.01 marketing /
5.08 dashboard** (≥4.5; the M3 amber variants measure higher at 5.63/6.01);
border minimum — **3.40 marketing / 3.69 dashboard** (≥3.0). The initial
extended-run FAILs (amber 4.31; line-strong 2.81/2.64) and the token fixes
recorded at the head of §6 are the defect→fix record behind these PASSes.
**Rendered-browser computed-style confirmation remains NOT_TESTED** (§5) and
is not claimed; this verdict covers token-computed ratios only.
