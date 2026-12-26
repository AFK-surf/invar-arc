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
| Accordion | 56 pt rows, subtle dividers, padded trigger, muted chevron | 44 pt rows between border-colour hairlines, flush 13 / 500 display title (secondary under the pointer), 18 pt chevron (muted, foreground under the pointer, link accent while open), 18 pt under the answer; the height on a .3 s spring, the leaving answer 6 pt up as it clears over 140 ms |
| Tabs | 36 pt pill, borderless track, inactive in secondary ink | 38 pt bordered track (r 14), 32 pt pill (inside a 36 pt hit area), secondary labels, link accent for the chosen one, no hover ink, 12 pt to the panel, whose words come 4 pt across |
| Breadcrumb | 6 pt crumb padding, 600 current | 2 pt padding, r 7, 400 links in secondary ink, 500 current, 27 pt between crumbs |
| Expandable card | r 20, 15 / 600 title, chevron in a disc | r 24 with the 1 pt card shadow, 13 / 500 title, 12 pt muted summary, plain chevron, 19 / 17 header padding |
| Dialog | hairline under the header, bordered close, 17 / 500 title | 400 wide, r 24, 15 / 500 title over 13 pt text, bare 16 pt close, 21 pt padding, the raised shadow; from .96 and 8 pt down on the smooth spring |
| Drawer | 354 wide, shadow, fades on its way out | 352 wide, r 22 on the page side only, a line on that side and under the header, 32 pt bordered close (r 13), no shadow; in on the smooth spring, out over 180 ms, opaque throughout |
| Floating shadows | 24 / 10 pt | large cards 0 20 48 (light 10.5 %), 0 22 55 (dark 34 %); menus, popovers and tooltips 0 1 3 (3.5 %) and 0 8 24 −8 (10 %), dark 0 10 28 −8 (45 %) |
| Scrims | dialog 34 %, drawer = dialog, sheet constant | dialog 22 % (50 % dark), drawer 16 %, sheet 34 % (52 % dark) of which .78 shows at the first detent and all at the tallest; in over 180 ms, out over 140 ms |
| Hover card | inline stats, 600 name, bio in foreground, bare footer | 296 wide, r 20, 48 pt ringed portrait, 14 / 500 name, value-over-label stats under a hairline, 16 pt clock before the footer line; from .96 and 4 pt on the snappy spring, back to both over 120 ms; within 300 ms of another card it opens after 80 ms and only fades |
| Tooltip | 12 / 500 text, r 8, 8 / 5 padding, 6 pt off | 12 / 400 text, 34 pt high, r 14, 13 / 9 padding, 1 pt edge, 8 pt off; after 180 ms, up 4 pt from .97 over 140 ms |
| Popover | 21 / 18.5 pt padding, the large cards' shadow | 19 pt padding inside a 1 pt edge, r 20, 6 pt off; down 4 pt from .975 over 140 ms, back 2.5 pt and to .98 over 120 ms |
| Bottom sheet | 40 pt taller than its detent (its over-pull skirt showed), left-aligned past 576 pt | exactly its detent (the skirt hangs below the room), centred at 576 pt, 36 × 5 grabber, bare 16 pt close in muted ink; up and down on the smooth spring |
| Resizable panels | the grip sat low on the divider | centred both ways |
| Confirm popover | grew out of the button in both directions, muted Cancel, solid tone fill with the inverted label | the card stands at its full 320 at once and opens downwards over 220 ms; Cancel : Confirm .88 : 1, Confirm in the accent, half faint until the phrase matches; the count runs up to each report and reaches 100 % before the card folds back to the button, tinted by its tone |
| Share access | 17 / 600 heading, 32 pt avatars, r 34 | 14 / 500 heading, 28 pt avatars, 16 pt padding, r 32 (concentric with the 32 pt footer pills) |
| Floating surfaces (popover, menus, hover card, tooltip, confirm card, mega panel) | hosted beside their trigger: later rows were drawn over an open menu | hosted at the tree root (scoped to their trigger's life, reading its tokens): nothing made after the trigger covers them |

**Kept on purpose**

| Difference | Why |
| --- | --- |
| Glyph shapes / advance widths | Invar draws with the platform UI face (SF on Apple); the reference uses its web font. Sizes, weights, line heights match. |
| Demo scenery (stoneware product page, "Atlas settings" card, phone mock behind the sheet, image strip, header hero) | Part of the reference's demo pages, not of the components; the remaining % for expandable text, scroll area, bottom sheet, drawer and mega menu is mostly this. |
| Pill r 9 inside the tab track (reference r 11), share panel r 32 | Invar Arc's craft gate requires concentric corners (inner radius = outer radius − inset); the reference is not concentric there. |
| 36 pt hit areas (tabs, crumbs, close buttons) and 36 pt table-of-contents rows (reference about 20 pt) | Repository room rule; the drawn visuals keep the reference's 32 / 26 pt sizes inside them. |
| No backdrop blur under modal scrims | The live page draws none either, though its specification names one. |
| Confirm keeps the accent and shows no fill, and neither a wrong phrase nor a failure shakes the card; the tab panel moves 4 pt, not 8; a hover card's rows come together | The live page over its specification, which names a danger fill that follows the typing and the progress, 8 pt a shake and a small stagger. |
| A folding confirm card shows its button's words 1–2 frames later; an old tab panel goes one frame sooner | The framework allows no words over words; the reference crossfades them. |
| Drawer / sheet sizes relative to their container | The reference sizes from the viewport; Invar Arc lays the layer over what holds it (a page root gives the same result). |
| Tooltip in its own picture (`shots/w2a-tooltip-{light,dark}.png`), not in `w2a` | One pointer per picture: the overview uses it for the hover card. |

## Not yet in the case framework

The reference here is each component's whole preview (rest, or the open state reached by a press or a hover), not
yet per-control cases in `scripts/uiarc_cases.mjs` / `packages/arc_shots/src/parity.pion`; the audit frames are
`packages/arc_shots/src/w2a_px.pion` (`ARC_SHOTS_SET=w2a-px`).
