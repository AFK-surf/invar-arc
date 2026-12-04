# Wave 2A parity: disclosure

Sheets (reference | Invar Arc | heat map, one per component and theme) are regenerated, never committed:
`python3 scripts/parity_px.py --wave w2a --ref <captures> --cand <dir>` after `node scripts/capture_uiarc_ref.mjs
--slug <slug> --out <captures>/<slug>` (the references) and `ARC_SHOTS_SET=w2a-px ARC_SHOTS_OUT=<dir> $PIONC run
packages/arc_shots` (the frames). The original sheets drew the heat map ×3; the shared command draws it ×4.

## Method

Reference: each component's live preview captured with headless Chrome over CDP at 2× (light and dark), computed
styles read from the DOM (sizes, radii, shadows, borders, type, popover offsets, scrim opacity). Ours: the same
component alone in a reference-sized 628 × 520 frame (`ARC_SHOTS_SET=w2a-px`, Metal 2×, neutral accent, the reference
demo's words), aligned by best offset (the demos place components differently), then a ×3 difference heat map.
Share of pixels differing by more than 24/255 after the fixes:

| Component | light | dark | Component | light | dark |
| --- | --- | --- | --- | --- | --- |
| Tabs | 0.8 % | 0.8 % | Dialog | 11.0 % | 4.2 % |
| Breadcrumb | 0.6 % | 0.6 % | Drawer | 15.2 % | 4.4 % |
| Mega menu morph | 4.0 % | 4.0 % | Bottom sheet | 15.9 % | 1.7 % |
| TOC progress | 3.0 % | 2.9 % | Popover | 1.3 % | 1.3 % |
| Scroll area | 7.8 % | 7.7 % | Hover card | 2.4 % | 2.4 % |
| Accordion | 1.6 % | 1.6 % | Tooltip (open) | 1.0 % | 1.0 % |
| Expandable card | 0.5 % | 0.5 % | Share access | 4.0 % | 4.0 % |
| Resizable panels | 0.4 % | 0.4 % | Confirm popover | 3.3 % | 3.2 % |
| Expandable text | 15.6 % | 15.3 % | | | |

**Fixed (were misses)**

| Where | Before | Now (matches the reference) |
| --- | --- | --- |
| Type scale, all | 15 pt labels / 13 pt meta | 13 pt / 500 labels, 12 pt meta, 13 pt / 1.4 body |
| Accordion | 56 pt rows, subtle dividers, padded trigger, muted chevron | 46 pt rows, border-colour hairlines above / between / below, flush text, foreground chevron, answer padding 0 24 18 0 |
| Tabs | 36 pt pill, borderless track, inactive in secondary ink | 42 pt bordered track (r 14), 32 pt pill with border on the surface colour (inside a 36 pt hit area), inactive muted / active near-foreground, 16 pt to the panel, 12 pt panel text |
| Breadcrumb | 6 pt crumb padding, 600 current | 2 pt padding, r 7, 400 links in secondary ink, 500 current, 27 pt between crumbs |
| Expandable card | r 20, 15 / 600 title, chevron in a disc | r 24 with the 1 pt card shadow, 13 / 500 title, 12 pt muted summary, plain chevron, 19 / 17 header padding |
| Dialog / Drawer | no header divider, 28 pt quiet close, 600 title | hairline between header and body, 32 pt bordered close (r 14), 17 / 500 title, 21 pt padding |
| Floating shadows | 24 / 10 pt | 0 20 48 (light 10.5 %), 0 22 55 (dark 34 %) as the reference |
| Scrims | dialog 34 %, drawer = dialog, sheet constant | dialog 44 % (as captured), drawer a third of that, sheet dim follows its height (light at the peek) |
| Hover card | inline stats, 600 name, bio in foreground, bare footer | name 15 / 500, bio secondary, value-over-label stats under a hairline, clock before the footer line |
| Tooltip | 12 / 500 text, r 8, 8 / 5 padding, 6 pt off | 13 / 400 text, r 14, 16 / 12 padding, 1 pt edge, 9 pt off, the reference shadow |
| Bottom sheet | 40 pt taller than its detent (its over-pull skirt showed), left-aligned past 576 pt | exactly its detent (the skirt hangs below the room), centred at 576 pt |
| Resizable panels | the grip sat low on the divider | centred both ways |
| Confirm popover | r 20 card, 36 pt buttons, tinted (not filled) confirm | r 22 card, 40 pt buttons, muted Cancel without border, solid tone fill with the inverted label (the fill had no height: fixed) |
| Share access | 17 / 600 heading, 32 pt avatars, r 34 | 14 / 500 heading, 28 pt avatars, 16 pt padding, r 32 (concentric with the 32 pt footer pills) |
| Floating surfaces (popover, menus, hover card, tooltip, confirm card, mega panel) | hosted beside their trigger: later rows were drawn over an open menu | hosted at the tree root (scoped to their trigger's life, reading its tokens): nothing made after the trigger covers them |

**Kept on purpose**

| Difference | Why |
| --- | --- |
| Glyph shapes / advance widths | Invar draws with the platform UI face (SF on Apple); the reference uses its web font. Sizes, weights, line heights match. |
| Demo scenery (stoneware product page, "Atlas settings" card, phone mock behind the sheet, image strip, header hero) | Part of the reference's demo pages, not of the components; the remaining % for expandable text, scroll area, bottom sheet, drawer and mega menu is mostly this. |
| Pill r 9 inside the tab track (reference r 11), confirm buttons r 6 (reference r 12), share panel r 32, dialog close 10 pt from the corner (reference 17 / 21) | Invar Arc's craft gate requires concentric corners (inner radius = outer radius − inset); the reference is not concentric there. |
| 36 pt hit areas (tabs, crumbs, close buttons) and 36 pt table-of-contents rows (reference about 20 pt) | Repository room rule; the drawn visuals keep the reference's 32 / 26 pt sizes inside them. |
| No backdrop blur under modal scrims | Opacity matches; a blur layer per modal is left out for frame cost. |
| Drawer / sheet sizes relative to their container | The reference sizes from the viewport; Invar Arc lays the layer over what holds it (a page root gives the same result). |
| Tooltip in its own picture (`shots/w2a-tooltip-{light,dark}.png`), not in `w2a` | One pointer per picture: the overview uses it for the hover card. |

## Not yet in the case framework

The reference here is each component's whole preview (rest, or the open state reached by a press or a hover), not
yet per-control cases in `scripts/uiarc_cases.mjs` / `packages/arc_shots/src/parity.pion`; the audit frames are
`packages/arc_shots/src/w2a_px.pion` (`ARC_SHOTS_SET=w2a-px`).
