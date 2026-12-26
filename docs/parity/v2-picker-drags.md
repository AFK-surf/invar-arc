# Picker drags and rating previews

The offscreen comparisons use the same eight pointer positions before and after, at
60 Hz for drags. A move occupies one frame. The two setup frames put the native middle
samples 3–21 ms later than the reference. Each frame has 1,275,040 pixels at 2×.
Counts below include a pixel if any channel differs by at least 25. Across 30 frames
the total changed from 357,117 to 352,199 of 38,251,200 (0.934% to 0.921%).

| Drag or preview | Light before → after | Dark before → after |
| --- | --- | --- |
| Rating | 8,928 → 8,243 | 8,865 → 8,229 |
| Elastic | 12,398 → 12,477 | 14,412 → 14,455 |
| Histogram | 10,307 → 9,975 | 10,691 → 10,297 |
| Ruler | 18,557 → 18,374 | 17,131 → 16,918 |
| Window | 28,850 → 28,924 | 28,016 → 28,138 |

## Rating

The live preview takes precedence over lines 117–119 of the Rating brief.
Each of the first four clip edges starts moving in the same frame on hover.
Their visible widths in a 24 pt box were 6.36, 13.08, 18.56, 22.44 and 24 pt
in light mode and 6.93, 13.52, 18.90, 22.64 and 24 pt in dark mode.
The fifth stayed empty. Leaving reduced the first fill from 100% to 74%, 46%,
23%, 7% and 0% over 83 ms in light mode, and to 76%, 48%, 24%, 8% and
less than 0.1% in dark mode. Neither trace showed overshoot. The four clips now
interpolate together. A press also starts the preview on devices without hover.

After 350 ms of hover the fill was complete. Holding for 640 and 670 ms gave
23.28 pt in both themes. The 23.9 to 24 pt tail belongs to the release of
the pressed star. Only that star scales to 0.97. A full clip hides the base.
Empty stars use secondary outlines until selection and a faint fill with an
outline after selection. The glyphs moved down 1 pt and retain the icon library
contour. The avatar and saved row belong to the example.

## Sliders

The Histogram guide meets the top of the 22 pt white thumb and uses the accent.
The sixth and seventh moves show $130 and $140. The eighth reaches $150.
Release projects one bin further to $165 and 83 stays. The same positions
drive the label and thumb. Elastic shows 92% at move six. Its tag now tilts
with lag. The halo remains about one physical pixel lower at the top. At
x=906, y=516 the settled light ring reads (79,142,230) against (76,129,201)
and dark reads (38,97,181) against (56,111,191). The stronger edge and tilted
tag cost 79 and 43 pixels in the two middle frames.

Ruler now separates the rolling number from the needle. The controlled and
accessible values track the tape. A steady 80 pt flick ends at 206 cm,
down from 207. Separate long captures with coalesced pointer events ended at
205 and 204 cm. These are settled comparisons at 2.8 s versus 2 s. The number
still trails the dark reference by part of one digit in the middle frame.

Window rails use 2 pt. At x=975 the reference covers rows 466–469 and
the candidate covers 467–470, including its antialiased edge. The former
candidate extended to 471. The fractional vertical origin contributes to
the higher pixel count in both themes. The dragged grip extends from 16
to 24 pt. Presets and the rolling visitor total belong to the example.

## Date Range

Clipping the whole preset row cut off the extended separator. Only the scroll
port now clips. The test intersects both painted rectangles with their clips.
Inside a 352 pt panel the upper line spans 351 pt between the half-point
edges, and the lower line keeps its 8 pt insets. At 2× the only changed
pixels lie within x=407–1107, y=828–829 on the full frame. In the cropped
comparison the red channel at x=412,420,424,700,1090,1094,1106 on rows
314 and 315 is 244 in light and 29 in dark across the line in both images.

## Follow-up with matching pointer positions

The reference trace assigned a name once per node. A second recording
reads the live value on each frame. In particular, Window can show Aug 16
at x=406.39 and Aug 13 on the next frame at the same x. The text in a
still cannot identify the pointer event on its own.

For the eight moves in each theme the maximum absolute difference in thumb
centre was 1.40 pt for Elastic, 1.73 for Histogram and 1.23 for Window.
These differences change with rounding to percentages, price steps and days.
At x=429.69 the Elastic thumb centre is 429.14. Its bubble centre changed
from 378.66 to 363.70 (reference 363.71 light and 361.37 dark), and tilt
is −2.79° against −3.33° and −3.19°. The focus outline uses the theme's
72% ink over the actual surface. At (906,516) the settled light and dark
samples now read (75,128,200) and (57,112,192), within one level.

The empty star uses muted ink. The 83 ms tween explicitly selects the
reduced motion snap. The earlier helper passed the custom tween through.
Both price and volume readouts use 500 weight. Six frames per component,
7,650,240 pixels each set, give Rating 56,161 → 55,196, Elastic 43,441 →
35,819 and Histogram 47,313 → 47,353. The heavier price figures cost
40 pixels across the six frames. In the one-month preset rail the live
radius is 12 pt. With the new tracking and inset the selected background
begins at x=325 versus 327 in the desktop 2× crop (previously 321).

## Continuous drag review

Eight moves at 60 Hz use the same pointer positions in both themes.
The render position follows fractional input, while callbacks, spoken
values and labels retain their steps. Releasing settles the remainder.
Maximum center differences in points from the reference were 1.40,
1.73 and 1.23 before the change and 0.05, 0 and 0.18 afterwards for
Elastic, Histogram and Window. Elastic includes the rubber-band end.
Its 100% tag now measures 62.49 pt with a raised shadow. Web text can
trail a move, so a matching pointer can have a different label.

The window plot uses the first and last secants at the endpoints,
averages secants inside, zeroes slopes at reversals and limits each
pair to three times the segment slope in Euclidean norm. On 181
segments reconstructed from the rounded source knots, maximum control
ordinate error is 0.01 in 100 vertical units (0.0144 pt for 144 pt).
The chart package uses a harmonic mean which differs by 3.94 units
on that trace. The desktop polyline samples each cubic in quarters.
The last point has no outer halo.

At the elastic limit an outward release carries bounded velocity into
the responsive spring. The peak is 465.33 pt vs 464.53 light and
465.78 dark, returning to 452.5. The 100% label remains stepped.
