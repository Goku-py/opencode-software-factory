# AC-09 Contrast Measurement — Phase 5 Functional Test (closes Phase 4 F2 gap)

- Role: qa-lead (Batch A), subagent only — no orchestration authority
- Date: 2026-12-16 (date-only; no clock in this session)
- Status: **FINALIZED 2026-12-16 (Step-10 M2/L3 cure complete)** — director run 1
  (original five pairs): exit 0, 10 PASS (§4). Director rerun of the extended
  checker (`python tests/contrast_check.py`): exit 0, summary
  `14 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE` (§4b). **Full-scope AC-09 pair set
  (7 pairs × 2 schemes): PASS at the token-measurement level** — AC-09
  measured-contrast criterion **MET** (computed from CSS tokens, both schemes,
  incl. Step-10 border ≥3:1 and placeholder ≥4.5:1). Rendered-browser
  computed-style confirmation remains **NOT_TESTED** (§5). QA executed no shell
  command (post-H1 restriction, §5) and did **not** run either version of the
  script; all ratios are director-run values transcribed verbatim.
- Closes gap: Phase 4 QA report §5 item 3 (`fixtures/phase4/qa/QA_REPORT.md:133-138`)
  recorded rendered/frontend contrast (AC-09) as NOT_TESTED. Acceptance criterion:
  `fixtures/phase4/design/DESIGN.md:193` (AC-09) — "Contrast tool/measurement for token
  pairs in §2.3, both schemes"; text/muted/danger ≥ 4.5:1, borders/focus ≥ 3:1,
  in **both** schemes.
- Skill applied: `diagnosing-bugs` (loaded via skill tool before writing; see
  `DELEGATION_LOG.md` Phase 5 section). Applied here as: reproduce-the-gap from
  recorded baseline (§1), ranked measurement hypothesis instead of assumed PASS (§4),
  regression protection = read-only product code, new test is additive (§5).
- Owned trees written: `tests/contrast_check.py`, `fixtures/phase4/qa/CONTRAST_AC09.md`,
  `fixtures/phase4/qa/DELEGATION_LOG.md` (append). No product code edited.

## 1. Baseline (observed before writing the test)

Source file: `fixtures/fullstack-todo/frontend/index.html`, `<style>` at lines 7–77.

- Light `:root` tokens (lines 8–21), colour tokens observed by direct read:
  `--color-bg: #ffffff`, `--color-surface: #ffffff`, `--color-surface-hover: #f0f0f0`,
  `--color-text: #1a1a1a`, `--color-text-muted: #595959`, `--color-border: #767676`,
  `--color-primary: #1a56db`, `--color-primary-hover: #1448b3`,
  `--color-on-primary: #ffffff`, `--color-danger: #b00020`, `--color-focus: #1a56db`.
- Dark overrides inside `@media (prefers-color-scheme: dark)` `:root` (lines 22–29):
  `--color-bg: #121212`, `--color-surface: #1f1f1f`, `--color-surface-hover: #2c2c2c`,
  `--color-text: #f5f5f5`, `--color-text-muted: #b3b3b3`, `--color-border: #9e9e9e`,
  `--color-primary: #1a56db`, `--color-primary-hover: #1448b3`,
  `--color-on-primary: #ffffff`, `--color-danger: #ff8a80`, `--color-focus: #8ab4f8`.
  Every colour token is overridden in dark; none relies on light inheritance in the
  current file (the script still implements cascade inheritance and would report it).
- Token→usage grounding (static read): `body { color: var(--color-text); background:
  var(--color-bg) }` (line 35); `.title-done` uses `--color-text-muted` (line 55);
  `#add-button { background: var(--color-primary); color: var(--color-on-primary) }`
  (line 65); `:focus-visible { outline: 3px solid var(--color-focus) }` (line 68);
  `.error { color: var(--color-danger) }` (line 69). Step-10 extension grounding:
  text input `background: var(--color-surface)` (line 43) with
  `border: var(--border-width) solid var(--color-border)` (line 44; buttons use
  the same border token, line 62), and
  `::placeholder { color: var(--color-text-muted); opacity: 1 }` (line 67) —
  i.e. placeholder foreground is `--color-text-muted` on `--color-surface`.
- Phase 4 baseline: no measured ratios existed anywhere (DESIGN §2.3/AC-09 required
  measurement; frontend/QA logs left it NOT_TESTED). That unmeasured-AC-09 gap is the
  reproducer; this doc + `tests/contrast_check.py` are the measurement instrument.

## 2. Method (`tests/contrast_check.py`, stdlib only)

1. Read `fixtures/fullstack-todo/frontend/index.html` (path resolved from the script's
   repo root, so cwd does not matter; optional argv[1] override), extract the first
   `<style>` block with `re`.
