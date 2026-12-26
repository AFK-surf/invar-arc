# Wave 7B parity: effects

The fifteen components of `packages/arc_fx`, each compared with its live preview on <https://uiarc.dev> (light and
dark, neutral accent, 2×). The heat-map sheets are not committed (each triple is several MB); they are produced by the
commands below and were reviewed row by row.

## Method

1. **Reference.** `node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>` keeps each preview
   (`preview.png`, light and dark) and its served rules (`rules.css`, read for sizes, radii, colours and type). The
   Wave 7B entries of `scripts/uiarc_cases.mjs` take the whole preview.
2. **Ours.** `packages/arc_shots/src/w7b.pion` draws each effect in a frame the size of its preview with the reference
   demo's words and values (`ARC_SHOTS_SET=w7b-px ARC_SHOTS_OUT=<out> $PIONC run packages/arc_shots`, Metal, 2×). Effects
   that move on their own are drawn at rest: the orbit and the wheel paused, the charge session at speed 0, the
   onboarding hint and the dot matrix at their key poses, the image trail as its intro sweep held on screen.
3. **Compare.** `python3 scripts/parity_px.py --wave w7b --ref <captures> --cand <out>` moves our frame onto the
   reference by the offset between the two content boxes, then writes a half-size triple per slug and theme
   (reference | Invar Arc | heat map) and `scripts/pixel_compare.py`'s metrics.

Share of pixels differing by more than 24 / 255, first draw → after the fixes:

| Component | light | dark |
| --- | --- | --- |
| `<CelebrateButton>` | 0.27 % → 0.07 % | 0.27 % → 0.06 % |
| `<SlideToConfirm>` | 1.88 % → 1.88 % | 1.86 % → 1.86 % |
| `<ChargeSession>` | 3.38 % → 3.41 % | 3.20 % → 3.33 % |
| `<ArmingSwitch>` | 15.14 % → 11.71 % → 11.13 % (shader metal) | 23.41 % → 16.11 % → 8.93 % (shader metal) |
| `<PadlockToggle>` | 2.58 % → 2.51 % → 1.84 % (shader metal) | 3.47 % → 3.39 % → 1.73 % (shader metal) |
| `<DotMatrixLoader>` | 2.17 % → 2.43 % | 2.12 % → 2.35 % |
| `<StickerPeel>` | 5.98 % → 0.84 % | 6.57 % → 2.01 % |
| `<TicketTear>` | 2.79 % → 2.23 % | 4.48 % → 4.25 % |
| `<OrbitLogos>` | 2.34 % → 2.00 % | 2.34 % → 2.34 % |
| `<PrizeWheel>` | 5.86 % → 6.09 % | 9.17 % → 9.45 % |
| `<DotGrid>` | 1.34 % → 1.34 % | 1.07 % → 1.07 % |
| `<ImageTrail>` | 35.19 % → 44.64 % | 4.17 % → 33.31 % |
| `<GravityWell>` | 42.56 % → 42.56 % | 42.32 % → 42.32 % |
| `<GestureOnboarding>` | 6.01 % → 4.53 % | 6.59 % → 4.63 % |
| `<CursorTrailDraw>` | 1.12 % → 0.78 % | 1.13 % → 0.86 % |

A few rows rose while the scene became the reference's: the image trail's first frame showed one stray photo (now its
intro sweep of seven, as the preview), the dot matrix's dots grew to the reference's size, the wheel kept the reward
card's room. Where the share is high the heat map is photographs and brushed metal, not layout (see below).

Overview: `shots/w7b-light.png`, `shots/w7b-dark.png` (every effect in its frame, violet accent; `ARC_SHOTS_SET=w7b`).

## Fixed (were misses)

