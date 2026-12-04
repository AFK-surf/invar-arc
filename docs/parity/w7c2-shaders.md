# Wave 7C-2 parity: GPU shaders

The five components of `packages/arc_shaders`, each compared with its live preview on <https://uiarc.dev> (light and
dark, neutral accent, 2×). Every one draws with a custom fragment shader on the GPU (`ui::CustomShader`,
`ui::ShaderTarget`, `ui::PingPongTarget`, portable GLSL ES 3.00 translated to Metal, GLES3 / WebGL2 and Direct3D 11);
the pictures below are Metal renders of the real shaders. The heat-map sheets are not committed (each is several MB);
they are produced by the commands below and were reviewed row by row.

## Method

1. **Reference.** `node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>` keeps each preview
   (`preview.png`, light and dark) and its served rules (`rules.css`, read for sizes, radii, colours and type). The
   Wave 7C-2 entries of `scripts/uiarc_cases.mjs` take the whole preview. The capturing browser has no WebGL, so the
   references show each demo's fallback: the ink calm, the mesh as its CSS model, the black hole at rest.
2. **Ours.** `packages/arc_shots/src/w7c2.pion` draws each demo in a frame the size of its preview with the reference
   demo's words and values (`ARC_SHOTS_SET=w7c2-px ARC_SHOTS_OUT=<out> $PIONC run packages/arc_shots`, Metal, 2×): the
   ink at rest, the mesh paused, the inbox before a delete, the spoilers hidden, the sand settled. The same set draws the
   effects mid-run by name (`ARC_SHOTS_ONLY=ink-fluid-run,black-hole-run,sand-text-run`).
3. **Compare.** `python3 scripts/parity_px.py --wave w7c2 --ref <captures> --cand <out>` moves our frame onto the
   reference by the offset between the two content boxes, then writes a half-size triple per slug and theme
   (reference | Invar Arc | heat map) and `scripts/pixel_compare.py`'s metrics.

Share of pixels differing by more than 24 / 255, after the fixes below:

| Component | light | dark |
| --- | --- | --- |
| `<InkFluid>` | 2.27 % | 2.42 % |
| `<GradientMesh>` | 2.50 % | 2.82 % |
| `<BlackHole>` | 3.62 % | 3.69 % |
| `<SpoilerDust>` | 11.41 % | 10.46 % |
| `<SandText>` | 2.54 % | 2.47 % |

Overview: `shots/w7c2-light.png`, `shots/w7c2-dark.png` (2× native pixels, violet accent, every effect caught running:
the ink stirred, two mails falling into the hole, a spoiler blown open, the sand pouring in).

## Fixed (were misses)

