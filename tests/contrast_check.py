#!/usr/bin/env python3
"""WCAG 2.x colour-contrast check for the fullstack-todo frontend (AC-09).

Stdlib only. Parses the CSS custom-property colour tokens actually present in
``fixtures/fullstack-todo/frontend/index.html`` (the ``<style>`` block):

* light scheme -- the base ``:root`` block, and
* dark scheme  -- the ``:root`` block inside
  ``@media (prefers-color-scheme: dark)``.  Dark values that are not
  overridden there inherit the light value (normal CSS cascade), and the
  output says so per token where that matters.

For each dispatched pair it prints the pair name, the foreground/background
tokens and hex values, the contrast ratio rounded to 2 decimal places, and a
verdict against the threshold (``PASS>=4.5`` for normal text,
``PASS>=3.0`` for the focus indicator / large-scale use).  Verdicts are
computed on the *unrounded* ratio; the printed ratio is rounded for display.

Pairs are *derived from the token names present in the file*: each pair lists
candidate token names (first match wins), so a token that has been renamed is
still found if a known alias is in use, and a pair whose tokens are all
absent is reported as ``MISSING`` -- never silently skipped.

Exit code: 0 whenever the script runs to completion and prints its report,
whether individual pairs PASS, FAIL, or are MISSING (per dispatch: verdicts
are carried in the printed output, not in the exit code).  A source file that
cannot be read / contains no ``<style>`` block is reported on stdout and also
exits 0, so the director's run transcript is the evidence record either way.

WARNING (Step-10 review L3): this script exits 0 whenever it prints a report,
including when stdout contains FAIL, MISSING, UNPARSEABLE, or ERROR lines.
Do NOT wire it as a CI gate on exit code alone -- gate only by parsing stdout
(pair verdict lines and the ``summary:`` line), or a failing contrast check
will pass CI silently.

Alpha: an 8-digit ``#rrggbbaa`` hex is reported as UNPARSEABLE with an explicit
alpha note.  Alpha is never silently dropped and never implicitly composited
against an assumed background.

Director run (from repo root):

    python tests/contrast_check.py

An alternate HTML source may be given as ``python tests/contrast_check.py <path>``.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "fixtures" / "fullstack-todo" / "frontend" / "index.html"

# (pair name, fg token candidates, bg token candidates, threshold, threshold kind)
PAIRS = [
    ("text-on-background",
     ["--color-text"], ["--color-bg"], 4.5, "normal text"),
    ("muted-text-on-background",
     ["--color-text-muted", "--color-muted-text", "--color-muted"],
     ["--color-bg"], 4.5, "normal text"),
    ("danger-on-background",
     ["--color-danger", "--color-error"], ["--color-bg"], 4.5, "normal text"),
    ("focus-on-background",
     ["--color-focus", "--color-focus-ring", "--color-outline"],
     ["--color-bg"], 3.0, "focus/large"),
    ("button-text-on-primary",
     ["--color-on-primary", "--color-on-primary-text", "--color-button-text"],
     ["--color-primary"], 4.5, "normal text"),
    # Step-10 review M2 (DESIGN.md:193 AC-09 also requires borders >=3:1 and
    # placeholder >=4.5:1).  Border token is used for input/button borders
    # (index.html lines 44, 62); placeholder rule (line 67) is
    # ``color: var(--color-text-muted); opacity: 1`` on the text input whose
    # background is ``var(--color-surface)`` (line 43).
    ("border-on-background",
     ["--color-border"], ["--color-bg"], 3.0, "border/large"),
    ("placeholder-on-surface",
     ["--color-text-muted", "--color-muted-text", "--color-muted"],
     ["--color-surface"], 4.5, "normal text (placeholder)"),
]


def extract_style(html):
    """Return the text of the first <style> block, or None."""
    m = re.search(r"<style[^>]*>(.*?)</style>", html, re.S | re.I)
    return m.group(1) if m else None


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
    for name in candidates:
        if name in tokens:
            return name, tokens[name]
    return None, None


def report_scheme(scheme, tokens, inherited_from_light):
    """Print one line per pair for a scheme; return (pass, fail, missing) counts."""
    counts = {"PASS": 0, "FAIL": 0, "MISSING": 0}
    for pair_name, fg_candidates, bg_candidates, threshold, kind in PAIRS:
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


def main(argv):
    source = Path(argv[1]).resolve() if len(argv) > 1 else DEFAULT_SOURCE
    print("contrast_check: source=%s" % source)
    try:
        html = source.read_text(encoding="utf-8")
    except OSError as exc:
        print("ERROR could not read source: %s" % exc)
        print("verdicts: none (source unreadable)")
        return 0
    css = extract_style(html)
    if css is None:
        print("ERROR no <style> block found in source")
        print("verdicts: none (no style block)")
        return 0

    light, dark, dark_overrides, notes = parse_tokens(css)
    if light is None:
        for note in notes:
            print("NOTE %s" % note)
        print("verdicts: none (no :root token block)")
        return 0

    for note in notes:
        print("NOTE %s" % note)
    print("light :root tokens: %s" % ", ".join(sorted(light)))
    print("dark @media overrides: %s" % (", ".join(sorted(dark_overrides)) or "(none)"))

    totals = {"PASS": 0, "FAIL": 0, "MISSING": 0}
    for scheme, tokens in (("light", light), ("dark", dark)):
        inherited = set(light) - set(dark_overrides) if scheme == "dark" else set()
        counts = report_scheme(scheme, tokens, inherited)
        for key in totals:
            totals[key] += counts[key]
    print("summary: %d PASS, %d FAIL, %d MISSING-OR-UNPARSEABLE lines (see above); "
          "exit 0 per dispatch (verdicts in output)" % (totals["PASS"], totals["FAIL"], totals["MISSING"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
