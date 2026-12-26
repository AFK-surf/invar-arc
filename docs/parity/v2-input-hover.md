# Input hover edge

Arc v2, 2026-12-24. Desktop Chrome with both hover and a fine pointer verified
by matchMedia. Move over the editable text, then leave. Read the border on
the input or the enclosing painted element in each theme. Pause the browser
transition and seek its local time. Sample the flat top edge in 2× offscreen
renders at 60 Hz. Keep pointer dispatch and tween time separate.

| Direct consumer | Light and dark hover target |
| --- | --- |
| Input | text_muted 70% with border_strong 30% in OKLab |
| Textarea | foreground |
| Password Field | foreground |
| Password Strength | text_muted |
| Search Field | foreground |
| Phone Input | foreground |
| Combobox | unchanged border_strong |
| Shortcut Recorder, All shortcuts search | unchanged border |

Only Input opts into the blend. The other rows describe measured targets
and keep their existing behavior in this change. Nested pointer hits count.
In both themes, forced aria-invalid stays danger under focus and after
disabling the native field. Disabled fields lose focus and suppress hover.
Enabled focus takes precedence over hover.

Both directions use 140 ms with cubic-bezier(0.22, 1, 0.36, 1). The old
resting red channel remained 217 light and 53 dark on hover. The new
endpoints are 137 and 119. At 66.67 ms into entry the rendered values are
141 and 115 against 140 and 115 in the reference. Rounded palette channels
can shift the result by one level. The film script requests movement at
frames 30 and 60. The first changed frames are 33 and 64. Use frames 32
and 63 as the last unchanged samples when comparing tween progress.