| Where | Before | Now (as the reference) |
| --- | --- | --- |
| Celebrate button | 15 pt label, 16 pt side padding (119 pt wide) | the small type size (13 pt) with 21 pt sides: 110 × 40 pt |
| Dot grid, gravity well | every dot or tile placed analytically from the lens or well: no wake | each dot (and each tile, place and scale) rides a damped spring of its own, so a fast pointer leaves a jelly wake that wobbles and settles; the springs are stepped only while something moves and the tree goes idle once all have settled |
| Padlock, arming switch metal | rows of flat streaks over flat shapes (36 on the padlock, 28 on the plate); the padlock's parts rebuilt as polygons every frame it moved | drawn by fragment shaders: continuous anisotropic brushed steel and aluminium, a round shaded shackle that lifts and swivels, the keyhole sunk in its well with its glow, the plate's screws and engraving; uniforms change as it moves, nothing rebuilt on the CPU. Without a GPU (headless) a plain drawing of a few parts, no streaks; nothing left on the GPU once unmounted |
| Padlock, arming switch hover | no hover light | a specular streak glides across the metal from the side the pointer came in and follows it, the panel leans toward it, a closed arming cover lifts off its seat; only while hovered or settling back, nothing at rest, none with reduced motion |
| Sticker peel | upright stickers (a node turns what it draws, not what it holds); the whole surface collapsed in a centring frame | every part of a sticker turns with it (die cut, face, words, fold); the surface fills its frame |
| Sticker faces | the logo sticker dark in both themes | the accent face, light in the dark theme |
| Orbit | six logos on the inner ring, rings in phase | five inner and nine outer, the outer ring a third of a step back; the panel 20 pt lower; the hint centred |
| Prize wheel | 17 pt title, 15 pt slice words, 20 pt rim, the odds jumping up while no prize is shown | 18 pt title, 16 pt slice words, 24 pt rim, a 22 pt pointer; the reward card's room kept before a prize lands |
| Ticket | 104 pt stub, roomier body | the demo's 96 pt stub; the body's gaps as the reference's |
| Arming switch | the plate high under the heading; the cover opaque | 50 pt of stage above the plate (room for the lifted cover); the cover translucent (0.5 light, 0.3 dark) over its well |
| Dot matrix | 3.9 pt brightest dot; no cell rules | 4.4 pt dots; the demo grid's hairlines between cells |
| Charge session | the 50 % axis label a third of the way across; packets crowding the cable | labels at 0, the middle and the end; 12 packets; the curve's taper as the reference's (0.26 of peak at 80 %) |
| Gesture onboarding | a 428 pt card (read off the wrong scale) | the reference's 521 pt card, 504 × 453 stage, 15 / 13 pt rows |
| Gesture onboarding steps | 6 pt dots, an 18 pt pill | the reference's 8 pt dots and 22 × 8 pt pill, the first pill where the reference's starts |
| Cursor trail draw | the item count off its line; a toolbar 390 pt wide; the selected tool unmarked | the count centred on the title's line; 40 pt tools 1 pt apart; active Pen and Snap shapes buttons use soft accent fill + accent stroke, snap pill shows short shape name with accent check |
| Celebrate button | pill corners (`h * 0.5`) | 13 pt rounded-rect corners matching live v2 |
| Slide to confirm | translucent 8% fill, muted track remaining under collapse, muted chevron/spinner | solid accent liquid fill, richer muted track fading cleanly on collapse, accent chevron and spinner, solid accent check disc on confirm |
| Ticket tear | detached the left body instead of the right stub | body stays anchored (20 pt left corners) while the right accent stub leans, detaches, tilts, falls, and fades on tear |
| Dot matrix loader | 362 ms delay before glyph colour on success/failure; grey inactive dots | immediate glyph colour transition with soft tinted inactive grid (5 variants in 1 row) |
| Image trail | 161 × 201 pt portrait cards with 90 pt spacing | 116 × 116 pt square cards with 55 pt spacing |
| Orbit logos | bordered active chip, solid connected dot, long idle hint, legacy detail card | soft accent active chip (no border), green check badge on connected logos, `"Choose an integration."` hint, v2 detail card (`< > ×`, soft green `✓ Connected` pill, `Docs ↗`) |
| Prize wheel | muted hub/pointer, left-aligned idle heading, quick click ignored | solid accent hub with white `Spin` + 12-o'clock dot, solid accent pointer, featured slice text in accent, centred idle heading/hint, quick click spins at medium strength |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Glyph shapes and advances | the words in every row | Invar draws with the platform UI face; the reference with its web font. Sizes, weights and line heights match. |
| Photographs (gravity well tiles, image trail, onboarding avatars, slide avatar) | gravity well 42 %, image trail 33–45 % | The repository carries no photographs: the demos draw gradients in their place. Tile and photo geometry (61 pt tiles 9 pt apart, 168 × 210 pt photos, 14 pt corners) match; the heat map is the pictures' content. |
| Brand marks (orbit logos) | ~2 % | The demo draws generic icons in the brands' colours instead of trademarked marks. |
| Brushed metal grain (arming switch, padlock) and the wheel hub's chrome | arming 9–11 %, wheel 6–9 % | The metal is a shader's noise, not the reference's texture image: the grain differs pixel by pixel while its direction, contrast and shading match. The wheel hub stays flat shapes. Geometry (plate, screws, cover, bat, lamp, shackle, keyhole) follows the reference. |
| Concentric corners | charge session card r 34, arming card r 35, onboarding card r 33.5 (reference 24) | Invar's craft gate: a corner holding a round control is the control's radius plus its inset. |
| Captured mid-motion | celebrate (rest), image trail (intro sweep), cursor board (an intro stroke) | Ours are drawn at rest or at a fixed pose so the pictures are deterministic. |
| Idle drift (wheel before the first spin) | — | Implemented, off when `paused`, after a spin and with reduced motion. |
| Ready light beat, lamp breath | — | Kept still at rest for the same reason; the lamp lights, holds and changes colour as specified. |
| Arming cover colour | neutral accent: the foreground, translucent | The reference preview draws the neutral cover in the theme's ink; other accents get the specified safety red. |
| Gesture onboarding step pitch | 36 pt between dots (reference 24) | Each dot is a 36 pt pointer target; on the reference's pitch the targets would be drawn over each other. |
| Gesture onboarding action width | the button fits its word (reference: 124 pt for Skip, Next and Finish) | `arc_actions`' button sizes to its words and takes no fixed width; giving it one is a change to that package, left to its own PR. |
| Gravity well keyboard ring | a 2 pt outline round the current tile | The well itself shows where the keyboard is, as specified; the ring makes the focus visible to the craft gate. |
