#!/usr/bin/env python3
"""Generate packages/arc_tokens/src/palette_gen.pion from the Arc colour token table.

The table below restates the Arc foundation colour tokens (OKLCH / hex values, light and
dark themes, eight accents). Colours are converted to sRGB 0xRRGGBBAA once, here, so the
Pion package carries plain constants and pays no colour math at runtime.

  python3 scripts/gen_palette.py          # rewrite the generated file
  python3 scripts/gen_palette.py --check  # fail when the generated file is stale
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "packages", "arc_tokens", "src", "palette_gen.pion")

# ---------------------------------------------------------------- colour math

def _oklab_to_linear(l, a, b):
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    l3, m3, s3 = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
        -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
        -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3,
    )


def _enc(v):
    v = min(1.0, max(0.0, v))
    e = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return int(round(e * 255.0)) & 0xFF


def oklch(l, c, h, alpha=1.0):
    """OKLCH -> 0xRRGGBBAA, reducing chroma until the colour fits sRGB."""
    rad = math.radians(h)
    ch = c
    while ch > 0.0:
        r, g, b = _oklab_to_linear(l, ch * math.cos(rad), ch * math.sin(rad))
        if all(-0.0001 <= x <= 1.0001 for x in (r, g, b)):
            break
        ch -= 0.001
    ch = max(ch, 0.0)
    r, g, b = _oklab_to_linear(l, ch * math.cos(rad), ch * math.sin(rad))
    a = int(round(min(1.0, max(0.0, alpha)) * 255.0))
    return (_enc(r) << 24) | (_enc(g) << 16) | (_enc(b) << 8) | a


def oklch_clipped(l, c, h):
    """OKLCH -> 0xRRGGBBFF, each sRGB channel clipped where the colour falls outside sRGB (as a browser draws an
    out-of-gamut relative colour; the reference's own hex fallbacks for the neutral series are exactly these)."""
    rad = math.radians(h)
    r, g, b = _oklab_to_linear(l, c * math.cos(rad), c * math.sin(rad))
    return (_enc(r) << 24) | (_enc(g) << 16) | (_enc(b) << 8) | 0xFF


def grey(l, alpha=1.0):
    return oklch(l, 0.0, 0.0, alpha)


def hexc(s, alpha=1.0):
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    v = int(s, 16)
    return (v << 8) | int(round(alpha * 255.0))


def _dec(v):
    v /= 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def to_oklch(rgba):
    r, g, b = _dec((rgba >> 24) & 0xFF), _dec((rgba >> 16) & 0xFF), _dec((rgba >> 8) & 0xFF)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = l ** (1 / 3), m ** (1 / 3), s ** (1 / 3)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    A = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    B = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(A, B)
    H = math.degrees(math.atan2(B, A)) % 360.0
    return L, C, H


def clamp(lo, v, hi):
    return min(hi, max(lo, v))

# ---------------------------------------------------------------- token table

ACCENTS = ["Neutral", "Violet", "Blue", "Green", "Amber", "Orange", "Coral", "Rose"]

LIGHT = dict(
    background=grey(1.0), surface=grey(1.0), surface_raised=grey(1.0), surface_muted=grey(0.978),
    foreground=grey(0.15), text_secondary=grey(0.46), text_muted=grey(0.59),
    border=grey(0.935), border_subtle=grey(0.965), border_strong=grey(0.82),
    control_track=grey(0.895), control_track_hover=grey(0.86), control_thumb=grey(1.0),
    tone_teal=oklch(0.50, 0.095, 182), tone_sky=oklch(0.51, 0.11, 240), tone_orchid=oklch(0.52, 0.17, 322),
    tone_violet=oklch(0.51, 0.16, 290), tone_rose=oklch(0.53, 0.18, 10), tone_amber=oklch(0.55, 0.12, 68),
    tone_green=oklch(0.50, 0.12, 162),
    arc_gradient_from=oklch(0.90, 0.045, 300),
    arc_gradient_to=oklch(0.92, 0.045, 65),
    arc_gradient_foreground=oklch(0.22, 0.01, 300),
    arc_gradient_soft_from=oklch(0.975, 0.016, 300),
    arc_gradient_soft_to=oklch(0.98, 0.016, 65),
    arc_gradient_line_from=oklch(0.83, 0.06, 300),
    arc_gradient_line_to=oklch(0.86, 0.06, 65),
    arc_gradient_ink_from=oklch(0.47, 0.1, 300),
    arc_gradient_ink_to=oklch(0.50, 0.09, 55),
)
DARK = dict(
    background=grey(0.19), surface=grey(0.215), surface_raised=grey(0.24), surface_muted=grey(0.26),
    foreground=grey(0.96), text_secondary=grey(0.77), text_muted=grey(0.64),
    border=grey(0.29), border_subtle=grey(0.25), border_strong=grey(0.40),
    control_track=grey(0.33), control_track_hover=grey(0.37), control_thumb=grey(0.97),
    tone_teal=oklch(0.79, 0.13, 182), tone_sky=oklch(0.79, 0.095, 236), tone_orchid=oklch(0.76, 0.15, 322),
    tone_violet=oklch(0.74, 0.125, 290), tone_rose=oklch(0.71, 0.155, 8), tone_amber=oklch(0.83, 0.12, 78),
    tone_green=oklch(0.79, 0.14, 162),
    arc_gradient_from=oklch(0.38, 0.05, 300),
    arc_gradient_to=oklch(0.40, 0.045, 60),
    arc_gradient_foreground=oklch(0.96, 0.005, 300),
    arc_gradient_soft_from=oklch(0.235, 0.016, 300),
    arc_gradient_soft_to=oklch(0.24, 0.014, 65),
    arc_gradient_line_from=oklch(0.48, 0.06, 300),
    arc_gradient_line_to=oklch(0.52, 0.055, 65),
    arc_gradient_ink_from=oklch(0.82, 0.07, 300),
    arc_gradient_ink_to=oklch(0.86, 0.065, 70),
)

# accent, accent_strong, accent_subtle, accent_foreground (None: the background)
ACCENT_LIGHT = {
    "Neutral": (grey(0.33), grey(0.24), grey(0.33, 0.10), None),
    "Violet": (hexc("7747ff"), hexc("5528ce"), hexc("7747ff", 0.13), None),
    "Blue": (hexc("0562ef"), hexc("074db7"), hexc("0562ef", 0.12), None),
    "Green": (hexc("0db879"), hexc("087c54"), hexc("0db879", 0.13), hexc("102016")),
    "Amber": (hexc("f3ad20"), hexc("9c6300"), hexc("f3ad20", 0.16), hexc("20190d")),
    "Orange": (hexc("f48120"), hexc("aa4700"), hexc("f48120", 0.13), hexc("17130f")),
    "Coral": (hexc("f15f55"), hexc("b92c27"), hexc("f15f55", 0.14), hexc("21110f")),
    "Rose": (hexc("ed4e9d"), hexc("ae2570"), hexc("ed4e9d", 0.14), hexc("250f1b")),
}
ACCENT_DARK = {
    "Neutral": (grey(0.80), grey(0.91), grey(0.80, 0.13), None),
    "Violet": (hexc("a78bff"), hexc("c7b7ff"), hexc("7747ff", 0.22), None),
    "Blue": (hexc("6ba3ff"), hexc("a4c7ff"), hexc("0562ef", 0.22), None),
    "Green": (hexc("53dca6"), hexc("93efd0"), hexc("0db879", 0.20), hexc("102016")),
    "Amber": (hexc("ffcb62"), hexc("ffe0a1"), hexc("f3ad20", 0.20), hexc("20190d")),
    "Orange": (hexc("ffad5e"), hexc("ffd0a0"), hexc("f48120", 0.20), hexc("17130f")),
    "Coral": (hexc("ff9386"), hexc("ffc1ba"), hexc("f15f55", 0.20), hexc("21110f")),
    "Rose": (hexc("ff8bc5"), hexc("ffc0df"), hexc("ed4e9d", 0.20), hexc("250f1b")),
}
# control_on, control_thumb_on, control_glyph, control_fill (None: control_on)
CONTROL_LIGHT = {
    "Neutral": (grey(0.23), grey(1.0), grey(1.0), None),
    "Violet": (hexc("7747ff"), hexc("fff"), hexc("fff"), None),
    "Blue": (hexc("0562ef"), hexc("fff"), hexc("fff"), None),
    "Green": (hexc("10a870"), hexc("fff"), hexc("fff"), None),
    "Amber": (hexc("eda11a"), hexc("fff"), hexc("2a1c03"), None),
    "Orange": (hexc("f07818"), hexc("fff"), hexc("fff"), None),
    "Coral": (hexc("ec564b"), hexc("fff"), hexc("fff"), None),
    "Rose": (hexc("e64494"), hexc("fff"), hexc("fff"), None),
}
CONTROL_DARK = {
    "Neutral": (grey(0.93), grey(0.19), grey(0.19), grey(0.62)),
    "Violet": (hexc("8a66ff"), hexc("fff"), hexc("fff"), hexc("8a66ff")),
    "Blue": (hexc("3b82f6"), hexc("fff"), hexc("fff"), hexc("3b82f6")),
    "Green": (hexc("1fae78"), hexc("fff"), hexc("fff"), hexc("1fae78")),
    "Amber": (hexc("e8a52a"), hexc("fff"), hexc("241803"), hexc("e8a52a")),
    "Orange": (hexc("ef873a"), hexc("fff"), hexc("fff"), hexc("ef873a")),
    "Coral": (hexc("ec6a60"), hexc("fff"), hexc("fff"), hexc("ec6a60")),
    "Rose": (hexc("e457a0"), hexc("fff"), hexc("fff"), hexc("e457a0")),
}


def series(accent, dark):
    """Chart series 1..4 rotated from the accent's hue (a near-grey accent falls back to blue)."""
    l, c, h = to_oklch(accent)
    chromatic = c - 0.02 > 0
    base_l = l if chromatic else (0.73 if dark else 0.58)
    base_c = c if chromatic else 0.15
    base_h = h if chromatic else 250.0
    # The reference's `oklch(from var(--accent) ...)` rules, clipped to sRGB channel by channel as drawn there.
    if dark:
        return [
            oklch_clipped(base_l, base_c, base_h),
            oklch_clipped(clamp(0.485, base_l - 0.19, 0.665), 0.21, (base_h + 66) % 360),
            oklch_clipped(clamp(0.485, base_l + 0.02, 0.665), 0.21, (base_h + 175) % 360),
            oklch_clipped(clamp(0.485, base_l - 0.10, 0.665), 0.18, (base_h + 270) % 360),
        ]
    return [
        oklch_clipped(base_l, base_c, base_h),
        oklch_clipped(clamp(0.45, base_l - 0.25, 0.76), 0.19, (base_h + 57) % 360),
        oklch_clipped(clamp(0.45, base_l + 0.14, 0.76), 0.18, (base_h + 184) % 360),
        oklch_clipped(clamp(0.45, base_l, 0.76), 0.21, (base_h + 292) % 360),
    ]


FIELDS = [
    "background", "surface", "surface_raised", "surface_muted", "foreground", "text_secondary", "text_muted",
    "border", "border_subtle", "border_strong", "accent", "accent_strong", "accent_subtle", "accent_foreground",
    "control_on", "control_on_subtle", "control_glyph", "control_track", "control_track_hover", "control_thumb", "control_thumb_on",
    "control_fill", "tone_teal", "tone_sky", "tone_orchid", "tone_violet", "tone_rose", "tone_amber", "tone_green",
    "success", "warning", "danger", "info", "series_1", "series_2", "series_3", "series_4", "focus_outline",
    "arc_gradient_from", "arc_gradient_to", "arc_gradient_foreground",
    "arc_gradient_soft_from", "arc_gradient_soft_to",
    "arc_gradient_line_from", "arc_gradient_line_to",
    "arc_gradient_ink_from", "arc_gradient_ink_to",
]


def mix_alpha(c, a):
    return (c & ~0xFF) | int(round((c & 0xFF) * a))


def palette(dark, accent):
    base = dict(DARK if dark else LIGHT)
    acc, strong, subtle, fg = (ACCENT_DARK if dark else ACCENT_LIGHT)[accent]
    on, thumb_on, glyph, fill = (CONTROL_DARK if dark else CONTROL_LIGHT)[accent]
    p = dict(base)
    p.update(
        accent=acc, accent_strong=strong, accent_subtle=subtle,
        accent_foreground=fg if fg is not None else base["background"],
        control_on=on, control_on_subtle=mix_alpha(on, 0.10), control_thumb_on=thumb_on, control_glyph=glyph,
        control_fill=fill if fill is not None else on,
        success=base["tone_green"], warning=base["tone_amber"], danger=base["tone_rose"], info=base["tone_sky"],
        # Keyboard focus outline: the strong accent at 72%.
        focus_outline=mix_alpha(strong, 0.72),
    )
    s = series(acc, dark)
    p.update(series_1=s[0], series_2=s[1], series_3=s[2], series_4=s[3])
    return p


def render():
    out = [
        "// Generated by scripts/gen_palette.py. Do not edit by hand.",
        "// Every colour is sRGB 0xRRGGBBAA.",
        "",
    ]
    for dark in (False, True):
        mode = "dark" if dark else "light"
        for accent in ACCENTS:
            p = palette(dark, accent)
            out.append(f"fn palette_{mode}_{accent.lower()}() -> ArcPalette {{")
            out.append("  ArcPalette::{")
            for f in FIELDS:
                out.append(f"    {f}: 0x{p[f]:08X}L,")
            out.append("  }")
            out.append("}")
            out.append("")
    out.append("/// The palette for `mode` and `accent`.")
    out.append("pub fn palette_of(mode : ArcThemeMode, accent : ArcAccent) -> ArcPalette {")
    out.append("  match (mode, accent) {")
    for dark in (False, True):
        mode = "Dark" if dark else "Light"
        for accent in ACCENTS:
            out.append(f"    ({mode}, {accent}) => palette_{mode.lower()}_{accent.lower()}()")
    out.append("  }")
    out.append("}")
    return "\n".join(out) + "\n"


def main():
    text = render()
    if "--check" in sys.argv[1:]:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"{os.path.relpath(OUT, ROOT)} is stale: run python3 scripts/gen_palette.py", file=sys.stderr)
            return 1
        print("palette ok")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
