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


def _cbrt(x):
    return -((-x) ** (1 / 3)) if x < 0.0 else x ** (1 / 3)


def _to_oklab(rgba):
    r, g, b = _dec((rgba >> 24) & 0xFF), _dec((rgba >> 16) & 0xFF), _dec((rgba >> 8) & 0xFF)
    l = _cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = _cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = _cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def color_mix_oklab(a, t, b):
    """`color-mix(in oklab, a t, b)` matching packages/arc_tokens/src/mix.pion."""
    t = clamp(0.0, t, 1.0)
    u = 1.0 - t
    l1, a1, b1 = _to_oklab(a)
    l2, a2, b2 = _to_oklab(b)
    r, g, bb = _oklab_to_linear(l1 * t + l2 * u, a1 * t + a2 * u, b1 * t + b2 * u)
    alpha = ((a & 0xFF) / 255.0) * t + ((b & 0xFF) / 255.0) * u
    return (_enc(r) << 24) | (_enc(g) << 16) | (_enc(bb) << 8) | int(round(clamp(0.0, alpha, 1.0) * 255.0))


def to_oklch(rgba):
    L, A, B = _to_oklab(rgba)
    C = math.hypot(A, B)
    H = math.degrees(math.atan2(B, A)) % 360.0
    return L, C, H


def clamp(lo, v, hi):
    return min(hi, max(lo, v))

# ---------------------------------------------------------------- token table

ACCENTS = ["Neutral", "Violet", "Blue", "Green", "Amber", "Orange", "Coral", "Rose"]

_LIGHT_SURFACE = grey(1.0)
_LIGHT_TEXT_SECONDARY = grey(0.44)
_LIGHT_LINK_ACCENT = oklch(0.54, 0.20, 259)
_LIGHT_V2_GREEN = oklch(0.52, 0.165, 150)
_LIGHT_V2_AMBER = oklch(0.57, 0.15, 68)
_LIGHT_V2_RED = oklch(0.54, 0.21, 25)

