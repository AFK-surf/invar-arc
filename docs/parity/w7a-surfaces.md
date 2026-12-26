# Wave 7A parity: surfaces

The thirty-two components of `packages/arc_surfaces` (navigation and menus, glass, card stacks and galleries,
dashboards, time, terminal and morphing feedback), each compared with its live preview on <https://uiarc.dev> (light
and dark, neutral accent, 2×). The heat-map sheets are not committed (each triple is several MB); they are produced by
the commands below and were reviewed row by row.

## Method

1. **Reference.** `node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>` keeps each preview
   (`preview.png`, light and dark) and its served rules (`rules.css`, read for sizes, radii, colours and type). The
   Wave 7A entries of `scripts/uiarc_cases.mjs` take the whole preview (no per-control cases).
2. **Ours.** `packages/arc_shots/src/w7a.pion` draws each surface in a frame the size of its preview with the reference
   demo's words and values (`ARC_SHOTS_SET=w7a-px ARC_SHOTS_OUT=<out> [ARC_SHOTS_ONLY=<slug>] $PIONC run
   packages/arc_shots`, Metal, 2×). Surfaces that play on their own are drawn at rest (the code steps and the
   terminal paused, the link composer without auto play).
3. **Compare.** `python3 scripts/parity_px.py --wave w7a --ref <captures> --cand <out>` moves our frame onto the
   reference by the offset between the two content boxes (refined by the best match within a few pixels), then writes
   a half-size triple per slug and theme (reference | Invar | heat map) and the metrics of `scripts/pixel_compare.py`.

The overview pictures `shots/w7a-{light,dark}.png` are drawn at 1× (2646 × 6011): the 32 frames at 2× would make
each about 5292 × 12022 and over 8 MB. Every `w7a-px` frame compared here is drawn at 2×, as the references are.

## Metrics

Share of pixels differing by more than 24 / 255 (light / dark), at the first full run of all 32 frames and after the
fixes below. Most of what is left on the photo surfaces is the photographs themselves (see *Kept on purpose*).

| Component | First full run | Now |
| --- | --- | --- |
| Share sheet | 0.21 % / 0.20 % | 0.21 % / 0.20 % |
| Action morph | 1.95 % / 2.06 % | 1.95 % / 2.06 % |
| Morph nav | 1.24 % / 1.13 % | 0.95 % / 0.96 % |
| Dock | 7.79 % / 10.36 % | 7.86 % / 10.42 % |
| Liquid tab bar | 0.94 % / 0.91 % | 0.94 % / 0.91 % |
| Orbit menu | 19.61 % / 22.98 % | 19.59 % / 22.88 % |
| Gooey menu | 1.42 % / 1.35 % | 1.42 % / 1.35 % |
| Glass menu | 43.97 % / 44.53 % | 43.97 % / 44.53 % |
| Glass segmented | 53.23 % / 52.79 % | 53.23 % / 52.79 % |
| Glass card | 34.28 % / 34.29 % | 32.66 % / 30.39 % |
| Glass tabbar | 0.80 % / 0.55 % | 0.80 % / 0.55 % |
| Sheet stack | 1.68 % / 2.67 % | 1.68 % / 2.67 % |
| Wallet stack | 6.08 % / 6.20 % | 6.08 % / 6.20 % |
| Control center | 6.92 % / 7.53 % | 5.15 % / 8.20 % |
| Card to article | 48.76 % / 48.78 % | 48.76 % / 48.78 % |
| Link unfurl | 2.46 % / 2.85 % | 2.45 % / 2.85 % |
| Product gallery | 30.14 % / 30.32 % | 30.14 % / 30.32 % |
| Lightbox gallery | 58.20 % / 39.58 % | 58.20 % / 39.58 % |
| Photo grid | 47.37 % / 47.34 % | 47.37 % / 47.34 % |
| Infinite moodboard | 66.08 % / 63.82 % | 66.08 % / 63.82 % |
| Now playing | 0.88 % / 0.86 % | 0.88 % / 0.86 % |
| Booking pill | 0.14 % / 0.32 % | 0.14 % / 0.32 % |
| Activity rings | 5.69 % / 5.12 % | 5.69 % / 5.12 % |
| Time dial | 3.49 % / 3.04 % | 3.47 % / 3.02 % |
| Date reel | 5.55 % / 5.46 % | 5.55 % / 5.46 % |
| Keycap keyboard | 10.00 % / 14.46 % | 9.55 % / 13.92 % |
| Code magic move | 1.75 % / 1.80 % | 1.75 % / 1.80 % |
| Typewriter terminal | 2.12 % / 0.95 % | 2.12 % / 0.95 % |
| Stretch refresh | 4.47 % / 4.36 % | 4.38 % / 4.38 % |
| Feedback morph | 3.81 % / 3.81 % | 3.81 % / 3.81 % |
| Morph loader | 0.69 % / 0.52 % | 0.69 % / 0.52 % |
| Skeleton morph | 0.08 % / 0.07 % | 0.08 % / 0.07 % |

## Fixed (were misses)

| Where | Before | Now (matches the reference) |
| --- | --- | --- |
| Control center | the panel took its content's height (380 pt), the toggle tiles put their words right under the icon | 360 × 396 pt with rows of 84 and 104 pt, each narrow tile keeps its icon at the top and its words at the bottom (status at 12 pt), the meters centred in the rest |
| Keycap keyboard demo | the layout switch sat at a fixed height and was covered by the (wider, see below) board | the switch follows the board 16 pt under it, as the demo's grid gap |
| Glass card demo | 346 pt wide | 360 pt, the demo's own `max-width`; the card keeps its 4 : 5 ratio |
| Stretch refresh rows | the rows slid down as one block while pulled | the gaps between rows open with the pull (by its damped stretch) and spring shut on release or when the refresh is done; reduced motion: no spread |
| Liquid tab bar lens | the lens slid as one rigid shape and stopped dead at the ends | two edges on their own springs: a fast drag stretches the lens the way it goes, a hovered neighbour pulls its near edge, past either end it presses against the bar's wall and squashes under growing resistance (never drawn outside the bar) and springs back; reduced motion jumps |
| Date reel | a flat list, every entry the same size | a drum: each entry follows the drum's projected position, width, cosine height and fade (20° apart), using glyphs from the shared atlas in the main scene. The lens and its neighbours stay whole 36 pt targets |
| Card to article | 28 pt cards with the tag 12.5 pt in | 26 pt, as the reference's cards, with the tag inset kept concentric |
| Time dial | the city list ran the full width; zone icons centred on two-line rows; the side quarter labels (10 pt) straddled the long ticks and met the outer city's mark ("6 AM" against "TYO"); city codes sat 15 pt straight in from their marks | the list stops at 420 pt; icons sit on the city's first line; quarter labels 9.5 pt just inside their ticks, orbits 60 – 74 pt, each code beside its mark toward the middle (after a mark at the left, under one at the top), as the reference sets them |
| Keycap keyboard | no caret; new characters appeared at once | the accent caret (2 × 32 pt) before the placeholder and after the text, still while typing and blinking (half of each 1.06 s) 600 ms after the last key; the newest character fades in over 140 ms; neither where motion is reduced |
| Product gallery | 56 pt thumbnails | 60 pt, as the reference's strip |
| Typewriter terminal | the progress bar moved as its percentage gained a digit; the scrubber jumped from the end to the start on each loop | the percentage is padded to three figures (the bar holds its place); the scrubber glides home during the rest before the loop |
| Wallet stack | the face's details were placed in fixed points; the network mark sat on its own line | every detail placed in hundredths of the card's width (the reference's container units), the ring mark after its name |
| Morph nav | a brand mark without a name still drew an empty pill | the mark alone is a 36 pt icon button named Home |
| Dock / orbit menu demos | one canvas card; the photo card's image overran its rounded corners | the second canvas card ("Ocean Beach, dusk"); the photo card clips its image to its corners |

## Kept on purpose

| Difference | Why |
| --- | --- |
| Photographs drawn as two-tone gradients (glass menu, glass segmented, glass card, card to article, product gallery, lightbox gallery, photo grid, infinite moodboard, wallet / dock / orbit scenery) | The repository ships no photographs (licensing and size); every image slot takes an `ArcPicture` whose `tone` stands in until a caller gives a source. This is nearly all of the 30–66 % on those surfaces: the layout, corners, chrome and words over the pictures line up (see the triples). |
| Lightbox gallery columns | The reference preview shows seven of the eight photos at staggered heights (columns of three, three and one, apparently caught while photos were still loading); ours shows the settled masonry of all eight. |
| Infinite moodboard tile placement | The reference scatters its tiles by its own layout; ours gives each photo its own cell of a repeating grid (no photo beside a copy of itself). |
| Keycaps on a 37 pt pitch (reference about 29 pt at this width) | The 36 pt room rule for every pointer target; the board is about 40 pt wider and 30 pt taller. |
| Date reel shown at rest on the chosen time | The reference capture is mid-spin (Today 7:45 while the header reads 9:00). |
| Radii of the share sheet (26), action morph (24), feedback morph (30), control center panel (42, tiles 32) | Concentric with the round controls in their corners (craft gate). |
| Link unfurl: links in a lane under the words, favicon as a letter disc | A lane keeps every link a whole 36 pt target that never breaks across lines; the composer, cards and folding work as specified. |
| Demo control icons (activity rings: clock, pen, file, undo for timer, pencil, book, rotate) | The nearest names in `invar/icons`; the controls belong to the demo, not to the component. |
| Demo scenery (comment pins and dot grid on the dock canvas, avatar on the orbit card, "Reset photo" button) | Part of the reference demos, not of the components. |
| Dark-theme percentages of control center, sheet stack, link unfurl, booking pill, code magic move and lightbox gallery | The aligner's content box slips on these dark frames (offsets of 27–244 px instead of a few); their light rows, which align, are the measure. |
| Glyph shapes / advance widths | Invar draws with the platform UI face; the reference uses Inter. Sizes, weights and line heights match. |

## Live v2 alignment (Batch 5 — first 13 surfaces)

- `00_parts::pill_button`: `look=2` solid primary CTAs switched to `palette.accent` ground with `palette.accent_foreground` ink.
- `ActivityRings`: selected day cell now uses soft `faded(accent, 0.14)` fill and `accent` label ink.
- `BookingPill`: trigger calendar icon uses `accent`; expanded date-strip lens and selected time slot use `accent` ground + `accent_foreground` ink.
- `CodeMagicMove`: active step indicator pill fill switched to `accent`.
- `ControlCenter`: active tile uses `faded(accent, 0.14)` ground with solid `accent` icon disc (`accent_foreground` icon); lit volume/text-size meter bars switched to `accent`.
- `DateReel`: selected reel lens tinted with `faded(accent, 0.12)` + subtle accent edge; active preset pill uses `faded(accent, 0.14)` + `accent` text/edge; `Schedule` CTA uses solid `accent` + `accent_foreground`.
- `FeedbackMorph`: trigger icon uses `accent`; expanded `Send` CTA uses `accent` ground + `accent_foreground` text/icon.
- `GooeyMenu`: trigger FAB, action bubbles, and retracting necks/drops switched to `accent` with `accent_foreground` icons.
- `KeycapKeyboard`: `Return` / accent cap uses `accent` face with `accent_foreground` icon.

## Live v2 alignment (Batch 6 — last 13 surfaces)

- `00_parts::count_badge`: badge ink on `palette.accent` uses `palette.accent_foreground` directly so dark mode stays white-on-blue.
- `LinkUnfurl`: send circle button switched to `accent` ground + `accent_foreground` icon.
- `LiquidTabBar`: gliding lens pill and notification count badge switched to `accent` ground with `accent_foreground` icons/labels (and inverted white badge when covered by the lens).
- `NowPlaying`: filled expanded play/pause disc switched to `accent` + `accent_foreground`; played waveform bars switched to `accent`.
- `ProductGallery`: selected thumbnail ring, color swatch ring, and active size pill switched to `accent` (`accent_foreground` ink).
- `ShareSheet`: `Share` trigger pill, morph start ground, and bottom `Send` CTA switched to `accent` + `accent_foreground`.
- `TimeDial`: dial hand, home sun/moon knob (`accent_foreground` glyph), and selected home city row (`faded(accent, 0.12)` + `accent` city name) aligned with live v2.

## Live v2 alignment (Final polish)

- `00_parts::icon_button`: `solid=true` circular next/action buttons (used by `BookingPill` step transitions) switched to `palette.accent` ground with `palette.accent_foreground` icon.
- `FolderStack`: flipped frosted folder polarity to match live v2 high-contrast styling (dark smoked frosted folder in light mode, bright frosted folder in dark mode).
- `WalletStack`: replaced the `radio` glyph with 3 concentric NFC arcs (`paint::arc`) and increased rear-card rest peek (`36pt`, `stack_top=116pt`) so rear card headers are clearly legible at rest.
- `TimeDial` & `MorphLoader` (`w7a.pion`): removed the `1px` border on the selected home city row (`edge=(0, 0)`) and softened its fill (`0.08` light / `0.14` dark); switched `Find overlap` and `Succeed` demo CTA buttons to `variant={.Primary}`.
- `KeycapKeyboard`: converged output/placeholder type size to `20pt` and caret height to `22pt` (keeping the idle caret before the placeholder per `keycap_keyboard_test.pion`).
