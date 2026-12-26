# Wave 4B parity: charts

The twenty charts of `packages/arc_charts`, each compared with its live preview on <https://uiarc.dev> (light and dark,
neutral accent, 2×). The heat-map sheets are not committed (each is several MB); they are produced by the commands
below and were reviewed row by row.

## Method

1. **Reference.** `node scripts/capture_uiarc_ref.mjs --slug <slug>` keeps each chart's whole preview
   (`preview.png`, light and dark) and its served rules (`rules.css`, read for strokes, fills, mixes and type).
   `node scripts/capture_uiarc_scene.mjs <slug> ...` keeps the preview's scene: where the demo card, its words,
   segmented switches and switches sit, where the chart's figure is, and the demo's data as the chart's own screen
   reader table (or its labels) publishes it.
2. **Ours.** `python3 scripts/parity_px.py frames --wave w4b` turns the scenes into `packages/arc_shots/src/w4b_px.pion`: each chart in a
   frame the size of its preview, the demo card and words placed where the reference has them, the chart where the
   reference's figure is, fed the same data. `ARC_SHOTS_SET=w4b-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots`
   draws them (Metal, 2×).
3. **Compare.** `python3 scripts/pixel_compare.py --ref <preview.png> --cand <dir>/px4b-<slug>-<theme>.png
   --out-sbs <triple.png>` for each chart and theme (reference | Invar Arc | heat map). The figure below is the share
   of pixels differing by more than 16/255 (what survives type antialiasing).

| Chart | light before → after | dark before → after |
| --- | --- | --- |
| `<LineChart>` | 1.78 % → 1.78 % | 1.76 % → 1.76 % |
| `<BarChart>` | 2.41 % → 1.54 % | 2.36 % → 1.50 % |
| `<DonutChart>` | 2.61 % → 2.61 % | 2.69 % → 2.69 % |
| `<Streamgraph>` | 10.10 % → 9.99 % | 9.98 % → 8.63 % |
| `<BrushChart>` | 7.90 % → 5.13 % | 7.70 % → 5.08 % |
| `<WaffleChart>` | 4.26 % → 4.26 % | 7.21 % → 7.21 % |
| `<SlopeChart>` | 3.75 % → 3.75 % | 3.72 % → 3.72 % |
| `<Sparkline>` | 1.41 % → 1.41 % | 0.97 % → 0.97 % |
| `<Gauge>` | 1.33 % → 1.36 % | 1.33 % → 1.35 % |
| `<ActivityHeatmap>` | 10.22 % → 7.42 % | 8.56 % → 6.33 % |
| `<Ridgeline>` | 17.06 % → 13.61 % | 14.74 % → 12.74 % |
| `<Treemap>` | 14.87 % → 6.58 % | 14.43 % → 9.32 % |
| `<SplitBar>` | 4.55 % → 4.55 % | 3.81 % → 3.81 % |
| `<Beeswarm>` | 5.92 % → 5.92 % | 6.29 % → 6.29 % |
| `<Sunburst>` | 13.92 % → 13.12 % | 11.68 % → 10.72 % |
| `<SankeyFlow>` | 14.10 % → 7.32 % | 14.63 % → 8.09 % |
| `<FunnelChart>` | 5.61 % → 5.61 % | 5.39 % → 5.39 % |
| `<RadarChart>` | 6.92 % → 6.92 % | 6.45 % → 6.45 % |
| `<RealtimeStream>` | 8.92 % → 9.13 % | 8.70 % → 8.90 % |
| `<RaceBarChart>` | 7.00 % → 7.00 % | 5.88 % → 5.88 % |

Overview: `shots/w4b-light.png`, `shots/w4b-dark.png` (every chart in its frame, violet accent; `ARC_SHOTS_SET=w4b`).

## Fixed (were misses)

