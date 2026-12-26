# Wave 6B parity: AI, growth and diagrams

Heat-map sheets are not committed (each triple is several MB); regenerate them locally with the commands below.

## Method

Reference: each component's live preview on <https://uiarc.dev> captured with headless Chrome over CDP at 2×, light
and dark, neutral accent (`node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>`: `preview.png`
plus the component's own CSS rules, `rules.css`, read for sizes, radii, colours and type). The Wave 6B entries in
`scripts/uiarc_cases.mjs` take the whole preview. Ours: each component alone in its reference preview's frame (627.5 pt
wide, as tall as that preview, muted ground, 20 pt corners) with the reference demo's words, values and scenery
(`ARC_SHOTS_SET=w6b-px`, Metal 2×, `packages/arc_shots/src/w6b_px.pion`; the moving ones are taken at a fixed frame of
their loop, `w6b_px_frame`). `python3 scripts/parity_px.py --wave w6b --ref <captures> --cand <out>` moves our frame
onto the reference by the offset between the two content boxes (refined by the best match within a few pixels), then
writes a half-size triple per slug and theme (reference | Invar | heat map) and the metrics of
`scripts/pixel_compare.py`. Every triple was read side by side; the first pass compared the two pictures by eye
(component by component, light and dark) and fixed each miss before these numbers were taken.

Share of pixels differing by more than 24 / 255 after the fixes:

| Component | light | dark | Component | light | dark |
| --- | --- | --- | --- | --- | --- |
| Provider status | 4.63 % | 4.68 % | Live visitors | 3.11 % | 3.22 % |
| Training run | 2.46 % | 2.33 % | Social proof toast | 0.59 % | 0.36 % |
| AI command | 1.86 % | 1.72 % | Install snippet | 3.35 % | 3.06 % |
| Starter prompts | 3.11 % | 2.93 % | Data flow | 1.51 % | 2.41 % |
| AI mascot | 1.80 % | 1.86 % | Payment flow | 3.10 % | 3.38 % |
| Image reveal | 1.08 % | 1.03 % | DNS resolution | 2.49 % | 2.31 % |
| AI spark | 1.47 % | 1.49 % | Model training | 2.42 % | 2.46 % |
| Pixel mascot | 3.54 % | 3.87 % | Multi region failover | 3.14 % | 3.03 % |
| Ghost mascot | 3.65 % | 3.64 % | Vector search | 1.12 % | 1.26 % |
| Cube mascot | 4.79 % | 5.49 % | Branch graph | 3.33 % | 4.08 % |
| Tone tuner | 6.10 % | 6.25 % | Agent loop | 3.24 % | 3.18 % |
| Upgrade prompt | 3.55 % | 3.43 % | Mixture of experts | 2.58 % | 2.71 % |
| Referral card | 3.34 % | 3.28 % | Speculative decoding | 5.21 % | 4.96 % |
| Trial banner | 1.20 % | 1.26 % | Prompt cache | 2.81 % | 3.04 % |
| Team switcher | 2.31 % | 2.10 % | Reasoning tree | 1.21 % | 1.17 % |

Most of what remains is glyph shapes and advances (every row of words moves a little), and in the diagrams the moment
of the loop each picture catches (a packet or a token a few points along its path): the reference's moment is the page's
own, ours a fixed frame.

**Fixed (were misses)**

| Where | Before | Now (matches the reference) |
| --- | --- | --- |
| Tone tuner | Friendly and Empathetic wore the heart and the filled heart; the scale's words were 14 pt and sat 3 pt low, the sliders 16 pt apart | the smile and the heart outline; 12 pt words 12 pt under the track; the sliders 12 pt apart |
| AI command | the groups stacked flush, each heading 4 pt higher than the last | 4 pt between one group and the next |
| Starter prompts | Shuffle, Analyze and Plan used stand-in icons (refresh, sliders, list) | the shuffle, bar-chart and list-check marks, drawn in the icon set's stroke |
| Install snippet | the package-manager pill (surface-muted on the muted block) did not show; the header stood 4 pt taller | the pill is the foreground at 7%; the header's top and foot match the reference's rendered rhythm |
| Branch graph | sample parents drew the merge line from the wrong commit; branch tips stopped short of their rows | the reference's parents; each tip runs to its row |

**Kept on purpose**

