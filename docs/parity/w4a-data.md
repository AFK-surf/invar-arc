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

**Fixed (were misses), against the live page at rest and in motion**

Read frame by frame at 60 a second, light and dark, from the rendered page only; ours is drawn from the same scene and
the same presses. Where the page and its published specification disagree, the page wins.

| Where | Before | Now |
| --- | --- | --- |
| Filter toolbar | the menu opened beside its trigger; a field's values replaced the list at once; 36 pt pills | the 32 pt trigger (r 14) grows into the 258 pt menu and back (springs of .155 s and .13 s, its words clearing before the menu's come); a field turns to its values in place and back; a removed chip fades over 100 ms while the rest and the card's height close up behind it |
| Pagination | an edged and shadowed mark, numbers sliding on a 95 ms belt | the accent's soft ground, r 14, on the morph spring; the numbers stand at once where the window then puts them |
| Avatar group | a hovered face's outline turned stronger, its tip came at once | the face comes in front of its neighbours, the tip after 80 ms, up 1 pt; slots open and close on the smooth spring, the chip's count turning; a 2 pt cut-out on each face and 2 pt round it |
| Presence stack | faces 64 % of a face apart | faces 68 % apart, the earlier on top; one leaving goes small and clear over 105 ms; one name label glides between the faces |
| Reorderable list | 54 pt rows with a position number, the dragged row lifted to 1.04 with a deep shadow | 56 pt rows, a 16 pt grip in a 40 pt handle, the dragged row in the accent's soft ground and edge at its own size; rows give way and land on one .29 s spring |
| Sortable data table | 60 pt check column, 14 pt arrows, checked rows washed in ink, the sorted column plain | 36 pt check column, 12 pt cells, a 16 pt arrow, the accent's wash on the sorted column and on checked rows; rows glide to their places |
| Tree table | rows came and went with a short fade and rise | rows open and close on the smooth spring, those closing clearing as they go; indent guides light up along the branch; one button opens or closes every row |
| JSON viewer | 30 pt rows without a gap; the rows under an opened one slid as one block over .56 s | 28 pt rows, 2 pt apart; every row opens and closes its own height; one ground glides to the current row; the search scrolls straight to its match; copy buttons fade over 80 ms; a press gives its row the keys |
| Data grid | 40 pt header; a sort reordered the rows at once; an edit showed nothing of itself | 45 pt header, 52 pt toolbar, 12 pt cells; a sort fades the rows and brings them back in their new order; changed cells wash for .9 s |
| Chat thread | the viewer's bubbles in ink, 36 pt and more high (r 20), 36 pt chips, the picker in the flow, the send disc turned at once | the viewer's bubbles in the accent, 33 pt high (r 16.5, 6 between a group's), attachments over the text and the add-reaction button beside the middle of both (a picture takes the widest bubble's room), reactions and readers under them, 28 pt chips; the picker floats over the bubble (under it near the top); the list glides up as one is sent; a message growing at the foot is glided up to as well; "Jump to latest" once more than 180 pt off the foot; the send disc fills as there is something to send |
| Avatar | a flat face; a status dot of its own size | the page's glass light over the face; the dot at the page's size and place, cut out of the face |
| Badge | wider room, the words rose as they changed | the page's paddings and ground, which fades over 100 ms to and from the outline; words change in place, the width on the morph spring; a removed one closes its room |
| Card | 16 pt sides, the picture grew under the pointer | 17 pt sides (16 and the edge); the picture stays as it is |
| Metric card | the number changed at once, a larger face, more room | its digits roll in place, the page's sizes; the chip's ground is the tone's 12 % (7 % in the dark) over the surface |
| Empty state | a plate under the icon; the words rose as they changed | the icon alone, the page's margins; title and description change in place, each at its own width |
| Tree view | a branch slid in as one block | 36 pt rows 2 pt apart (r 12), each opening its own height on the smooth spring as it comes 8 pt from the left, its words clearing in 50 ms and starting back 4 pt on the way out; a chosen name turns to the accent over 100 ms |
| Code block | 40 pt header, 16 pt sides | 52 pt header, 17 pt sides; the copied tick changes in place |
| Timeline | its own row pitch and markers, a new update faded in at once | the page's days, markers and pitch; the day's count rolls; a new update makes its room from the top and comes 12 pt; a detail opens under its row on the smooth spring |
| Kbd | a 1.5 pt ledge, the edge blended, 260 ms back | a 1 pt ledge (2 at the large size); the edge changes at once, ground and sign go back in 100 ms, the cap rises over 160 ms |
| Status dot | the ring and the words changed on their own | ground, ring and words change together over 170 ms, the width on the morph spring |
| Presence stack, Escape | the list closed without showing where the focus went | the focus ring comes on the button after the list has closed, however it was opened |
| Animated counter | the text face, 28 pt high, a turn over .6 s, a new leading figure whole at once | the display face, 0.03 em close, a 24 pt line 8 pt under its label; a turn over .29 s as the page's; a new figure's column clears in as it opens |
| Image compare | r 16, text buttons 36 pt high in a bar of its own; the divider eased on the smooth spring wherever it went | the page's frame (r 20), captions, handle and Horizontal / Vertical and Centre buttons; the divider swings to its other way about its middle, goes to a pressed place on the snappy spring and keeps to a pointer that drags it; the handle stretches with its speed |
| Carousel | buttons, dots and gaps of its own sizes; the dots each took their own turn | the slides beside the one in view at .9 and half clear, taking size and strength from how far they are; dots in one strip, their mark shared between two as it goes; previous, next and pause at the page's sizes |
| Card stack | buttons of its own, 40 pt high; the pile on the snappy spring; a thrown card left on a fade of its own; the card stood off the hand as it leaned | cards 12 pt apart from the bottom edge, leaning about the middle the way they are held; a thrown card goes 1.59 widths on with its speed, whole for 80 ms and clear 200 ms later; stamps in the corners; undone, it comes back the way it went |

