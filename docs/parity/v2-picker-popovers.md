# Picker panels and calendar

Measured the December 24 v2 previews at 2× with Inter and replayed the same actions in Tester.
Positions and sizes below are in points. The one-month preview has a 566 pt crop over a taller
viewport. Keeping placement within that crop alone moved the whole range panel up 28 pt.
The production control still uses the available window.

| Measurement | Reference | Previous | Current |
| --- | --- | --- | --- |
| Calendar card height / heading y | 402.63 / 72.84 | 398.57 / 70.85 | 402.57 / 72.85 |
| Date panel height / Clear x | 414.6 / 166.3 | 414.29 / 160.5 | 414.57 / 166.5 |
| Time list height / row height | 250 / 36 | 251 / 35 | 250 / 36 |
| Range panel x, y, width, height | 203.63, 109, 352, 483 | 210.84, 81.2, 352, 484.8 | 202.84, 109, 352, 484.8 |
| Color panel width / height | 304 / 438 | 304 / 438 | 304 / 438 |
| Hex minimum width / contrast gap | 66.64 / 10 | 56 / 6 | 67 / 10 |

The temporary calendar card includes the reference padding. The calendar uses weight 500 for
today and the chosen day. Selected ink switches when the moving disc covers the target center.
The range rail fits all four presets and keeps scrolling for longer labels. Field arrows now use a
spring in place of a 90 ms tween. Color swatches have a 1 pt black edge at 8% opacity. The add
control has no dashed outline. The color panel still starts 1.2 pt to the right and 1 pt lower
because it follows the trigger. Natural line boxes and the 36 pt action targets leave the range
panel 1.8 pt taller and the date panel 0.03 pt shorter.

## Layout and motion

One-month expansion previously measured a box constrained by the height being animated.
At frame four the measured box height followed the panel height plus 357. Multiplication by
0.12278 on each pass caused 13 layouts. The panel now reveals a fraction of the full 336 pt
wide content. The bottom padding interpolates from the remaining 30 pt of a 38 pt trigger to
8 pt. A compositor shift keeps the top aligned. Color uses the same approach below its header.
At 60 Hz each of the 24 opening frames takes one pass. The regression replays 48 frames of
open and close, then closes after five opening frames in both themes for all four panels.

The reference summary and day count stay at y 507 and 526.84. The old summary slid 44 pt
while opacity went from .45 to 1 in 240 ms and the buttons stayed opaque. The two measured
opacity curves fit the enter easing over 140.28 and 140.08 ms. Both groups now fade in over
the first 140 ms of a single 400 ms clock. Their resting text positions are 508 and 527.
Fractional shifts snap within half a point. The reference actions start at 552.23 against
549.8 for our 36 pt hit areas.

Compare motion from the first observed change in each trace. Range width/height RMS error
fell from 12.92/36.76 to 0.95/3.35 in light and 12.56/35.76 to 0.88/2.99 in dark.
Calendar x/y fell from 3.44/1.18 to 3.07/0.50 and 5.60/1.48 to 5.49/0.91.
The 60 Hz replay measured 672 frames across both themes. Every active frame needed one
layout and every idle frame zero. The range clip alone controls the exit. A second
vertical offset had caused two layouts on exit frames two and eight in both themes. Date fades in on
a 140 ms enter curve and Color on a 100 ms curve. Date opens on muted gray with the
link edge, Time keeps its surface and uses the fill accent. In dark mode these edges
are #59A4FF and #297CEF. Time uses a #1F2633 selected row without a bottom fade.
The previous-month control is disabled where the example supplies a minimum date.
The reference Date divider is visible in the light intermediate frame at y 458,
red 244 on 255. Ours has red 244 at y 457. The 4 pt today marker starts one line
height below the cell center. The endpoint band extends 1 pt beyond the discs.

## Desktop replay and reversals

The following counts compare the previous implementation with this revision against the
same desktop preview at 2×. A pixel counts if any RGB channel differs by 25 or more.
The range preview now has a fine pointer over Yesterday. Its settled background is
foreground at 4%. The top rule spans the panel and the footer rule retains its inset.
Month buttons use secondary text when available and muted text at full opacity at a
boundary, with a not-allowed cursor. The reference range stops at December. Forcing
the disabled attribute for 350 ms on Calendar and Date gave the same muted lightness
(0.52 light, 0.67 dark) as the disabled forward button on Range.

