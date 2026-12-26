# Wave 3B parity: pickers

Heat-map sheets are not committed (each triple is several MB); regenerate them locally with the commands below.

## Method

Reference: each component's live preview on <https://uiarc.dev> captured with headless Chrome over CDP at 2×, light
and dark, neutral accent (`node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>`: `preview.png`
plus the component's own CSS rules, `rules.css`, read for sizes, radii, colours and type). The Wave 3B entries in
`scripts/uiarc_cases.mjs` take the whole preview (no per-control cases yet). Ours: each picker alone in a
reference-sized 628 × 520 frame with the reference demo's words and values (`ARC_SHOTS_SET=w3b-px`, Metal 2×,
`packages/arc_shots/src/w3b_px.pion`). `python3 scripts/parity_px.py --wave w3b --ref <captures> --cand <out>` moves
our frame onto the reference by the offset between the two content boxes (refined by the best match within a few
pixels: the demos place their components differently), then writes a half-size triple per slug and theme (reference |
Invar | heat map) and the metrics of `scripts/pixel_compare.py`.

Share of pixels differing by more than 24 / 255 after the fixes:

| Component | light | dark | Component | light | dark |
| --- | --- | --- | --- | --- | --- |
| Checkbox | 0.49 % | 0.47 % | Lens range | 4.20 % | 4.22 % |
| Radio group | 1.79 % | 1.66 % | Calendar | 0.80 % | 0.78 % |
| Switch | 0.07 % | 0.08 % | Date picker | 0.49 % | 0.47 % |
| Segmented control | 0.10 % | 0.10 % | Date range picker | 0.20 % | 0.19 % |
| Rating | 1.19 % | 1.23 % | Time picker | 0.34 % | 0.32 % |
| Toggle group | 1.98 % | 1.96 % | Color picker | 0.13 % | 0.25 % |
| Slider | 2.46 % | 2.08 % | Emoji picker | 7.03 % | 7.07 % |
| Elastic slider | 2.60 % | 1.74 % | Signature pad | 2.27 % | 2.29 % |
| Range histogram slider | 2.40 % | 2.24 % | File dropzone | 3.35 % | 3.22 % |
| Ruler slider | 0.87 % | 0.86 % | Avatar upload | 4.43 % | 4.44 % |
| Window range | 4.94 % | 4.93 % | | | |

**Fixed (were misses)**