| Where | Before | Now (as the reference) |
| --- | --- | --- |
| Mesh falloff | each point faded out at half its spread: islands of colour on the base | the falloff reaches its full spread; the reach ring is drawn at its half-way point (0.52) |
| Mesh drift | the drift's offset at loop share 0 moved a paused design off its saved places | each point's offset is taken less its value at share 0: the loop starts where the design is |
| Mesh layout | inspector rows 0 pt apart, an extra 8 pt above Animate, 36 pt buttons that sized to their words | rows 4 pt apart, the settings' 12 pt gap, 32 pt buttons filling a two-column grid |
| Mesh hint | 1.3 line height (26.5 pt pill) | 1.5 (30.5 pt) |
| Ink hero | the title two separate lines 49 pt apart, the content top-aligned | one balanced 34 pt display heading (1.06 lines), the content centred in the card |
| Ink stir | a move reported twice (as a pointer move and a drag) zeroed the pointer's velocity: faint blots, no swirl | a move counts once; the field carries the ink into wisps |
| Ink start | the ambient stir started at mount | 1.2 s after the scene first runs, as after a last move |
| Spoiler lines | 1.5 line height | the tokens' 1.4 |
| Spoiler photo | the frosted photo's corners square (the blur escaped the clip), dust as dense as on text; revealed, the photo stayed 24 pt too large each way (cut by the clip) | the blur inside the rounded clip; half the grains on a photo; the photo grown past the clip only while frosted, shown whole once revealed |
| Inbox | the Delete button 36 pt | the small 32 pt button |
| Spoiler reveal | blown grains faded out within 8 pt of their homes (the shader's cell search) | each grain flies out from the tap at its own speed under drag and fades over 0.42 … 0.92 s: 11 … 33 pt off words, 20 … 63 pt off a photo (found by tracing the flight backwards); the canvas reaches 44 pt past its boxes, the clock stops when the last grain is gone. A pixel first finds the boxes near it (a pixel near none is clear at once); resting grains are looked for in the 5 × 5 cells round it (was 11 × 11) and only for those boxes; the flight pass runs only in the ring a box's blown grains can be in now |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Glyph shapes and advances | the words in every row | Invar draws with the platform UI face; the reference with its web font. Sizes, weights and line heights match. |
| Spoiler photo | 11 % (the photo and its grains) | The repository carries no photographs: the demo draws a dim room in its place. Its geometry (300 pt, 4:3, 14 pt corners) matches; the grains are seeded, not the reference's. |
| Mesh grain | the canvas's film grain | Seeded per device pixel; the reference's CSS fallback uses an SVG noise. |
| Mesh inspector corners | bar 24 pt (reference 16), first and last swatch 14 pt in (reference 22), base button 17 pt | Invar's craft gate: a round 40 pt button 4 pt inside a corner wants a 24 pt corner, and the swatches sit concentric in it (40 pt cells spread across instead of flex cells). The bottom buttons take 8 pt corners, concentric 16 pt inside the card's 24. |
| Mesh icons | a palette icon for the custom colour (reference: a pipette), refresh for Randomize (reference: shuffle) | `invar/icons` has neither glyph; adding them is an upstream change of its own. |
| Mesh handles | clamped 22 pt inside the canvas (reference 14.5) | The dot's shadow must not be cut by the canvas's clip (craft gate). |
| Save PNG | works where the mesh is drawn on the GPU | The design drawn once more 2400 pixels wide into a texture of its own, read back as a PNG (`ui::ShaderTarget::encode_png`, Wave 9B), saved as `gradient-mesh.png` and handed to `on_png`. Without GPU shaders it is disabled, as the reference's without WebGL. |
| Hide all | 12 pt corner (reference 14) | Concentric 12 pt inside the card's 24 pt corner. |
| Ink, black hole, sand | captured at rest | The references are WebGL-less fallbacks; our pictures are the GPU paths at rest. The running effects are in the overview. |

## Specification over the brief

The brief described the components loosely; `https://uiarc.dev/components/<slug>/markdown` wins where they differ:

- **InkFluid** has no clear, palette or pause props: the spec's are `intensity`, `tint`, `force`, `ambient`,
  `interactive`, `quality` (and the content as children). The ink colour follows the theme's foreground and accent.
- **GradientMesh** is the spec's mesh editor (draggable points, double press to add, inspector, grain, drift, CSS
  export), not a free-running flow shader; `mode=.Background` gives the bare mesh.
- **BlackHole** is the spec's delete transition (`swallow` / `release` on a handle), not a pointer-dragged lensing
  toy.
- **SpoilerDust** is the spec's scope with `Spoiler` blocks and hidden text runs (`SpoilerText`, Invar's way of
  placing a spoiler inside a line), and the sample conversation without children.
- **SandText** is the spec's falling-sand headline (pour, dig, heal, collapse on a new word).

## Notes on the GPU paths

- Idle: every component reads the frame clock only while something moves (a stir, a drift, a reveal, a run, a pour);
  at rest the tree is idle and nothing is drawn (`t.assert_idle()`, `Tree::cycle_read()`), with reduced motion each
  shows a still state. Every shader, target and frame capture is bound to its node and let go on unmount (tested with
  counting shader hooks).
- `capture_frame_snapshot` captures the last presented frame, which may be a partial (damaged) one: the black hole
  and the sand first run a draw (which asks for the whole window) and capture the next frame.
- Multi-input passes (the ink's advection, the sand's mask, the hole's release) rely on `AFK-surf/invar#472` (input
  texture ids read as 4-byte slots), which this wave pins.