2. Brace-matched extraction of (a) the light `:root` block (dark span removed first, so
   the nested dark `:root` cannot be mistaken for light) and (b) the `:root` inside
   `@media (prefers-color-scheme: dark)`. Parse `--name: value;` custom properties.
3. Effective dark tokens = light tokens updated by dark overrides (CSS cascade).
4. Pairs are derived from token names actually present: each pair has candidate token
   names (canonical name first, then known aliases); first present wins. A pair with
   no candidate present prints `MISSING`, and a non-`#hex` value prints `UNPARSEABLE`
   — neither is silently skipped.
5. WCAG 2.x math: per channel, `c = v/255`; linearised `c/12.92` if `c <= 0.03928`
   else `((c+0.055)/1.055)^2.4`; luminance `L = 0.2126R + 0.7152G + 0.0722B`;
   ratio `(L_lighter+0.05)/(L_darker+0.05)`. Supports `#rgb`, `#rrggbb`. An
   8-digit `#rrggbbaa` value is **UNPARSEABLE-with-alpha-note** (Step-10 L3 cure):
   alpha is never silently dropped and never implicitly composited against an
   assumed background. (No 8-digit token occurs in the current file.)
6. Output per pair/scheme: pair name, fg/bg hex + token names, ratio rounded to 2dp,
   verdict `PASS>=4.5` / `FAIL>=4.5` (normal text) or `PASS>=3.0` / `FAIL>=3.0`
   (focus/large). Verdict uses the **unrounded** ratio; rounding is display-only.
7. Exit code: `0` whenever the script runs to completion and prints its report —
   including per-pair FAIL/MISSING verdicts (dispatch: verdicts are in the output,
   not the exit code). Unreadable source / missing style prints `ERROR` and also
   exits 0, so the director's stdout transcript is the evidence record either way.
   **Warning (Step-10 L3, also in the script header): do not wire this script as a
   CI gate on exit code alone** — it exits 0 even when stdout contains FAIL /
   MISSING / UNPARSEABLE / ERROR lines; a gate must parse stdout (pair verdict
   lines and the `summary:` line).

## 3. Token pairs checked

