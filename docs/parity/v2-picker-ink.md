# Picker readouts and ratings

Two themes, 613 × 520 pt, 2× offscreen. Each comparison uses identical pointer input and
the reference sample times. The chosen stars, elastic percentage, both ruler glyph layers and
two histogram prices now use the same link accent as the segmented control. The needle and
histogram bars retain the fill token.

The dominant dark ink for the stars, percentage and ruler was RGB (41,124,239) against
(89,164,255). The shared token yields (102,166,254), a residual of (+13,+2,−1). Light blue
remains (15,103,224). Prices previously used secondary text. The thumb's 4 pt halo now uses
only an edge. Its guide ends at the top of the thumb and leaves the white center exposed.
The held thumb still grows from 22 to 25.08 pt while the reference stays near 22 pt.

| Pixels differing by at least 25 in any RGB channel out of 1,275,040 | Light before → after | Dark before → after |
| --- | --- | --- |
| Rating settled | 17758 → 17758 | 20449 → 17577 |
| Elastic rest | 2895 → 2895 | 3095 → 2963 |
| Ruler rest | 4199 → 4199 | 4148 → 4089 |
| Histogram drag | 22048 → 21756 | 21633 → 20983 |

The saved row is a sibling of Rating in the preview. The period selection and visitor count
also come from the preview, which used a constant 30d value and two static strings. WindowRange
accepts the measured 144 pt plot height through its height parameter. Its default is 112 pt.
These scene controls and the 32 pt height difference require changes at the call site.