| Difference | Why |
| --- | --- |
| Glyph shapes / advance widths | Invar draws with the platform UI face; the reference uses Inter. Sizes, weights and line heights match. |
| Brand and app marks (providers, frameworks, package managers, apps, payment network) | Drawn from simple shapes in the brand colours; no third-party logo artwork is shipped. |
| Avatars and photos (referral card, social proof toast, image reveal) | Tinted initials and gradient tiles instead of portraits; the image reveal paints a procedural landscape where the demo loads photos. |
| Animated diagrams caught at another moment of their loop | Each picture is one frame of a loop; ours is a fixed frame chosen near the reference's. |
| AI command: the demo's autoplay walkthrough is not drawn | Scenery of the preview page (a scripted cursor), not part of the component. |
| Tone tuner reserves the height of its longest rewrite (the message wraps a word earlier in the reference's face, so its body is taller) | Nothing below moves while a rewrite streams in; most of the tone tuner's 6 %. |
| Team switcher trigger r 20 (reference 14), tile r 8 | Concentric with the 32 pt tile 12 pt in (craft gate). |
| Team switcher chevron, check, role and shortcut on the name's line (reference centred on the row) | The craft gate: a mark beside two lines sits on the first. Same for the provider marks and chevrons (wide rows), the training run's model mark, the data flow and payment flow node marks, the agent loop's check states and the model training ring. |
| Team switcher create pane: back button r 12 at 6 pt in, footer 48 pt with 8 pt at the side | Concentric with the panel's 20 pt corners (craft gate). |
| Install snippet copy buttons 14 pt from the block's side (reference 6), package-manager pill 28 pt tall, r 8, 6 pt in | Out of / concentric with the 14 pt block corner (craft gate). |
| Live visitors lists' foot 20 pt (reference 16) | Keeps the last row's bar out of the card's corner (craft gate). |
| Provider status refresh button 22 pt from the side (reference 16); the 30 day ticks drawn as one picture | Out of the card's corner (craft gate); one drawing instead of 30 marks. |
| AI command bar's right padding 20 (reference 12) | The mode toggle out of the palette's corner (craft gate). |
| Starter prompts composer r 26 (reference 20) | Concentric with the round send button 8 pt in (craft gate). |
| Trial banner (wide) snooze and dismiss faces r 8, 12 pt in | Concentric with the banner's 20 pt corners (craft gate). |
| Image reveal progress pill shadow blur 5 (reference 6) at the medium size | The shadow stays inside the picture's clip (craft gate). |
| Prompt cache 24 pt above and below (reference 20), mixture of experts 24 pt above, reasoning tree footer 24 pt at the sides, speculative decoding transport buttons 6 pt further in | Controls out of the 24 pt card corners they do not follow (craft gate). |
| Social proof toast: an arriving card turns opaque before its words show | The words-over-words gate (the stack's cards overlap as one comes in). |
| Branch graph: a row's words hide while it travels to another place | Rows cross as the strategy changes (words-over-words gate). |
| DNS resolution: each packet leg eases in and out; its tag fades near a node and passes over the nodes' words | Sizes-steady gate (nothing stops dead) and the words-over-words gate. |
| Mixture of experts reserves two lines for the routing note; the image reveal's step count keeps the width of its last count; the failover's traffic split gives each region an equal half; a node's status chip keeps the width of its widest count | Nothing moves while the diagrams count and their notes change length (sizes-steady gate, checked through each whole loop). |
| Tooltips and hover tags drawn simpler (one line, no arrow) | The words and placement match; the reference's arrow is decoration. |
| Live v2 accent parity (`ai-command`, `branch-graph`, `install-snippet`, `referral-card`, `team-switcher`, `upgrade-prompt`) | Active mode/strategy/framework/package tabs, selected command/workspace rows, `referral-card` Send button, and `upgrade-prompt` usage meter aligned to theme `accent` / `accent_foreground` in both light and dark modes. |

## Commands

```sh
node scripts/capture_uiarc_ref.mjs --slug <slug> --out <captures>/<slug>
ARC_SHOTS_SET=w6b-px ARC_SHOTS_OUT=<out> $PIONC run packages/arc_shots     # ARC_SHOTS_ONLY=<slug> for one
python3 scripts/parity_px.py --wave w6b --ref <captures> --cand <out> --out <sheets>
ARC_SHOTS_SET=w6b ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots         # shots/w6b-light.png, shots/w6b-dark.png
```


## Live v2 follow-ups (Batch 5)

- `AiCommand`: mode toggle active pill restored to `surface` + `border_subtle` + resting shadow with `accent` text; selected row keeps soft `accent` ground + `accent` icon with `foreground` label ink.
- `BranchGraph` & `00_parts::tab_list`: active segmented tab indicator restored to `surface_raised` (+ subtle border when ringed/light; `faded(foreground, 0.07)` when unringed) with `accent` text/icon.
- `SocialProofToast`: `Verified` badge icon switched to `accent`.
- `LiveVisitors`: `Live` status rendered as soft green pill (`faded(success, 0.12)` + `success` text, breathing alpha, no left dot).
- `UpgradePrompt`: `Limit reached` status wrapped in soft amber pill (`faded(warning, 0.12)` + subtle amber edge + `warning` ink).