| Where | Before | Now (as the reference) |
| --- | --- | --- |
| Value axes (bar, brush) | nice ticks over the data (a 100 top for 86 min, 40K for 20.3K users) | the top rounded up to one figure, ticks in thirds (90 / 30, 30K / 10K); pinned in `parity_test.pion` |
| Line chart plot | 6 pt inset above and below the lines | 12 pt above, the baseline on the plot's foot; time labels anchored from their start at the first point to their end at the last |
| Legend rows (line, stream, split bar, radar, beeswarm) | a 36 pt row | 32 pt drawn inside 36 pt targets (the row gives 2 pt back above and below) |
| Bar chart | 62 % accent bars at any width | at most 28 pt wide on the band's step; 62 % / 76 % (dark) accent mix, 24 % / 34 % while another bar is read; pinned |
| Treemap | 13 pt labels, branch tiles unshaded (their measure 0), one shade strength | 12 / 500 labels 8 pt in; a branch shades by its leaves' value-weighted measure; mix 0.17 + 0.32 k (dark × 0.8); pinned |
| Sankey | every column centred | the first column fills from the top, later columns settle to the foot (flows fall as they narrow); pinned |
| Ridgeline | a fixed 2.4 rows of room above the first ridge; median scale outside the plot | as much room as the ridges reach above the first row; the scale inside the plot so the tooltip passes over it |
| Activity heatmap | months 6 pt nearer the grid; a levels caption at rest | 26 pt month row; no caption at rest (the bubble names the day) |
| Streamgraph | the fifth and sixth layers in dark greys; axis labels 14 pt under the plot | light neutral steps for layers past the four hues; labels 9 pt under |
| Sunburst | 28 pt centre value, 20 pt under the breadcrumb | 24 pt value, 16 pt gap; ring names that would meet another give way |
| Funnel | long step names on one line (they ran into the next step) | wrapped onto two lines above the count; pinned |
| Compact numbers | one decimal under 10 (32K) | one decimal under 100 (31.6K, 61.2K), as the reference's headings |
| Tooltips | faded in through half-opacity | whole or gone with a 0.96 → 1 scale (half-seen, its words showed through over the plot's: Invar's words-over-words gate) |
| Series hues (fixed after the wave) | the third and fourth hues up to 20 per channel off (up to 72 on other accents) | `scripts/gen_palette.py` now clips the reference's own `oklch(from var(--accent) ...)` series rules to sRGB channel by channel, as the browser draws them: all four hues of every accent, light and dark, equal the live preview's pixels (63 of 64 exactly, one off by 1); the neutral ones are the reference's own sRGB fallbacks, pinned in `tokens_test.pion` |

**Fixed (were misses), against the live page at rest and in motion**

Read frame by frame at 60 a second, light and dark, from the rendered page only; ours is drawn from the same scene and
the same presses. Where the page and its published specification disagree, the page wins.