| Where | Before | Now (matches the reference) |
| --- | --- | --- |
| Radio group | the highlight's control-colour edge was hidden under the row's own border | the chosen row's edge takes the control colour as the highlight lands |
| Slider | ticks inside the fill were drawn under it; the last mark label ellipsized ("10…") | ticks over the fill (glyph colour at 60%), labels centred and kept inside the control |
| Slider, dragged | the thumb grew before it was held and its halo was tinted; the bubble was cut to a line and its digits with it | the thumb is 1.14 only while held; the bubble is 28 pt, its digits roll through all of it, out of focus for its first two frames; its shadow (11 pt, 6 down, 2.8 % light and 17 % dark) falls on the thumb; the readout's digits roll too |
| Lens range, dragged | the lines bent about the wrong place and the thumb went from step to step | the lens is the reference's curve at rest, under the pointer and held (0.44, 0.78, 1); the thumb stays under the pointer and springs to its step when let go; the bubbles follow it, their tips over the thumbs |
| Radio group, chosen | the card's tint slid from row to row | each card's edge and tint, and its mark, fade in place over 140 ms; the dot is as clear as its mark, from 0.4 of its size on the snappy spring |
| Range histogram slider | the lit bars were not cut at the thumbs (a node's clip cuts what it holds, not its own drawing) | the lit copy is a box inside the clip: bars cut exactly at each thumb |
| Window range | the muted copy was faded as a whole, its line showing dots at every joint | the muted line is the series colour mixed 32% into the ground, the area 3.2% |
| Color picker | the checkerboard under the chip and the opacity track had square corners | the checkerboard is clipped round with them |
| Ruler slider | major tick labels ellipsized ("1…") | labels centred on their ticks, full width |
| Emoji picker | the search field pushed the tone button out of the 352 pt picker | the field shares the row (basis 0); the preview glyph is no longer cut |
| Emoji picker, frame by frame | categories, names and cells were our own; the tones appeared at once; the pressed tab could give way to its neighbour | nine tabs in the reference's order with its marks, "Smileys and people" one category, names capitalised, cells the width's share; the tones unroll out of their button and roll back; the pressed tab stays current where the grid comes to rest, also out of a search |
| File dropzone, frame by frame | the title swapped at once, rows came and went at their full height, the bar vanished | under the pointer the target takes the quiet ground and dashes in the muted ink over 140 ms; the dashes close and the title's words change in turn as a file comes over; rows open and close on the smooth spring, out of focus on the way; the bar and its percentage share one spring and close once sent; the row's words at the reference's places |
| Avatar upload | an empty message line held room under the hint | the message line is laid out only while it says something |
| Switch, checkbox, segmented control | colours changed at once or on the control's spring | grounds and edges ease over 140 ms, the thumb, the check's stroke and the highlight on the reference's springs, frame by frame |
| Switch | the hairline drawn inside the 18 pt thumb left 17 pt of it white | the hairline runs round the outside: 18 pt of white, light and dark, on and off |
| Toggle group, dark | the chosen ground was the accent's soft one | the control colour mixed 14 % into the surface |
| Toggle group, two neighbours pressed | a hairline of the surface between their fills where the edges met between pixels | one under the other by half a point once joined |
| Checkbox | a bright dot where the check's stroke starts as it is drawn | one ink, the mark faded as a whole |

**Kept on purpose**

| Difference | Why |
| --- | --- |
| Glyph shapes / advance widths | Invar draws with the platform UI face; the reference uses Inter. Sizes, weights and line heights match. |
| Toggle group icons: lines 14 pt wide and slightly heavier (reference 13 pt), a shorter U | The icon set's own marks. |
| Demo scenery (avatars and portraits, "Adopt and sign", sample photos, the "Try a failure" row, the window range's trend icon, the lens demo's own period switch) | Part of the reference demos, not of the components; most of the remaining % of avatar upload, window range and lens range. |
| Emoji picker frame | The reference preview shows a chat composer with the picker closed; our frame shows the picker open (the component itself). |
| Radio rows r 20.5 (reference 14), mark on the title's first line (reference centred on the row) | The craft gate: a mark beside two lines sits on the first, and a round mark in a corner makes that corner concentric. |
| File row type icon on the name's line | Same first-line rule. |
| Date picker popover r 32, date range panel r 26, color picker panel r 22 (reference 20) | Concentric with the round buttons in their corners (craft gate). |
| Time list shows six whole rows (226 pt, reference up to 250) | Rows cut by the list's edge fail the 36 pt room rule. |
| Signature pad exports SVG and the point set (reference PNG and SVG) | No raster encoder in the dependency set; the SVG and points are lossless. |
| Avatar upload hands over the original bytes and the crop square (reference encodes the crop) | Same reason; the caller's storage cuts and encodes. |
| Hidden words under opening layers (tone menu, date range panel, time list) step aside at once instead of cross-fading | The words-over-words gate. |
| Emoji: a selected set with its own search words; the drawings are the system font's | No emoji data in the dependency set. A newer drawing can be wider than its cell on some systems and is cut there. |
| Words that change in turn (dropzone title and status) come 2 to 3 frames after the old | The words-over-words gate. |
| Dropzone, a file held over it while the pointer already was: the accent's ground (the reference keeps its hover look) | A file held over it says so whatever the pointer did before. |
| Dropzone rows in our frames have no picture | The component takes one (`thumb`); the demo gives none. |
| No release momentum on the slider, no rubber band on the range histogram, no paste into the dropzone | Left for a follow-up; drag, keys and drops work as specified. |
| The slider's bubble is whole from its first frame (the reference's fades in over three) | It lies over the header's words, which would show through. |
| The slider's digits stop at the value let go at (the reference's spin on through others for 300 ms) | A readout never shows a value the slider does not have. |
| One locale (en-US) for month, weekday and time names | The `locale` prop is accepted and ignored. |