**Kept on purpose**

| Difference | Size | Why |
| --- | --- | --- |
| Glyph shapes / advances | most of every strict share | Invar draws with the platform UI face; sizes, weights and line heights follow the reference. |
| Avatars and photos | avatar 2.0 %, card 23.7 %, image compare 60.8 %, carousel 38.8 %, chat 15.6 % (loose) | The reference demos use gradient avatars and photographs; the scenes use initials and flat colour fields (no image assets in the repository). |
| Demo chrome | data grid (title, Reset), timeline (project header, Add update), json viewer (request line, hint), tree table (footer), sortable table (sort strip), metric ticker (heading, Pause stream), chat thread (participants header) | Part of the reference's demo pages, not of the components; it also shifts the component vertically in the frame. |
| Metric ticker position | about 96 pt along | The marquee drifts from the start (32 pt/s); the picture is taken 3 s in, the reference at rest. |
| Hit areas | filter chip remove 36 pt, carousel dots one 36 pt strip, data grid header sort buttons inset 4 pt | Repository room rule (≥ 36 pt targets), drawn visuals keep the reference sizes. |
| Corners | json row actions r 5, path copy r 14, comment thread and composer paddings 20 pt, image-compare captions 24 pt (r 12) 10 pt in | The craft gate requires concentric corners; the reference is not concentric there. |
| Chat panel glide / ticker panel crossfade | — | The words-over-words gate forbids crossfading words: the ticker panel's words change in place while it glides. |
| New words after old | 1–3 frames | The framework allows no words over words: where the page crossfades a label, a menu's pages, a count or a chip, ours follow one another. |
| Filter chips on their way out | — | The page's chips first go a little the wrong way and its card closes late; ours close up directly. |
| Reorderable drag | — | The page's row jumps as it is taken and once more about 24 frames on; ours follows the pointer. |
| Data grid sort | — | The specification has the rows slide; the page fades them in place, and so do we. |
| Tree table Reset, JSON typeahead | — | The page's Reset stays enabled with nothing to reset; its typeahead finds only rows in sight, and so does ours. |
| Chat readers | — | A reader's face flies to what they read next, as the specification says; the page's demo never shows it. |
| Card's picture, kbd's release, status words | — | The specification has the picture grow under the pointer and the cap take 260 ms to rise; the page does neither, and neither do we. |
| Code block's face | about 8.0 pt a character against 7.73 | The platform's monospaced face is wider. |
| Counter's turn | .29 s against .6 s | The specification says .6 s; the page turns twice as fast, and so do we. |
| Image compare, the divider in a hand | one pointer step | Ours is drawn where the last pointer event had it, the page a step further on; both rest in one place. |
| Carousel, several slides at once | — | A jump of more than one slide eases the size of the slides it passes, which would otherwise stop dead; single steps are the page's. |
| Carousel, first and last slide | — | The page's disabled button keeps a trace of its hover ground and edge; ours is the plain disabled button. |
| Card stack, quick throws | — | At most two cards are on their way off at once; a third takes the place of the first. |
| Card stack, the stamp of a small card | — | The framework allows no words over words: the stamp has its own ground over what is written there. |
