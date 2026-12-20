def lum(hex_color):
    h = hex_color.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

pairs = [
    ("ink on surface", "#1B1F24", "#FFFFFF", 4.5),
    ("ink on page bg", "#1B1F24", "#F6F7F9", 4.5),
    ("muted ink on surface", "#5A6472", "#FFFFFF", 4.5),
    ("control border on surface", "#7A828E", "#FFFFFF", 3.0),
    ("focus ring on surface", "#1D4ED8", "#FFFFFF", 3.0),
    ("focus ring on page bg", "#1D4ED8", "#F6F7F9", 3.0),
    ("active status ink on tint", "#0B5D2A", "#E8F5EC", 4.5),
    ("trial status ink on tint", "#1D4ED8", "#E8EEFF", 4.5),
    ("churned status ink on tint", "#B42318", "#FDECEA", 4.5),
    ("paused status ink on tint", "#92400E", "#FEF3C7", 4.5),
    ("positive delta on surface", "#0B5D2A", "#FFFFFF", 4.5),
    ("negative delta on surface", "#B42318", "#FFFFFF", 4.5),
    ("danger ink on danger bg", "#7A271A", "#FDECEA", 4.5),
    ("disabled ink on page bg (exempt)", "#8A93A0", "#F6F7F9", 3.0),
]
for name, fg, bg, target in pairs:
    r = ratio(fg, bg)
    print(f"{'PASS' if r >= target else 'FAIL'}  {name}: {r:.2f}:1 (target {target}:1)")
