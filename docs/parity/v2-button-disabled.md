# Disabled primary actions

The desktop preview was sampled in both themes after forcing disabled on
the preview button, including icon-only cases. Primary retains its accent
and white ink at 0.52 group opacity. Secondary, Ghost and Danger keep their
own disabled paints at opacity 1. Loading has aria-busy, remains at opacity
1 and ignores activation. A forced outline class yielded 0.52 but Outline
is not a standard Button variant in the component API.

The old paint blended the primary fill against the page in advance and
left the label opaque. Group compositing now includes the glyph and words
once over the actual parent. The 2× comparisons cover a contrasting card,
an accent tint and a raised surface. Disabled secondary is the control case.
