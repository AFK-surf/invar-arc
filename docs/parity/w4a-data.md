# Wave 4A parity: data

Sheets (not committed, they are several MB each; attached to the PR review): `w4a-parity-{light,dark}-{1,2,3}.png`,
one row a component: reference | Invar Arc | heat map. Overview pictures: [`shots/w4a-light.png`](../../shots/w4a-light.png),
[`shots/w4a-dark.png`](../../shots/w4a-dark.png).

## Method

Reference: each component's live preview at 2× (light and dark, neutral accent) from
`scripts/capture_uiarc_ref.mjs --slug <slug>` (`preview.png`, plus `metrics.json` and `rules.css`, read for
sizes, radii, type and colours while building). Ours: the same scene (the demo's words and data) drawn by
`packages/arc_shots/src/w4a.pion` in a frame the reference preview's size (628 pt wide, its own height),
`ARC_SHOTS_SET=w4a-px`, Metal at 2×, taken 3 s in. Compared with `scripts/pixel_compare.py` (centred on the same
canvas, no offset search): share of pixels differing by more than 2/255 (strict) and 16/255 (loose: what survives
font antialiasing), and the RMSE.

| Component | loose, first pass (light) | light: strict / loose | dark: strict / loose | RMSE (light) |
| --- | --- | --- | --- | --- |
| pagination | 0.33 % | 0.46 % / 0.33 % | 0.45 % / 0.33 % | 5.6 |
| avatar | 1.68 % | 2.53 % / 2.04 % | 2.50 % / 2.02 % | 19.1 |
| avatar-group | 1.18 % | 2.03 % / 1.19 % | 2.00 % / 1.16 % | 11.2 |
| badge | 2.21 % | 15.79 % / 2.75 % | 15.78 % / 2.65 % | 21.9 |
| presence-stack | 2.72 % | 8.98 % / 3.08 % | 8.94 % / 3.03 % | 23.9 |
| card | 23.32 % | 31.60 % / 23.68 % | 31.55 % / 21.26 % | 68.6 |
| metric-card | 2.54 % | 3.57 % / 1.69 % | 3.49 % / 1.62 % | 17.4 |
| empty-state | 2.05 % | 1.75 % / 1.33 % | 1.73 % / 1.32 % | 16.8 |
| metric-ticker | 1.55 % | 23.39 % / 1.55 % | 23.37 % / 1.53 % | 19.0 |
| animated-counter | 0.89 % | 3.43 % / 0.89 % | 7.89 % / 0.89 % | 14.9 |
| data-grid | 7.68 % | 24.09 % / 7.28 % | 23.83 % / 6.46 % | 41.7 |
| sortable-data-table | 5.25 % | 16.93 % / 5.25 % | 16.73 % / 4.99 % | 29.7 |
| tree-table | 4.33 % | 18.16 % / 4.33 % | 17.89 % / 4.27 % | 27.0 |
| tree-view | 1.72 % | 22.11 % / 1.72 % | 22.09 % / 1.70 % | 14.9 |
| reorderable-list | 2.58 % | 7.40 % / 2.58 % | 7.38 % / 2.54 % | 20.3 |
| filter-toolbar | 1.53 % | 6.82 % / 1.41 % | 6.80 % / 1.37 % | 13.8 |
| code-block | 1.65 % | 4.04 % / 1.65 % | 4.46 % / 1.42 % | 16.8 |
| json-viewer | 3.00 % | 17.33 % / 3.70 % | 17.03 % / 3.66 % | 25.3 |
| timeline | 5.79 % | 55.81 % / 5.79 % | 55.85 % / 5.57 % | 37.6 |
| comment-thread | 7.98 % | 23.03 % / 8.40 % | 23.09 % / 8.15 % | 38.2 |
| chat-thread | 16.16 % | 49.63 % / 15.64 % | 51.14 % / 15.56 % | 72.6 |
| image-compare | 60.83 % | 67.53 % / 60.83 % | 67.59 % / 61.00 % | 55.7 |
| carousel | 38.79 % | 43.71 % / 38.79 % | 43.51 % / 40.18 % | 41.1 |
| card-stack | 5.57 % | 16.35 % / 5.57 % | 17.12 % / 6.37 % | 40.1 |

The strict share is dominated by glyph shapes (the platform face against the reference's web font) and, where the
demo draws chrome around the component (headings, demo buttons, footers), by that chrome and the vertical offset it
causes; the loose share is what is left after antialiasing.

**Fixed while comparing**

| Where | Before | Now |
| --- | --- | --- |
| Data grid | no active cell on open, status bar empty | A1 active on open (outline, fill handle, "A1 Count 1") as the reference |
| Filter toolbar | plain row, chips "Status: Open" in one weight, Clear all before the spacer | the toolbar is the card (radius panel, 16 pt padding), chips "Status · In review" (field quiet, value 500), Add filter then Clear all at the end; chips present from the start do not animate in (they reflowed and wrapped mid-spring) |
| Chat thread | words flush to the bubble edge, the add-reaction row under every bubble (36 pt gaps), composer cut off | 16 / 10 pt bubble padding, add-reaction beside the bubble on hover / focus, reactions row only with reactions, composer shrinks to its room |
| Comment thread | body text and composer overran the card | the comment column and the composer shrink to the card; Reply / Edit / Delete in the secondary ink |
| Filter toolbar, narrow | Clear all wrapped alone onto a second line | the chips wrap on their own; Add filter and Clear all stay together at the right of the first line |
| Presence stack | faces wore a 2 pt surface edge and a 1 pt outline, the +N counter the other way round | faces and the counter both wear a 1 pt border edge and a 2 pt surface cut-out |
| Chip widths (filter toolbar) | measured with label tracking, value clipped | measured with the words' own tracking |

**Kept on purpose**

| Difference | Size | Why |
| --- | --- | --- |
| Glyph shapes / advances | most of every strict share | Invar draws with the platform UI face; sizes, weights and line heights follow the reference. |
| Avatars and photos | avatar 2.0 %, card 23.7 %, image compare 60.8 %, carousel 38.8 %, chat 15.6 % (loose) | The reference demos use gradient avatars and photographs; the scenes use initials and flat colour fields (no image assets in the repository). |
| Demo chrome | data grid (title, Reset), timeline (project header, Add update), json viewer (request line, hint), tree table (footer), sortable table (sort strip), metric ticker (heading, Pause stream), chat thread (participants header) | Part of the reference's demo pages, not of the components; it also shifts the component vertically in the frame. |
| Metric ticker position | about 96 pt along | The marquee drifts from the start (32 pt/s); the picture is taken 3 s in, the reference at rest. |
| Hit areas | json viewer rows 36 pt (reference 30), filter chip remove 36 pt, carousel dots one 36 pt strip, data grid header sort buttons inset 4 pt | Repository room rule (≥ 36 pt targets), drawn visuals keep the reference sizes. |
| Corners | json row actions r 5, path copy r 14, comment thread and composer paddings 20 pt, image-compare captions 24 pt (r 12) 10 pt in, reorderable rows 56 pt | The craft gate requires concentric corners; the reference is not concentric there. |
| Data grid scope | — | Group-by, xlsx export, data source, header menus, select / date editors and the hidden-columns menu are not built yet (the rest of the spec is). |
| Add-reaction glyph | — | The icon set has no smile-plus; a drawn glyph stands in (to be upstreamed to invar/icons). |
| Chat panel glide / ticker panel crossfade | — | The words-over-words gate forbids crossfading words: the ticker panel's words change in place while it glides. |
