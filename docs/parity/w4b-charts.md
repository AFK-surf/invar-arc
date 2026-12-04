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

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Glyph shapes and advances | most of what is left in every row | Invar draws with the platform UI face; the reference with its web font. Sizes, weights and line heights match. |
| Demo data the reference does not publish | brush (the history before the table's 90 days), ridgeline (raw values: only the five-number summary is published), realtime (the 40 readings before the table's 20) | Synthesised from what is published (the weekly rhythm; values spread by the quartiles; the spike the preview shows); shapes differ by that, not by drawing. Ridgeline's 13.6 % and the brush strip are mostly this. |
| Captured mid-motion | race (the reference was caught a quarter into its autoplay), realtime (its stream scrolls), sankey and funnel (particles / dots) | Ours are drawn at rest (frame 0, flow off) so the picture is deterministic. |
| Streamgraph wiggle | layer centre lines within ~6 pt | Byron–Wattenberg wiggle with our own centring; the reference's baseline constant differs. Same ordering, separators and labels. |
| Treemap / sunburst tile geometry | within ~4 pt | Squarified layout ties broken in data order; small tiles shift a few points. |
| Legend swatch spacing (heatmap levels, waffle, split bar) | 36 pt targets for 11–12 pt swatches (reference 15 pt apart) | Repository room rule: every pointer target is at least 36 pt. |
| Donut dot beside a two-line legend row | on the first line (reference: centred on both) | Invar's craft gate (`first line`) requires a leading mark to sit on its row's first line. |
| Donut legend placement at 480 pt | stacked under the ring (spec: beside it from 460 pt) | The published preview stacks it at its 480 pt card; the threshold is 500 pt so the preview is matched. |
| Bar chart scope | single series with an average line | The published specification (single series, average, scrubbable headline) wins over the brief's grouped / stacked bars. |
| Screen reader tables | a summary in the figure's description and a live reading per step, no hidden table | Invar's said tree reads the figure's summary and each reading; a hidden table of hundreds of cells would cost a node per cell. |
| Sankey upright layout, funnel vertical orientation | not in the previews | Implemented below 420 pt (unit tests), not compared. |
