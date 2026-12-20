# V20 dashboard contrast measurement (director-run)

Method: WCAG 2.x relative luminance formula, computed by `contrast.py` (director shell, exit 0).
Pairs are the concrete tokens from `design/v20-dashboard/DESIGN_SPEC.md` §3.1. QA checklist item 9.

| Pair | Ratio | Target | Result |
|---|---|---|---|
| ink #1B1F24 on surface #FFFFFF | 16.56:1 | 4.5 | PASS |
| ink on page bg #F6F7F9 | 15.45:1 | 4.5 | PASS |
| muted ink #5A6472 on surface | 6.00:1 | 4.5 | PASS |
| control border #7A828E on surface | 3.88:1 | 3.0 | PASS |
| focus ring #1D4ED8 on surface | 6.70:1 | 3.0 | PASS |
| focus ring on page bg | 6.25:1 | 3.0 | PASS |
| active status #0B5D2A on #E8F5EC | 7.16:1 | 4.5 | PASS |
| trial status #1D4ED8 on #E8EEFF | 5.78:1 | 4.5 | PASS |
| churned status #B42318 on #FDECEA | 5.75:1 | 4.5 | PASS |
| paused status #92400E on #FEF3C7 | 6.37:1 | 4.5 | PASS |
| positive delta #0B5D2A on surface | 8.04:1 | 4.5 | PASS |
| negative delta #B42318 on surface | 6.57:1 | 4.5 | PASS |
| danger ink #7A271A on #FDECEA | 8.61:1 | 4.5 | PASS |
| disabled ink #8A93A0 on page bg | 2.90:1 | 3.0 | FAIL (WCAG-exempt: disabled controls) |

Honest note: the disabled-text pair is below 3:1. WCAG exempts inactive controls from contrast
minimums, and the spec uses this token only for disabled controls; it is recorded, not hidden.
All non-exempt pairs pass.