LIGHT = dict(
    background=grey(0.992), surface=_LIGHT_SURFACE, surface_raised=grey(1.0), surface_muted=grey(0.972),
    foreground=grey(0.205), text_secondary=_LIGHT_TEXT_SECONDARY, text_muted=grey(0.52),
    border=grey(0.944), border_subtle=grey(0.968), border_strong=grey(0.885),
    control_track=grey(0.91), control_track_hover=grey(0.88), control_thumb=grey(1.0),
    scrim=grey(0.12, 0.22),
    link_accent=_LIGHT_LINK_ACCENT,
    accent_soft=color_mix_oklab(_LIGHT_LINK_ACCENT, 0.08, _LIGHT_SURFACE),
    accent_soft_hover=color_mix_oklab(_LIGHT_LINK_ACCENT, 0.13, _LIGHT_SURFACE),
    v2_green=_LIGHT_V2_GREEN, v2_amber=_LIGHT_V2_AMBER, v2_red=_LIGHT_V2_RED,
    v2_blue=_LIGHT_LINK_ACCENT, v2_neutral=_LIGHT_TEXT_SECONDARY,
    tone_teal=oklch(0.50, 0.095, 182), tone_sky=oklch(0.51, 0.11, 240), tone_orchid=oklch(0.52, 0.17, 322),
    tone_violet=oklch(0.51, 0.16, 290), tone_rose=oklch(0.53, 0.18, 10), tone_amber=oklch(0.55, 0.12, 68),
    tone_green=_LIGHT_V2_GREEN,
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

_DARK_SURFACE = oklch(0.195, 0.002, 286)
_DARK_TEXT_SECONDARY = grey(0.77)
_DARK_LINK_ACCENT = oklch(0.72, 0.17, 257)
_DARK_V2_GREEN = oklch(0.78, 0.175, 150)
_DARK_V2_AMBER = oklch(0.84, 0.16, 78)
_DARK_V2_RED = oklch(0.72, 0.18, 23)
_DARK_BLUE_ACCENT = oklch(0.60, 0.19, 258)

DARK = dict(
    background=oklch(0.165, 0.002, 286), surface=_DARK_SURFACE, surface_raised=oklch(0.215, 0.002, 286), surface_muted=oklch(0.235, 0.002, 286),
    foreground=grey(0.94), text_secondary=_DARK_TEXT_SECONDARY, text_muted=grey(0.67),
    border=oklch(0.265, 0.002, 286), border_subtle=oklch(0.23, 0.002, 286), border_strong=oklch(0.33, 0.002, 286),
    control_track=grey(0.31), control_track_hover=grey(0.35), control_thumb=grey(0.97),
    scrim=grey(0.0, 0.5),
    link_accent=_DARK_LINK_ACCENT,
    accent_soft=color_mix_oklab(_DARK_LINK_ACCENT, 0.14, _DARK_SURFACE),
    accent_soft_hover=color_mix_oklab(_DARK_LINK_ACCENT, 0.20, _DARK_SURFACE),
    v2_green=_DARK_V2_GREEN, v2_amber=_DARK_V2_AMBER, v2_red=_DARK_V2_RED,
    v2_blue=_DARK_LINK_ACCENT, v2_neutral=_DARK_TEXT_SECONDARY,
    tone_teal=oklch(0.79, 0.13, 182), tone_sky=oklch(0.79, 0.095, 236), tone_orchid=oklch(0.76, 0.15, 322),
    tone_violet=oklch(0.74, 0.125, 290), tone_rose=oklch(0.71, 0.155, 8), tone_amber=oklch(0.83, 0.12, 78),
    tone_green=_DARK_V2_GREEN,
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
    "Blue": (_LIGHT_LINK_ACCENT, color_mix_oklab(_LIGHT_LINK_ACCENT, 0.86, grey(0.0)), (_LIGHT_LINK_ACCENT & ~0xFF) | int(round(255 * 0.12)), grey(1.0)),
    "Green": (hexc("0db879"), hexc("087c54"), hexc("0db879", 0.13), hexc("102016")),
    "Amber": (hexc("f3ad20"), hexc("9c6300"), hexc("f3ad20", 0.16), hexc("20190d")),
    "Orange": (hexc("f48120"), hexc("aa4700"), hexc("f48120", 0.13), hexc("17130f")),
    "Coral": (hexc("f15f55"), hexc("b92c27"), hexc("f15f55", 0.14), hexc("21110f")),
    "Rose": (hexc("ed4e9d"), hexc("ae2570"), hexc("ed4e9d", 0.14), hexc("250f1b")),
}
ACCENT_DARK = {
    "Neutral": (grey(0.80), grey(0.91), grey(0.80, 0.13), None),
    "Violet": (hexc("a78bff"), hexc("c7b7ff"), hexc("7747ff", 0.22), None),
    "Blue": (_DARK_BLUE_ACCENT, oklch(0.66, 0.18, 258), (_DARK_BLUE_ACCENT & ~0xFF) | int(round(255 * 0.22)), grey(1.0)),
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
    "Blue": (_LIGHT_LINK_ACCENT, grey(1.0), grey(1.0), None),
    "Green": (hexc("10a870"), hexc("fff"), hexc("fff"), None),
    "Amber": (hexc("eda11a"), hexc("fff"), hexc("2a1c03"), None),
    "Orange": (hexc("f07818"), hexc("fff"), hexc("fff"), None),
    "Coral": (hexc("ec564b"), hexc("fff"), hexc("fff"), None),
    "Rose": (hexc("e64494"), hexc("fff"), hexc("fff"), None),
}
CONTROL_DARK = {
    "Neutral": (grey(0.93), grey(0.19), grey(0.19), grey(0.62)),
    "Violet": (hexc("8a66ff"), hexc("fff"), hexc("fff"), hexc("8a66ff")),
    "Blue": (_DARK_BLUE_ACCENT, grey(1.0), grey(1.0), _DARK_BLUE_ACCENT),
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
    "link_accent", "accent_soft", "accent_soft_hover", "scrim",
    "v2_green", "v2_amber", "v2_red", "v2_blue", "v2_neutral",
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
        success=base["v2_green"], warning=base["v2_amber"], danger=base["v2_red"], info=base["v2_blue"],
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