| Panel | Light middle | Dark middle | Light end | Dark end |
| --- | --- | --- | --- | --- |
| calendar | 16,866 → 16,866 | 14,333 → 14,333 | 13,511 → 13,511 | 12,843 → 12,843 |
| date-picker | 22,952 → 21,710 | 21,989 → 21,500 | 25,370 → 25,370 | 24,508 → 24,508 |
| time-picker | 15,733 → 15,764 | 16,749 → 16,773 | 12,429 → 12,383 | 12,317 → 12,272 |
| date-range-picker | 32,441 → 32,455 | 25,009 → 25,006 | 23,582 → 23,609 | 23,932 → 23,942 |
| color-picker | 31,265 → 34,963 | 32,435 → 25,725 | 23,862 → 22,348 | 24,754 → 22,125 |

The screenshots use the closest captured visual phase for Calendar and Range. The browser
records metadata before capturing the image. For Calendar the light screenshot at
127.2 ms showed x 382.51 against 356.10 in the 133.3 ms replay. Aligning the first visible
change in the two traces leaves 344.34 versus 334.68 at +100.1 ms and 360.73 versus 355.11
at +116.7 ms. The timing of the capture explains part of the gap. The spring still trails
the reference. The desktop Range screenshots show about 316 and 303 pt of width despite
metadata widths of 264 and 235. The replay uses frames 11 and 10 respectively.

The earlier dark Time middle count grew from 15,557 to 16,749. The selected row region
added 1,314 pixels and the rest lost 122. The lower edge is about 1 pt off. Changing the
selected blue channel from 43 to 51 put two rows above the threshold against 25.
The larger link-colored check adds another 24 in motion and removes 45 at rest after opening.
The checker reds at x 364 and y 644/654 now match the sampled 253/213 and 45/76.

Date fades on a reversed enter curve over 130 ms and shrinks to 97%. Time takes 100 ms
and shrinks to 98%. Their first absent light frames came at 144 and 110 ms. The range
retains a single opening clock and transfers velocity into a critically damped spring
at 30 per second on close. With reduced motion Date, Time and Color disappear on the
first sample and Range returns directly to trigger height.

Color uses the visible clip edges. Width and height open at rates of 48 and 54 per
second. Across the first 300 ms from the first observed change, mean absolute errors
in width/height are 4.74/14.22 pt light and 4.80/14.58 pt dark. The first sampled web
heights were already 250 and 276 pt against 146 pt. From 100 ms onward the height
error is below 7 pt. The longer reveal increases the light middle pixel count.

On Escape at visible frame five, the reference heights are 407.85 and 434.11 pt against
414.46 pt in the replay. Rescaling each closing excursion about 44 pt to its own
starting height gives mean absolute errors of 6.57 and 8.62 pt over paired samples
including the origin. The dark trace skips a frame and still has opacity 0.494 at
166.6 ms, after our panel has unmounted. Color holds its entry opacity and fades
late over a 160 ms exit. On reopening six frames after Escape, the reference dips
briefly below its previous opacity. The replay rises continuously from 0.927 to 0.955.
Closing and reopening preserve spring velocity. The tests interrupt at frames two
and five and check intermediate alphas and sizes in both themes.

## Shadow measurements

The default shadow accepts an opacity multiplier for an attached menu. The following
values are the computed panel box shadows.

| Panel | Theme | Computed value |
| --- | --- | --- |
| Date, Time | Light | `oklch(0 0 0 / 0.1) 0px 8px 24px -8px, oklch(0 0 0 / 0.035) 0px 1px 3px 0px` |
| Date, Time | Dark | `oklch(0 0 0 / 0.45) 0px 10px 28px -8px` |
| Date Range, Color | Light | `oklch(0 0 0 / 0.16) 0px 16px 36px -10px, oklch(0 0 0 / 0.05) 0px 2px 6px -2px` |
| Date Range, Color | Dark | `oklch(0 0 0 / 0.6) 0px 18px 44px -10px, oklch(1 0 0 / 0.04) 0px 0px 0px 1px` |

Color also has an outer filter. Its drop-shadow blur is already a standard deviation.
Light uses black at 12% with offset (0, 18) and sigma 36, then black at 6% with
offset (0, 2) and sigma 6. Dark uses black at 50% with offset (0, 20) and sigma 44.
The inner clip and outer layer cast the light shadows separately.

Red-channel attenuation at 2, 4, 8, 16, 24, 32 and 40 pt outside the left edge
in the intermediate frame follows the measured falloff within one level.

| Theme | Reference | Previous | Current |
| --- | --- | --- | --- |
| Light | 21 18 15 11 8 6 4 | 14 12 8 3 1 0 0 | 21 19 14 11 8 6 4 |
| Dark | 8 7 7 6 5 4 3 | 6 5 4 2 1 0 0 | 7 7 6 5 4 3 3 |

The single-layer box shadow approximation lacks negative spread. At 16 pt, Date
and Time measure 0 versus 0 in light and 0 versus 1 in dark. Range measures
3 versus 2 in light and 2 versus 2 in dark.