| Where | Before | Now |
| --- | --- | --- |
| Value axes (line, bar, brush) | thirds of a rounded top; a new range swapped its ticks at once | about four steps of 1, 2, 3, 5 or 10 (437: 600 by 200s); lines and ticks of the old scale clear as the new ones come, the plot gliding between the two |
| Bar chart | the headline swapped, bars of a new range grew from nothing | the headline's digits roll (the display face, 24 pt); bars kept by a range slide to their new places, those that come and go do so beside them; the ones that come grow one after the other, 3 ms apart, nearest first |
| Line chart | the headline swapped; a hidden series faded where it was | the digits roll; the swatch shortens as its series goes; a 3 pt swatch, a half-strength strike |
| Donut | the read segment lifted; a hidden row stayed as it was | no lift; the ring closes round a hidden segment on the smooth spring, the numbers ahead of it on the quick one; centre words turn in place; a row's wash and its words ease to the hidden look |
| Sparkline | the curve crossed from one range to the next point by point, kinking when their counts differ | the curve itself moves, at 144 places across; the value and the words beside it take their places over a few frames |
| Gauge | the number swapped, words rose | number and arc move together, the band's ink over 140 ms from where the count crosses; radius 42 and stroke 9 of 100; the words keep what the old and the new share |
| Activity heatmap | a caption, one size for every label, a year faded in | the count rolls and the year turns; days change one after another from corner to corner, backwards for an earlier year; month names slide to their weeks; a two-line bubble 8 pt over the day |
| Split bar | one readout, labels cut where they did not fit | labels sit in the bar or in a lane under it, joined by a leader; the readout turns between the total and what is read; the last one shown shakes when asked to go |
| Brush chart | the raw line at every range; the crosshair in the border's ink | far out the seven day average takes over from the raw line, in a band running straight from each week's lowest and highest to the next's, and the tooltip names them; a crosshair at 45 % of the ink; events 18 pt from the top; the overview's own window, handles and dots |
| Slope chart | labels pushed down the column; the lines jumped as the scale changed | labels stand about the middle of where they would be and go there on the lines' spring; lines go from place to place; dots clear of what meets them; the tooltip gives the change and the rank |
| Tooltips | figures of their own widths in a row's name | every figure as wide as the next, the box measured so; once nothing is read, the card left empty fades over 150 ms |
| What a pointer or a press recolours | the waffle's row wash, a hidden series' name and the sparkline's change took their colour at once | over 140 ms |
| Washes that ease into another (`arc_parts::eased_ink`) | colours mixed as if both were solid: a pale wash fading out flashed grey | each colour counted by how solid it is |
| Waffle chart | cells dipped and set off one after another | all cells go at once on the smooth spring, each category's in the order they stood; a frame shows its colour at once, what it holds follows in 140 ms |
| Accent as words and lone lines (race bars' first group and play mark, radar and chord's first hue, a ridge's lit name, a tile's ring) | the filled accent, too deep in the dark | the brighter link blue the page uses there (`lead_ink`) |
| Funnel | the taper redrawn at once on a new view; counts swapped | the shape, the counts and the shares glide together; split bands grow from the whole; 1.75 pt dots drift through while it flows |
| Race bars | rows swapped in steps; one ink per bar | bars grow and pass each other on one drawn time that follows the one playing; a tint with a full hue rim, thinning into the corners; words step aside while rows cross |
| Radar | shapes swapped; one tooltip width | shapes glide corner by corner; the axis read lights with its markers; names as the page sets them |
| Ridgeline | ridges of one strength; the scale over the tooltip | the ridge read lifts in full hue and the rest step back over 140 ms; its median line, share and name read together |
| Sankey | flows recoloured at once | the part of every flow that passes through what is read grows along it from the source; the rest dims in the page's own mix; dots drift; bands glide between quarters |
| Streamgraph | our own baseline; names placed for good | the published wiggle; a new range morphs whatever its length; a name keeps its place until another is a fifth thicker, starts at the edge when its layer is thickest there, and shows from 20 pt of layer; dates new to the axis fade in over 100 ms, a week marked before and after stays |
| Treemap | a zoom faded from one level to the next | every tile travels from where it was to where it goes, those of the new level grow out of their parent; crumbs come in from the left; two rings: the tile read and the one that holds it |
| Beeswarm | dots placed at once | dots set off one after another and settle; those of a hidden group shrink where they are; lanes and axis come and go with them |
| Chord diagram | ribbons swapped | ribbons and arcs glide; one group read alone keeps its own ribbons, the rest step back; names move with their arcs |
| Realtime stream | the line stepped with each reading | the window slides steadily, its scale gliding; the reading counts; the live mark breathes |
| Sunburst | a zoom faded | every arc turns and widens on the smooth spring, the opened ring fading as it reaches the middle; the path lit from the ring and from the legend; the middle's figure rolls |
| Rolling figures (`arc_data` counter) | a sign lost as the count of digits changed (`$49.8K` to `049.8K`) | what stands before the first digit and after the last stays there; a counter that leaves whole fades as it stands; pinned |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Glyph shapes and advances | most of what is left in every row | Invar draws with the platform UI face; the reference with its web font. Sizes, weights and line heights match. |
| Demo data the reference does not publish | brush (the history before the table's 90 days), ridgeline (raw values: only the five-number summary is published), realtime (the 40 readings before the table's 20) | Synthesised from what is published (the weekly rhythm; values spread by the quartiles; the spike the preview shows); shapes differ by that, not by drawing. Ridgeline's 13.6 % and the brush strip are mostly this. |
| Heatmap level swatches | targets 15 pt wide, 36 pt high | The page has them 15 pt apart; wider targets would lie over each other. |
| Donut dot beside a two-line legend row | on the first line (reference: centred on both) | Invar's craft gate (`first line`) requires a leading mark to sit on its row's first line. |
| Donut legend placement at 480 pt | stacked under the ring (spec: beside it from 460 pt) | The published preview stacks it at its 480 pt card; the threshold is 500 pt so the preview is matched. |
| Bar chart scope | single series with an average line | The published specification (single series, average, scrubbable headline) wins over the brief's grouped / stacked bars. |
| Screen reader tables | a summary in the figure's description and a live reading per step, no hidden table | Invar's said tree reads the figure's summary and each reading; a hidden table of hundreds of cells would cost a node per cell. |
| Sankey upright layout, funnel vertical orientation | not in the previews | Implemented below 420 pt (unit tests), not compared. |
| Donut, the read segment | — | The specification lifts it; the page does not, and neither do we. |
| Waffle, the flight | — | The specification has cells dip and set off in turn; the page moves them together, and so do we. |
| Slope labels passing each other | up to about 10 frames | The framework allows no words over words: the label that is passed over clears while the two are in one place; the page draws one over the other. |
| Tooltips and changing words | 1–4 frames | The same rule: a tooltip is whole or gone, and new words follow the old where the page crossfades them. |
| Waffle, a cell between two hues | one channel up to 60 of 255 off, about 4 frames | The page eases to colours outside sRGB and clips each frame; ours are 8-bit sRGB from the start. Both ends and the timing match. |
| Moving dots of the funnel and the sankey | places differ | Theirs are random on every visit. Size, speed and strength match; how fast the sankey dots sway across their band is our estimate. |
| Sankey on a new quarter | about 1 frame | The page takes its dots away for a frame and starts them again; ours carry on. |
| Beeswarm axis words | about 5 frames | Old words leave at once, new ones come in: both would stand over each other. |
| Sunburst legend and crumbs on a zoom | 3 frames | The rows hand over in turn (no words over words). |
| Streamgraph names that change places | up to 2 frames | The page moves them in one frame; ours fade in at the new place (no visible word may leap). |
| Treemap, a share of 48.1 % (page: 48 %) and sunburst 18.3 % (page: 18.2 %) | one tenth | The demo's published figures are rounded; ours are worked out from them. |
| Split bar's legend | 34 pt rows | The page's rows are 34 pt apart; 36 pt targets would lie over each other, which the craft gate forbids. |
