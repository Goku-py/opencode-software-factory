#!/usr/bin/env python3
"""WCAG 2.x colour-contrast check for BOTH design-studio fixtures (Phase 7, M-5/D-5).

Stdlib only. Reuses the approach of ``tests/contrast_check.py``: parses the CSS
custom-property colour tokens actually present in each fixture stylesheet

* ``fixtures/design-studio/marketing/styles.css``
* ``fixtures/design-studio/dashboard/styles.css``

(light ``:root`` block, plus ``:root`` overrides inside
``@media (prefers-color-scheme: dark)`` if present -- neither studio fixture
has such a block at time of writing, in which case the dark scheme falls back
to the light tokens and the output says so per line).

For each fixture and scheme it prints one line per pair: pair name, the
foreground/background tokens (or ``literal #RRGGBB`` where the CSS uses a
literal hex, e.g. primary-button text), the hex values, the contrast ratio
rounded to 2 decimal places, and a verdict (`PASS>=4.5` for normal text,
`PASS>=3.0` for the focus indicator / UI-component / border pairs). Verdicts
are computed on the *unrounded*
ratio; the printed ratio is rounded for display.

Pairs are *derived from the token names actually present in each file* (each
pair lists candidate token names, first match wins, with literal-hex
candidates where the stylesheet hard-codes the colour). A pair whose tokens
are all absent is reported as ``MISSING`` -- never silently skipped.

Exit code: 0 whenever the script runs to completion and prints its report,
whether individual pairs PASS, FAIL, or are MISSING (per dispatch: verdicts
are carried in the printed output, not in the exit code). A fixture file that
cannot be read / contains no ``:root`` block is reported on stdout, the other
fixture is still reported, and the script also exits 0, so the director's run
transcript is the evidence record either way.

WARNING (Step-10 review L3, carried over from contrast_check.py): this script
exits 0 whenever it prints a report, including when stdout contains FAIL,
MISSING, UNPARSEABLE, or ERROR lines. Do NOT wire it as a CI gate on exit code
alone -- gate only by parsing stdout (pair verdict lines and the ``summary:``
lines), or a failing contrast check will pass CI silently.

Alpha: an 8-digit ``#rrggbbaa`` hex is reported as UNPARSEABLE with an explicit
alpha note. Alpha is never silently dropped and never implicitly composited
against an assumed background.

Director run (from repo root):

    python tests/contrast_check_studio.py

Optional alternate sources (marketing path, dashboard path):
``python tests/contrast_check_studio.py <marketing.css> <dashboard.css>``.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETING_SOURCE = ROOT / "fixtures" / "design-studio" / "marketing" / "styles.css"
DASHBOARD_SOURCE = ROOT / "fixtures" / "design-studio" / "dashboard" / "styles.css"

# (pair name, fg token/literal candidates, bg token candidates, threshold, kind)
# Candidate order matters: the first candidate actually present in the file
# wins. Literal "#RRGGBB" candidates match the literal hex hard-coded in the
# stylesheet (primary-button text is #FFFFFF in both fixtures, not a token).
#
# Marketing token grounding (fixtures/design-studio/marketing/styles.css):
#   :root lines 3-18 (--paper #FBF9F4, --surface #FFFFFF, --ink #16202E,
#   --muted #52627A, --accent #0E4D64, --success #256B3A, --danger #A4262C,
#   --focus #0E4D64); body bg --paper / text --ink (lines 44-45);
#   .btn-primary bg --accent, text #FFFFFF (lines 183-187);
#   .form-error --danger (line 793), .form-success --success (line 801) on the
#   page (--paper) background; :focus-visible uses --accent (line 61), whose
#   value equals the --focus token.
MARKETING_PAIRS = [
    ("text-on-background",
     ["--ink", "--color-text"], ["--paper", "--color-bg"], 4.5, "normal text"),
    ("muted-text-on-background",
     ["--muted", "--color-text-muted", "--color-muted-text"],
     ["--paper", "--color-bg"], 4.5, "normal text"),
    ("danger-on-background",
     ["--danger", "--color-danger", "--color-error"],
     ["--paper", "--color-bg"], 4.5, "normal text"),
    ("success-on-background",
     ["--success", "--good", "--color-success"],
     ["--paper", "--color-bg"], 4.5, "normal text"),
    ("focus-on-background",
     ["--focus", "--color-focus", "--color-focus-ring", "--accent"],
     ["--paper", "--color-bg"], 3.0, "focus/large"),
    ("button-text-on-primary",
     ["#FFFFFF", "--color-on-primary", "--on-primary-text", "--on-primary"],
     ["--accent", "--color-primary"], 4.5, "normal text"),
    # Step-10 review extension (H2): pairs appended after the original six,
    # same candidate-token discipline. Grounding (marketing styles.css):
    # .rec-label colour --amber (line 642) inside the Recommended row whose
    # background is --accent-soft (line 635); --ink-2 is the secondary text
    # colour throughout (e.g. lines 267, 321, 492) on the --paper page;
    # links use --accent (line 57); functional borders use --line-strong
    # (e.g. lines 296, 756, 835).
    ("amber-on-accent-soft",
     ["--amber", "--color-amber"], ["--accent-soft"], 4.5, "normal text"),
    ("secondary-text-on-background",
     ["--ink-2", "--color-text-secondary"], ["--paper", "--color-bg"],
     4.5, "normal text"),
    ("accent-on-background",
     ["--accent", "--color-accent"], ["--paper", "--color-bg"],
     3.0, "UI component"),
    ("border-strong-on-background",
     ["--line-strong", "--color-border-strong"], ["--paper", "--color-bg"],
     3.0, "border/large"),
    # Confirmation-review M3 (brief-exact pairs, appended after H2 extension):
    # --ink text on the --accent-soft fill, and --amber on --paper (the brief's
    # exact background for amber, distinct from amber-on-accent-soft above).
    ("ink-on-accent-soft",
     ["--ink", "--color-text"], ["--accent-soft"], 4.5, "normal text"),
    ("amber-on-paper",
     ["--amber", "--color-amber"], ["--paper", "--color-bg"], 4.5, "normal text"),
]

# Dashboard token grounding (fixtures/design-studio/dashboard/styles.css):
#   :root lines 2-25 (--paper #F4F2EC, --surface #FFFFFF, --ink #16202E,
#   --muted #52627A, --accent #0E4D64, --good #256B3A, --bad #A4262C,
#   --focus #0E4D64); body bg --paper / text --ink (lines 33-34);
#   .button-primary bg --accent, text #FFFFFF (line 233);
#   .error-panel bg --surface with .error-title --bad (lines 439-445);
#   .kpi-strip bg --surface with .delta-up --good (lines 264, 288);
#   :focus-visible outline --focus (line 64).
DASHBOARD_PAIRS = [
    ("text-on-background",
     ["--ink", "--color-text"], ["--paper", "--color-bg"], 4.5, "normal text"),
    ("muted-text-on-background",
     ["--muted", "--color-text-muted", "--color-muted-text"],
     ["--paper", "--color-bg"], 4.5, "normal text"),
    ("danger-on-background",
     ["--bad", "--danger", "--color-danger", "--color-error"],
     ["--surface", "--color-bg", "--paper"], 4.5, "normal text"),
    ("success-on-background",
     ["--good", "--success", "--color-success"],
     ["--surface", "--color-bg", "--paper"], 4.5, "normal text"),
    ("focus-on-background",
     ["--focus", "--color-focus", "--color-focus-ring", "--accent"],
     ["--paper", "--color-bg"], 3.0, "focus/large"),
    ("button-text-on-primary",
     ["#FFFFFF", "--color-on-primary", "--on-primary-text", "--on-primary"],
     ["--accent", "--color-primary"], 4.5, "normal text"),
    # Step-10 review extension (H2): pairs appended after the original six.
    # Grounding (dashboard styles.css): --ink-2 secondary text throughout
    # (e.g. lines 189, 206, 479) on the --paper page; links/UI accents use
    # --accent (e.g. line 382 chart summary link); functional borders use
    # --line-strong (e.g. lines 196, 246, 265); --sidebar-secondary is the
    # secondary text/border colour on the --sidebar-ink sidebar ground
    # (lines 114, 122, 161). --good/--bad on --surface are already covered
    # above (success-on-background / danger-on-background). NOTE: --amber is
    # defined in the dashboard :root (line 18) but no usage rule was found
    # in the dashboard stylesheet at extension time -- the pair still
    # measures the token pair as dispatched.
    ("amber-on-accent-soft",
     ["--amber", "--color-amber"], ["--accent-soft"], 4.5, "normal text"),
    ("secondary-text-on-background",
     ["--ink-2", "--color-text-secondary"], ["--paper", "--color-bg"],
     4.5, "normal text"),
    ("accent-on-background",
     ["--accent", "--color-accent"], ["--paper", "--color-bg"],
     3.0, "UI component"),
    ("border-strong-on-background",
     ["--line-strong", "--color-border-strong"], ["--paper", "--color-bg"],
     3.0, "border/large"),
    ("sidebar-secondary-on-sidebar-ink",
     ["--sidebar-secondary", "--color-sidebar-secondary"],
     ["--sidebar-ink", "--color-sidebar-ink"], 4.5, "normal text"),
    # Confirmation-review M3 (brief-exact pairs, appended after H2 extension):
    # literal white sidebar text (#FFFFFF hard-coded in the stylesheet, cf.
    # styles.css:91-99) on --sidebar-ink, and --amber on --surface (brief-
    # exact background, distinct from amber-on-accent-soft above).
    ("white-on-sidebar-ink",
     ["#FFFFFF", "--sidebar-text", "--color-on-sidebar"],
     ["--sidebar-ink", "--color-sidebar-ink"], 4.5, "normal text"),
    ("amber-on-surface",
     ["--amber", "--color-amber"], ["--surface", "--color-bg"],
     4.5, "normal text"),
]

FIXTURES = [
    ("marketing", MARKETING_SOURCE, MARKETING_PAIRS),
    ("dashboard", DASHBOARD_SOURCE, DASHBOARD_PAIRS),
]


def matching_brace(text, open_index):
    """Index of the '}' matching the '{' at open_index, or -1."""
    depth = 0
    for i in range(open_index, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1


def root_block_after(css, start=0):
    """Return (block_text, block_start, block_end) of the first :root{...} at/after start."""
    m = re.search(r":root\s*\{", css[start:])
    if not m:
        return None, -1, -1
    open_index = start + m.end() - 1  # position of '{'
    close_index = matching_brace(css, open_index)
    if close_index == -1:
        return None, -1, -1
    return css[open_index + 1:close_index], open_index, close_index


def dark_media_span(css):
    """Return (inner_start, inner_end) of the prefers-color-scheme: dark @media block, or None."""
    m = re.search(r"@media[^{]*prefers-color-scheme\s*:\s*dark[^{]*\{", css, re.I)
    if not m:
        return None
    open_index = m.end() - 1
    close_index = matching_brace(css, open_index)
    if close_index == -1:
        return None
    return open_index + 1, close_index


def parse_custom_properties(block):
    """Parse '--name: value;' declarations from a CSS block into a dict."""
    props = {}
    for name, value in re.findall(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;]+);", block):
        props[name.strip()] = value.strip()
    return props


def parse_tokens(css):
    """Return (light_tokens, effective_dark_tokens, dark_overrides, notes)."""
    notes = []
    dark_span = dark_media_span(css)
    dark_overrides = {}
    if dark_span is not None:
        inner = css[dark_span[0]:dark_span[1]]
        dark_block, _, _ = root_block_after(inner)
        if dark_block is not None:
            dark_overrides = parse_custom_properties(dark_block)
        else:
            notes.append("dark @media block found but contains no :root block")
    else:
        notes.append("no @media (prefers-color-scheme: dark) block found; "
                     "dark scheme falls back to light tokens")

    # Light :root is the first :root outside the dark @media block.  Searching
    # the CSS with the dark span removed avoids matching the nested dark :root.
    if dark_span is not None:
        css_without_dark = css[:dark_span[0]] + css[dark_span[1]:]
    else:
        css_without_dark = css
    light_block, _, _ = root_block_after(css_without_dark)
    if light_block is None:
        return None, None, dark_overrides, notes + ["no light :root block found"]
    light = parse_custom_properties(light_block)

    # Effective dark = light values overridden by the dark block (CSS cascade).
    effective_dark = dict(light)
    effective_dark.update(dark_overrides)
    return light, effective_dark, dark_overrides, notes


def parse_hex(value):
    """Parse #rgb / #rrggbb hex to ((r, g, b) 0-255, has_alpha).

    Returns (None, False) for a non-hex value, and (None, True) for an
    8-digit #rrggbbaa value: alpha is reported by the caller as
    UNPARSEABLE-with-alpha-note, never silently dropped (Step-10 review L3)
    and never implicitly composited against an assumed background.
    """
    v = value.strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})", v)
    if not m:
        return None, False
    h = m.group(1)
    if len(h) == 8:  # #rrggbbaa -- alpha channel present; do not drop it
        return None, True
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)), False


def relative_luminance(rgb):
    """WCAG 2.x relative luminance of an (r, g, b) 0-255 tuple."""
    def linear(channel):
        c = channel / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_rgb, bg_rgb):
    l1, l2 = relative_luminance(fg_rgb), relative_luminance(bg_rgb)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def first_present(candidates, tokens):
    """First candidate present in tokens, or a literal '#RRGGBB' candidate.

    Returns (display_name, value) or (None, None).  Literal candidates are
    returned immediately (they are hard-coded in the stylesheet, so they are
    always 'present'); the display name is 'literal #RRGGBB'.
    """
    for name in candidates:
        if name.startswith("#"):
            return "literal %s" % name, name
        if name in tokens:
            return name, tokens[name]
    return None, None


def report_scheme(scheme, tokens, inherited_from_light, pairs):
    """Print one line per pair for a scheme; return (pass, fail, missing) counts."""
    counts = {"PASS": 0, "FAIL": 0, "MISSING": 0}
    for pair_name, fg_candidates, bg_candidates, threshold, kind in pairs:
        fg_token, fg_value = first_present(fg_candidates, tokens)
        bg_token, bg_value = first_present(bg_candidates, tokens)
        missing = []
        if fg_token is None:
            missing.append("fg token(s) %s" % ", ".join(fg_candidates))
        if bg_token is None:
            missing.append("bg token(s) %s" % ", ".join(bg_candidates))
        if missing:
            counts["MISSING"] += 1
            print("[%s] %s  MISSING %s  ratio=n/a  verdict=MISSING (need %s)"
                  % (scheme, pair_name, "; ".join(missing), kind))
            continue
        (fg_rgb, fg_alpha), (bg_rgb, bg_alpha) = parse_hex(fg_value), parse_hex(bg_value)
        if fg_rgb is None or bg_rgb is None:
            counts["MISSING"] += 1
            if fg_rgb is None:
                bad, bad_value, bad_alpha = fg_token, fg_value, fg_alpha
            else:
                bad, bad_value, bad_alpha = bg_token, bg_value, bg_alpha
            if bad_alpha:
                note = ("8-digit #rrggbbaa hex carries an alpha channel: "
                        "UNPARSEABLE (alpha not silently dropped/composited)")
            else:
                note = "expected #rgb/#rrggbb hex"
            print("[%s] %s  UNPARSEABLE %s=%r (%s)  ratio=n/a  verdict=MISSING"
                  % (scheme, pair_name, bad, bad_value, note))
            continue
        ratio = contrast_ratio(fg_rgb, bg_rgb)
        verdict = "PASS>=%s" % threshold if ratio >= threshold else "FAIL>=%s" % threshold
        counts["PASS" if ratio >= threshold else "FAIL"] += 1
        inherited = ""
        if scheme == "dark":
            got = [t for t in (fg_token, bg_token) if t in inherited_from_light]
            if got:
                inherited = "  (inherited from light: %s)" % ", ".join(got)
        print("[%s] %s  fg=%s (%s)  bg=%s (%s)  ratio=%.2f  %s (%s)%s"
              % (scheme, pair_name, fg_value, fg_token, bg_value, bg_token,
                 ratio, verdict, kind, inherited))
    return counts


def report_fixture(label, source, pairs):
    """Print one fixture section; return its (pass, fail, missing) counts."""
    print("=== fixture: %s  source=%s ===" % (label, source))
    try:
        css = source.read_text(encoding="utf-8")
    except OSError as exc:
        print("ERROR [%s] could not read source: %s" % (label, exc))
        print("verdicts: none for %s (source unreadable)" % label)
        return {"PASS": 0, "FAIL": 0, "MISSING": 0}

    light, dark, dark_overrides, notes = parse_tokens(css)
    if light is None:
        for note in notes:
            print("NOTE [%s] %s" % (label, note))
        print("verdicts: none for %s (no :root token block)" % label)
        return {"PASS": 0, "FAIL": 0, "MISSING": 0}

    for note in notes:
        print("NOTE [%s] %s" % (label, note))
    print("[%s] light :root tokens: %s" % (label, ", ".join(sorted(light))))
    print("[%s] dark @media overrides: %s"
          % (label, ", ".join(sorted(dark_overrides)) or "(none)"))

    totals = {"PASS": 0, "FAIL": 0, "MISSING": 0}
    for scheme, tokens in (("light", light), ("dark", dark)):
        inherited = set(light) - set(dark_overrides) if scheme == "dark" else set()
        counts = report_scheme(scheme, tokens, inherited, pairs)
        for key in totals:
            totals[key] += counts[key]
    print("[%s] fixture summary: %d PASS, %d FAIL, %d MISSING-OR-UNPARSEABLE lines"
          % (label, totals["PASS"], totals["FAIL"], totals["MISSING"]))
    return totals


def main(argv):
    print("contrast_check_studio: WCAG 2.x contrast for both studio fixtures")
    fixtures = FIXTURES
    if len(argv) == 3:
        fixtures = [
            ("marketing", Path(argv[1]).resolve(), MARKETING_PAIRS),
            ("dashboard", Path(argv[2]).resolve(), DASHBOARD_PAIRS),
        ]
    elif len(argv) != 1:
        print("ERROR usage: contrast_check_studio.py [<marketing.css> <dashboard.css>]")
        print("verdicts: none (bad arguments)")
        return 0

    totals = {"PASS": 0, "FAIL": 0, "MISSING": 0}
    expected_lines = 0
    for label, source, pairs in fixtures:
        counts = report_fixture(label, source, pairs)
        expected_lines += 2 * len(pairs)  # light + dark schemes per fixture
        for key in totals:
            totals[key] += counts[key]
    print("summary: %d PASS, %d FAIL, %d MISSING-OR-UNPARSEABLE lines across both "
          "fixtures (%d pair lines expected: light+dark schemes x per-fixture "
          "pair counts, which may differ); "
          "exit 0 per dispatch (verdicts in output)"
          % (totals["PASS"], totals["FAIL"], totals["MISSING"],
             expected_lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
