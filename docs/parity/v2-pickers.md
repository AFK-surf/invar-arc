# Picker and chart interaction checks

Arc v2 previews on December 24, 2026, compared with two offscreen renders at 2× with the same demo data and fonts. Each row sums rest, an intermediate frame near the recorded interaction and the settled frame. Counts include shadows, text, example content and pointer timing. A pixel counts once when the largest absolute RGB channel difference exceeds 24.

| Preview | Mode | Before | After | Pixels | Before % | After % |
|---|---|---:|---:|---:|---:|---:|
| checkbox | light | 13000 | 13000 | 3825120 | 0.340 | 0.340 |
| checkbox | dark | 12501 | 12501 | 3825120 | 0.327 | 0.327 |
| radio-group | light | 46419 | 46419 | 3825120 | 1.214 | 1.214 |
| radio-group | dark | 44168 | 44168 | 3825120 | 1.155 | 1.155 |
| switch | light | 4103 | 4103 | 3825120 | 0.107 | 0.107 |
| switch | dark | 4316 | 4316 | 3825120 | 0.113 | 0.113 |
| segmented-control | light | 4422 | 4422 | 3825120 | 0.116 | 0.116 |
| segmented-control | dark | 4234 | 4234 | 3825120 | 0.111 | 0.111 |
| rating | light | 52513 | 46948 | 3825120 | 1.373 | 1.227 |
| rating | dark | 51812 | 52385 | 3825120 | 1.355 | 1.369 |
| slider | light | 55130 | 52781 | 3825120 | 1.441 | 1.380 |
| slider | dark | 56471 | 53595 | 3825120 | 1.476 | 1.401 |
| elastic-slider | light | 24233 | 22592 | 3825120 | 0.634 | 0.591 |
| elastic-slider | dark | 27126 | 25746 | 3825120 | 0.709 | 0.673 |
| range-histogram-slider | light | 59438 | 57762 | 3825120 | 1.554 | 1.510 |
| range-histogram-slider | dark | 63497 | 61029 | 3825120 | 1.660 | 1.595 |
| ruler-slider | light | 64926 | 39553 | 3825120 | 1.697 | 1.034 |
| ruler-slider | dark | 58907 | 37264 | 3825120 | 1.540 | 0.974 |
| window-range | light | 185299 | 185285 | 3825120 | 4.844 | 4.844 |
| window-range | dark | 182130 | 181281 | 3825120 | 4.761 | 4.739 |
| lens-range | light | 162550 | 148478 | 3825120 | 4.250 | 3.882 |
| lens-range | dark | 166046 | 153514 | 3825120 | 4.341 | 4.013 |
| calendar | light | 70370 | 73092 | 3876612 | 1.815 | 1.885 |
| calendar | dark | 68546 | 71521 | 3876612 | 1.768 | 1.845 |
| date-picker | light | 66063 | 61923 | 4281192 | 1.543 | 1.446 |
| date-picker | dark | 57465 | 57477 | 4281192 | 1.342 | 1.343 |
| date-range-picker | light | 137504 | 131480 | 4163496 | 3.303 | 3.158 |
| date-range-picker | dark | 128011 | 137576 | 4163496 | 3.075 | 3.304 |
| time-picker | light | 44958 | 44556 | 3825120 | 1.175 | 1.165 |
| time-picker | dark | 42837 | 42608 | 3825120 | 1.120 | 1.114 |
| emoji-picker | light | 202988 | 198875 | 3825120 | 5.307 | 5.199 |
| emoji-picker | dark | 204104 | 201163 | 3825120 | 5.336 | 5.259 |
| signature-pad | light | 67780 | 69833 | 3825120 | 1.772 | 1.826 |
| signature-pad | dark | 67175 | 69997 | 3825120 | 1.756 | 1.830 |
| file-dropzone | light | 112489 | 112446 | 3832476 | 2.935 | 2.934 |
| file-dropzone | dark | 103931 | 103935 | 3832476 | 2.712 | 2.712 |
| dialog | light | 49162 | 49162 | 1621800 | 3.031 | 3.031 |
| dialog | dark | 62581 | 62581 | 1621800 | 3.859 | 3.859 |
| dot-matrix-loader | light | 37437 | 37437 | 1684800 | 2.222 | 2.222 |
| dot-matrix-loader | dark | 36433 | 36433 | 1684800 | 2.162 | 2.162 |
| sparkline | light | 24949 | 18400 | 1161120 | 2.149 | 1.585 |
| sparkline | dark | 22406 | 16809 | 1161120 | 1.930 | 1.448 |
| bar-chart | light | 47993 | 47140 | 2772960 | 1.731 | 1.700 |
| bar-chart | dark | 48560 | 47897 | 2772960 | 1.751 | 1.727 |
| color-picker | light | 86954 | 86578 | 2277600 | 3.818 | 3.801 |
| color-picker | dark | 79052 | 72836 | 2277600 | 3.471 | 3.198 |

## Interaction checks and remaining differences

* Dialog reversals at 40 ms and 45 ms retain panel opacity, scale and scrim opacity. The opening stills do not exercise interruptions. Tests cover both directions.
* Sparkline uses one-sided endpoint tangents and an animated guide. The wheel baseline and bar unit now share a closer baseline. Guide position and rolling digits depend on the input frame. The earlier overlap with Total has no confirmed cause.
* Histogram release speed can add at most one bin. For a 50 pt drag the fast release ends at 165 and the slow or paused release at 150. Recorded drag samples differ from a constant-step replay. The ruler throw remains sensitive to this difference.
* Calendar selection still trails the light intermediate frame by 35 pt horizontally. The final center is within 2 pt. The one-month date range popup shifts up near the viewport edge by about 27 pt more than the reference. Its preset row still reflects pointer hover.
* Color picker content measures 304 × 438 pt. The light panel edge differs by roughly half a point. Reveal clipping and shadows still change the bottom edge in motion.
* Emoji ordering, avatar substitutes, icon silhouettes, sample series and text rasterization contribute to the remaining counts. Dot labels and chart header styling belong to the demo. Both render sets use the same demo styling.

## Letter spacing

Read off the rendered pages (computed style, every word of the preview and of its opened panel, light): the pickers'
words take the page's own spacing, -0.065 pt (-0.07 pt outside the components, where the page is set at 14 pt), whatever
their size. At 0 are only a button's own words (Today, Clear, Cancel, Apply, Retry, Upload photo, PNG, SVG, Sign, the
color format, the contrast grade), the color picker's trigger, which is a button, and the emoji.

| | Before | After |
| --- | --- | --- |
| 39 runs of words across 15 pickers | 0 | -0.065 |
| File dropzone's limits; avatar upload's title | -0.14; -0.15 | -0.065 |
| Buttons drawn as plain labels (8) | -0.065 | 0 |
| Ruler's unit | 14 on 15.4 | 13 on 14.3, as measured |

Words measured to be centred (a slider's marks, the ruler's figures, the window range's ticks, the signature's hint) are
now drawn at the spacing they were measured at. `spacing_test.pion` holds every drawn word to this.