| Pair | Foreground token (candidate order) | Background token | Threshold | Kind / basis |
|---|---|---|---|---|
| `text-on-background` | `--color-text` | `--color-bg` | ≥ 4.5 | normal text (body text line 35; also covers h1, whose stricter 4.5 here exceeds AC-09's h1 ≥ 3:1) |
| `muted-text-on-background` | `--color-text-muted`, `--color-muted-text`, `--color-muted` | `--color-bg` | ≥ 4.5 | normal text (`.title-done` line 55; placeholder line 67 uses the same token — see §5 limits) |
| `danger-on-background` | `--color-danger`, `--color-error` | `--color-bg` | ≥ 4.5 | normal text (`.error` text line 69) |
| `focus-on-background` | `--color-focus`, `--color-focus-ring`, `--color-outline` | `--color-bg` | ≥ 3.0 | focus/large (non-text indicator, `:focus-visible` line 68; AC-09 borders/focus ≥ 3:1) |
| `button-text-on-primary` | `--color-on-primary`, `--color-on-primary-text`, `--color-button-text` | `--color-primary` | ≥ 4.5 | normal text (`#add-button` line 65) |
| `border-on-background` *(Step-10 M2)* | `--color-border` | `--color-bg` | ≥ 3.0 | border/large, non-text (input border line 44; button border line 62) |
| `placeholder-on-surface` *(Step-10 M2)* | `--color-text-muted`, `--color-muted-text`, `--color-muted` | `--color-surface` | ≥ 4.5 | normal text, placeholder (`::placeholder` line 67 is `color: var(--color-text-muted); opacity: 1`, on the input whose background is `var(--color-surface)`, line 43) |

Each pair is evaluated in **both** schemes (light `:root` values and effective dark
values) — **14 pair-scheme lines** expected on rerun (7 pairs × 2 schemes; the
first director run covered the original 10), plus header lines listing the tokens
found in each scheme and any inheritance. Scope note: hover tokens
(`--color-primary-hover`, `--color-surface-hover`) remain outside the pair set;
`--color-surface` is now covered as the placeholder background.

## 4. Results — Director Run (FINALIZED 2026-12-16)

Attribution: Factory Director executed the checker fresh-process and relayed the
stdout verbatim to QA; QA transcribed it here on follow-up. QA itself ran no shell
command (§5 item 1).

- Exact command: `python tests/contrast_check.py` (from repo root)
- Exit code: **0** (director-recorded)
- Summary line: `10 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`
- Parsed fg/bg hex values match QA's static read in §1 exactly (all 10 rows);
  no token was missing, renamed, or unparseable in either scheme.

Verbatim stdout as relayed by the director:

```
light :root tokens: --border-width, --color-bg, --color-border, --color-danger, --color-focus, --color-on-primary, --color-primary, --color-primary-hover, --color-surface, --color-surface-hover, --color-text, --color-text-muted, --container-max, --control-min-height, --font-sans, --radius, --space-1, --space-2, --space-3, --space-4, --space-6, --space-8, --target-min, --text-base, --text-muted-size, --text-title
dark @media overrides: --color-bg, --color-border, --color-danger, --color-focus, --color-on-primary, --color-primary, --color-primary-hover, --color-surface, --color-surface-hover, --color-text, --color-text-muted
[light] text-on-background fg=#1a1a1a bg=#ffffff ratio=17.40 PASS>=4.5
[light] muted-text-on-background fg=#595959 bg=#ffffff ratio=7.00 PASS>=4.5
[light] danger-on-background fg=#b00020 bg=#ffffff ratio=7.33 PASS>=4.5
[light] focus-on-background fg=#1a56db bg=#ffffff ratio=6.18 PASS>=3.0
[light] button-text-on-primary fg=#ffffff bg=#1a56db ratio=6.18 PASS>=4.5
[dark] text-on-background fg=#f5f5f5 bg=#121212 ratio=17.18 PASS>=4.5
[dark] muted-text-on-background fg=#b3b3b3 bg=#121212 ratio=8.93 PASS>=4.5
[dark] danger-on-background fg=#ff8a80 bg=#121212 ratio=8.21 PASS>=4.5
[dark] focus-on-background fg=#8ab4f8 bg=#121212 ratio=8.89 PASS>=3.0
[dark] button-text-on-primary fg=#ffffff bg=#1a56db ratio=6.18 PASS>=4.5
summary: 10 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE
```

Transcribed results table (ratios 2dp, thresholds per §3):

| Scheme | Pair | fg hex | bg hex | Ratio (2dp) | Threshold | Verdict |
|---|---|---|---|---|---|---|
| light | text-on-background | `#1a1a1a` (`--color-text`) | `#ffffff` (`--color-bg`) | 17.40 | ≥ 4.5 | PASS>=4.5 |
| light | muted-text-on-background | `#595959` (`--color-text-muted`) | `#ffffff` (`--color-bg`) | 7.00 | ≥ 4.5 | PASS>=4.5 |
| light | danger-on-background | `#b00020` (`--color-danger`) | `#ffffff` (`--color-bg`) | 7.33 | ≥ 4.5 | PASS>=4.5 |
| light | focus-on-background | `#1a56db` (`--color-focus`) | `#ffffff` (`--color-bg`) | 6.18 | ≥ 3.0 | PASS>=3.0 |
| light | button-text-on-primary | `#ffffff` (`--color-on-primary`) | `#1a56db` (`--color-primary`) | 6.18 | ≥ 4.5 | PASS>=4.5 |
| dark | text-on-background | `#f5f5f5` (`--color-text`) | `#121212` (`--color-bg`) | 17.18 | ≥ 4.5 | PASS>=4.5 |
| dark | muted-text-on-background | `#b3b3b3` (`--color-text-muted`) | `#121212` (`--color-bg`) | 8.93 | ≥ 4.5 | PASS>=4.5 |
| dark | danger-on-background | `#ff8a80` (`--color-danger`) | `#121212` (`--color-bg`) | 8.21 | ≥ 4.5 | PASS>=4.5 |
| dark | focus-on-background | `#8ab4f8` (`--color-focus`) | `#121212` (`--color-bg`) | 8.89 | ≥ 3.0 | PASS>=3.0 |
| dark | button-text-on-primary | `#ffffff` (`--color-on-primary`) | `#1a56db` (`--color-primary`) | 6.18 | ≥ 4.5 | PASS>=4.5 |

### AC-09 verdict

**Original five pairs: MET** — contrast ratios measured/computed from the declared
CSS tokens meet AC-09 thresholds in **both** schemes for all five originally
dispatched pairs (normal-text pairs ≥ 4.5:1, focus ≥ 3.0:1; lowest normal-text
margin is button-text-on-primary at 6.18 in both schemes).

**Full-scope AC-09: MET at the measurement level (final, superseding the
interim scope correction).** Step-10 review established that AC-09 as written
(`DESIGN.md:193`) also requires border ≥3:1 and placeholder ≥4.5:1; the extended
checker now measures those pairs (§4b director rerun: exit 0,
`summary: 14 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`). Combined with §4, the
full AC-09 pair set — **7 pairs × 2 schemes = 14 measurements — PASSes** its
thresholds at the token-measurement level. Rendered-browser computed-style
confirmation (actual browser applying the tokens, screenshots/V375/V1280)
remains **NOT_TESTED** — see §5 item 2; it is not claimed here and is not
required for the token-computed AC-09 verdict.

## 4b. Step-10 Extension Pairs — Director Rerun (FINALIZED 2026-12-16)

Script changes (QA, 2026-12-16; QA did **not** run the extended script — shell
denied post-H1, §5): added `border-on-background` and `placeholder-on-surface`
to `PAIRS` (§3); 8-digit `#rrggbbaa` now reports UNPARSEABLE-with-alpha-note
instead of silently dropping alpha; header carries the explicit
do-not-use-as-CI-gate-on-exit-code warning (§2 item 7). MISSING/UNPARSEABLE
discipline is unchanged for the new pairs.

Attribution: Factory Director reran the extended checker fresh-process and
relayed the new-pair lines + summary verbatim to QA; QA transcribed them here.
QA estimated none of the ratios.

- Exact command: `python tests/contrast_check.py` (from repo root)
- Exit code: **0** (director-recorded)
- Summary line (full 7-pair × 2-scheme run): `14 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`
- Parsed fg/bg hex values match QA's static read (§1, lines 17–18 / 24–25) exactly.

Verbatim new-pair lines as relayed by the director:

```
[light] border-on-background fg=#767676 bg=#ffffff ratio=4.54 PASS>=3.0
[light] placeholder-on-surface fg=#595959 bg=#ffffff ratio=7.00 PASS>=4.5
[dark] border-on-background fg=#9e9e9e bg=#121212 ratio=6.99 PASS>=3.0
[dark] placeholder-on-surface fg=#b3b3b3 bg=#1f1f1f ratio=7.86 PASS>=4.5
summary: 14 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE
```

Transcribed results table:

| Scheme | Pair | fg hex | bg hex | Ratio (2dp) | Threshold | Verdict |
|---|---|---|---|---|---|---|
| light | border-on-background | `#767676` (`--color-border`) | `#ffffff` (`--color-bg`) | 4.54 | ≥ 3.0 | PASS>=3.0 |
| light | placeholder-on-surface | `#595959` (`--color-text-muted`) | `#ffffff` (`--color-surface`) | 7.00 | ≥ 4.5 | PASS>=4.5 |
| dark | border-on-background | `#9e9e9e` (`--color-border`) | `#121212` (`--color-bg`) | 6.99 | ≥ 3.0 | PASS>=3.0 |
| dark | placeholder-on-surface | `#b3b3b3` (`--color-text-muted`) | `#1f1f1f` (`--color-surface`) | 7.86 | ≥ 4.5 | PASS>=4.5 |

All four extension measurements PASS. Combined with §4, the full AC-09 pair
set (7 pairs × 2 schemes) PASSes at the measurement level — see the final
verdict in §4. Rendered-browser computed-style confirmation remains
**NOT_TESTED** (§5 item 2).

## 5. Limits / NOT_TESTED (explicit)

1. **Execution by QA: NOT_TESTED (by design); by director: DONE.** QA's shell is
   restricted (`node --check *` only for this role post-H1; executing
   `python tests/*` is denied — self-authored scripts run via shell would be a
   transitive-execution escape). QA did **not** attempt to run
   `tests/contrast_check.py`; the §4 ratios are the Factory Director's fresh-process
   run (exit 0), transcribed verbatim — QA estimated none of them. Likewise QA
   did **not** run the extended (Step-10) script; the §4b ratios are the
   director's rerun (exit 0), transcribed verbatim — QA estimated none of them.
2. **Token-pair measurement, not rendered output**: ratios are computed from the
   declared CSS tokens, not from a browser's computed styles/screenshots.
   Actual compositing and hover states `--color-primary-hover` /
   `--color-surface-hover` are outside the pair set: **NOT_TESTED** here.
   Placeholder text (line 67, `color: var(--color-text-muted)`) sits on input
   `--color-surface` (line 43; `#ffffff` light / `#1f1f1f` dark), not
   `--color-bg`; it is now measured explicitly as `placeholder-on-surface`
   (§4b director rerun: light 7.00 PASS>=4.5, dark 7.86 PASS>=4.5) rather than
   approximated by muted-on-background. Rendered-browser confirmation of any
   pair remains NOT_TESTED.
3. No product code was changed by QA; if the director run shows FAIL/MISSING lines,
   those are defects recorded for the director to route, not fixed by QA.

## 6. Director runbook (exact)

```
python tests/contrast_check.py
```

(run from repo root; stdlib only — no dependencies.) First director run executed
2026-12-16: exit 0, output as transcribed in §4 (10 pair lines,
`summary: 10 PASS, 0 FAIL, 0 MISSING-OR-UNPARSEABLE`). **Director rerun of the
Step-10 extension executed 2026-12-16: exit 0**, `summary: 14 PASS, 0 FAIL,
0 MISSING-OR-UNPARSEABLE` (new-pair lines transcribed in §4b; gate on stdout
verdicts, not exit code — §2 item 7). §4b and the cure section of
`DELEGATION_LOG.md` are finalized/closed with this revision.
