# Wave 7C-3 parity: the microphone components

The two components of `packages/arc_audio` (`<VoiceOrb>` with its demo `<VoiceMode>`, and `<VoiceRecorder>`), each
compared with its live preview on <https://uiarc.dev> (light and dark, neutral accent, 2×) in every state the preview
reaches: the orb at rest and in a live session, the recorder at rest, recording and in review. Both read a real
microphone through Invar's `ui::MicStream` (RMS, peak and log-spaced bands; six hosts); the offscreen host and the
headless reference browser have none, so both sides draw their simulated voice here. The heat-map sheets are not
committed; they are produced by the commands below and were reviewed row by row.

## Method

1. **Reference.** `node scripts/capture_uiarc_ref.mjs --slug <slug> --cell 640x560 --out <captures>/<slug>` takes the
   whole preview in each state of `scripts/uiarc_cases.mjs` (`rest`, `live`; `rest`, `recording`, `review`: the
   preview's own buttons pressed) and keeps its served rules (`rules.css`, read for sizes, radii, colours and the
   capsule's mix); `node scripts/capture_uiarc_scene.mjs --preview --slugs voice-orb,voice-recorder` gives every
   element's box (the orb's 200 pt canvas, the bubbles' 3 pt bars on a 5 pt pitch, the composer's 48 pt buttons).
2. **Ours.** `packages/arc_shots/src/w7c3.pion` draws each demo in the reference cell, the preview's frame centred, with
   the reference demo's words and values, and drives it into each state with the same presses
   (`ARC_SHOTS_SET=w7c3-px ARC_SHOTS_OUT=<out> $PIONC run packages/arc_shots`, Metal, 2×).
3. **Compare.** `python3 scripts/parity_px.py --wave w7c3 --ref <captures> --cand <out>` moves our frame onto the
   reference by the offset between the two content boxes (looked for past the frame's corners in a state's cell), then
   writes a half-size triple per slug, state and theme (reference | Invar Arc | heat map) and
   `scripts/pixel_compare.py`'s metrics.

Share of pixels differing by more than 24 / 255, first draw → after the fixes:

| Component, state | light | dark |
| --- | --- | --- |
| `<VoiceOrb>` (`<VoiceMode>`), rest | 1.02 % → 0.88 % | 0.92 % → 0.78 % |
| `<VoiceOrb>` (`<VoiceMode>`), live | 1.07 % → 0.99 % | 1.19 % → 1.21 % |
| `<VoiceRecorder>`, rest | 2.38 % → 2.22 % | 2.40 % → 2.20 % |
| `<VoiceRecorder>`, recording | 2.34 % → 2.08 % | 2.40 % → 2.16 % |
| `<VoiceRecorder>`, review | 2.63 % → 2.20 % | 2.68 % → 2.25 % |

The live orb in dark stays near its first draw because the final frames are caught later in the session (0:03, as the
reference, instead of 0:01): more of the scripted words show, and they are not the reference's words. Geometry lines up: the orb's
sphere 61.2 pt in radius in a 200 pt orb (the reference's 61.25), the halo out to 1.6 of its radius, two ripple rings while it
listens; the controls pill 44 pt; the recorder's bubbles 44 pt with 32 pt play disks, 3 pt bars on a 5 pt pitch and 22
pt tall, the composer's 48 pt mic, stop and send and 40 pt bin, the 48 pt capsule.

Overview: `shots/w7c3-light.png`, `shots/w7c3-dark.png` (the voice mode live and the recorder recording, violet accent,
2×).

## Fixed (were misses)

| Where | Before | Now (as the reference) |
| --- | --- | --- |
| Orb size | a 60 pt sphere in the 200 pt orb | 61.2 pt (30.6 % of its size) |
| Orb body | a mid grey (the ink mixed the wrong way round) | the foreground lifted a fifth toward the ground: 64 / 255 at the rim in light, 192 in dark |
| Orb halo | a dark ring a sixth of the ink at the sphere's edge | 7 % of the ink at the edge fading to nothing at 1.6 r, in 24 steps |
| Orb light | visible bands in the highlight | 28 soft discs: the highlight peaks at 58 % white up and to the left, no bands at 2× |
| Voice mode card | pinned to the frame's left | 520 pt, centred, its note centred under the controls |
| Voice mode note | shown while live | said at rest; while live only when the microphone cannot be heard (its room kept) |
| Live controls | the round buttons 5 pt from the pill's ends, 2 pt from its top and bottom | 2 pt all round: concentric with the pill's 22 pt ends (Invar's craft audit) |
| Recorder capsule | the accent at 93 % (the mix the wrong way round) | 7 % of the accent in the muted surface |
| Review waveform | a few wide-spaced bars | the take stretched to as many 1.5–3 pt bars as the capsule holds |
| Bubble play disks | 8 pt from the bubble's left, 6 from its top | 6 and 6: a 32 pt disk lies at its own size, its press target reaching to 36 pt past it |
| Stop mark | a box node not concentric with the 48 pt disk | a drawn mark |
| Live v2 accent parity | neutral grey orb, outlined Start pill, grey recorder play/mic buttons, static bubble duration while playing | vibrant accent 3D lit orb with tight upper-left specular glow, solid accent `Start voice chat` pill, accent play disks / outgoing bubble / mic button, `"Record a voice note"` prompt, live elapsed clock while playing |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Avatars | the bubbles' 28 pt avatars | The repository carries no photographs: incoming notes without an `avatar` show the sender's initials on the muted surface; the header's avatar is a painted light. |
| Bubble bar heights | the bars of every bubble | The preview's `voicePeaks` data are its own; `voice_peaks` makes deterministic peaks of the same count (14 + 4/3 of a bar a second) and look (phrases and the dots between). |
| Words and glyphs | the words in every row | Invar draws with the platform UI face, the reference with its web font; sizes, weights and line heights match. The scripted conversation's words are ours. |
| Orb at rest | still | The specification lets idle breathe; Invar Arc keeps nothing reading the frame clock at rest, so idle draws one still frame (the breath's middle). Every live state moves. |
| Orb drawing | one GPU pass | The reference draws a 96-point blob with gradients on a canvas. Here one fragment shader (`orb_glsl`) draws the halo, the ripples, the wobbling body, its shading, its light and the thinking band as smooth radial fields in one pass, redrawn once a frame only while the orb lives or a spring settles (0.06 ms of CPU a frame live); it replaced 66 translucent discs of 48 sides (and the body's 96-point outline) drawn on the CPU every frame, and draws the same picture (47–48 dB PSNR against them at 2×, light and dark, rest and live). Where no shader runs (a host without them, headless tests) 17 discs stand in, each field as dense in total. |
| Phone-off glyph | the handset with a slash | `invar/icons` has no phone-off: the handset icon is cut by a drawn slash. |
| Pause while recording | none | The brief asked for a paused take; the specification records, stops into review (where playback pauses) and sends or discards, so a take does not pause. |
| Simulated voice | both sides | Recording and the orb read the microphone; with none (the offscreen host, the headless browser) both run a simulated voice, so the bars and the orb's level differ by their own simulations. |
